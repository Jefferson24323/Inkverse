#!/usr/bin/env python3
"""INKVERSE pacote 207 - paridade manga x anime (leva 15).

Desempenho com ~94 mil animes, sem mudar comportamento:
a consulta da Biblioteca de Animes vira agregada numa
passada so (LEFT JOIN + GROUP BY) em vez de 6
subconsultas por linha, com indices novos (migracao
30.sqm, so indice, nenhum dado muda); resumo,
agrupamento e lista de fontes da biblioteca calculam
fora da thread da tela (filtro/busca/ordenacao ja
estavam fora desde o pacote 202, nao refeitos);
atribuicoes de categorias/pastas so sao lidas quando
ha categoria/pasta; capas personalizadas da fonte,
busca global e Feed vem em lote numa consulta so em
vez de uma por capa; o atualizador vira paginado (o
banco entrega paginas leves ja na ordem certa, sem
carregar a biblioteca inteira com contagens), sem
reler os episodios salvos duas vezes por anime, e a
contagem do dialogo de atualizar vem direto do banco.
Manual continua sem limite (pacote 191); limite so
onde ja existia (rodada automatica), intervalo por
obra (203) intacto, nada automatico nasce ligado.
Nunca toca .github/workflows/. Exige o pacote 206 ja
aplicado (secao dele no CHANGELOG); antes dele, aborta
sem escrever nada. Idempotente e convergente de
estado parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

EDICOES = [('data/src/main/sqldelight/tachiyomi/data/anime.sq',
  'CREATE INDEX anime_favorite_index ON anime(favorite);\n',
  'CREATE INDEX anime_favorite_index ON anime(favorite);\n'
  '\n'
  '-- INKVERSE pacote 207 (paridade, leva 15): indices pra\n'
  '-- biblioteca de ~94 mil animes nao varrer tabela a cada\n'
  '-- leitura (migracao 30.sqm; so indice, nenhum dado muda).\n'
  'CREATE INDEX anime_favorite_title_index\n'
  'ON anime(favorite, title COLLATE NOCASE);\n'),
 ('data/src/main/sqldelight/tachiyomi/data/anime.sq',
  'CREATE INDEX anime_episode_anime_id_index ON anime_episode(anime_id);\n',
  'CREATE INDEX anime_episode_anime_id_index ON anime_episode(anime_id);\n'
  '\n'
  'CREATE INDEX anime_episode_anime_seen_index\n'
  'ON anime_episode(anime_id, seen);\n'),
 ('data/src/main/sqldelight/tachiyomi/data/anime.sq',
  'getAnimeLibrary:\n'
  'SELECT\n'
  '    a.id, a.source_id, a.url, a.title,\n'
  '    coalesce(a.custom_thumbnail_url, a.thumbnail_url) AS thumbnail_url,\n'
  '    a.status,\n'
  '    a.favorite_at, a.last_update,\n'
  '    (SELECT count(*) FROM anime_episode e WHERE e.anime_id = a.id) AS total_episodes,\n'
  '    (SELECT count(*) FROM anime_episode e WHERE e.anime_id = a.id AND e.seen = 0)\n'
  '        AS unseen_episodes,\n'
  '    (SELECT count(*) FROM anime_episode e WHERE e.anime_id = a.id AND e.seen = 1)\n'
  '        AS seen_episodes,\n'
  '    EXISTS (\n'
  '        SELECT 1 FROM anime_episode e\n'
  '        WHERE e.anime_id = a.id AND e.last_position_ms > 0\n'
  '    ) AS in_progress,\n'
  '    (SELECT max(e.last_seen_at) FROM anime_episode e WHERE e.anime_id = a.id)\n'
  '        AS last_seen_at,\n'
  '    (SELECT max(e.date_upload) FROM anime_episode e WHERE e.anime_id = a.id)\n'
  '        AS latest_episode_at,\n'
  '    a.author, a.artist, a.genre\n'
  'FROM anime a\n'
  'WHERE a.favorite = 1\n'
  'ORDER BY a.title COLLATE NOCASE;\n'
  '\n',
  '-- INKVERSE pacote 207 (paridade, leva 15): mesma\n'
  '-- biblioteca, mas agregada numa passada so (LEFT JOIN +\n'
  '-- GROUP BY) em vez de 6 subconsultas por linha; com\n'
  '-- ~94 mil animes isso era a leitura mais pesada do app.\n'
  '-- Mesmas colunas e ordem; em_progresso vira 0/1.\n'
  'getAnimeLibrary:\n'
  'SELECT\n'
  '    a.id, a.source_id, a.url, a.title,\n'
  '    coalesce(a.custom_thumbnail_url, a.thumbnail_url) AS thumbnail_url,\n'
  '    a.status,\n'
  '    a.favorite_at, a.last_update,\n'
  '    count(e.id) AS total_episodes,\n'
  '    CAST(coalesce(sum(CASE WHEN e.seen = 0 THEN 1 ELSE 0 END), 0)\n'
  '        AS INTEGER) AS unseen_episodes,\n'
  '    CAST(coalesce(sum(CASE WHEN e.seen = 1 THEN 1 ELSE 0 END), 0)\n'
  '        AS INTEGER) AS seen_episodes,\n'
  '    CAST(coalesce(max(\n'
  '        CASE WHEN e.last_position_ms > 0 THEN 1 ELSE 0 END\n'
  '    ), 0) AS INTEGER) AS in_progress,\n'
  '    max(e.last_seen_at) AS last_seen_at,\n'
  '    max(e.date_upload) AS latest_episode_at,\n'
  '    a.author, a.artist, a.genre\n'
  'FROM anime a\n'
  'LEFT JOIN anime_episode e ON e.anime_id = a.id\n'
  'WHERE a.favorite = 1\n'
  'GROUP BY a.id\n'
  'ORDER BY a.title COLLATE NOCASE;\n'
  '\n'),
 ('data/src/main/sqldelight/tachiyomi/data/anime.sq',
  '-- Sincroniza o episodio vindo da fonte preservando assistido,',
  '-- INKVERSE pacote 207 (paridade, leva 15): atualizador\n'
  '-- paginado. So id/fonte/url/titulo/capa da pagina, na\n'
  '-- mesma ordem de antes (assistindo: visto por ultimo;\n'
  '-- biblioteca toda: episodio mais novo), sem carregar\n'
  '-- os ~94 mil animes com contagens so pra verificar.\n'
  '-- somenteAssistindo 1 = ja assistiu ou parou no meio.\n'
  'getAnimeLibraryUpdatePage:\n'
  'SELECT\n'
  '    a.id, a.source_id, a.url, a.title,\n'
  '    coalesce(a.custom_thumbnail_url, a.thumbnail_url) AS thumbnail_url\n'
  'FROM anime a\n'
  'LEFT JOIN anime_episode e ON e.anime_id = a.id\n'
  'WHERE a.favorite = 1\n'
  'GROUP BY a.id\n'
  'HAVING :somenteAssistindo = 0\n'
  '    OR coalesce(sum(\n'
  '        CASE\n'
  '            WHEN e.seen = 1 OR e.last_position_ms > 0 THEN 1\n'
  '            ELSE 0\n'
  '        END\n'
  '    ), 0) > 0\n'
  'ORDER BY\n'
  '    CASE\n'
  '        WHEN :somenteAssistindo = 1\n'
  '            THEN coalesce(max(e.last_seen_at), 0)\n'
  '        ELSE coalesce(max(e.date_upload), 0)\n'
  '    END DESC,\n'
  '    a.title COLLATE NOCASE\n'
  'LIMIT :limit OFFSET :offset;\n'
  '\n'
  'getAnimeLibraryUpdateCount:\n'
  'SELECT count(*)\n'
  'FROM anime a\n'
  'WHERE a.favorite = 1\n'
  '    AND (\n'
  '        :somenteAssistindo = 0\n'
  '        OR EXISTS (\n'
  '            SELECT 1 FROM anime_episode e\n'
  '            WHERE e.anime_id = a.id\n'
  '                AND (e.seen = 1 OR e.last_position_ms > 0)\n'
  '        )\n'
  '    );\n'
  '\n'
  '-- INKVERSE pacote 207: o atualizador so precisa das\n'
  '-- urls ja salvas pra saber o que e novo, e dos ids dos\n'
  '-- episodios novos depois de sincronizar; nao reler os\n'
  '-- episodios inteiros duas vezes por anime.\n'
  'getAnimeEpisodeUrls:\n'
  'SELECT url\n'
  'FROM anime_episode\n'
  'WHERE anime_id = :animeId;\n'
  '\n'
  'getAnimeEpisodeIdsByUrls:\n'
  'SELECT id, url\n'
  'FROM anime_episode\n'
  'WHERE anime_id = :animeId AND url IN :urls;\n'
  '\n'
  '-- Sincroniza o episodio vindo da fonte preservando assistido,'),
 ('data/src/main/sqldelight/tachiyomi/data/anime.sq',
  'getAnimeCustomCover:\n'
  'SELECT custom_thumbnail_url\n'
  'FROM anime\n'
  'WHERE source_id = :sourceId AND url = :url;\n',
  'getAnimeCustomCover:\n'
  'SELECT custom_thumbnail_url\n'
  'FROM anime\n'
  'WHERE source_id = :sourceId AND url = :url;\n'
  '\n'
  '-- INKVERSE pacote 207 (paridade, leva 15): capas\n'
  '-- personalizadas da tela inteira numa consulta so (so\n'
  '-- as urls pedidas, pelo indice unico fonte+url), em\n'
  '-- vez de uma consulta por capa na fonte/busca/Feed.\n'
  'getAnimeCustomCovers:\n'
  'SELECT url, custom_thumbnail_url\n'
  'FROM anime\n'
  'WHERE source_id = :sourceId\n'
  '    AND custom_thumbnail_url IS NOT NULL\n'
  '    AND url IN :urls;\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt',
  '                emProgresso = emProgresso,\n',
  '                emProgresso = emProgresso == 1L,\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt',
  '    /** Grava a capa personalizada; null volta a original. */\n',
  '    // INKVERSE pacote 207 (paridade, leva 15): capas\n'
  '    // personalizadas da tela em lote (fonte, busca\n'
  '    // global e Feed), em pedacos pra nao estourar o\n'
  '    // limite de variaveis do SQLite; so volta quem tem\n'
  '    // capa trocada.\n'
  '    suspend fun capasPersonalizadas(\n'
  '        context: Context,\n'
  '        fonteId: Long,\n'
  '        urls: List<String>,\n'
  '    ): Map<String, String> {\n'
  '        val pedidas = urls.distinct()\n'
  '        if (pedidas.isEmpty()) return emptyMap()\n'
  '        return withContext(Dispatchers.IO) {\n'
  '            val resultado = mutableMapOf<String, String>()\n'
  '            pedidas.chunked(400).forEach { lote ->\n'
  '                banco(context).animeQueries\n'
  '                    .getAnimeCustomCovers(fonteId, lote)\n'
  '                    .awaitAsList()\n'
  '                    .forEach { linha ->\n'
  '                        val capa = linha.custom_thumbnail_url\n'
  '                        if (!capa.isNullOrBlank()) {\n'
  '                            resultado[linha.url] = capa\n'
  '                        }\n'
  '                    }\n'
  '            }\n'
  '            resultado\n'
  '        }\n'
  '    }\n'
  '\n'
  '    // INKVERSE pacote 207: pagina leve do atualizador\n'
  '    // (sem contagens de episodios) e total direto no\n'
  '    // banco, pra rodada nao carregar a biblioteca\n'
  '    // inteira de ~94 mil animes na memoria.\n'
  '    suspend fun bibliotecaAtualizacaoPagina(\n'
  '        context: Context,\n'
  '        somenteAssistindo: Boolean,\n'
  '        tamanhoPagina: Long,\n'
  '        deslocamento: Long,\n'
  '    ): List<AnimeSalvo> {\n'
  '        return banco(context).animeQueries\n'
  '            .getAnimeLibraryUpdatePage(\n'
  '                somenteAssistindo = if (somenteAssistindo) 1L else 0L,\n'
  '                limit = tamanhoPagina,\n'
  '                offset = deslocamento,\n'
  '            ) { id, fonteId, url, titulo, capa ->\n'
  '                AnimeSalvo(\n'
  '                    id = id,\n'
  '                    fonteId = fonteId,\n'
  '                    url = url,\n'
  '                    titulo = titulo,\n'
  '                    capa = capa,\n'
  '                    totalEpisodios = 0,\n'
  '                    naoAssistidos = 0,\n'
  '                )\n'
  '            }\n'
  '            .awaitAsList()\n'
  '    }\n'
  '\n'
  '    suspend fun bibliotecaAtualizacaoTotal(\n'
  '        context: Context,\n'
  '        somenteAssistindo: Boolean,\n'
  '    ): Long {\n'
  '        return banco(context).animeQueries\n'
  '            .getAnimeLibraryUpdateCount(\n'
  '                somenteAssistindo = if (somenteAssistindo) 1L else 0L,\n'
  '            )\n'
  '            .awaitAsOne()\n'
  '    }\n'
  '\n'
  '    // INKVERSE pacote 207: urls ja salvas e ids por url,\n'
  '    // pro atualizador nao reler os episodios inteiros.\n'
  '    suspend fun urlsEpisodiosSalvos(\n'
  '        context: Context,\n'
  '        animeId: Long,\n'
  '    ): Set<String> {\n'
  '        if (animeId < 0) return emptySet()\n'
  '        return banco(context).animeQueries\n'
  '            .getAnimeEpisodeUrls(animeId)\n'
  '            .awaitAsList()\n'
  '            .toSet()\n'
  '    }\n'
  '\n'
  '    suspend fun idsEpisodiosPorUrl(\n'
  '        context: Context,\n'
  '        animeId: Long,\n'
  '        urls: List<String>,\n'
  '    ): List<Long> {\n'
  '        if (animeId < 0 || urls.isEmpty()) return emptyList()\n'
  '        val porUrl = mutableMapOf<String, Long>()\n'
  '        urls.distinct().chunked(400).forEach { lote ->\n'
  '            banco(context).animeQueries\n'
  '                .getAnimeEpisodeIdsByUrls(animeId, lote)\n'
  '                .awaitAsList()\n'
  '                .forEach { linha -> porUrl[linha.url] = linha.id }\n'
  '        }\n'
  '        return urls.mapNotNull { porUrl[it] }\n'
  '    }\n'
  '\n'
  '    /** Grava a capa personalizada; null volta a original. */\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSeloBiblioteca.kt',
  '// INKVERSE pacote 192: a opcao "Ocultar titulos que ja\n',
  '// INKVERSE pacote 207 (paridade, leva 15): capas\n'
  '// personalizadas da lista inteira numa consulta so,\n'
  '// igual ao selo acima; antes era uma consulta por\n'
  '// capa. Voltar dos detalhes recarrega, pra capa\n'
  '// trocada la aparecer aqui sem reiniciar o app.\n'
  '@Composable\n'
  'fun capasPersonalizadasAnime(\n'
  '    fonteId: Long,\n'
  '    animes: List<SAnime>,\n'
  '): Map<String, String> {\n'
  '    val context = LocalContext.current\n'
  '    var resultado by remember(fonteId) {\n'
  '        mutableStateOf<Map<String, String>>(emptyMap())\n'
  '    }\n'
  '    var retomada by remember { mutableStateOf(0) }\n'
  '    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {\n'
  '        retomada++\n'
  '    }\n'
  '    val urls = remember(animes) { animes.map { it.url } }\n'
  '    LaunchedEffect(fonteId, urls, retomada) {\n'
  '        resultado = try {\n'
  '            AnimeBanco.capasPersonalizadas(context, fonteId, urls)\n'
  '        } catch (e: CancellationException) {\n'
  '            throw e\n'
  '        } catch (e: Exception) {\n'
  '            emptyMap()\n'
  '        }\n'
  '    }\n'
  '    return resultado\n'
  '}\n'
  '\n'
  '// INKVERSE pacote 192: a opcao "Ocultar titulos que ja\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
  '    val ocultarNaBiblioteca = ocultarNaBibliotecaAnime()\n',
  '    val ocultarNaBiblioteca = ocultarNaBibliotecaAnime()\n'
  '    // INKVERSE pacote 207: capas personalizadas da\n'
  '    // listagem numa consulta so, nao uma por capa.\n'
  '    val capasPersonalizadas = capasPersonalizadasAnime(\n'
  '        fonteId = fonteId,\n'
  '        animes = animes,\n'
  '    )\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
  '                                ItemAnimeLista(\n'
  '                                    fonteId = fonteId,\n'
  '                                    anime = anime,',
  '                                ItemAnimeLista(\n'
  '                                    capaPersonalizada =\n'
  '                                        capasPersonalizadas[anime.url],\n'
  '                                    anime = anime,'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
  '                            ItemAnimeGrade(\n'
  '                                fonteId = fonteId,\n'
  '                                anime = anime,',
  '                            ItemAnimeGrade(\n'
  '                                capaPersonalizada =\n'
  '                                    capasPersonalizadas[anime.url],\n'
  '                                anime = anime,'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
  'private fun ItemAnimeGrade(\n    fonteId: Long,\n    anime: SAnime,',
  'private fun ItemAnimeGrade(\n    capaPersonalizada: String?,\n    anime: SAnime,'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
  'private fun ItemAnimeLista(\n    fonteId: Long,\n    anime: SAnime,',
  'private fun ItemAnimeLista(\n    capaPersonalizada: String?,\n    anime: SAnime,'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
  '        val capa = capaPersonalizadaAnime(fonteId, anime.url)\n'
  '            ?: anime.thumbnail_url',
  '        val capa = capaPersonalizada ?: anime.thumbnail_url'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt',
  '                val capa = capaPersonalizadaAnime(fonteId, anime.url)\n'
  '                    ?: anime.thumbnail_url',
  '                val capa = capaPersonalizada ?: anime.thumbnail_url'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
  '    val ocultarNaBiblioteca = ocultarNaBibliotecaAnime()\n',
  '    val ocultarNaBiblioteca = ocultarNaBibliotecaAnime()\n'
  '    // INKVERSE pacote 207: capas personalizadas do\n'
  '    // grupo numa consulta so, nao uma por capa.\n'
  '    val capasPersonalizadas = capasPersonalizadasAnime(\n'
  '        fonteId = fonte.id,\n'
  '        animes = resultado.animes,\n'
  '    )\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
  '                        CapaBuscaGlobal(\n'
  '                            fonteId = fonte.id,\n'
  '                            anime = anime,',
  '                        CapaBuscaGlobal(\n'
  '                            capaPersonalizada =\n'
  '                                capasPersonalizadas[anime.url],\n'
  '                            anime = anime,'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
  'private fun CapaBuscaGlobal(\n    fonteId: Long,\n    anime: SAnime,',
  'private fun CapaBuscaGlobal(\n    capaPersonalizada: String?,\n    anime: SAnime,'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBuscaGlobal.kt',
  '        val capa = capaPersonalizadaAnime(fonteId, anime.url)\n'
  '            ?: anime.thumbnail_url',
  '        val capa = capaPersonalizada ?: anime.thumbnail_url'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFeed.kt',
  '    val ocultarNaBiblioteca = ocultarNaBibliotecaAnime()\n',
  '    val ocultarNaBiblioteca = ocultarNaBibliotecaAnime()\n'
  '    // INKVERSE pacote 207: capas personalizadas do\n'
  '    // grupo numa consulta so, nao uma por capa.\n'
  '    val capasPersonalizadas = capasPersonalizadasAnime(\n'
  '        fonteId = salva.fonteId,\n'
  '        animes = resultado?.animes ?: emptyList(),\n'
  '    )\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFeed.kt',
  '                        CapaFeed(\n'
  '                            fonteId = salva.fonteId,\n'
  '                            anime = anime,',
  '                        CapaFeed(\n'
  '                            capaPersonalizada =\n'
  '                                capasPersonalizadas[anime.url],\n'
  '                            anime = anime,'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFeed.kt',
  'private fun CapaFeed(\n    fonteId: Long,\n    anime: SAnime,',
  'private fun CapaFeed(\n    capaPersonalizada: String?,\n    anime: SAnime,'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFeed.kt',
  '        val capa = capaPersonalizadaAnime(fonteId, anime.url)\n'
  '            ?: runCatching { anime.thumbnail_url }.getOrNull()',
  '        val capa = capaPersonalizada\n'
  '            ?: runCatching { anime.thumbnail_url }.getOrNull()'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAtualizacoes.kt',
  '            AnimeFontes.carregar(context)\n'
  '            var biblioteca = AnimeBanco.biblioteca(context)\n'
  '            biblioteca = if (somenteAssistindo) {\n'
  '                biblioteca\n'
  '                    .filter { it.assistidos > 0 || it.emProgresso }\n'
  '                    .sortedByDescending { it.vistoPorUltimo }\n'
  '            } else {\n'
  '                biblioteca.sortedByDescending { it.ultimoEpisodioEm }\n'
  '            }\n'
  '            // INKVERSE pacote 203: intervalo por obra\n'
  '            // so pula na rodada automatica; a manual\n'
  '            // verifica tudo, sem limite.\n'
  '            val devidos = if (automatica) {\n'
  '                biblioteca.filter {\n'
  '                    intervaloAnimeVencido(\n'
  '                        context,\n'
  '                        it.fonteId,\n'
  '                        it.url,\n'
  '                    )\n'
  '                }\n'
  '            } else {\n'
  '                biblioteca\n'
  '            }\n'
  '            val selecionados = if (limite == null) {\n'
  '                devidos\n'
  '            } else {\n'
  '                devidos.take(limite.coerceIn(1, 5000))\n'
  '            }\n'
  '            total = selecionados.size\n'
  '            publicar()\n'
  '            if (selecionados.isEmpty()) {\n'
  '                publicar(\n'
  '                    mensagemFinal = "Nenhum anime pra verificar com " +\n'
  '                        "essa escolha.",\n'
  '                    rodando = false,\n'
  '                )\n'
  '                return\n'
  '            }\n'
  '            // No maximo 3 fontes ao mesmo tempo e um anime por vez\n'
  '            // dentro da mesma fonte, pra não martelar o site dela.\n'
  '            val permissoes = Semaphore(3)\n'
  '            coroutineScope {\n'
  '                selecionados.groupBy { it.fonteId }.entries.map { entrada ->\n'
  '                    async {\n'
  '                        permissoes.withPermit {\n'
  '                            val carregada = AnimeFontes.fonte(entrada.key)\n'
  '                            if (carregada == null) {\n'
  '                                pulados.addAndGet(entrada.value.size)\n'
  '                                feitos.addAndGet(entrada.value.size)\n'
  '                                publicar()\n'
  '                                return@withPermit\n'
  '                            }\n'
  '                            var falhas = 0\n'
  '                            var primeiroErro: String? = null\n'
  '                            for (anime in entrada.value) {\n'
  '                                ensureActive()\n'
  '                                try {\n'
  '                                    val achados = atualizarUm(\n'
  '                                        context,\n'
  '                                        carregada,\n'
  '                                        anime,\n'
  '                                    )\n'
  '                                    novos.addAndGet(achados.size)\n'
  '                                    if (achados.isNotEmpty()) {\n'
  '                                        val protegida =\n'
  '                                            bloqueadas.isNotEmpty() &&\n'
  '                                                runCatching {\n'
  '                                                    AnimeBanco\n'
  '                                                        .categoriasDoAnime(\n'
  '                                                            context,\n'
  '                                                            anime.id,\n'
  '                                                        )\n'
  '                                                }.getOrDefault(emptySet())\n'
  '                                                    .any { it in bloqueadas }\n'
  '                                        if (!protegida) {\n'
  '                                            novosVisiveis.addAndGet(\n'
  '                                                achados.size,\n'
  '                                            )\n'
  '                                            obrasVisiveis.add(\n'
  '                                                ObraNovaAnime(\n'
  '                                                    animeId = anime.id,\n'
  '                                                    fonteId = anime.fonteId,\n'
  '                                                    animeUrl = anime.url,\n'
  '                                                    titulo = anime.titulo,\n'
  '                                                    episodioIds = achados,\n'
  '                                                ),\n'
  '                                            )\n'
  '                                            idsVisiveis.addAll(achados)\n'
  '                                        }\n'
  '                                    }\n'
  '                                } catch (e: CancellationException) {\n'
  '                                    throw e\n'
  '                                } catch (e: Throwable) {\n'
  '                                    falhas++\n'
  '                                    if (primeiroErro == null) {\n'
  '                                        primeiroErro = mensagemErroFonte(e)\n'
  '                                    }\n'
  '                                }\n'
  '                                registrarVerificacaoAnime(\n'
  '                                    context,\n'
  '                                    anime.fonteId,\n'
  '                                    anime.url,\n'
  '                                )\n'
  '                                feitos.incrementAndGet()\n'
  '                                publicar()\n'
  '                            }\n'
  '                            if (falhas > 0) {\n'
  '                                erros.add(\n'
  '                                    carregada.nome + ": " + falhas +\n'
  '                                        " anime(s) não atualizaram. " +\n'
  '                                        (primeiroErro ?: ""),\n'
  '                                )\n'
  '                                publicar()\n'
  '                            }\n'
  '                        }\n'
  '                    }\n'
  '                }.awaitAll()\n'
  '            }\n',
  '            AnimeFontes.carregar(context)\n'
  '            // INKVERSE pacote 207 (paridade, leva 15):\n'
  '            // atualizador paginado. Antes a biblioteca\n'
  '            // inteira (~94 mil animes, com contagens)\n'
  '            // era carregada e ordenada na memoria so pra\n'
  '            // escolher quem verificar; agora o banco\n'
  '            // entrega paginas leves ja na ordem certa e\n'
  '            // cada pagina e verificada antes da proxima.\n'
  '            // Manual continua sem limite (pacote 191);\n'
  '            // o limite so existe onde ja existia (rodada\n'
  '            // automatica) e o intervalo por obra (203)\n'
  '            // continua valendo so nela.\n'
  '            val limiteEfetivo = limite?.coerceIn(1, 5000)\n'
  '            total = AnimeBanco.bibliotecaAtualizacaoTotal(\n'
  '                context,\n'
  '                somenteAssistindo,\n'
  '            ).let { totalBanco ->\n'
  '                if (limiteEfetivo == null) {\n'
  '                    totalBanco\n'
  '                } else {\n'
  '                    minOf(totalBanco, limiteEfetivo.toLong())\n'
  '                }\n'
  '            }.toInt()\n'
  '            publicar()\n'
  '            if (total == 0) {\n'
  '                publicar(\n'
  '                    mensagemFinal = "Nenhum anime pra verificar com " +\n'
  '                        "essa escolha.",\n'
  '                    rodando = false,\n'
  '                )\n'
  '                return\n'
  '            }\n'
  '            // No maximo 3 fontes ao mesmo tempo e um anime por vez\n'
  '            // dentro da mesma fonte, pra não martelar o site dela.\n'
  '            val permissoes = Semaphore(3)\n'
  '            var deslocamento = 0L\n'
  '            var selecionadosTotal = 0\n'
  '            while (\n'
  '                limiteEfetivo == null ||\n'
  '                selecionadosTotal < limiteEfetivo\n'
  '            ) {\n'
  '                ensureActive()\n'
  '                val pagina = AnimeBanco\n'
  '                    .bibliotecaAtualizacaoPagina(\n'
  '                        context = context,\n'
  '                        somenteAssistindo = somenteAssistindo,\n'
  '                        tamanhoPagina = 500L,\n'
  '                        deslocamento = deslocamento,\n'
  '                    )\n'
  '                if (pagina.isEmpty()) break\n'
  '                deslocamento += pagina.size\n'
  '                var devidos = if (automatica) {\n'
  '                    pagina.filter {\n'
  '                        intervaloAnimeVencido(\n'
  '                            context,\n'
  '                            it.fonteId,\n'
  '                            it.url,\n'
  '                        )\n'
  '                    }\n'
  '                } else {\n'
  '                    pagina\n'
  '                }\n'
  '                if (limiteEfetivo != null) {\n'
  '                    devidos = devidos.take(\n'
  '                        limiteEfetivo - selecionadosTotal,\n'
  '                    )\n'
  '                }\n'
  '                selecionadosTotal += devidos.size\n'
  '                if (devidos.isEmpty()) continue\n'
  '                coroutineScope {\n'
  '                    devidos.groupBy { it.fonteId }.entries.map { entrada ->\n'
  '                        async {\n'
  '                            permissoes.withPermit {\n'
  '                                val carregada = AnimeFontes.fonte(entrada.key)\n'
  '                                if (carregada == null) {\n'
  '                                    pulados.addAndGet(entrada.value.size)\n'
  '                                    feitos.addAndGet(entrada.value.size)\n'
  '                                    publicar()\n'
  '                                    return@withPermit\n'
  '                                }\n'
  '                                var falhas = 0\n'
  '                                var primeiroErro: String? = null\n'
  '                                for (anime in entrada.value) {\n'
  '                                    ensureActive()\n'
  '                                    try {\n'
  '                                        val achados = atualizarUm(\n'
  '                                            context,\n'
  '                                            carregada,\n'
  '                                            anime,\n'
  '                                        )\n'
  '                                        novos.addAndGet(achados.size)\n'
  '                                        if (achados.isNotEmpty()) {\n'
  '                                            val protegida =\n'
  '                                                bloqueadas.isNotEmpty() &&\n'
  '                                                    runCatching {\n'
  '                                                        AnimeBanco\n'
  '                                                            .categoriasDoAnime(\n'
  '                                                                context,\n'
  '                                                                anime.id,\n'
  '                                                            )\n'
  '                                                    }.getOrDefault(emptySet())\n'
  '                                                        .any { it in bloqueadas }\n'
  '                                            if (!protegida) {\n'
  '                                                novosVisiveis.addAndGet(\n'
  '                                                    achados.size,\n'
  '                                                )\n'
  '                                                obrasVisiveis.add(\n'
  '                                                    ObraNovaAnime(\n'
  '                                                        animeId = anime.id,\n'
  '                                                        fonteId = anime.fonteId,\n'
  '                                                        animeUrl = anime.url,\n'
  '                                                        titulo = anime.titulo,\n'
  '                                                        episodioIds = achados,\n'
  '                                                    ),\n'
  '                                                )\n'
  '                                                idsVisiveis.addAll(achados)\n'
  '                                            }\n'
  '                                        }\n'
  '                                    } catch (e: CancellationException) {\n'
  '                                        throw e\n'
  '                                    } catch (e: Throwable) {\n'
  '                                        falhas++\n'
  '                                        if (primeiroErro == null) {\n'
  '                                            primeiroErro = mensagemErroFonte(e)\n'
  '                                        }\n'
  '                                    }\n'
  '                                    registrarVerificacaoAnime(\n'
  '                                        context,\n'
  '                                        anime.fonteId,\n'
  '                                        anime.url,\n'
  '                                    )\n'
  '                                    feitos.incrementAndGet()\n'
  '                                    publicar()\n'
  '                                }\n'
  '                                if (falhas > 0) {\n'
  '                                    erros.add(\n'
  '                                        carregada.nome + ": " + falhas +\n'
  '                                            " anime(s) não atualizaram. " +\n'
  '                                            (primeiroErro ?: ""),\n'
  '                                    )\n'
  '                                    publicar()\n'
  '                                }\n'
  '                            }\n'
  '                        }\n'
  '                    }.awaitAll()\n'
  '                }\n'
  '            }\n'
  '            if (selecionadosTotal == 0) {\n'
  '                publicar(\n'
  '                    mensagemFinal = "Nenhum anime pra verificar com " +\n'
  '                        "essa escolha.",\n'
  '                    rodando = false,\n'
  '                )\n'
  '                return\n'
  '            }\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAtualizacoes.kt',
  '        val existentes = AnimeBanco.episodiosSalvos(context, anime.id)\n',
  '        // INKVERSE pacote 207: so as urls salvas, sem\n'
  '        // carregar os episodios inteiros.\n'
  '        val existentes = AnimeBanco.urlsEpisodiosSalvos(\n'
  '            context,\n'
  '            anime.id,\n'
  '        )\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAtualizacoes.kt',
  '        val salvos = AnimeBanco.episodiosSalvos(context, anime.id)\n'
  '        val ids = novosEpisodios.mapNotNull { salvos[it.url]?.id }\n',
  '        // INKVERSE pacote 207: ids so dos episodios\n'
  '        // novos, sem reler todos os salvos do anime.\n'
  '        val ids = AnimeBanco.idsEpisodiosPorUrl(\n'
  '            context,\n'
  '            anime.id,\n'
  '            novosEpisodios.map { it.url },\n'
  '        )\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAtualizacoes.kt',
  '                        val biblioteca = runCatching {\n'
  '                            AnimeBanco.biblioteca(context)\n'
  '                        }.getOrDefault(emptyList())\n'
  '                        totalBiblioteca = biblioteca.size\n'
  '                        totalAssistindo = biblioteca.count {\n'
  '                            it.assistidos > 0 || it.emProgresso\n'
  '                        }\n',
  '                        // INKVERSE pacote 207: contagem\n'
  '                        // direto no banco, sem carregar os\n'
  '                        // ~94 mil animes so pra abrir o\n'
  '                        // dialogo de atualizar.\n'
  '                        totalBiblioteca = runCatching {\n'
  '                            AnimeBanco.bibliotecaAtualizacaoTotal(\n'
  '                                context,\n'
  '                                somenteAssistindo = false,\n'
  '                            )\n'
  '                        }.getOrDefault(0L).toInt()\n'
  '                        totalAssistindo = runCatching {\n'
  '                            AnimeBanco.bibliotecaAtualizacaoTotal(\n'
  '                                context,\n'
  '                                somenteAssistindo = true,\n'
  '                            )\n'
  '                        }.getOrDefault(0L).toInt()\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt',
  '            categorias = AnimeBanco.categorias(context)\n'
  '            atribuicoes = AnimeBanco.atribuicoesBiblioteca(context)\n',
  '            categorias = AnimeBanco.categorias(context)\n'
  '            // INKVERSE pacote 207: atribuicoes so quando\n'
  '            // ha categoria; sem nenhuma, nao ler as\n'
  '            // ligacoes da biblioteca inteira a toa.\n'
  '            atribuicoes = if (categorias.isEmpty()) {\n'
  '                emptyMap()\n'
  '            } else {\n'
  '                AnimeBanco.atribuicoesBiblioteca(context)\n'
  '            }\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt',
  '            pastas = AnimeBanco.pastas(context)\n'
  '            atribuicoesPastas = AnimeBanco.atribuicoesPastas(context)\n',
  '            pastas = AnimeBanco.pastas(context)\n'
  '            // INKVERSE pacote 207: idem pras pastas.\n'
  '            atribuicoesPastas = if (pastas.isEmpty()) {\n'
  '                emptyMap()\n'
  '            } else {\n'
  '                AnimeBanco.atribuicoesPastas(context)\n'
  '            }\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt',
  '    val resumoAnimes = remember(\n'
  '        animes,\n'
  '        atribuicoes,\n'
  '        categoriasBloqueadas,\n'
  '        categoriasDesbloqueadas,\n'
  '        atribuicoesCarregadas,\n'
  '    ) {\n'
  '        val fechadas = categoriasBloqueadas -\n'
  '            categoriasDesbloqueadas\n'
  '        var total = 0\n'
  '        var continuar = 0\n'
  '        var andamento = 0\n'
  '        var concluidos = 0\n'
  '        var naoVistos = 0\n'
  '        var episodios = 0L\n'
  '        var assistidos = 0L\n'
  '        if (fechadas.isEmpty() || atribuicoesCarregadas) {\n'
  '            animes.forEach { anime ->\n'
  '                val protegido = fechadas.isNotEmpty() &&\n'
  '                    atribuicoes[anime.id].orEmpty()\n'
  '                        .any { it in fechadas }\n'
  '                if (!protegido) {\n'
  '                    total++\n'
  '                    if (anime.emProgresso) continuar++\n'
  '                    if (anime.status == 1L) andamento++\n'
  '                    if (anime.status == 2L ||\n'
  '                        anime.status == 4L\n'
  '                    ) {\n'
  '                        concluidos++\n'
  '                    }\n'
  '                    if (anime.totalEpisodios > 0 &&\n'
  '                        anime.naoAssistidos > 0\n'
  '                    ) {\n'
  '                        naoVistos++\n'
  '                    }\n'
  '                    episodios +=\n'
  '                        anime.totalEpisodios.coerceAtLeast(0L)\n'
  '                    assistidos +=\n'
  '                        anime.assistidos.coerceAtLeast(0L)\n'
  '                }\n'
  '            }\n'
  '        }\n'
  '        ResumoBibliotecaAnimes(\n'
  '            total = total,\n'
  '            continuar = continuar,\n'
  '            andamento = andamento,\n'
  '            concluidos = concluidos,\n'
  '            naoVistos = naoVistos,\n'
  '            episodiosAssistidos = assistidos,\n'
  '            episodiosTotal = episodios,\n'
  '        )\n'
  '    }\n',
  '    // INKVERSE pacote 207: resumo contado fora da\n'
  '    // thread da tela (94 mil animes); o anterior fica\n'
  '    // na tela enquanto o novo calcula.\n'
  '    var resumoAnimes by remember {\n'
  '        mutableStateOf(\n'
  '            ResumoBibliotecaAnimes(0, 0, 0, 0, 0, 0L, 0L),\n'
  '        )\n'
  '    }\n'
  '    LaunchedEffect(\n'
  '        animes,\n'
  '        atribuicoes,\n'
  '        categoriasBloqueadas,\n'
  '        categoriasDesbloqueadas,\n'
  '        atribuicoesCarregadas,\n'
  '    ) {\n'
  '        resumoAnimes = withContext(Dispatchers.Default) {\n'
  '        val fechadas = categoriasBloqueadas -\n'
  '            categoriasDesbloqueadas\n'
  '        var total = 0\n'
  '        var continuar = 0\n'
  '        var andamento = 0\n'
  '        var concluidos = 0\n'
  '        var naoVistos = 0\n'
  '        var episodios = 0L\n'
  '        var assistidos = 0L\n'
  '        if (fechadas.isEmpty() || atribuicoesCarregadas) {\n'
  '            animes.forEach { anime ->\n'
  '                val protegido = fechadas.isNotEmpty() &&\n'
  '                    atribuicoes[anime.id].orEmpty()\n'
  '                        .any { it in fechadas }\n'
  '                if (!protegido) {\n'
  '                    total++\n'
  '                    if (anime.emProgresso) continuar++\n'
  '                    if (anime.status == 1L) andamento++\n'
  '                    if (anime.status == 2L ||\n'
  '                        anime.status == 4L\n'
  '                    ) {\n'
  '                        concluidos++\n'
  '                    }\n'
  '                    if (anime.totalEpisodios > 0 &&\n'
  '                        anime.naoAssistidos > 0\n'
  '                    ) {\n'
  '                        naoVistos++\n'
  '                    }\n'
  '                    episodios +=\n'
  '                        anime.totalEpisodios.coerceAtLeast(0L)\n'
  '                    assistidos +=\n'
  '                        anime.assistidos.coerceAtLeast(0L)\n'
  '                }\n'
  '            }\n'
  '        }\n'
  '        ResumoBibliotecaAnimes(\n'
  '            total = total,\n'
  '            continuar = continuar,\n'
  '            andamento = andamento,\n'
  '            concluidos = concluidos,\n'
  '            naoVistos = naoVistos,\n'
  '            episodiosAssistidos = assistidos,\n'
  '            episodiosTotal = episodios,\n'
  '        )\n'
  '        }\n'
  '    }\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt',
  '    val gruposBiblioteca = remember(\n'
  '        filtrados,\n'
  '        config.grupo,\n'
  '        nomesFontes,\n'
  '        categorias,\n'
  '        categoriasBloqueadas,\n'
  '        categoriasDesbloqueadas,\n'
  '        atribuicoes,\n'
  '    ) {\n'
  '        agrupar(\n'
  '            filtrados,\n'
  '            config.grupo,\n'
  '            nomesFontes,\n'
  '            categorias.filter {\n'
  '                it.id !in categoriasBloqueadas ||\n'
  '                    it.id in categoriasDesbloqueadas\n'
  '            },\n'
  '            atribuicoes,\n'
  '        )\n'
  '    }\n'
  '    val fontesFolha = remember(animes, nomesFontes) {\n'
  '        animes.map { it.fonteId }.distinct()\n'
  '            .map { id -> id to (nomesFontes[id] ?: "Fonte $id") }\n'
  '            .sortedBy { it.second.lowercase() }\n'
  '    }\n'
  '\n',
  '    // INKVERSE pacote 207: agrupamento e lista de\n'
  '    // fontes fora da thread da tela; o anterior fica\n'
  '    // na tela enquanto o novo calcula.\n'
  '    var gruposBiblioteca by remember {\n'
  '        mutableStateOf<List<Pair<String?, List<AnimeSalvo>>>>(\n'
  '            emptyList(),\n'
  '        )\n'
  '    }\n'
  '    LaunchedEffect(\n'
  '        filtrados,\n'
  '        config.grupo,\n'
  '        nomesFontes,\n'
  '        categorias,\n'
  '        categoriasBloqueadas,\n'
  '        categoriasDesbloqueadas,\n'
  '        atribuicoes,\n'
  '    ) {\n'
  '        gruposBiblioteca = withContext(Dispatchers.Default) {\n'
  '            agrupar(\n'
  '                filtrados,\n'
  '                config.grupo,\n'
  '                nomesFontes,\n'
  '                categorias.filter {\n'
  '                    it.id !in categoriasBloqueadas ||\n'
  '                        it.id in categoriasDesbloqueadas\n'
  '                },\n'
  '                atribuicoes,\n'
  '            )\n'
  '        }\n'
  '    }\n'
  '    var fontesFolha by remember {\n'
  '        mutableStateOf<List<Pair<Long, String>>>(emptyList())\n'
  '    }\n'
  '    LaunchedEffect(animes, nomesFontes) {\n'
  '        fontesFolha = withContext(Dispatchers.Default) {\n'
  '            animes.map { it.fonteId }.distinct()\n'
  '                .map { id -> id to (nomesFontes[id] ?: "Fonte $id") }\n'
  '                .sortedBy { it.second.lowercase() }\n'
  '        }\n'
  '    }\n'
  '\n'),
 ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt',
  '            totalAssistindo = animes.count {\n'
  '                it.assistidos > 0 || it.emProgresso\n'
  '            },',
  '            // INKVERSE pacote 207: contagem memorizada,\n'
  '            // sem varrer os ~94 mil a cada recomposicao\n'
  '            // do dialogo.\n'
  '            totalAssistindo = remember(animes) {\n'
  '                animes.count {\n'
  '                    it.assistidos > 0 || it.emProgresso\n'
  '                }\n'
  '            },')]

NOVOS = {
    "data/src/main/sqldelight/tachiyomi/migrations/30.sqm": (
        "-- INKVERSE pacote 207 (paridade manga x anime,\n"
        "-- leva 15): indices de desempenho pra biblioteca\n"
        "-- de ~94 mil animes. So indice: nenhum dado,\n"
        "-- tabela, historico ou progresso muda.\n"
        "\n"
        "CREATE INDEX anime_favorite_title_index\n"
        "ON anime(favorite, title COLLATE NOCASE);\n"
        "\n"
        "CREATE INDEX anime_episode_anime_seen_index\n"
        "ON anime_episode(anime_id, seen);\n"
    ),
}

SECAO_CHANGELOG = """
## INKVERSE pacote 207 — paridade mangá x anime (leva 15)

Desempenho com ~94 mil animes, sem mudar comportamento:
consulta da Biblioteca de Animes agregada numa passada
só (LEFT JOIN + GROUP BY) em vez de 6 subconsultas por
linha, com índices novos (migração 30.sqm, só índice,
nenhum dado muda); resumo, agrupamento e lista de
fontes calculando fora da thread da tela (filtro,
busca e ordenação já estavam fora desde o 202);
atribuições de categorias/pastas só lidas quando há
categoria/pasta; capas personalizadas da fonte, busca
global e Feed em lote numa consulta só em vez de uma
por capa; atualizador paginado (páginas leves já na
ordem certa, sem carregar a biblioteca inteira com
contagens), sem reler os episódios salvos duas vezes
por anime e contagem do diálogo de atualizar direto
no banco. Manual continua sem limite (191), limite só
onde já existia, nada automático nasce ligado.
NOVIDADES pt/en anotado. Sem apagar dado, função,
biblioteca, histórico ou progresso.
"""

NOVIDADE_PT = (
    "- Biblioteca de animes mais leve pra quem tem muitos "
    "animes salvos: a leitura da biblioteca ficou numa "
    "passada só, o resumo e os agrupamentos calculam sem "
    "travar a tela, as capas personalizadas carregam em "
    "lote e a atualização da biblioteca verifica em "
    "páginas, sem carregar tudo de uma vez. Nada muda no "
    "que você vê: atualizar continua sem limite e nenhum "
    "dado é apagado.\n"
)

NOVIDADE_EN = (
    "- A lighter anime library for very large collections: "
    "the library now loads in a single pass, the summary "
    "and groupings compute without freezing the screen, "
    "custom covers load in one batch and library updates "
    "check in pages instead of loading everything at "
    "once. Nothing changes in what you see: updating "
    "still has no limit and no data is deleted.\n"
)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 206" not in texto_changelog:
        print(
            "Pacote 207 aguardando: o pacote 206 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 206."
        )
        return 1

    arquivos = {}
    for caminho, antigo, novo in EDICOES:
        texto = arquivos.get(caminho)
        if texto is None:
            texto = ler(caminho)
        if novo in texto:
            arquivos[caminho] = texto
            continue
        if texto.count(antigo) != 1:
            print(
                "Pacote 207 abortado: ancora nao unica ou "
                "ausente em " + caminho + ": " + antigo[:80]
            )
            return 1
        arquivos[caminho] = texto.replace(antigo, novo, 1)

    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 207 abortado: arquivo novo ja "
                    "existe diferente: " + caminho
                )
                return 1
            continue
        arquivos[caminho] = conteudo

    if "## INKVERSE pacote 207" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        if novidades.count("### O que melhorou\n") != 1:
            print("Pacote 207 abortado: NOVIDADES sem ancora pt.")
            return 1
        novidades = novidades.replace(
            "### O que melhorou\n",
            "### O que melhorou\n" + NOVIDADE_PT,
            1,
        )
    if NOVIDADE_EN not in novidades:
        if novidades.count("### What improved\n") != 1:
            print("Pacote 207 abortado: NOVIDADES sem ancora en.")
            return 1
        novidades = novidades.replace(
            "### What improved\n",
            "### What improved\n" + NOVIDADE_EN,
            1,
        )
    arquivos["NOVIDADES.md"] = novidades

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 207 aplicado: desempenho com ~94 mil "
        "animes (biblioteca agregada com indices, resumo "
        "e agrupamento fora da thread da tela, atribuicoes "
        "so quando precisa, capas personalizadas em lote "
        "e atualizador paginado sem reler episodios)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
