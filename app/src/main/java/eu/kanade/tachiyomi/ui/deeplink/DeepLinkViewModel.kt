package eu.kanade.tachiyomi.ui.deeplink

import android.content.Context
import androidx.compose.runtime.Immutable
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.Assisted
import dev.zacsweers.metro.AssistedFactory
import dev.zacsweers.metro.AssistedInject
import dev.zacsweers.metro.ContributesIntoMap
import dev.zacsweers.metrox.viewmodel.ManualViewModelAssistedFactory
import dev.zacsweers.metrox.viewmodel.ManualViewModelAssistedFactoryKey
import eu.kanade.tachiyomi.animesource.online.ResolvableAnimeSource
import eu.kanade.tachiyomi.animesource.online.UriType
import eu.kanade.tachiyomi.source.ResolvableSource
import eu.kanade.tachiyomi.source.Source
import eu.kanade.tachiyomi.source.model.SChapter
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import mihon.domain.manga.model.toDomainManga
import mihon.domain.source.interactor.UpdateMangaFromRemote
import tachiyomi.domain.chapter.interactor.GetChapterByUrlAndMangaId
import tachiyomi.domain.chapter.model.Chapter
import tachiyomi.domain.manga.interactor.NetworkToLocalManga
import tachiyomi.domain.manga.model.Manga
import tachiyomi.domain.source.service.SourceManager

@AssistedInject
class DeepLinkViewModel(
    @Assisted query: String,
    private val sourceManager: SourceManager,
    private val networkToLocalManga: NetworkToLocalManga,
    private val getChapterByUrlAndMangaId: GetChapterByUrlAndMangaId,
    private val updateMangaFromRemote: UpdateMangaFromRemote,
    private val context: Context,
) : ViewModel() {

    val state: StateFlow<DeepLinkViewModel.State>
        field = MutableStateFlow<DeepLinkViewModel.State>(State.Loading)

    @AssistedFactory
    @ManualViewModelAssistedFactoryKey
    @ContributesIntoMap(AppScope::class)
    interface Factory : ManualViewModelAssistedFactory {
        fun create(query: String): DeepLinkViewModel
    }

    init {
        viewModelScope.launch(Dispatchers.IO) {
            // INKVERSE pacote 205: URL compartilhada pode
            // vir com titulo junto ("Titulo\nhttps://...");
            // a URL e que resolve, igual ao manga. Sem URL,
            // o texto inteiro segue como busca, como antes.
            val url = extrairUrl(query)
            val busca = url ?: query
            val source = sourceManager.getAll()
                .firstOrNull {
                    it is ResolvableSource &&
                        runCatching { it.isResolvable(busca) }
                            .getOrDefault(false)
                }
            val resource = (source as? ResolvableSource)?.let {
                runCatching { it.resolve(busca) }.getOrNull()
            }
            if (source != null &&
                resource is ResolvableSource.Resource.Manga
            ) {
                val manga = networkToLocalManga(
                    resource.manga.toDomainManga(source.id),
                )
                val chapter = resource.chapter?.let {
                    getChapterFromSChapter(it, manga, source)
                }
                state.update { State.Result(manga, chapter?.id) }
                return@launch
            }

            // INKVERSE pacote 205: nao era manga, tenta o
            // anime certo na fonte instalada que sabe
            // resolver a URL (ResolvableAnimeSource, o
            // mesmo contrato do manga), fora da thread da
            // tela. Fonte que nao resolve, busca global.
            val anime = url?.let { resolverAnime(it) }
            if (anime != null) {
                state.update {
                    State.AnimeResult(anime.first, anime.second)
                }
            } else {
                state.update { State.NoResults }
            }
        }
    }

    private fun extrairUrl(texto: String): String? {
        return Regex("https?://\\S+").find(texto)?.value
            ?.trimEnd('.', ',', ')', ']', '"', '\'')
            ?.takeIf { it.length > "https://".length }
    }

    private suspend fun resolverAnime(
        url: String,
    ): Pair<Long, String>? {
        runCatching { AnimeFontes.carregar(context) }
        for (carregada in AnimeFontes.fontes) {
            val fonte = carregada.fonte as? ResolvableAnimeSource
                ?: continue
            val tipo = runCatching { fonte.getUriType(url) }
                .getOrNull() ?: continue
            if (tipo == UriType.Unknown) continue
            // Episodio resolvido nao traz o anime pai no
            // contrato da fonte; so abre quando a fonte
            // tambem devolve o anime da URL, sem adivinhar
            // endereco nem abrir obra errada.
            val anime = runCatching { fonte.getAnime(url) }
                .getOrNull() ?: continue
            if (anime.url.isBlank()) continue
            AnimeFontes.lembrarAnime(carregada.id, anime)
            return carregada.id to anime.url
        }
        return null
    }

    private suspend fun getChapterFromSChapter(sChapter: SChapter, manga: Manga, source: Source): Chapter? {
        val localChapter = getChapterByUrlAndMangaId.await(sChapter.url, manga.id)

        if (localChapter != null) return localChapter
        val _ = updateMangaFromRemote(manga, updateChapters = true).getOrElse { return null }
        return getChapterByUrlAndMangaId.await(sChapter.url, manga.id)
    }

    sealed interface State {
        @Immutable
        data object Loading : State

        @Immutable
        data object NoResults : State

        @Immutable
        data class Result(val manga: Manga, val chapterId: Long? = null) : State

        // INKVERSE pacote 205: URL resolvida num anime.
        @Immutable
        data class AnimeResult(
            val fonteId: Long,
            val animeUrl: String,
        ) : State
    }
}
