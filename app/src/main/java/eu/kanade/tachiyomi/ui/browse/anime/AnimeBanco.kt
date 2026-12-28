package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import app.cash.sqldelight.async.coroutines.awaitAsList
import app.cash.sqldelight.async.coroutines.awaitAsOneOrNull
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import mihon.app.di.appGraph
import tachiyomi.data.Database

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
        return true
    }

    suspend fun biblioteca(context: Context): List<AnimeSalvo> {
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
                emProgresso = emProgresso,
                vistoPorUltimo = vistoPorUltimo ?: 0L,
                ultimoEpisodioEm = ultimoEpisodioEm ?: 0L,
            )
        }.awaitAsList()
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
        val terminou = duracaoMs > 0 &&
            (posicaoMs >= duracaoMs - 5_000 || posicaoMs >= duracaoMs * 9 / 10)
        val posicaoSalva = if (terminou) 0L else posicaoMs
        val agora = System.currentTimeMillis()
        val queries = banco(context).animeQueries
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

    // Grava os episódios vindos da fonte sem tocar nos dados do
    // anime (titulo, estado, favorito): so episódio, preservando
    // assistido e posição pelo upsert que já existia.
    suspend fun sincronizarEpisodios(
        context: Context,
        animeId: Long,
        episódios: List<SEpisode>,
    ) {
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
            )
        }.awaitAsList()
    }

    suspend fun removerAtualizacao(context: Context, episodioId: Long) {
        banco(context).animeQueries.deleteAnimeEpisodeUpdate(episodioId)
    }

    suspend fun limparAtualizacoes(context: Context) {
        banco(context).animeQueries.deleteAllAnimeEpisodeUpdates()
    }

    suspend fun removerHistorico(context: Context, animeId: Long) {
        banco(context).animeQueries.deleteAnimeHistory(animeId)
    }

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
        }
        return !jaEstava
    }
}
