package eu.kanade.tachiyomi.ui.inicio.discovery

import android.content.Context
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import app.inkverse.feature.home.discovery.HomeCatalogFormat
import app.inkverse.feature.home.discovery.HomeCatalogSearchCoordinator
import app.inkverse.feature.home.discovery.HomeCatalogSearchProvider
import app.inkverse.feature.home.discovery.HomeCatalogSearchResult
import app.inkverse.feature.home.discovery.HomeDiscoveryFilter
import app.inkverse.feature.home.discovery.HomeDiscoveryPolicy
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.ContributesIntoMap
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.binding
import dev.zacsweers.metrox.viewmodel.ViewModelKey
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import tachiyomi.domain.source.service.SourceManager

/** UI state for the INKVERSE discovery section. */
data class DiscoveryUiState(
    val query: String = "",
    val isSearching: Boolean = false,
    val result: HomeCatalogSearchResult? = null,
    val errorMessage: String? = null,
    val selectedFormat: HomeCatalogFormat = HomeCatalogFormat.ALL,
    val selectedGenreIds: Set<String> = emptySet(),
    val visibleItemCount: Int = 12,
    // INKVERSE pacote 327: progresso da busca
    // do Descobrir, fontes que ja responderam
    // de quantas foram consultadas.
    val fontesRespondidas: Int = 0,
    val totalFontes: Int = 0,
) {
    val filteredItems
        get() = result?.let { searchResult ->
            HomeDiscoveryPolicy.search(
                searchResult.items,
                HomeDiscoveryFilter(format = selectedFormat, genreIds = selectedGenreIds),
            )
        }.orEmpty()

    val availableGenres
        get() = result?.items.orEmpty()
            .flatMap { it.genreIds }
            .map { it.trim().lowercase() }
            .filter(String::isNotEmpty)
            .distinct()
            .sorted()
}

@Inject
@ViewModelKey
@ContributesIntoMap(AppScope::class, binding = binding<ViewModel>())
class DiscoveryViewModel(
    private val context: Context,
    private val sourceManager: SourceManager,
) : ViewModel() {

    private val coordinator = HomeCatalogSearchCoordinator()
    private val _state = MutableStateFlow(DiscoveryUiState())
    private var searchJob: Job? = null
    val state: StateFlow<DiscoveryUiState> = _state.asStateFlow()

    fun updateQuery(query: String) {
        _state.update { it.copy(query = query.take(120), errorMessage = null) }
    }

    fun selectFormat(format: HomeCatalogFormat) {
        _state.update { it.copy(selectedFormat = format, visibleItemCount = 12) }
    }

    fun toggleGenre(genreId: String) {
        _state.update { current ->
            val normalized = genreId.trim().lowercase()
            val selected = if (normalized in current.selectedGenreIds) {
                current.selectedGenreIds - normalized
            } else {
                current.selectedGenreIds + normalized
            }
            current.copy(selectedGenreIds = selected, visibleItemCount = 12)
        }
    }

    fun showMore() {
        _state.update { it.copy(visibleItemCount = it.visibleItemCount + 12) }
    }

    fun search() {
        val query = state.value.query.trim().take(120)
        if (query.isBlank()) {
            _state.update { it.copy(result = null, isSearching = false, errorMessage = null) }
            return
        }

        searchJob?.cancel()
        searchJob = viewModelScope.launch {
            _state.update {
                it.copy(
                    isSearching = true,
                    result = null,
                    errorMessage = null,
                    selectedFormat = HomeCatalogFormat.ALL,
                    selectedGenreIds = emptySet(),
                    visibleItemCount = 12,
                    fontesRespondidas = 0,
                    totalFontes = 0,
                )
            }
            try {
                // INKVERSE pacote 216: mangas e animes no
                // mesmo catalogo da descoberta.
                val mangas = InstalledSourceHomeSearchProviderFactory(sourceManager).create()
                val animes = InstalledAnimeSourceHomeSearchProviderFactory(context).create()
                // INKVERSE pacote 327: manga e anime
                // intercalados, pros dois lados
                // aparecerem cedo; resultado parcial
                // entra na tela a cada fonte que
                // responde, sem esperar todas.
                val providers = buildList<HomeCatalogSearchProvider> {
                    val maior = maxOf(mangas.size, animes.size)
                    for (indice in 0 until maior) {
                        mangas.getOrNull(indice)?.let(::add)
                        animes.getOrNull(indice)?.let(::add)
                    }
                }
                val result = coordinator.search(query, providers) { parcial, total ->
                    _state.update {
                        it.copy(
                            result = parcial,
                            fontesRespondidas = parcial.providerResults.size,
                            totalFontes = total,
                        )
                    }
                }
                _state.update {
                    it.copy(
                        isSearching = false,
                        result = result,
                        fontesRespondidas = providers.size,
                        totalFontes = providers.size,
                    )
                }
            } catch (error: CancellationException) {
                throw error
            } catch (error: Exception) {
                _state.update {
                    it.copy(
                        isSearching = false,
                        errorMessage = error.message?.takeIf(String::isNotBlank)
                            ?: "Não foi possível pesquisar agora.",
                    )
                }
            }
        }
    }
}
