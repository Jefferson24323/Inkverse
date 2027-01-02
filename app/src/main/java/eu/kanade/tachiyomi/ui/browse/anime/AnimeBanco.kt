package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import app.cash.sqldelight.async.coroutines.awaitAsList
import app.cash.sqldelight.async.coroutines.awaitAsOne
import app.cash.sqldelight.async.coroutines.awaitAsOneOrNull
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import tachiyomi.data.Database
import java.text.Normalizer
import kotlin.math.roundToLong

/**
 * INKVERSE fase 3a: biblioteca, episódios e histórico de anime.
 *
 * Tabelas próprias (`anime`, `anime_episode`, `anime_history`) no
 * mesmo banco SQLDelight do app, criadas pela migração 23 — nenhuma
 * tabela de mangá é tocada, e o backup automático existente não
 * quebra (nesta fase ele ainda não inclui anime). Só entram dados
 * das fontes dos repositórios que o usuário cadastrou.
 */

data class AnimeSalvo(
    val id: Long,
    val fonteId: Long,
    val url: String,
    val titulo: String,
    val capa: String?,
    val totalEpisodios: Long,
    val naoAssistidos: Long,
    val status: Long = 0,
    val incluidoEm: Long = 0,
    val assistidos: Long = 0,
    val emProgresso: Boolean = false,
    val vistoPorUltimo: Long = 0,
    val ultimoEpisodioEm: Long = 0,
    // INKVERSE pacote 202: autor, artista e generos
    // salvos, pra busca da biblioteca achar sem acento
    // igual a Biblioteca de mangas.
    val autor: String? = null,
    val artista: String? = null,
    val generos: String? = null,
)

// INKVERSE (auditoria 69): detalhes salvos de um
// anime, pra tela de detalhes abrir mesmo sem a
// extensao da fonte instalada.
data class AnimeDetalheSalvo(
    val id: Long,
    val titulo: String,
    val capa: String?,
    val autor: String?,
    val artista: String?,
    val descricao: String?,
    val generos: String?,
    val status: Long,
    val naBiblioteca: Boolean,
)

data class EpisodioSalvo(
    val id: Long,
    val url: String,
    val nome: String,
    val numero: Double,
    val assistido: Boolean,
    val posicaoMs: Long,
    val duracaoMs: Long,
)

data class CategoriaAnime(
    val id: Long,
    val nome: String,
    val ordem: Long,
    val total: Long,
)

// INKVERSE pacote 71: pasta da biblioteca de animes.
data class PastaAnime(
    val id: Long,
    val nome: String,
    val ordem: Long,
    val total: Long,
)

data class HistoricoAnimeSalvo(
    val animeId: Long,
    val fonteId: Long,
    val animeUrl: String,
    val animeTitulo: String,
    val capa: String?,
    val episodioId: Long,
    val episodioUrl: String,
    val episodioNome: String,
    val episodioNumero: Double,
    val episodioMiniatura: String?,
    val posicaoMs: Long,
    val duracaoMs: Long,
    val assistidoEm: Long,
    // INKVERSE pacote 203: coracao de favoritar no
    // historico, igual ao manga.
    val naBiblioteca: Boolean = false,
)

data class AtualizacaoAnimeSalva(
    val animeId: Long,
    val fonteId: Long,
    val animeUrl: String,
    val animeTitulo: String,
    val capa: String?,
    val episodioId: Long,
    val episodioUrl: String,
    val episodioNome: String,
    val episodioNumero: Double,
    val encontradoEm: Long,
    // INKVERSE pacote 196: ja comecou este anime
    // (assistiu ou parou no meio), pro filtro.
    val comecado: Boolean = false,
)

// INKVERSE pacote 78: lancamento do calendario, com a data
// do ultimo episodio que a fonte informou (0 = sem data).
data class LancamentoAnimeSalvo(
    val animeId: Long,
    val fonteId: Long,
    val animeUrl: String,
    val animeTitulo: String,
    val capa: String?,
    val status: Long,
    val ultimoEpisodioEm: Long,
    val ultimoEpisodioNome: String?,
    val ultimoEpisodioNumero: Double?,
    val naoVistos: Long,
)

// INKVERSE pacote 96: linha do widget de proximos
// episodios (atualizacao nova ou proximo nao
// assistido de anime em andamento).
data class ProximoEpisodioWidget(
    val animeId: Long,
    // INKVERSE pacote 205: fonte e endereco pra o toque
    // no widget abrir o anime certo.
    val fonteId: Long,
    val animeUrl: String,
    val titulo: String,
    val capa: String?,
    val episodioNome: String?,
    val episodioNumero: Double?,
    val atualizacao: Boolean,
    val encontradoEm: Long,
)

// INKVERSE pacote 91: anime marcado pra assistir
// depois, na ordem em que foi marcado.
data class AnimeAssistirDepois(
    val id: Long,
    val fonteId: Long,
    val url: String,
    val titulo: String,
    val capa: String?,
    val naBiblioteca: Boolean,
    val marcadoEm: Long,
)

// INKVERSE pacote 92: anime sorteado pra assistir,
// com o proximo episodio nao assistido.
data class AnimeSorteado(
    val id: Long,
    val fonteId: Long,
    val url: String,
    val titulo: String,
    val capa: String?,
    val proximoEpisodioNome: String?,
    val proximoEpisodioNumero: Double?,
    val naoAssistidos: Long,
)

// INKVERSE pacote 93: mesmo anime ja na biblioteca
// vindo de outra fonte (aviso de repetido).
data class AnimeRepetido(
    val fonteId: Long,
    val titulo: String,
    // INKVERSE pacote 203: id e url do duplicado, pra
    // migrar ele pra fonte aberta sem salvar duplicado.
    val animeId: Long = -1L,
    val url: String = "",
)

// INKVERSE auditoria 36: numeros da tela de estatisticas.
data class EstatisticasAnime(
    val biblioteca: Long,
    val episodiosAssistidos: Long,
    val tempoAssistidoMs: Long,
    val assistidosSemDuracao: Long,
    // INKVERSE pacote 189 (v56): episodios cuja duracao
    // absurda foi limitada a 6h na conta do tempo.
    val duracoesLimitadas: Long,
    val episodiosBiblioteca: Long,
    val emAndamento: Long,
    val concluidos: Long,
    val historico: Long,
    val categorias: Long,
    val downloadsConcluidos: Long,
    val downloadsNaFila: Long,
    val downloadsBytes: Long,
    val fontesMaisAssistidas: List<FonteMaisAssistida>,
    // INKVERSE pacote 206 (paridade, leva 14): dias
    // assistidos, vinculos de tracker e atualizacao
    // automatica, pro perfil e pros blocos das
    // estatisticas de anime igual aos do manga.
    val diasAssistidos: List<Long> = emptyList(),
    val animesVinculadosTracker: Long = 0L,
    val servicosTracker: Long = 0L,
    val atualizacaoAutomaticaLigada: Boolean = false,
    val atualizacaoAutomaticaIntervaloHoras: Int = 0,
    val atualizacaoAutomaticaLimite: Int = 0,
    val animesNaAtualizacaoAutomatica: Long = 0L,
    // INKVERSE pacote 352: habitos e notas
    // do anime pras estatisticas.
    val habitos: HabitosAnime? = null,
    val notas: NotasAnime? = null,
)

// INKVERSE pacote 352: periodo preferido
// (0 manha, 1 tarde, 2 noite, 3 madrugada,
// -1 sem dado), ritmo por semana nos
// ultimos 30 dias e destaque de 24h/30d,
// igual ao AniZen (Apache 2.0, credito).
data class HabitosAnime(
    val periodoPreferido: Int,
    val porSemana: Double,
    val destaque24h: String?,
    val destaque30d: String?,
    val total: Long,
)

data class NotasAnime(
    val totalAvaliados: Long,
    val distribuicao: List<Long>,
)

data class FonteMaisAssistida(
    val nome: String,
    val assistidos: Long,
)

// INKVERSE pacote 169 (item 55 do PDF): parte de anime da
// retrospectiva do ano. Tempo assistido com teto por
// episodio (duracao absurda de backup importado nao vira
// numero); generos somados so dos animes assistidos.
data class RetrospectivaAnime(
    val tempoAssistidoMs: Long,
    val duracoesLimitadas: Long,
    val generosMaisAssistidos: List<GeneroRetrospectiva>,
    val animeMaisAssistido: DestaqueRetrospectiva?,
)

data class GeneroRetrospectiva(
    val nome: String,
    val total: Long,
)

data class DestaqueRetrospectiva(
    val titulo: String,
    val total: Long,
)

// INKVERSE pacote 32: migracao de anime entre fontes, no
// mesmo espirito da migracao de manga (MigrateMangaUseCase):
// o destino entra na biblioteca com categorias e progresso
// casados por numero do episodio, e o antigo so sai da
// biblioteca no final, sem ser apagado do banco.

/** Episodios de um destino: o proprio anime ou uma temporada. */
data class GrupoEpisodiosMigracao(
    val anime: SAnime,
    val episodios: List<SEpisode>,
)

/** O que a tela de confirmacao mostra antes de migrar. */
data class PreviaMigracaoAnime(
    val episodiosDestino: Int,
    val progressoCasado: Int,
    val progressoSemPar: Int,
    val categorias: Int,
    val destinoJaNaBiblioteca: Boolean,
    val temHistorico: Boolean,
    val historicoCasado: Boolean,
)

/** Resumo devolvido depois que a migracao conclui. */
data class ResultadoMigracaoAnime(
    val destinoId: Long,
    val progressoCasado: Int,
    val progressoSemPar: Int,
    val categorias: Int,
    val destinoJaEstavaNaBiblioteca: Boolean,
)

object AnimeBanco {

    private fun banco(context: Context): Database =
        context.applicationContext.appGraph.database

    /**
     * Grava/atualiza o anime e os episódios vindos da fonte,
     * preservando favorito, assistidos e posições já salvos.
     * Devolve o id do anime no banco.
     */
    suspend fun sincronizar(
        context: Context,
        fonteId: Long,
        anime: SAnime,
        episodios: List<SEpisode>,
    ): Long {
        val queries = banco(context).animeQueries
        queries.upsertAnime(
            sourceId = fonteId,
            url = anime.url,
            title = anime.title,
            thumbnailUrl = anime.thumbnail_url,
            author = anime.author,
            artist = anime.artist,
            description = anime.description,
            genre = anime.genre,
            status = anime.status.toLong(),
            lastUpdate = System.currentTimeMillis(),
            initialized = if (anime.initialized) 1L else 0L,
        )
        val salvo = queries.getAnimeBySourceAndUrl(fonteId, anime.url)
            .awaitAsOneOrNull()
            ?: return -1L
        episodios.forEach { episodio ->
            queries.upsertAnimeEpisode(
                animeId = salvo.id,
                url = episodio.url,
                name = episodio.name,
                episodeNumber = episodio.episode_number.toDouble(),
                scanlator = episodio.scanlator,
                summary = episodio.summary,
                previewUrl = episodio.preview_url,
                dateUpload = episodio.date_upload,
            )
        }
        return salvo.id
    }

    suspend fun naBiblioteca(context: Context, fonteId: Long, url: String): Boolean {
        val salvo = banco(context).animeQueries
            .getAnimeBySourceAndUrl(fonteId, url)
            .awaitAsOneOrNull()
        return salvo?.favorite == 1L
    }

    /**
     * Quais destas urls ja estao na biblioteca nesta fonte.
     * Consulta leve pelo indice unico (fonte, url), em
     * lotes e fora da thread principal: nao carrega a
     * biblioteca inteira (que passa de 94 mil itens) so
     * pra desenhar o selo nas capas.
     */
    suspend fun urlsNaBiblioteca(
        context: Context,
        fonteId: Long,
        urls: Collection<String>,
    ): Set<String> {
        val unicas = urls.filter { it.isNotBlank() }.distinct()
        if (unicas.isEmpty()) return emptySet()
        return withContext(Dispatchers.IO) {
            val queries = banco(context).animeQueries
            val achadas = mutableSetOf<String>()
            unicas.chunked(400).forEach { lote ->
                achadas += queries
                    .getAnimeLibraryUrls(fonteId, lote)
                    .awaitAsList()
            }
            achadas
        }
    }

    /** Salva ou remove da biblioteca; devolve o novo estado. */
    suspend fun alternarBiblioteca(
        context: Context,
        fonteId: Long,
        anime: SAnime,
    ): Boolean {
        val id = sincronizar(context, fonteId, anime, emptyList())
        if (id < 0) return false
        val queries = banco(context).animeQueries
        val atual = queries.getAnimeBySourceAndUrl(fonteId, anime.url)
            .awaitAsOneOrNull()
        val novo = atual?.favorite != 1L
        queries.setAnimeFavorite(
            favorite = if (novo) 1L else 0L,
            favoriteAt = if (novo) System.currentTimeMillis() else null,
            id = id,
        )
        if (novo) aplicarCategoriaPadrao(context, id)
        return novo
    }

    /**
     * Adiciona a biblioteca sem alternar: quem ja esta continua.
     * Devolve true se entrou agora, false se ja estava.
     */
    suspend fun adicionarBiblioteca(
        context: Context,
        fonteId: Long,
        anime: SAnime,
    ): Boolean {
        if (naBiblioteca(context, fonteId, anime.url)) return false
        val id = sincronizar(context, fonteId, anime, emptyList())
        if (id < 0) return false
        banco(context).animeQueries.setAnimeFavorite(
            favorite = 1L,
            favoriteAt = System.currentTimeMillis(),
            id = id,
        )
        aplicarCategoriaPadrao(context, id)
        return true
    }

    // INKVERSE pacote 202: categoria padrao do anime,
    // igual a do manga (defaultCategory): anime novo na
    // biblioteca entra nela sozinho. -1 = nenhuma, o
    // comportamento de antes.
    fun categoriaPadrao(context: Context): Long {
        return context.getSharedPreferences(
            "inkverse_anime",
            Context.MODE_PRIVATE,
        ).getLong("bib_categoria_padrao", -1L)
    }

    fun definirCategoriaPadrao(context: Context, categoriaId: Long) {
        context.getSharedPreferences(
            "inkverse_anime",
            Context.MODE_PRIVATE,
        ).edit()
            .putLong("bib_categoria_padrao", categoriaId)
            .apply()
    }

    private suspend fun aplicarCategoriaPadrao(
        context: Context,
        animeId: Long,
    ) {
        val padrao = categoriaPadrao(context)
        if (padrao < 0) return
        val existe = runCatching {
            categorias(context).any { it.id == padrao }
        }.getOrDefault(false)
        if (existe) {
            atribuirCategorias(context, listOf(animeId), setOf(padrao))
        }
    }

    // INKVERSE pacote 202: episodio pra continuar da
    // capa da biblioteca: o em andamento ou o proximo
    // nao assistido, com a posicao salva, no mesmo
    // formato que o retomar do Historico usa.
    suspend fun episodioParaContinuar(
        context: Context,
        anime: AnimeSalvo,
    ): HistoricoAnimeSalvo? {
        val episodio = banco(context).animeQueries
            .getAnimeContinueEpisode(anime.id)
            .awaitAsOneOrNull() ?: return null
        return HistoricoAnimeSalvo(
            animeId = anime.id,
            fonteId = anime.fonteId,
            animeUrl = anime.url,
            animeTitulo = anime.titulo,
            capa = anime.capa,
            episodioId = episodio.id,
            episodioUrl = episodio.url,
            episodioNome = episodio.name,
            episodioNumero = episodio.episode_number,
            episodioMiniatura = episodio.preview_url,
            posicaoMs = episodio.last_position_ms,
            duracaoMs = episodio.duration_ms,
            assistidoEm = episodio.last_seen_at ?: 0L,
        )
    }

    // INKVERSE pacote 271: carimbo barato do que a
    // Biblioteca de Animes mostra. Igual ao da ultima
    // leitura boa, a tela nao rele as ~94 mil linhas
    // nem remonta o indice de busca ao voltar.
    suspend fun carimboBiblioteca(context: Context): String {
        return banco(context).animeQueries
            .getAnimeLibraryStamp {
                    total,
                    titulos,
                    capas,
                    estados,
                    ultimoFavorito,
                    textos,
                    episodios,
                    vistos,
                    emProgresso,
                    ultimoVisto,
                    ultimoEpisodio,
                    ligacoesCategoria,
                    categorias,
                    nomesCategoria,
                    ligacoesPasta,
                    pastas,
                    nomesPasta,
                ->
                listOf(
                    total, titulos, capas, estados,
                    ultimoFavorito, textos, episodios,
                    vistos, emProgresso, ultimoVisto,
                    ultimoEpisodio, ligacoesCategoria,
                    categorias, nomesCategoria,
                    ligacoesPasta, pastas, nomesPasta,
                ).joinToString("|")
            }
            .awaitAsOne()
    }

    suspend fun biblioteca(context: Context): List<AnimeSalvo> {
        // INKVERSE (auditoria 53): se a consulta completa
        // (com contagens de episodios) falhar, cai pra
        // leitura simples dos favoritos. A biblioteca nunca
        // some por causa das contagens.
        return try {
            bibliotecaCompleta(context)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            bibliotecaSimples(context)
        }
    }

    private suspend fun bibliotecaSimples(
        context: Context,
    ): List<AnimeSalvo> {
        return banco(context).animeQueries.getAnimeLibrarySimple {
                id,
                fonteId,
                url,
                titulo,
                capa,
                status,
                incluidoEm,
                atualizadoEm,
                autor,
                artista,
                generos,
            ->
            AnimeSalvo(
                id = id,
                fonteId = fonteId,
                url = url,
                titulo = titulo,
                capa = capa,
                totalEpisodios = 0,
                naoAssistidos = 0,
                status = status,
                incluidoEm = incluidoEm ?: atualizadoEm,
                autor = autor,
                artista = artista,
                generos = generos,
            )
        }.awaitAsList()
    }

    private suspend fun bibliotecaCompleta(
        context: Context,
    ): List<AnimeSalvo> {
        return banco(context).animeQueries.getAnimeLibrary {
                id,
                fonteId,
                url,
                titulo,
                capa,
                status,
                incluidoEm,
                atualizadoEm,
                total,
                naoAssistidos,
                assistidos,
                emProgresso,
                vistoPorUltimo,
                ultimoEpisodioEm,
                autor,
                artista,
                generos,
            ->
            AnimeSalvo(
                id = id,
                fonteId = fonteId,
                url = url,
                titulo = titulo,
                capa = capa,
                totalEpisodios = total,
                naoAssistidos = naoAssistidos,
                status = status,
                incluidoEm = incluidoEm ?: atualizadoEm,
                assistidos = assistidos,
                emProgresso = emProgresso == 1L,
                vistoPorUltimo = vistoPorUltimo ?: 0L,
                ultimoEpisodioEm = ultimoEpisodioEm ?: 0L,
                autor = autor,
                artista = artista,
                generos = generos,
            )
        }.awaitAsList()
    }

    // INKVERSE (auditoria 50): contagem da biblioteca por
    // fonte pra tela Migrar, direto no banco.
    suspend fun contagemBibliotecaPorFonte(
        context: Context,
    ): Map<Long, Long> {
        return banco(context).animeQueries
            .getAnimeLibraryCountBySource { fonteId, total ->
                fonteId to total
            }
            .awaitAsList()
            .toMap()
    }

    // INKVERSE (auditoria 69): animes da biblioteca
    // de uma fonte so, direto no banco, sem carregar
    // a biblioteca inteira. Vale tambem pra fonte
    // nao instalada: os dados salvos ficam no banco.
    suspend fun bibliotecaDaFonte(
        context: Context,
        fonteId: Long,
    ): List<AnimeSalvo> {
        return banco(context).animeQueries
            .getAnimeLibraryBySource(fonteId) {
                    id,
                    fonte,
                    url,
                    titulo,
                    capa,
                    status,
                    incluidoEm,
                    atualizadoEm,
                ->
                AnimeSalvo(
                    id = id,
                    fonteId = fonte,
                    url = url,
                    titulo = titulo,
                    capa = capa,
                    totalEpisodios = 0,
                    naoAssistidos = 0,
                    status = status,
                    incluidoEm = incluidoEm ?: atualizadoEm,
                )
            }
            .awaitAsList()
    }

    // INKVERSE (auditoria 69): detalhes salvos de um
    // anime, pra tela de detalhes abrir mesmo sem a
    // extensao da fonte instalada.
    suspend fun animeDetalheSalvo(
        context: Context,
        fonteId: Long,
        url: String,
    ): AnimeDetalheSalvo? {
        return banco(context).animeQueries
            .getAnimeSavedBySourceAndUrl(fonteId, url) {
                    id,
                    titulo,
                    capa,
                    autor,
                    artista,
                    descricao,
                    generos,
                    status,
                    favorito,
                ->
                AnimeDetalheSalvo(
                    id = id,
                    titulo = titulo,
                    capa = capa,
                    autor = autor,
                    artista = artista,
                    descricao = descricao,
                    generos = generos,
                    status = status,
                    naBiblioteca = favorito == 1L,
                )
            }
            .awaitAsOneOrNull()
    }

    /** Episódios salvos do anime, indexados pela url da fonte. */
    suspend fun episodiosSalvos(
        context: Context,
        animeId: Long,
    ): Map<String, EpisodioSalvo> {
        if (animeId < 0) return emptyMap()
        return banco(context).animeQueries.getAnimeEpisodes(animeId) {
                id,
                url,
                nome,
                numero,
                assistido,
                posicao,
                duracao,
            ->
            EpisodioSalvo(
                id = id,
                url = url,
                nome = nome,
                numero = numero,
                assistido = assistido == 1L,
                posicaoMs = posicao,
                duracaoMs = duracao,
            )
        }.awaitAsList().associateBy { it.url }
    }

    suspend fun marcarAssistido(context: Context, episodioId: Long, assistido: Boolean) {
        val queries = banco(context).animeQueries
        if (assistido) {
            queries.markAnimeEpisodeSeen(episodioId)
        } else {
            queries.markAnimeEpisodeUnseen(episodioId)
        }
        // INKVERSE (auditoria 57): marcar assistido na mao
        // tambem sincroniza AniList/MyAnimeList vinculados.
        runCatching {
            val animeId = queries.getAnimeIdByEpisode(episodioId)
                .awaitAsOneOrNull()
            if (animeId != null) {
                sincronizarTrackers(context, animeId)
            }
        }
    }

    // INKVERSE pacote 195 (paridade manga x anime):
    // marcar varios episodios de uma vez nos detalhes,
    // igual aos capitulos do manga. Lotes de ids fora
    // da thread da tela; tracker vinculado acompanha
    // uma vez so, como no marcar um episodio.
    suspend fun marcarEpisodiosAssistidos(
        context: Context,
        animeId: Long,
        episodioIds: Collection<Long>,
        assistido: Boolean,
    ) {
        val ids = episodioIds.filter { it > 0 }.distinct()
        if (ids.isEmpty()) return
        withContext(Dispatchers.IO) {
            val queries = banco(context).animeQueries
            ids.chunked(400).forEach { lote ->
                if (assistido) {
                    queries.markAnimeEpisodesSeen(lote)
                } else {
                    queries.markAnimeEpisodesUnseen(lote)
                }
            }
        }
        if (assistido && animeId >= 0) {
            sincronizarTrackers(context, animeId)
        }
    }

    // INKVERSE pacote 194 (paridade manga x anime):
    // acoes em lote da selecao da Biblioteca de Animes.
    // Tudo em lotes de ids fora da thread da tela, pra
    // biblioteca de ~94 mil nao travar nem estourar o
    // limite de parametros do SQLite.
    suspend fun marcarAnimesAssistidos(
        context: Context,
        animeIds: Collection<Long>,
        assistido: Boolean,
    ) {
        val ids = animeIds.filter { it > 0 }.distinct()
        if (ids.isEmpty()) return
        withContext(Dispatchers.IO) {
            val queries = banco(context).animeQueries
            ids.chunked(400).forEach { lote ->
                if (assistido) {
                    queries.markAnimeEpisodesSeenForAnimes(lote)
                } else {
                    queries.markAnimeEpisodesUnseenForAnimes(lote)
                }
            }
        }
        // Tracker vinculado acompanha, igual ao marcar um
        // episodio; em lote gigante nao martela o servico
        // com dezenas de milhares de pedidos.
        if (assistido && ids.size <= 200) {
            ids.forEach { sincronizarTrackers(context, it) }
        }
    }

    /** Remove da biblioteca sem apagar historico/downloads. */
    suspend fun removerAnimesDaBiblioteca(
        context: Context,
        animeIds: Collection<Long>,
    ) {
        val ids = animeIds.filter { it > 0 }.distinct()
        if (ids.isEmpty()) return
        withContext(Dispatchers.IO) {
            val queries = banco(context).animeQueries
            ids.chunked(400).forEach { lote ->
                queries.removeAnimesFromLibrary(lote)
            }
        }
    }

    // INKVERSE pacote 80: dos episodios pedidos, quais ja
    // estao assistidos - pra tela de Downloads oferecer
    // apagar os baixados ja vistos de uma vez.
    suspend fun episodiosAssistidos(
        context: Context,
        episodioIds: Collection<Long>,
    ): Set<Long> {
        val ids = episodioIds.filter { it > 0 }.distinct()
        if (ids.isEmpty()) return emptySet()
        return banco(context).animeQueries
            .getAnimeSeenEpisodeIds(ids)
            .awaitAsList()
            .toSet()
    }

    // INKVERSE (auditoria 57): manda o progresso pros
    // trackers vinculados (so este anime, em segundo
    // plano). Falha aqui nunca quebra assistir/marcar.
    suspend fun sincronizarTrackers(
        context: Context,
        animeId: Long,
    ) {
        runCatching {
            val queries = banco(context).animeQueries
            val anime = queries.getAnimeById(animeId) {
                    fonteId,
                    url,
                ->
                fonteId to url
            }.awaitAsOneOrNull() ?: return
            // MAX(...) pode vir nulo pro SQLDelight mesmo
            // com COALESCE; sem episodio visto, progresso 0.
            val progresso = queries
                .getAnimeSeenProgress(animeId) { maior, total ->
                    maxOf((maior ?: 0.0).toInt(), total.toInt())
                }
                .awaitAsOne()
            AnimeTrackers.sincronizarDepoisDeAssistir(
                context,
                anime.first,
                anime.second,
                progresso,
            )
        }
    }

    /**
     * Salva posição/duração do episódio e o histórico do anime.
     * Perto do fim (90% ou últimos 5s) marca como assistido e
     * zera a posição, pra próxima vez começar do início.
     */
    suspend fun salvarProgresso(
        context: Context,
        animeId: Long,
        episodioId: Long,
        posicaoMs: Long,
        duracaoMs: Long,
    ) {
        if (animeId < 0 || episodioId < 0 || posicaoMs < 0) return
        // Pacote 35: em modo anonimo assistir nao grava
        // historico, nao marca assistido e nao salva posicao.
        if (modoAnonimoAtivo(context)) return
        // INKVERSE (auditoria 48): ponto de marcar como
        // visto configuravel (Configuracoes -> Player ->
        // Player interno), igual aos prints (85%). Padrao
        // 90% = comportamento de antes.
        val pontoVisto = runCatching {
            context.getSharedPreferences("inkverse_player", 0)
                .getInt("ponto_visto_percento", 90)
        }.getOrDefault(90).coerceIn(50, 100)
        val terminou = duracaoMs > 0 &&
            (
                posicaoMs >= duracaoMs - 5_000 ||
                    posicaoMs >= duracaoMs * pontoVisto / 100
                )
        val posicaoSalva = if (terminou) 0L else posicaoMs
        val agora = System.currentTimeMillis()
        val queries = banco(context).animeQueries
        // INKVERSE pacote 200: anonimo por extensao nao
        // grava historico, assistido nem posicao dos
        // animes dessa extensao, igual ao manga.
        val fonteId = runCatching {
            queries.getAnimeById(animeId) { id, _ -> id }
                .awaitAsOneOrNull()
        }.getOrNull()
        if (modoAnonimoExtensaoAtivo(
                context,
                fonteId?.let { AnimeFontes.fonte(it)?.pacote },
            )
        ) {
            return
        }
        queries.updateAnimeEpisodeProgress(
            positionMs = posicaoSalva,
            durationMs = duracaoMs,
            seen = if (terminou) 1L else 0L,
            watchedAt = agora,
            id = episodioId,
        )
        queries.upsertAnimeHistory(
            animeId = animeId,
            episodeId = episodioId,
            positionMs = posicaoSalva,
            durationMs = duracaoMs,
            watchedAt = agora,
        )
        // INKVERSE (auditoria 57): terminou o episodio,
        // sincroniza AniList/MyAnimeList vinculados.
        if (terminou) {
            sincronizarTrackers(context, animeId)
        }
    }

    suspend fun historico(context: Context): List<HistoricoAnimeSalvo> {
        return banco(context).animeQueries.getAnimeHistory {
                animeId,
                fonteId,
                animeUrl,
                animeTitulo,
                capa,
                episodioId,
                episodioUrl,
                episodioNome,
                episodioNumero,
                episodioMiniatura,
                posicao,
                duracao,
                assistidoEm,
                favorito,
            ->
            HistoricoAnimeSalvo(
                animeId = animeId,
                fonteId = fonteId,
                animeUrl = animeUrl,
                animeTitulo = animeTitulo,
                capa = capa,
                episodioId = episodioId,
                episodioUrl = episodioUrl,
                episodioNome = episodioNome,
                episodioNumero = episodioNumero,
                episodioMiniatura = episodioMiniatura,
                posicaoMs = posicao,
                duracaoMs = duracao,
                assistidoEm = assistidoEm,
                naBiblioteca = favorito == 1L,
            )
        }.awaitAsList()
    }

    // Grava os episódios vindos da fonte sem tocar nos dados do
    // anime (titulo, estado, favorito): so episódio, preservando
    // assistido e posição pelo upsert que já existia.
    suspend fun sincronizarEpisodios(
        context: Context,
        animeId: Long,
        episódios: List<SEpisode>,
    ) {
        // INKVERSE pacote 323: todos os episodios
        // numa transacao so; antes cada episodio
        // era uma escrita separada no banco.
        banco(context).transaction {
            val queries = banco(context).animeQueries
            episódios.forEach { episódio ->
                queries.upsertAnimeEpisode(
                    animeId = animeId,
                    url = episódio.url,
                    name = episódio.name,
                    episodeNumber = episódio.episode_number.toDouble(),
                    scanlator = episódio.scanlator,
                    summary = episódio.summary,
                    previewUrl = episódio.preview_url,
                    dateUpload = episódio.date_upload,
                )
            }
            queries.updateAnimeLastUpdate(
                lastUpdate = System.currentTimeMillis(),
                id = animeId,
            )
        }
    }

    // Marca episódios como novidade encontrada agora. Se já
    // estavam na lista, a data da primeira vez fica.
    suspend fun registrarAtualizacoes(
        context: Context,
        episodioIds: List<Long>,
        encontradoEm: Long,
    ) {
        val queries = banco(context).animeQueries
        episodioIds.forEach { episodioId ->
            queries.insertAnimeEpisodeUpdate(
                episodeId = episodioId,
                foundAt = encontradoEm,
            )
        }
    }

    suspend fun atualizações(
        context: Context,
    ): List<AtualizacaoAnimeSalva> {
        return banco(context).animeQueries.getAnimeEpisodeUpdates {
                animeId,
                fonteId,
                animeUrl,
                animeTitulo,
                capa,
                episodioId,
                episodioUrl,
                episodioNome,
                episodioNumero,
                encontradoEm,
                comecado,
            ->
            AtualizacaoAnimeSalva(
                animeId = animeId,
                fonteId = fonteId,
                animeUrl = animeUrl,
                animeTitulo = animeTitulo,
                capa = capa,
                episodioId = episodioId,
                episodioUrl = episodioUrl,
                episodioNome = episodioNome,
                episodioNumero = episodioNumero,
                encontradoEm = encontradoEm,
                comecado = comecado,
            )
        }.awaitAsList()
    }

    // INKVERSE pacote 196: total real das atualizacoes
    // (a lista mostra as 500 mais recentes e avisa).
    suspend fun totalAtualizacoes(context: Context): Long {
        return banco(context).animeQueries
            .getAnimeEpisodeUpdatesCount()
            .awaitAsOne()
    }

    suspend fun removerAtualizacao(context: Context, episodioId: Long) {
        banco(context).animeQueries.deleteAnimeEpisodeUpdate(episodioId)
    }

    suspend fun limparAtualizacoes(context: Context) {
        banco(context).animeQueries.deleteAllAnimeEpisodeUpdates()
    }

    // INKVERSE pacote 96: widget de proximos
    // episodios (item 24 do PDF de sugestoes).
    // Atualizacoes nao assistidas primeiro, depois o
    // proximo episodio dos em andamento; um por
    // anime, no maximo 5. Anime de categoria
    // protegida (pacote 95) fica fora.
    suspend fun proximosEpisodiosWidget(
        context: Context,
        categoriasBloqueadas: Set<Long>,
        limite: Int = 5,
    ): List<ProximoEpisodioWidget> {
        val bloqueadas = categoriasBloqueadas
            .ifEmpty { setOf(-1L) }
            .toList()
        return banco(context).animeQueries.getAnimeWidgetNext(
            blockedCategoryIds = bloqueadas,
            limit = (limite * 3).toLong(),
        ) {
                animeId,
                fonteId,
                animeUrl,
                titulo,
                capa,
                episodioNome,
                episodioNumero,
                kind,
                encontradoEm,
            ->
            ProximoEpisodioWidget(
                animeId = animeId,
                fonteId = fonteId,
                animeUrl = animeUrl,
                titulo = titulo,
                capa = capa,
                episodioNome = episodioNome,
                episodioNumero = episodioNumero,
                atualizacao = kind == 0L,
                encontradoEm = encontradoEm ?: 0L,
            )
        }.awaitAsList()
            .distinctBy { it.animeId }
            .take(limite)
    }

    // INKVERSE pacote 77: fileira "Continuar assistindo" do
    // Inicio. Consulta direta e limitada no banco, so os
    // comecados e nao terminados mais recentes.
    suspend fun continuarAssistindo(
        context: Context,
        limite: Long = 20,
    ): List<HistoricoAnimeSalvo> {
        return banco(context).animeQueries.getAnimeContinueWatching(limite) {
                animeId,
                fonteId,
                animeUrl,
                animeTitulo,
                capa,
                episodioId,
                episodioUrl,
                episodioNome,
                episodioNumero,
                episodioMiniatura,
                posicao,
                duracao,
                assistidoEm,
            ->
            HistoricoAnimeSalvo(
                animeId = animeId,
                fonteId = fonteId,
                animeUrl = animeUrl,
                animeTitulo = animeTitulo,
                capa = capa,
                episodioId = episodioId,
                episodioUrl = episodioUrl,
                episodioNome = episodioNome,
                episodioNumero = episodioNumero,
                episodioMiniatura = episodioMiniatura,
                posicaoMs = posicao,
                duracaoMs = duracao,
                assistidoEm = assistidoEm,
            )
        }.awaitAsList()
    }

    // INKVERSE pacote 78: calendario de lancamentos. So
    // animes em andamento na biblioteca, mais os marcados
    // como assistindo no monitoramento; consulta direta e
    // limitada no banco, sem carregar a biblioteca inteira.
    suspend fun calendarioLancamentos(
        context: Context,
    ): List<LancamentoAnimeSalvo> {
        val agora = System.currentTimeMillis()
        val diaMs = 24L * 60 * 60 * 1000
        return banco(context).animeQueries.getAnimeCalendarReleases(
            minAt = agora - 730 * diaMs,
            maxAt = agora + 31 * diaMs,
            limit = 500L,
        ) {
                animeId,
                fonteId,
                animeUrl,
                animeTitulo,
                capa,
                status,
                ultimoEm,
                ultimoNome,
                ultimoNumero,
                naoVistos,
            ->
            LancamentoAnimeSalvo(
                animeId = animeId,
                fonteId = fonteId,
                animeUrl = animeUrl,
                animeTitulo = animeTitulo,
                capa = capa,
                status = status,
                ultimoEpisodioEm = ultimoEm ?: 0L,
                ultimoEpisodioNome = ultimoNome,
                ultimoEpisodioNumero = ultimoNumero,
                naoVistos = naoVistos,
            )
        }.awaitAsList()
            .filter { item ->
                item.status == 1L ||
                    AnimeMonitoramento.status(
                        context,
                        item.fonteId,
                        item.animeUrl,
                    ) == "assistindo"
            }
            .take(300)
    }

    // INKVERSE pacote 78: em andamento sem data conhecida.
    suspend fun calendarioSemData(
        context: Context,
    ): List<LancamentoAnimeSalvo> {
        return banco(context).animeQueries.getAnimeCalendarNoDate(
            limit = 200L,
        ) {
                animeId,
                fonteId,
                animeUrl,
                animeTitulo,
                capa,
                status,
                naoVistos,
            ->
            LancamentoAnimeSalvo(
                animeId = animeId,
                fonteId = fonteId,
                animeUrl = animeUrl,
                animeTitulo = animeTitulo,
                capa = capa,
                status = status,
                ultimoEpisodioEm = 0L,
                ultimoEpisodioNome = null,
                ultimoEpisodioNumero = null,
                naoVistos = naoVistos,
            )
        }.awaitAsList()
            .filter { item ->
                item.status == 1L ||
                    AnimeMonitoramento.status(
                        context,
                        item.fonteId,
                        item.animeUrl,
                    ) == "assistindo"
            }
            .take(100)
    }

    suspend fun removerHistorico(context: Context, animeId: Long) {
        banco(context).animeQueries.deleteAnimeHistory(animeId)
    }

    // INKVERSE pacote 183: lixeira do topo do historico.
    suspend fun limparHistorico(context: Context) {
        banco(context).animeQueries.deleteAllAnimeHistory()
    }

    // INKVERSE pacote 91: lista "quero assistir
    // depois". Consulta direta e limitada no banco,
    // so os marcados, sem carregar a biblioteca.
    suspend fun assistirDepois(
        context: Context,
        limite: Long = 50,
    ): List<AnimeAssistirDepois> {
        return banco(context).animeQueries.getAnimeWatchLater(limite) {
                id,
                fonteId,
                url,
                titulo,
                capa,
                favorito,
                marcadoEm,
            ->
            AnimeAssistirDepois(
                id = id,
                fonteId = fonteId,
                url = url,
                titulo = titulo,
                capa = capa,
                naBiblioteca = favorito == 1L,
                marcadoEm = marcadoEm,
            )
        }.awaitAsList()
    }

    suspend fun estaAssistirDepois(
        context: Context,
        fonteId: Long,
        url: String,
    ): Boolean {
        return banco(context).animeQueries
            .getAnimeWatchLaterBySourceAndUrl(fonteId, url)
            .awaitAsOneOrNull() != null
    }

    // Marca ou desmarca pra assistir depois, sem por
    // nem tirar da biblioteca. Devolve o novo estado.
    suspend fun alternarAssistirDepois(
        context: Context,
        fonteId: Long,
        anime: SAnime,
    ): Boolean {
        val id = sincronizar(context, fonteId, anime, emptyList())
        if (id < 0) return false
        val queries = banco(context).animeQueries
        return if (estaAssistirDepois(context, fonteId, anime.url)) {
            queries.deleteAnimeWatchLater(id)
            false
        } else {
            queries.insertAnimeWatchLater(
                animeId = id,
                addedAt = System.currentTimeMillis(),
            )
            true
        }
    }

    // Tira da lista sem apagar biblioteca nem o anime.
    suspend fun removerAssistirDepois(
        context: Context,
        animeId: Long,
    ) {
        banco(context).animeQueries.deleteAnimeWatchLater(animeId)
    }

    // INKVERSE pacote 94: anotacao livre por anime
    // (item 22 do PDF de sugestoes). Guardada no
    // banco, mostrada nos detalhes, editavel e
    // apagavel; vai no backup. Anotar nao poe nem
    // tira da biblioteca.
    suspend fun anotacao(
        context: Context,
        fonteId: Long,
        url: String,
    ): String? {
        return banco(context).animeQueries
            .getAnimeNoteBySourceAndUrl(fonteId, url)
            .awaitAsOneOrNull()
            ?.takeIf { it.isNotBlank() }
    }

    // Salva a anotacao e devolve o texto guardado;
    // texto vazio apaga a anotacao e devolve null.
    suspend fun salvarAnotacao(
        context: Context,
        fonteId: Long,
        anime: SAnime,
        texto: String,
    ): String? {
        val id = sincronizar(context, fonteId, anime, emptyList())
        if (id < 0) return null
        val queries = banco(context).animeQueries
        val limpo = texto.trim()
        if (limpo.isEmpty()) {
            queries.deleteAnimeNote(id)
            return null
        }
        queries.upsertAnimeNote(
            animeId = id,
            note = limpo,
            updatedAt = System.currentTimeMillis(),
        )
        return limpo
    }

    // INKVERSE pacote 92: sortear episodio. Um anime
    // da biblioteca com episodio nao assistido,
    // sorteado direto no banco: primeiro os marcados
    // pra assistir depois, depois os em andamento,
    // depois qualquer um da biblioteca. Sem carregar
    // a biblioteca inteira. Nada pra sortear: null.
    suspend fun sortearAnime(context: Context): AnimeSorteado? {
        return banco(context).animeQueries.getAnimeRandomPick {
                id,
                fonteId,
                url,
                titulo,
                capa,
                episodioNome,
                episodioNumero,
                naoAssistidos,
            ->
            AnimeSorteado(
                id = id,
                fonteId = fonteId,
                url = url,
                titulo = titulo,
                capa = capa,
                proximoEpisodioNome = episodioNome,
                proximoEpisodioNumero = episodioNumero,
                naoAssistidos = naoAssistidos,
            )
        }.awaitAsOneOrNull()
    }

    // INKVERSE pacote 93: aviso de repetido entre
    // fontes. Procura na biblioteca, em outras
    // fontes, anime com o mesmo titulo normalizado
    // (sem acento, caixa nem pontuacao, e sem selo
    // de dublado/legendado/ano). Temporada e parte
    // continuam no titulo: "Season 2" nao casa com
    // a primeira. A busca no banco vai por palavra
    // do titulo, com limite, fora da thread da
    // tela, sem carregar a biblioteca inteira.
    suspend fun repetidosEmOutraFonte(
        context: Context,
        fonteId: Long,
        titulo: String,
    ): List<AnimeRepetido> {
        val normalizado = normalizarTituloAnime(titulo)
        if (normalizado.length < 3) return emptyList()
        val palavras = titulo.split(Regex("[^\\p{L}\\p{N}]+"))
            .filter { it.length >= 3 }
            .distinctBy { it.lowercase() }
            .sortedWith(
                compareByDescending<String> { palavra ->
                    palavra.all { it.code < 128 }
                }.thenByDescending { it.length },
            )
        val busca1 = palavras.getOrNull(0) ?: titulo.trim()
        val busca2 = palavras.getOrNull(1) ?: busca1
        if (busca1.isBlank()) return emptyList()
        return withContext(Dispatchers.IO) {
            banco(context).animeQueries
                .getAnimeLibraryTitleCandidates(
                    fonteId,
                    "%" + escaparLike(busca1) + "%",
                    "%" + escaparLike(busca2) + "%",
                ) { idCandidato, fonte, tituloCandidato, url ->
                    AnimeRepetido(
                        fonteId = fonte,
                        titulo = tituloCandidato,
                        animeId = idCandidato,
                        url = url,
                    )
                }
                .awaitAsList()
                .filter {
                    normalizarTituloAnime(it.titulo) == normalizado
                }
                .distinctBy { it.fonteId }
                .take(3)
        }
    }

    // Titulo comparavel entre fontes: sem acento,
    // caixa nem pontuacao, e sem selo entre
    // parenteses/colchetes (dublado, legendado,
    // ano) nem selo solto no fim. Numero,
    // temporada e parte ficam, pra temporada
    // diferente nao casar com a outra.
    private fun normalizarTituloAnime(titulo: String): String {
        val selos = setOf(
            "dublado", "legendado", "dub", "sub", "raw",
            "pt", "br", "ptbr", "hd", "completo",
            "completa", "dual", "audio",
        )
        val semSelo = titulo.replace(
            Regex("[\\(\\[]([^\\)\\]]*)[\\)\\]]"),
        ) { achado ->
            val dentro = Normalizer.normalize(
                achado.groupValues[1],
                Normalizer.Form.NFD,
            ).replace(Regex("\\p{Mn}+"), "")
                .lowercase()
                .replace(Regex("[^a-z0-9]+"), " ")
                .trim()
            val palavras = dentro.split(" ")
                .filter { it.isNotBlank() }
            val soSelo = palavras.isNotEmpty() &&
                palavras.all { it in selos }
            val soAno = dentro.matches(Regex("\\d{4}"))
            if (soSelo || soAno) " " else achado.value
        }
        val limpo = Normalizer.normalize(semSelo, Normalizer.Form.NFD)
            .replace(Regex("\\p{Mn}+"), "")
            .lowercase()
            .replace(Regex("[^\\p{L}\\p{N}]+"), " ")
            .trim()
        val palavras = limpo.split(" ")
            .filter { it.isNotBlank() }
            .toMutableList()
        while (palavras.size > 1 && palavras.last() in selos) {
            palavras.removeAt(palavras.lastIndex)
        }
        return palavras.joinToString(" ")
    }

    private fun escaparLike(texto: String): String =
        texto.replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")

    // INKVERSE pacote 25: categorias de anime.

    /** Categorias na ordem do usuario, com a contagem da aba. */
    suspend fun categorias(context: Context): List<CategoriaAnime> {
        return banco(context).animeQueries.getAnimeCategories { id, nome, ordem, flags, total ->
            CategoriaAnime(
                id = id,
                nome = nome,
                ordem = ordem,
                total = total,
            )
        }.awaitAsList()
    }

    /** Cria se o nome estiver livre; devolve se criou. */
    suspend fun criarCategoria(context: Context, nome: String): Boolean {
        val limpo = nome.trim()
        if (limpo.isEmpty()) return false
        val existe = categorias(context).any {
            it.nome.equals(limpo, ignoreCase = true)
        }
        if (existe) return false
        banco(context).animeQueries.insertAnimeCategory(
            name = limpo,
            flags = 0L,
        )
        return true
    }

    suspend fun renomearCategoria(
        context: Context,
        categoriaId: Long,
        nome: String,
    ): Boolean {
        val limpo = nome.trim()
        if (limpo.isEmpty()) return false
        val existe = categorias(context).any {
            it.id != categoriaId && it.nome.equals(limpo, ignoreCase = true)
        }
        if (existe) return false
        banco(context).animeQueries.renameAnimeCategory(
            name = limpo,
            id = categoriaId,
        )
        return true
    }

    /** Exclui a categoria; os animes dela nao sao apagados. */
    suspend fun excluirCategoria(context: Context, categoriaId: Long) {
        banco(context).animeQueries.deleteAnimeCategory(categoriaId)
    }

    /**
     * Grava a nova ordem das categorias. Duas passadas (negativo,
     * depois final) porque a posicao e unica no banco.
     */
    suspend fun reordenarCategorias(
        context: Context,
        idsNaOrdem: List<Long>,
    ) {
        val queries = banco(context).animeQueries
        idsNaOrdem.forEachIndexed { indice, id ->
            queries.updateAnimeCategoryOrder(
                sortOrder = -(indice + 1).toLong(),
                id = id,
            )
        }
        idsNaOrdem.forEachIndexed { indice, id ->
            queries.updateAnimeCategoryOrder(
                sortOrder = indice.toLong(),
                id = id,
            )
        }
    }

    suspend fun categoriasDoAnime(
        context: Context,
        animeId: Long,
    ): Set<Long> {
        if (animeId < 0) return emptySet()
        return banco(context).animeQueries
            .getCategoryIdsForAnime(animeId)
            .awaitAsList()
            .toSet()
    }

    /** Define exatamente as categorias do anime (dialogo). */
    suspend fun definirCategorias(
        context: Context,
        animeId: Long,
        categoriaIds: Set<Long>,
    ) {
        if (animeId < 0) return
        val queries = banco(context).animeQueries
        queries.deleteAnimeCategoryLinks(animeId)
        categoriaIds.forEach { categoriaId ->
            queries.insertAnimeCategoryLink(animeId, categoriaId)
        }
    }

    /** Soma categorias a varios animes, sem tirar as que ja tem. */
    suspend fun atribuirCategorias(
        context: Context,
        animeIds: List<Long>,
        categoriaIds: Set<Long>,
    ) {
        val queries = banco(context).animeQueries
        animeIds.forEach { animeId ->
            categoriaIds.forEach { categoriaId ->
                queries.insertAnimeCategoryLink(animeId, categoriaId)
            }
        }
    }

    /** Soma pastas a varios animes, sem tirar as que ja tem. */
    suspend fun atribuirPastas(
        context: Context,
        animeIds: List<Long>,
        pastaIds: Set<Long>,
    ) {
        val queries = banco(context).animeQueries
        animeIds.forEach { animeId ->
            pastaIds.forEach { pastaId ->
                queries.insertAnimeFolderLink(animeId, pastaId)
            }
        }
    }

    /**
     * Atribuicoes de toda a biblioteca numa consulta so (so ids),
     * pra filtrar/agrupar em memoria sem consulta por capa.
     */
    suspend fun atribuicoesBiblioteca(
        context: Context,
    ): Map<Long, Set<Long>> {
        return banco(context).animeQueries
            .getAnimeCategoryAssignments()
            .awaitAsList()
            .groupBy({ it.anime_id }, { it.category_id })
            .mapValues { it.value.toSet() }
    }

    // INKVERSE pacote 71: pastas de anime, espelhando
    // as funcoes de categoria acima.

    /** Pastas na ordem do usuario, com a contagem da aba. */
    suspend fun pastas(context: Context): List<PastaAnime> {
        return banco(context).animeQueries.getAnimeFolders {
                id,
                nome,
                ordem,
                flags,
                total,
            ->
            PastaAnime(
                id = id,
                nome = nome,
                ordem = ordem,
                total = total,
            )
        }.awaitAsList()
    }

    /** Cria se o nome estiver livre; devolve se criou. */
    suspend fun criarPasta(context: Context, nome: String): Boolean {
        val limpo = nome.trim()
        if (limpo.isEmpty()) return false
        val existe = pastas(context).any {
            it.nome.equals(limpo, ignoreCase = true)
        }
        if (existe) return false
        banco(context).animeQueries.insertAnimeFolder(
            name = limpo,
            flags = 0L,
        )
        return true
    }

    suspend fun renomearPasta(
        context: Context,
        pastaId: Long,
        nome: String,
    ): Boolean {
        val limpo = nome.trim()
        if (limpo.isEmpty()) return false
        val existe = pastas(context).any {
            it.id != pastaId && it.nome.equals(limpo, ignoreCase = true)
        }
        if (existe) return false
        banco(context).animeQueries.renameAnimeFolder(
            name = limpo,
            id = pastaId,
        )
        return true
    }

    /** Exclui a pasta; os animes dela nao sao apagados. */
    suspend fun excluirPasta(context: Context, pastaId: Long) {
        banco(context).animeQueries.deleteAnimeFolder(pastaId)
    }

    /**
     * Grava a nova ordem das pastas. Duas passadas (negativo,
     * depois final) porque a posicao e unica no banco.
     */
    suspend fun reordenarPastas(
        context: Context,
        idsNaOrdem: List<Long>,
    ) {
        val queries = banco(context).animeQueries
        idsNaOrdem.forEachIndexed { indice, id ->
            queries.updateAnimeFolderOrder(
                sortOrder = -(indice + 1).toLong(),
                id = id,
            )
        }
        idsNaOrdem.forEachIndexed { indice, id ->
            queries.updateAnimeFolderOrder(
                sortOrder = indice.toLong(),
                id = id,
            )
        }
    }

    suspend fun pastasDoAnime(
        context: Context,
        animeId: Long,
    ): Set<Long> {
        if (animeId < 0) return emptySet()
        return banco(context).animeQueries
            .getFolderIdsForAnime(animeId)
            .awaitAsList()
            .toSet()
    }

    /** Define exatamente as pastas do anime (dialogo). */
    suspend fun definirPastas(
        context: Context,
        animeId: Long,
        pastaIds: Set<Long>,
    ) {
        if (animeId < 0) return
        val queries = banco(context).animeQueries
        queries.deleteAnimeFolderLinks(animeId)
        pastaIds.forEach { pastaId ->
            queries.insertAnimeFolderLink(animeId, pastaId)
        }
    }

    /**
     * Atribuicoes de pastas da biblioteca numa consulta so
     * (so ids), pra filtrar em memoria sem consulta por capa.
     */
    suspend fun atribuicoesPastas(
        context: Context,
    ): Map<Long, Set<Long>> {
        return banco(context).animeQueries
            .getAnimeFolderAssignments()
            .awaitAsList()
            .groupBy({ it.anime_id }, { it.folder_id })
            .mapValues { it.value.toSet() }
    }

    /**
     * Capa personalizada do anime, se houver. Consulta leve
     * pelo indice unico (fonte, url), fora da thread
     * principal: a busca/Feed/fonte chama por capa.
     */
    suspend fun capaPersonalizada(
        context: Context,
        fonteId: Long,
        url: String,
    ): String? {
        return withContext(Dispatchers.IO) {
            banco(context).animeQueries
                .getAnimeCustomCover(fonteId, url)
                .awaitAsOneOrNull()
                ?.custom_thumbnail_url
                ?.takeIf { it.isNotBlank() }
        }
    }

    // INKVERSE pacote 207 (paridade, leva 15): capas
    // personalizadas da tela em lote (fonte, busca
    // global e Feed), em pedacos pra nao estourar o
    // limite de variaveis do SQLite; so volta quem tem
    // capa trocada.
    suspend fun capasPersonalizadas(
        context: Context,
        fonteId: Long,
        urls: List<String>,
    ): Map<String, String> {
        val pedidas = urls.distinct()
        if (pedidas.isEmpty()) return emptyMap()
        return withContext(Dispatchers.IO) {
            val resultado = mutableMapOf<String, String>()
            pedidas.chunked(400).forEach { lote ->
                banco(context).animeQueries
                    .getAnimeCustomCovers(fonteId, lote)
                    .awaitAsList()
                    .forEach { linha ->
                        val capa = linha.custom_thumbnail_url
                        if (!capa.isNullOrBlank()) {
                            resultado[linha.url] = capa
                        }
                    }
            }
            resultado
        }
    }

    // INKVERSE pacote 207: pagina leve do atualizador
    // (sem contagens de episodios) e total direto no
    // banco, pra rodada nao carregar a biblioteca
    // inteira de ~94 mil animes na memoria.
    suspend fun bibliotecaAtualizacaoPagina(
        context: Context,
        somenteAssistindo: Boolean,
        tamanhoPagina: Long,
        deslocamento: Long,
    ): List<AnimeSalvo> {
        return banco(context).animeQueries
            .getAnimeLibraryUpdatePage(
                somenteAssistindo = if (somenteAssistindo) 1L else 0L,
                limit = tamanhoPagina,
                offset = deslocamento,
            ) { id, fonteId, url, titulo, capa ->
                AnimeSalvo(
                    id = id,
                    fonteId = fonteId,
                    url = url,
                    titulo = titulo,
                    capa = capa,
                    totalEpisodios = 0,
                    naoAssistidos = 0,
                )
            }
            .awaitAsList()
    }

    suspend fun bibliotecaAtualizacaoTotal(
        context: Context,
        somenteAssistindo: Boolean,
    ): Long {
        return banco(context).animeQueries
            .getAnimeLibraryUpdateCount(
                somenteAssistindo = if (somenteAssistindo) 1L else 0L,
            )
            .awaitAsOne()
    }

    // INKVERSE pacote 341: ids da fila da
    // atualizacao fotografados no comeco da
    // rodada, quem nunca foi verificado
    // primeiro. So ids: 96618 numeros nao pesam
    // e a ordem nao muda enquanto atualiza.
    suspend fun bibliotecaAtualizacaoIds(
        context: Context,
        somenteAssistindo: Boolean,
    ): List<Long> {
        return banco(context).animeQueries
            .getAnimeLibraryUpdateIds(
                somenteAssistindo = if (somenteAssistindo) 1L else 0L,
            )
            .awaitAsList()
    }

    // INKVERSE pacote 341: detalhes leves dos
    // ids da fila, devolvidos na ordem da foto.
    suspend fun bibliotecaAtualizacaoPorIds(
        context: Context,
        ids: List<Long>,
    ): List<AnimeSalvo> {
        if (ids.isEmpty()) return emptyList()
        val porId = banco(context).animeQueries
            .getAnimeLibraryUpdateByIds(ids) { id, fonteId, url, titulo, capa ->
                AnimeSalvo(
                    id = id,
                    fonteId = fonteId,
                    url = url,
                    titulo = titulo,
                    capa = capa,
                    totalEpisodios = 0,
                    naoAssistidos = 0,
                )
            }
            .awaitAsList()
            .associateBy { it.id }
        return ids.mapNotNull { porId[it] }
    }

    // INKVERSE pacote 341: titulo verificado
    // sem episodio novo marca a data, pra fila
    // da proxima rodada comecar por quem esta
    // ha mais tempo sem verificar.
    suspend fun marcarVerificado(
        context: Context,
        animeId: Long,
    ) {
        if (animeId < 0) return
        banco(context).animeQueries.updateAnimeLastUpdate(
            lastUpdate = System.currentTimeMillis(),
            id = animeId,
        )
    }

    // INKVERSE pacote 207: urls ja salvas e ids por url,
    // pro atualizador nao reler os episodios inteiros.
    suspend fun urlsEpisodiosSalvos(
        context: Context,
        animeId: Long,
    ): Set<String> {
        if (animeId < 0) return emptySet()
        return banco(context).animeQueries
            .getAnimeEpisodeUrls(animeId)
            .awaitAsList()
            .toSet()
    }

    suspend fun idsEpisodiosPorUrl(
        context: Context,
        animeId: Long,
        urls: List<String>,
    ): List<Long> {
        if (animeId < 0 || urls.isEmpty()) return emptyList()
        val porUrl = mutableMapOf<String, Long>()
        urls.distinct().chunked(400).forEach { lote ->
            banco(context).animeQueries
                .getAnimeEpisodeIdsByUrls(animeId, lote)
                .awaitAsList()
                .forEach { linha -> porUrl[linha.url] = linha.id }
        }
        return urls.mapNotNull { porUrl[it] }
    }

    /** Grava a capa personalizada; null volta a original. */
    suspend fun definirCapaPersonalizada(
        context: Context,
        animeId: Long,
        capa: String?,
    ) {
        if (animeId < 0) return
        banco(context).animeQueries.setAnimeCustomCover(
            customThumbnailUrl = capa,
            id = animeId,
        )
    }

    // INKVERSE pacote 324: grava a capa que a
    // atualizacao da biblioteca achou, so onde
    // ela faltava. Capa que ja existe e capa
    // personalizada ficam como estao.
    suspend fun gravarCapaFaltando(
        context: Context,
        animeId: Long,
        capa: String,
    ) {
        if (animeId < 0 || capa.isBlank()) return
        banco(context).animeQueries
            .setAnimeCoverIfMissing(
                thumbnailUrl = capa,
                id = animeId,
            )
    }

    /**
     * Salva na biblioteca ja atribuindo as categorias escolhidas
     * (selecao em lote da fonte). Devolve true se entrou agora.
     */
    suspend fun adicionarBibliotecaComCategorias(
        context: Context,
        fonteId: Long,
        anime: SAnime,
        categoriaIds: Set<Long>,
    ): Boolean {
        val jaEstava = naBiblioteca(context, fonteId, anime.url)
        val id = sincronizar(context, fonteId, anime, emptyList())
        if (id < 0) return false
        if (!jaEstava) {
            banco(context).animeQueries.setAnimeFavorite(
                favorite = 1L,
                favoriteAt = System.currentTimeMillis(),
                id = id,
            )
        }
        if (categoriaIds.isNotEmpty()) {
            atribuirCategorias(context, listOf(id), categoriaIds)
        } else if (!jaEstava) {
            // Sem categoria escolhida na selecao, vale a
            // categoria padrao, igual ao manga.
            aplicarCategoriaPadrao(context, id)
        }
        return !jaEstava
    }

    // INKVERSE pacote 32: migracao entre fontes. Sem tabela
    // nem consulta nova: reusa as consultas que ja existem
    // (upsert, favorito, categorias, progresso, historico e
    // atualizacoes), entao nao precisa de migracao de banco.

    // Numero que vale pra casar: o da fonte, ou o que aparece
    // no nome ("Episodio 12", "Ep. 12.5", "12 - titulo")
    // quando a fonte nao preenche o numero.
    private fun numeroEfetivo(numero: Double, nome: String): Double? {
        if (numero > 0) return numero
        val padroes = listOf(
            Regex("(?i)\\b(?:episodio|ep)\\.?\\s*(\\d+(?:[.,]\\d+)?)"),
            Regex("^\\s*(\\d+(?:[.,]\\d+)?)\\b"),
        )
        val semAcento = Normalizer.normalize(nome, Normalizer.Form.NFD)
            .replace(Regex("\\p{Mn}+"), "")
        for (padrao in padroes) {
            val achado = padrao.find(semAcento)?.groupValues?.getOrNull(1)
            val valor = achado?.replace(',', '.')?.toDoubleOrNull()
            if (valor != null && valor > 0) return valor
        }
        return null
    }

    // Chave de casamento do episodio: numero arredondado em
    // centesimos (12.5 casa com 12.50) ou, sem numero, o nome
    // normalizado (especial/OVA com o mesmo nome dos dois
    // lados). Sem chave, o episodio nao casa com nada.
    private fun chaveEpisodio(numero: Double, nome: String): String? {
        val efetivo = numeroEfetivo(numero, nome)
        if (efetivo != null) {
            return "n:" + (efetivo * 100).roundToLong()
        }
        val normalizado = Normalizer.normalize(nome, Normalizer.Form.NFD)
            .replace(Regex("\\p{Mn}+"), "")
            .lowercase()
            .replace(Regex("[^a-z0-9]+"), " ")
            .trim()
        return normalizado.takeIf { it.isNotBlank() }?.let { "t:$it" }
    }

    // Chaves dos episodios do destino, grupo a grupo. Quando
    // o destino e por temporadas e a numeracao recomeca a
    // cada temporada (1..12, 1..12), as seguintes contam
    // seguidas (13..24), igual a lista corrida da fonte
    // antiga. Se a numeracao ja vem seguida, nada muda.
    private fun chavesDestino(
        grupos: List<GrupoEpisodiosMigracao>,
    ): List<List<String?>> {
        var deslocamento = 0.0
        var maiorAnterior = 0.0
        return grupos.mapIndexed { indice, grupo ->
            val numeros = grupo.episodios.mapNotNull {
                numeroEfetivo(it.episode_number.toDouble(), it.name)
            }
            val menor = numeros.minOrNull()
            if (indice > 0 && menor != null && menor <= maiorAnterior) {
                deslocamento = maiorAnterior - menor + 1.0
            }
            val maior = numeros.maxOrNull()
            if (maior != null) {
                maiorAnterior = maxOf(maiorAnterior, maior + deslocamento)
            }
            grupo.episodios.map { episodio ->
                val numero = numeroEfetivo(
                    episodio.episode_number.toDouble(),
                    episodio.name,
                )
                if (numero != null) {
                    chaveEpisodio(numero + deslocamento, episodio.name)
                } else {
                    chaveEpisodio(0.0, episodio.name)
                }
            }
        }
    }

    private fun casou(chave: String?, chaves: Set<String>): Boolean =
        chave != null && chave in chaves

    // Melhor episodio da origem pra cada chave: assistido
    // ganha de nao assistido, depois a maior posicao. Fonte
    // com o mesmo numero repetido (versoes) nao perde nada.
    private fun melhorOrigemPorChave(
        origem: Collection<EpisodioSalvo>,
    ): Map<String, EpisodioSalvo> {
        val melhor = mutableMapOf<String, EpisodioSalvo>()
        origem.forEach { episodio ->
            val chave = chaveEpisodio(episodio.numero, episodio.nome)
                ?: return@forEach
            val atual = melhor[chave]
            val ganha = atual == null ||
                (episodio.assistido && !atual.assistido) ||
                (
                    episodio.assistido == atual.assistido &&
                        episodio.posicaoMs > atual.posicaoMs
                    )
            if (ganha) melhor[chave] = episodio
        }
        return melhor
    }

    /**
     * Previa da migracao, sem gravar nada: quantos episodios
     * assistidos/com posicao casam no destino, quantos ficam
     * sem par, categorias e se o destino ja esta na
     * biblioteca (nesse caso a migracao mescla, sem duplicar).
     */
    suspend fun previaMigracao(
        context: Context,
        origemId: Long,
        destinoFonteId: Long,
        destino: SAnime,
        grupos: List<GrupoEpisodiosMigracao>,
    ): PreviaMigracaoAnime {
        val origem = episodiosSalvos(context, origemId).values
        val chaves = chavesDestino(grupos).flatten().filterNotNull().toSet()
        val comProgresso = origem.filter { it.assistido || it.posicaoMs > 0 }
        val casado = comProgresso.count {
            casou(chaveEpisodio(it.numero, it.nome), chaves)
        }
        val historicoOrigem = historico(context)
            .firstOrNull { it.animeId == origemId }
        val historicoCasado = historicoOrigem?.let {
            casou(
                chaveEpisodio(it.episodioNumero, it.episodioNome),
                chaves,
            )
        } ?: false
        return PreviaMigracaoAnime(
            episodiosDestino = grupos.sumOf { it.episodios.size },
            progressoCasado = casado,
            progressoSemPar = comProgresso.size - casado,
            categorias = categoriasDoAnime(context, origemId).size,
            destinoJaNaBiblioteca = naBiblioteca(
                context,
                destinoFonteId,
                destino.url,
            ),
            temHistorico = historicoOrigem != null,
            historicoCasado = historicoCasado,
        )
    }

    /**
     * Migra o anime da origem pro destino ja buscado na outra
     * fonte. Ordem pensada pra nao perder nada: grava o
     * destino inteiro primeiro (biblioteca, categorias
     * somadas as que ele ja tiver, assistidos/posicoes
     * casados por numero, historico e marcadores de
     * atualizacao) e so no fim tira o antigo da biblioteca,
     * sem apagar a linha dele nem os episodios. Se der erro
     * no meio, o antigo continua na biblioteca e repetir a
     * migracao mescla de novo sem duplicar. Downloads
     * offline nao sao tocados: continuam apontando pro
     * anime antigo, acessiveis na tela de downloads.
     */
    suspend fun migrarAnime(
        context: Context,
        origemId: Long,
        destinoFonteId: Long,
        destino: SAnime,
        grupos: List<GrupoEpisodiosMigracao>,
    ): ResultadoMigracaoAnime {
        if (origemId < 0) {
            throw IllegalStateException(
                "Este anime ainda não está salvo na biblioteca.",
            )
        }
        if (grupos.isEmpty() || grupos.all { it.episodios.isEmpty() }) {
            throw IllegalStateException(
                "A fonte de destino não devolveu episódios.",
            )
        }
        val queries = banco(context).animeQueries
        val origem = episodiosSalvos(context, origemId).values
        val categoriasOrigem = categoriasDoAnime(context, origemId)
        val historicoTodos = historico(context)
        val historicoOrigem = historicoTodos
            .firstOrNull { it.animeId == origemId }
        val atualizacoesOrigem = atualizações(context)
            .filter { it.animeId == origemId }

        // Destino principal: favorito e categorias moram nele.
        // Com temporadas, os episodios moram em cada temporada.
        val grupoUnico = grupos.size == 1 &&
            grupos.first().anime.url == destino.url
        val destinoId = sincronizar(
            context,
            destinoFonteId,
            destino,
            if (grupoUnico) grupos.first().episodios else emptyList(),
        )
        if (destinoId < 0) {
            throw IllegalStateException(
                "Não deu pra salvar o anime na fonte de destino.",
            )
        }
        if (destinoId == origemId) {
            throw IllegalStateException(
                "O destino é o mesmo anime da fonte atual.",
            )
        }
        val grupoIds = grupos.map { grupo ->
            if (grupoUnico) {
                destinoId
            } else {
                sincronizar(
                    context,
                    destinoFonteId,
                    grupo.anime,
                    grupo.episodios,
                )
            }
        }
        if (grupoIds.any { it < 0 }) {
            throw IllegalStateException(
                "Não deu pra salvar os episódios na fonte de destino.",
            )
        }
        val destinoJaEstava = naBiblioteca(
            context,
            destinoFonteId,
            destino.url,
        )

        // Categorias somam: as do antigo entram sem tirar as
        // que o destino ja tiver.
        if (categoriasOrigem.isNotEmpty()) {
            atribuirCategorias(context, listOf(destinoId), categoriasOrigem)
        }

        val melhorOrigem = melhorOrigemPorChave(origem)
        val chavesPorGrupo = chavesDestino(grupos)
        val agora = System.currentTimeMillis()
        // Pra historico e atualizacoes: chave -> destino salvo.
        val destinoPorChave = mutableMapOf<String, Pair<Long, EpisodioSalvo>>()
        grupos.forEachIndexed { indice, grupo ->
            val salvos = episodiosSalvos(context, grupoIds[indice])
            grupo.episodios.forEachIndexed { posicao, episodio ->
                val chave = chavesPorGrupo[indice][posicao]
                    ?: return@forEachIndexed
                val salvoDestino = salvos[episodio.url]
                    ?: return@forEachIndexed
                if (chave !in destinoPorChave) {
                    destinoPorChave[chave] = grupoIds[indice] to salvoDestino
                }
                val salvoOrigem = melhorOrigem[chave]
                    ?: return@forEachIndexed
                if (!salvoOrigem.assistido && salvoOrigem.posicaoMs <= 0) {
                    return@forEachIndexed
                }
                queries.updateAnimeEpisodeProgress(
                    positionMs = maxOf(
                        salvoOrigem.posicaoMs,
                        salvoDestino.posicaoMs,
                    ),
                    durationMs = maxOf(
                        salvoOrigem.duracaoMs,
                        salvoDestino.duracaoMs,
                    ),
                    seen = if (salvoOrigem.assistido) 1L else 0L,
                    watchedAt = agora,
                    id = salvoDestino.id,
                )
            }
        }

        // Marcadores de episodio novo vao junto pro episodio
        // correspondente; os do antigo saem no fim.
        val origemPorId = origem.associateBy { it.id }
        atualizacoesOrigem.forEach { atualizacao ->
            val episodioOrigem = origemPorId[atualizacao.episodioId]
                ?: return@forEach
            val chave = chaveEpisodio(
                episodioOrigem.numero,
                episodioOrigem.nome,
            ) ?: return@forEach
            val alvo = destinoPorChave[chave] ?: return@forEach
            queries.insertAnimeEpisodeUpdate(
                episodeId = alvo.second.id,
                foundAt = atualizacao.encontradoEm,
            )
        }

        // Historico: vai pro episodio correspondente, com a
        // data original, sem cobrir um historico mais novo
        // que o destino ja tenha.
        if (historicoOrigem != null) {
            val chave = chaveEpisodio(
                historicoOrigem.episodioNumero,
                historicoOrigem.episodioNome,
            )
            val alvo = chave?.let { destinoPorChave[it] }
            val idsDestino = grupoIds.toSet() + destinoId
            val historicoDestino = historicoTodos
                .filter { it.animeId in idsDestino }
                .maxByOrNull { it.assistidoEm }
            if (alvo != null &&
                (
                    historicoDestino == null ||
                        historicoOrigem.assistidoEm >=
                        historicoDestino.assistidoEm
                    )
            ) {
                queries.upsertAnimeHistory(
                    animeId = alvo.first,
                    episodeId = alvo.second.id,
                    positionMs = historicoOrigem.posicaoMs,
                    durationMs = historicoOrigem.duracaoMs,
                    watchedAt = historicoOrigem.assistidoEm,
                )
            }
        }

        // Destino entra na biblioteca (se ja estava, a data
        // dele fica). So depois o antigo sai, sem ser apagado.
        if (!destinoJaEstava) {
            queries.setAnimeFavorite(
                favorite = 1L,
                favoriteAt = agora,
                id = destinoId,
            )
        }
        atualizacoesOrigem.forEach { atualizacao ->
            queries.deleteAnimeEpisodeUpdate(atualizacao.episodioId)
        }
        queries.setAnimeFavorite(
            favorite = 0L,
            favoriteAt = null,
            id = origemId,
        )

        val comProgresso = origem.filter { it.assistido || it.posicaoMs > 0 }
        val casado = comProgresso.count {
            casou(chaveEpisodio(it.numero, it.nome), destinoPorChave.keys)
        }
        return ResultadoMigracaoAnime(
            destinoId = destinoId,
            progressoCasado = casado,
            progressoSemPar = comProgresso.size - casado,
            categorias = categoriasOrigem.size,
            destinoJaEstavaNaBiblioteca = destinoJaEstava,
        )
    }

    // INKVERSE auditoria 36: estatisticas de anime (item 12 da
    // lista de paridade com AniZen/Aniyomi). Os numeros vem
    // agregados do banco, os downloads do motor de download
    // offline e o nome das fontes mais assistidas e resolvido
    // aqui: fonte nao instalada junta num grupo so, sem
    // inventar nome. Tempo assistido e estimativa declarada
    // na tela, nao numero exato.
    suspend fun estatisticas(context: Context): EstatisticasAnime {
        val queries = banco(context).animeQueries
        val base = queries.getAnimeStats {
                biblioteca,
                assistidos,
                tempoAssistidosMs,
                tempoParcialMs,
                assistidosSemDuracao,
                episodiosBiblioteca,
                emAndamento,
                concluidos,
                historico,
                categorias,
                duracoesLimitadas,
            ->
            EstatisticasAnime(
                biblioteca = biblioteca,
                episodiosAssistidos = assistidos,
                // sum(min(...)) volta Double no SQLDelight
                // (licao do pacote 174).
                tempoAssistidoMs =
                (tempoAssistidosMs + tempoParcialMs).toLong(),
                assistidosSemDuracao = assistidosSemDuracao,
                duracoesLimitadas = duracoesLimitadas,
                episodiosBiblioteca = episodiosBiblioteca,
                emAndamento = emAndamento,
                concluidos = concluidos,
                historico = historico,
                categorias = categorias,
                downloadsConcluidos = 0L,
                downloadsNaFila = 0L,
                downloadsBytes = 0L,
                fontesMaisAssistidas = emptyList(),
            )
        }.awaitAsOne()
        val porFonte = queries.getAnimeTopSources { fonteId, assistidos ->
            fonteId to assistidos
        }.awaitAsList()
        if (porFonte.isNotEmpty()) {
            AnimeFontes.carregar(context)
        }
        var semFonteInstalada = 0L
        val nomeadas = mutableListOf<FonteMaisAssistida>()
        for ((fonteId, assistidos) in porFonte) {
            val nome = AnimeFontes.fonte(fonteId)?.nome
            if (nome.isNullOrBlank()) {
                semFonteInstalada += assistidos
            } else {
                nomeadas += FonteMaisAssistida(
                    nome = nome,
                    assistidos = assistidos,
                )
            }
        }
        if (semFonteInstalada > 0L) {
            nomeadas += FonteMaisAssistida(
                nome = "Fonte não instalada",
                assistidos = semFonteInstalada,
            )
        }
        val fontes = nomeadas
            .sortedWith(
                compareByDescending<FonteMaisAssistida> { it.assistidos }
                    .thenBy { it.nome.lowercase() },
            )
            .take(5)
        // INKVERSE pacote 206: dias assistidos no fuso
        // atual, resumo dos vinculos de tracker (so
        // contagem, nenhum token sai daqui) e a
        // atualizacao automatica com quantos animes
        // entram na rodada dela.
        val deslocamentoMs = java.util.TimeZone
            .getDefault()
            .getOffset(System.currentTimeMillis())
            .toLong()
        val diasAssistidos = queries
            .getAnimeWatchedDays(deslocamentoMs)
            .awaitAsList()
        // INKVERSE pacote 352: habitos e
        // notas com falha isolada; se a
        // contagem falhar, so a secao some.
        val habitos = runCatching {
            val agora = System.currentTimeMillis()
            val diaMs = 86_400_000L
            val horas = queries.getAnimeHabitHours { hora, total ->
                hora to total
            }.awaitAsList()
            val janela = queries.getAnimeHabitWindow(
                agora - 30 * diaMs,
            ) { total, ultimos30, primeiro ->
                Triple(total, ultimos30, primeiro)
            }.awaitAsOne()
            val horaTopo = horas.maxByOrNull { it.second }
                ?.first?.toInt()
            val periodo = when (horaTopo) {
                null -> -1
                in 5..11 -> 0
                in 12..17 -> 1
                in 18..22 -> 2
                else -> 3
            }
            val primeiro = janela.third ?: 0L
            val dias = if (primeiro > 0L) {
                ((agora - primeiro) / diaMs)
                    .coerceIn(7L, 30L)
            } else {
                30L
            }
            HabitosAnime(
                periodoPreferido = periodo,
                porSemana = if (janela.second > 0L) {
                    janela.second.toDouble() /
                        (dias.toDouble() / 7.0)
                } else {
                    0.0
                },
                destaque24h = queries
                    .getAnimeTopWatched(agora - diaMs) { titulo, _ ->
                        titulo
                    }
                    .awaitAsOneOrNull(),
                destaque30d = queries
                    .getAnimeTopWatched(
                        agora - 30 * diaMs,
                    ) { titulo, _ ->
                        titulo
                    }
                    .awaitAsOneOrNull(),
                total = janela.first,
            )
        }.getOrNull()
        val notasLocais = runCatching {
            AnimeMonitoramento.todasNotas(context)
        }.getOrDefault(emptyList())
        val notas = NotasAnime(
            totalAvaliados = notasLocais.size.toLong(),
            distribuicao = (1..10).map { nota ->
                notasLocais.count { it == nota }.toLong()
            },
        )
        val vinculos = AnimeTrackers.resumoVinculos(context)
        val automatica = AnimeAtualizacaoAutomatica.ler(context)
        val naAutomatica = queries.getAnimeAutoUpdateCount(
            if (automatica.somenteAssistindo) 1L else 0L,
        ).awaitAsOne()
        AnimeDownloads.inicializar(context)
        val downloads = AnimeDownloads.itens.value
        return base.copy(
            diasAssistidos = diasAssistidos,
            animesVinculadosTracker = vinculos.animes,
            servicosTracker = vinculos.servicos,
            atualizacaoAutomaticaLigada = automatica.ligada,
            atualizacaoAutomaticaIntervaloHoras =
            automatica.intervaloHoras,
            atualizacaoAutomaticaLimite = automatica.limite,
            animesNaAtualizacaoAutomatica = naAutomatica,
            downloadsConcluidos = downloads.count {
                it.estado == EstadoDownloadAnime.CONCLUIDO
            }.toLong(),
            downloadsNaFila = downloads.count {
                it.estado != EstadoDownloadAnime.CONCLUIDO &&
                    it.estado != EstadoDownloadAnime.ERRO
            }.toLong(),
            downloadsBytes = AnimeDownloads.espacoUsadoBytes(context),
            fontesMaisAssistidas = fontes,
            habitos = habitos,
            notas = notas,
        )
    }

    // INKVERSE pacote 169 (item 55 do PDF): retrospectiva
    // de anime. Consultas agregadas no banco; genero vem
    // como texto separado por virgula da fonte e e somado
    // aqui, pesado pelos episodios assistidos de cada
    // anime. Sem genero salvo, a lista vem vazia e a tela
    // simplesmente nao mostra a linha.
    suspend fun retrospectiva(context: Context): RetrospectivaAnime {
        val queries = banco(context).animeQueries
        val tempo = queries.getAnimeRetrospectivaTempo {
                tempoAssistidosMs,
                tempoParcialMs,
                duracoesLimitadas,
            ->
            (tempoAssistidosMs + tempoParcialMs).toLong() to
                duracoesLimitadas
        }.awaitAsOne()
        val maisAssistido = queries.getAnimeMaisAssistido {
                titulo,
                assistidos,
            ->
            DestaqueRetrospectiva(
                titulo = titulo,
                total = assistidos,
            )
        }.awaitAsOneOrNull()
        val porAnime = queries.getAnimeGenerosAssistidos {
                genero,
                assistidos,
            ->
            genero to assistidos
        }.awaitAsList()
        val generos = mutableMapOf<String, Long>()
        for ((texto, assistidos) in porAnime) {
            texto.orEmpty()
                .split(',')
                .map { it.trim() }
                .filter { it.isNotBlank() }
                .distinct()
                .forEach { genero ->
                    generos[genero] =
                        (generos[genero] ?: 0L) + assistidos
                }
        }
        return RetrospectivaAnime(
            tempoAssistidoMs = tempo.first,
            duracoesLimitadas = tempo.second,
            generosMaisAssistidos = generos.entries
                .sortedWith(
                    compareByDescending<Map.Entry<String, Long>> {
                        it.value
                    }.thenBy { it.key.lowercase() },
                )
                .take(5)
                .map {
                    GeneroRetrospectiva(
                        nome = it.key,
                        total = it.value,
                    )
                },
            animeMaisAssistido = maisAssistido,
        )
    }
}
