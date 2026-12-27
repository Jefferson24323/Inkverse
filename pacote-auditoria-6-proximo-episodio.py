#!/usr/bin/env python3
"""INKVERSE auditoria 6: proximo episodio no player.

Sobre a main e3dcf40. No padrao AniZen/Aniyomi (Apache 2.0, credito
ja esta no README): botoes de episodio anterior/proximo nos
controles, avanco automatico ao terminar com contagem de 5s
cancelavel, e servidor/qualidade lembrados ao trocar de episodio
(mesmo servidor e qualidade mais proxima da escolhida, sem abrir a
folha de servidores; se falhar, erro em portugues no player com
caminho pra voltar e escolher manualmente).

Como funciona: detalhes e historico passam ao player so o id da
fonte, url/titulo do anime, servidor e qualidade escolhidos e a
ordem da lista (nada de lista enorme nos extras da intent). A lista
de episodios vem do banco de anime (AnimeBanco) pelo animeId, na
ordem exibida nos detalhes; cada episodio retoma da sua posicao
salva. Link/arquivo avulso nao tem anime/fonte, entao nao ganha
botao nem avanco automatico.

A resolucao de servidores/qualidades (hosters, resolveVideo,
timeout por servidor) sai dos detalhes/historico pra um arquivo
compartilhado, AnimeVideos.kt, usado pelos tres lugares sem
duplicar. Mantidos: posicao salva/historico/assistido por episodio,
faixas, +85s, PiP, gestos, headers/legendas da fonte, manga e a
identidade roxo/ciano. Sem scraping de site especifico nem fonte
embutida: so dados das fontes dos repositorios cadastrados.

Compatibilidade: usa os mesmos nomes do pacote servidor-local
(EXTRA_FONTE_ID, fonteIdInicial, parametro fonteId) e nao mexe nas
ancoras dele, entao funciona com ele aplicado antes ou depois.
Idempotente como um todo e de estado parcialmente aplicado: cada
edicao reconhece o proprio marcador e continua. Nao compilado
localmente: a compilacao real e no Montar INKVERSE.
"""

from pathlib import Path
import sys

BASE = "app/src/main/java/eu/kanade/tachiyomi"
PLAYER = Path(BASE + "/ui/player/PlayerActivity.kt")
DETALHES = Path(BASE + "/ui/browse/anime/AnimeDetailsScreen.kt")
HISTORICO = Path(BASE + "/ui/browse/anime/AnimeHistorico.kt")
VIDEOS = Path(BASE + "/ui/browse/anime/AnimeVideos.kt")


def aplicar(texto, antigo, novo, marcador, rotulo):
    if marcador in texto:
        print(f"  ja aplicado: {rotulo}")
        return texto
    if antigo not in texto:
        print(f"ERRO: trecho nao encontrado: {rotulo}")
        sys.exit(1)
    print(f"  aplicando: {rotulo}")
    return texto.replace(antigo, novo, 1)


def aplicar_um_de(texto, antigos, novo, marcador, rotulo):
    """Igual ao aplicar, aceitando variantes (ex.: com/sem servidor local)."""
    if marcador in texto:
        print(f"  ja aplicado: {rotulo}")
        return texto
    for antigo in antigos:
        if antigo in texto:
            print(f"  aplicando: {rotulo}")
            return texto.replace(antigo, novo, 1)
    print(f"ERRO: trecho nao encontrado: {rotulo}")
    sys.exit(1)


def remover(texto, trecho, marcador_ausente, rotulo):
    if trecho not in texto:
        print(f"  ja removido: {rotulo}")
        return texto
    print(f"  removendo: {rotulo}")
    return texto.replace(trecho, "", 1)


ANIME_VIDEOS = r'''package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import eu.kanade.tachiyomi.animesource.model.Hoster
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import eu.kanade.tachiyomi.animesource.model.Video
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.withContext

/**
 * INKVERSE: resolucao de servidores/qualidades de um episodio,
 * compartilhada entre detalhes, historico e o proximo episodio do
 * player (auditoria 6), no padrao AniZen/Aniyomi. So dados das
 * fontes dos repositorios que o usuario cadastrou: nenhum site
 * especifico e nenhuma fonte embutida.
 */

/** Video de um servidor, ja resolvido e com headers prontos. */
data class VideoEscolhivel(
    val servidor: String,
    val video: Video,
    val headers: Map<String, String>,
)

/**
 * Busca os servidores do episodio na fonte e resolve cada video
 * (resolveVideo quando a fonte pede), servidores em paralelo e
 * cada um com seu timeout e erro isolado: um servidor lento ou
 * quebrado nao trava os outros.
 */
suspend fun buscarVideosEpisodio(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
): List<VideoEscolhivel> = withContext(Dispatchers.IO) {
    val fonte = carregada.fonte
    val hosters = try {
        chamarFonte { fonte.getHosterList(anime, episodio) }
    } catch (e: IllegalStateException) {
        // Fonte antiga (pre-hoster): videos direto do episodio.
        listOf(
            Hoster(
                hosterName = carregada.nome,
                videoList = chamarFonte { fonte.getVideoList(episodio) },
            ),
        )
    }
    coroutineScope {
        hosters.map { hoster ->
            async {
                val doHoster = try {
                    chamarFonte {
                        hoster.videoList ?: fonte.getVideoList(hoster)
                    }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Throwable) {
                    emptyList()
                }
                doHoster.map { video ->
                    val resolvido = if (!video.initialized &&
                        fonte is AnimeHttpSource
                    ) {
                        try {
                            chamarFonte { fonte.resolveVideo(video) } ?: video
                        } catch (e: CancellationException) {
                            throw e
                        } catch (e: Throwable) {
                            video
                        }
                    } else {
                        video
                    }
                    val headers = mutableMapOf<String, String>()
                    val brutos = resolvido.headers
                        ?: (fonte as? AnimeHttpSource)?.headers
                    brutos?.forEach { (nome, valor) ->
                        if (nome !in headers) headers[nome] = valor
                    }
                    VideoEscolhivel(
                        servidor = hoster.hosterName
                            .takeIf {
                                it.isNotBlank() && it != "no_hoster_list"
                            } ?: carregada.nome,
                        video = resolvido,
                        headers = headers,
                    )
                }
            }
        }.awaitAll().flatten()
    }
}

/** Qualidade em p (720, 1080...) do video, se a fonte informar. */
fun qualidadeDoVideo(video: Video): Int? {
    video.resolution?.takeIf { it > 0 }?.let { return it }
    return Regex("""(\d{3,4})\s*p""", RegexOption.IGNORE_CASE)
        .find(video.videoTitle)
        ?.groupValues
        ?.getOrNull(1)
        ?.toIntOrNull()
}

/** URL que o player consegue tentar tocar (torrent nao toca). */
fun urlTocavel(url: String): Boolean {
    val limpa = url.trim()
    return limpa.isNotBlank() && limpa != "null" &&
        !limpa.startsWith("magnet:") &&
        !limpa.endsWith(".torrent", ignoreCase = true)
}

private fun usaServidorLocal(escolhivel: VideoEscolhivel): Boolean {
    val url = escolhivel.video.videoUrl
    return url.contains("localhost:1") || url.contains("127.0.0.1:1")
}

/**
 * Escolha automatica ao trocar de episodio: mesmo servidor de
 * antes primeiro, depois a qualidade mais proxima da escolhida,
 * depois o recomendado da fonte. Com evitarLocal, video de
 * servidor local da fonte so entra se nao houver outro.
 */
fun escolherVideoAutomatico(
    videos: List<VideoEscolhivel>,
    servidorPreferido: String?,
    qualidadePreferida: Int?,
    evitarLocal: Boolean = false,
): VideoEscolhivel? {
    val tocaveis: List<VideoEscolhivel> =
        videos.filter { urlTocavel(it.video.videoUrl) }
    return tocaveis.sortedWith(
        compareByDescending<VideoEscolhivel> {
            servidorPreferido != null &&
                it.servidor.equals(servidorPreferido, ignoreCase = true)
        }.thenBy {
            if (evitarLocal && usaServidorLocal(it)) 1 else 0
        }.thenBy {
            val qualidade = qualidadeDoVideo(it.video)
            when {
                qualidadePreferida == null -> 0
                qualidade == null -> 10_000
                else -> kotlin.math.abs(qualidade - qualidadePreferida)
            }
        }.thenByDescending {
            it.video.preferred
        }.thenByDescending {
            qualidadeDoVideo(it.video) ?: 0
        },
    ).firstOrNull()
}

/**
 * Resolve o episodio vizinho pro player: carrega a fonte se
 * precisar, busca os servidores e escolhe lembrando servidor e
 * qualidade. Devolve null se nenhum servidor devolver video
 * tocavel; erro da fonte sobe pra quem chamou mostrar em PT.
 */
suspend fun resolverEpisodioVizinho(
    context: Context,
    fonteId: Long,
    animeUrl: String,
    animeTitulo: String,
    episodio: EpisodioSalvo,
    servidorPreferido: String?,
    qualidadePreferida: Int?,
): VideoEscolhivel? {
    if (AnimeFontes.fonte(fonteId) == null) {
        AnimeFontes.carregar(context)
    }
    val carregada = AnimeFontes.fonte(fonteId) ?: return null
    val anime = SAnime.create().apply {
        url = animeUrl
        title = animeTitulo
    }
    val episodioFonte = SEpisode.create().apply {
        url = episodio.url
        name = episodio.nome
        episode_number = episodio.numero.toFloat()
    }
    val videos = buscarVideosEpisodio(carregada, anime, episodioFonte)
    return escolherVideoAutomatico(
        videos = videos,
        servidorPreferido = servidorPreferido,
        qualidadePreferida = qualidadePreferida,
    )
}
'''


def criar_anime_videos() -> None:
    if VIDEOS.exists() and VIDEOS.read_text(encoding="utf-8") == ANIME_VIDEOS:
        print("  ja aplicado: AnimeVideos.kt")
        return
    VIDEOS.write_text(ANIME_VIDEOS, encoding="utf-8")
    print("  aplicando: AnimeVideos.kt (resolucao compartilhada)")


def corrigir_player_imports(texto: str) -> str:
    texto = aplicar(
        texto,
        "import androidx.compose.runtime.getValue\n",
        "import androidx.compose.runtime.getValue\n"
        "import androidx.compose.runtime.key\n",
        "import androidx.compose.runtime.key",
        "player imports: key (troca de episodio)",
    )
    texto = aplicar(
        texto,
        "import androidx.compose.runtime.remember\n",
        "import androidx.compose.runtime.remember\n"
        "import androidx.compose.runtime.rememberCoroutineScope\n",
        "import androidx.compose.runtime.rememberCoroutineScope",
        "player imports: rememberCoroutineScope",
    )
    texto = aplicar(
        texto,
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco\n"
        "import eu.kanade.tachiyomi.ui.browse.anime.EpisodioSalvo\n"
        "import eu.kanade.tachiyomi.ui.browse.anime.mensagemErroFonte\n"
        "import eu.kanade.tachiyomi.ui.browse.anime.qualidadeDoVideo\n"
        "import eu.kanade.tachiyomi.ui.browse.anime.resolverEpisodioVizinho\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.resolverEpisodioVizinho",
        "player imports: resolver do episodio vizinho",
    )
    texto = aplicar(
        texto,
        "import mihon.icons.materialsymbols.roundedfilled.Pause\n",
        "import mihon.icons.materialsymbols.rounded.SkipNext\n"
        "import mihon.icons.materialsymbols.rounded.SkipPrevious\n"
        "import mihon.icons.materialsymbols.roundedfilled.Pause\n",
        "import mihon.icons.materialsymbols.rounded.SkipNext",
        "player imports: icones SkipNext/SkipPrevious",
    )
    return texto


def corrigir_player_entrada(texto: str) -> str:
    # Le os extras novos (fonte/anime/servidor/qualidade/ordem).
    texto = aplicar_um_de(
        texto,
        [
            "        val posicaoInicial = intent?.getLongExtra(EXTRA_POSICAO_MS, -1L) ?: -1L\n"
            "        val fonteIdInicial = intent?.getLongExtra(EXTRA_FONTE_ID, -1L) ?: -1L\n",
            "        val posicaoInicial = intent?.getLongExtra(EXTRA_POSICAO_MS, -1L) ?: -1L\n",
        ],
        "        val posicaoInicial = intent?.getLongExtra(EXTRA_POSICAO_MS, -1L) ?: -1L\n"
        "        val fonteIdInicial = intent?.getLongExtra(EXTRA_FONTE_ID, -1L) ?: -1L\n"
        "        val animeUrlInicial = intent?.getStringExtra(EXTRA_ANIME_URL)\n"
        "        val animeTituloInicial = intent?.getStringExtra(EXTRA_ANIME_TITULO)\n"
        "        val servidorInicial = intent?.getStringExtra(EXTRA_SERVIDOR)\n"
        "        val qualidadeInicial =\n"
        "            intent?.getIntExtra(EXTRA_QUALIDADE, -1)?.takeIf { it > 0 }\n"
        "        val ordemCrescenteInicial =\n"
        "            intent?.getBooleanExtra(EXTRA_ORDEM_CRESCENTE, true) ?: true\n",
        "val animeUrlInicial",
        "player: le extras do proximo episodio",
    )
    texto = aplicar_um_de(
        texto,
        [
            "                    posicaoInicialMs = posicaoInicial,\n"
            "                    fonteId = fonteIdInicial,\n",
            "                    posicaoInicialMs = posicaoInicial,\n",
        ],
        "                    posicaoInicialMs = posicaoInicial,\n"
        "                    animeUrl = animeUrlInicial,\n"
        "                    animeTitulo = animeTituloInicial,\n"
        "                    servidorPreferido = servidorInicial,\n"
        "                    qualidadePreferida = qualidadeInicial,\n"
        "                    ordemCrescente = ordemCrescenteInicial,\n"
        "                    fonteId = fonteIdInicial,\n",
        "animeUrl = animeUrlInicial",
        "player: passa extras pra tela",
    )
    texto = aplicar(
        texto,
        '        const val EXTRA_POSICAO_MS = "inkverse_player_posicao_ms"\n',
        '        const val EXTRA_POSICAO_MS = "inkverse_player_posicao_ms"\n'
        '        const val EXTRA_FONTE_ID = "inkverse_player_fonte_id"\n',
        'const val EXTRA_FONTE_ID = "inkverse_player_fonte_id"',
        "player: EXTRA_FONTE_ID",
    )
    texto = aplicar(
        texto,
        '        const val EXTRA_FONTE_ID = "inkverse_player_fonte_id"\n',
        '        const val EXTRA_FONTE_ID = "inkverse_player_fonte_id"\n'
        '        const val EXTRA_ANIME_URL = "inkverse_player_anime_url"\n'
        '        const val EXTRA_ANIME_TITULO = "inkverse_player_anime_titulo"\n'
        '        const val EXTRA_SERVIDOR = "inkverse_player_servidor"\n'
        '        const val EXTRA_QUALIDADE = "inkverse_player_qualidade"\n'
        '        const val EXTRA_ORDEM_CRESCENTE = "inkverse_player_ordem_crescente"\n',
        'const val EXTRA_ANIME_URL = "inkverse_player_anime_url"',
        "player: extras do proximo episodio",
    )
    return texto


def corrigir_player_tela(texto: str) -> str:
    # Estado do episodio em exibicao: trocar de episodio troca o
    # estado e o key recria o player (motor MPV novo, posicao do
    # episodio novo, servidor/qualidade lembrados atualizados).
    texto = aplicar(
        texto,
        "@Composable\nprivate fun TelaPlayerInkverse(\n",
        "/** Episodio em exibicao no player (auditoria 6). */\n"
        "private data class EstadoEpisodioPlayer(\n"
        "    val uri: Uri,\n"
        "    val titulo: String?,\n"
        "    val headers: Map<String, String>,\n"
        "    val legendas: List<Pair<String, String>>,\n"
        "    val episodioId: Long,\n"
        "    val posicaoInicialMs: Long,\n"
        "    val servidorPreferido: String?,\n"
        "    val qualidadePreferida: Int?,\n"
        ")\n"
        "\n"
        "@Composable\nprivate fun TelaPlayerInkverse(\n",
        "private data class EstadoEpisodioPlayer",
        "tela: estado do episodio",
    )
    texto = aplicar_um_de(
        texto,
        [
            "    animeId: Long = -1L,\n"
            "    episodioId: Long = -1L,\n"
            "    posicaoInicialMs: Long = -1L,\n"
            "    fonteId: Long = -1L,\n"
            "    onVoltar: () -> Unit,\n"
            ") {\n"
            "    var uriVideo by remember { mutableStateOf(uriInicial) }",
            "    animeId: Long = -1L,\n"
            "    episodioId: Long = -1L,\n"
            "    posicaoInicialMs: Long = -1L,\n"
            "    onVoltar: () -> Unit,\n"
            ") {\n"
            "    var uriVideo by remember { mutableStateOf(uriInicial) }",
        ],
        "    animeId: Long = -1L,\n"
        "    episodioId: Long = -1L,\n"
        "    posicaoInicialMs: Long = -1L,\n"
        "    animeUrl: String? = null,\n"
        "    animeTitulo: String? = null,\n"
        "    servidorPreferido: String? = null,\n"
        "    qualidadePreferida: Int? = null,\n"
        "    ordemCrescente: Boolean = true,\n"
        "    fonteId: Long = -1L,\n"
        "    onVoltar: () -> Unit,\n"
        ") {\n"
        "    var uriVideo by remember { mutableStateOf(uriInicial) }\n"
        "    var estado by remember(uriInicial) {\n"
        "        mutableStateOf(\n"
        "            uriVideo?.let { uri ->\n"
        "                EstadoEpisodioPlayer(\n"
        "                    uri = uri,\n"
        "                    titulo = tituloInicial,\n"
        "                    headers = headersIniciais,\n"
        "                    legendas = legendasIniciais,\n"
        "                    episodioId = episodioId,\n"
        "                    posicaoInicialMs = posicaoInicialMs,\n"
        "                    servidorPreferido = servidorPreferido,\n"
        "                    qualidadePreferida = qualidadePreferida,\n"
        "                )\n"
        "            },\n"
        "        )\n"
        "    }\n"
        "    val estadoAtual = estado",
        "    animeUrl: String? = null,\n"
        "    animeTitulo: String? = null,\n"
        "    servidorPreferido: String? = null,\n"
        "    qualidadePreferida: Int? = null,\n"
        "    ordemCrescente: Boolean = true,\n"
        "    fonteId: Long = -1L,\n"
        "    onVoltar: () -> Unit,\n"
        ") {\n"
        "    var uriVideo by remember { mutableStateOf(uriInicial) }\n"
        "    var estado by remember(uriInicial)",
        "tela: parametros e estado do proximo episodio",
    )
    corpo_sem_fonte = """        if (uriAtual == null) {
            EscolherVideoInkverse(
                onAssistir = { uriVideo = it },
                onVoltar = onVoltar,
            )
        } else {
            PlayerInkverse(
                uri = uriAtual,
                titulo = tituloInicial,
                headers = headersIniciais,
                legendas = legendasIniciais,
                animeId = animeId,
                episodioId = episodioId,
                posicaoInicialMs = posicaoInicialMs,
                onVoltar = onVoltar,
            )
        }"""
    corpo_com_fonte = corpo_sem_fonte.replace(
        "                posicaoInicialMs = posicaoInicialMs,\n",
        "                posicaoInicialMs = posicaoInicialMs,\n"
        "                fonteId = fonteId,\n",
    )
    corpo_novo = """        if (estadoAtual == null) {
            EscolherVideoInkverse(
                onAssistir = { uri ->
                    // Link/arquivo avulso: sem anime, sem botao de
                    // proximo episodio e sem avanco automatico.
                    estado = EstadoEpisodioPlayer(
                        uri = uri,
                        titulo = null,
                        headers = emptyMap(),
                        legendas = emptyList(),
                        episodioId = -1L,
                        posicaoInicialMs = -1L,
                        servidorPreferido = null,
                        qualidadePreferida = null,
                    )
                },
                onVoltar = onVoltar,
            )
        } else {
            key(estadoAtual.episodioId, estadoAtual.uri.toString()) {
                PlayerInkverse(
                    uri = estadoAtual.uri,
                    titulo = estadoAtual.titulo,
                    headers = estadoAtual.headers,
                    legendas = estadoAtual.legendas,
                    animeId = animeId,
                    episodioId = estadoAtual.episodioId,
                    posicaoInicialMs = estadoAtual.posicaoInicialMs,
                    animeUrl = animeUrl,
                    animeTitulo = animeTitulo,
                    servidorPreferido = estadoAtual.servidorPreferido,
                    qualidadePreferida = estadoAtual.qualidadePreferida,
                    ordemCrescente = ordemCrescente,
                    onTrocarEpisodio = { estado = it },
                    fonteId = fonteId,
                    onVoltar = onVoltar,
                )
            }
        }"""
    texto = aplicar_um_de(
        texto,
        [corpo_com_fonte, corpo_sem_fonte],
        corpo_novo,
        "onTrocarEpisodio = { estado = it }",
        "tela: troca de episodio recria o player",
    )
    # uriAtual nao existe mais depois da troca de estado.
    texto = remover(
        texto,
        "    val uriAtual = uriVideo\n",
        "",
        "tela: uriAtual antiga",
    )
    return texto


def corrigir_player_interno(texto: str) -> str:
    texto = aplicar_um_de(
        texto,
        [
            "    animeId: Long = -1L,\n"
            "    episodioId: Long = -1L,\n"
            "    posicaoInicialMs: Long = -1L,\n"
            "    fonteId: Long = -1L,\n"
            "    onVoltar: () -> Unit,\n"
            ") {\n"
            "    val context = LocalContext.current",
            "    animeId: Long = -1L,\n"
            "    episodioId: Long = -1L,\n"
            "    posicaoInicialMs: Long = -1L,\n"
            "    onVoltar: () -> Unit,\n"
            ") {\n"
            "    val context = LocalContext.current",
        ],
        "    animeId: Long = -1L,\n"
        "    episodioId: Long = -1L,\n"
        "    posicaoInicialMs: Long = -1L,\n"
        "    animeUrl: String? = null,\n"
        "    animeTitulo: String? = null,\n"
        "    servidorPreferido: String? = null,\n"
        "    qualidadePreferida: Int? = null,\n"
        "    ordemCrescente: Boolean = true,\n"
        "    onTrocarEpisodio: (EstadoEpisodioPlayer) -> Unit = {},\n"
        "    fonteId: Long = -1L,\n"
        "    onVoltar: () -> Unit,\n"
        ") {\n"
        "    val context = LocalContext.current",
        "    onTrocarEpisodio: (EstadoEpisodioPlayer) -> Unit = {},",
        "player interno: parametros do proximo episodio",
    )
    # Estado da troca de episodio.
    texto = aplicar(
        texto,
        "    var retomarAoGanharFoco by remember { mutableStateOf(false) }\n",
        "    var retomarAoGanharFoco by remember { mutableStateOf(false) }\n"
        "    var episodiosLista by remember {\n"
        "        mutableStateOf<List<EpisodioSalvo>>(emptyList())\n"
        "    }\n"
        "    var trocandoEpisodio by remember { mutableStateOf(false) }\n"
        "    var erroTroca by remember { mutableStateOf<String?>(null) }\n"
        "    var contagemProximo by remember { mutableStateOf<Int?>(null) }\n"
        "    var avancoCancelado by remember { mutableStateOf(false) }\n"
        "    val escopoTroca = rememberCoroutineScope()\n",
        "var episodiosLista by remember",
        "player interno: estado da troca",
    )
    # Lista do banco + vizinhos + funcao de troca, depois de
    # mostrarControles (salvar ja existe nesse ponto).
    ancora = """    fun mostrarControles() {
        controlesVisiveis = true
        ultimaInteracao = System.currentTimeMillis()
    }
"""
    troca = ancora + """
    // Proximo/anterior (auditoria 6): a lista vem do banco de
    // anime, na ordem exibida nos detalhes. Sem anime/fonte
    // (link ou arquivo avulso) a lista fica vazia e nao ha botao
    // nem avanco automatico.
    LaunchedEffect(animeId, fonteId) {
        episodiosLista = if (animeId >= 0 && fonteId >= 0) {
            val salvos: List<EpisodioSalvo> = runCatching {
                AnimeBanco.episodiosSalvos(context, animeId).values.toList()
            }.getOrDefault(emptyList())
            val ordenados: List<EpisodioSalvo> = salvos.sortedWith(
                compareBy<EpisodioSalvo> { it.numero }
                    .thenBy { it.nome.lowercase() },
            )
            if (ordemCrescente) ordenados else ordenados.reversed()
        } else {
            emptyList()
        }
    }
    val indiceAtual = episodiosLista.indexOfFirst { it.id == episodioId }
    val episodioAnterior: EpisodioSalvo? =
        if (indiceAtual > 0) episodiosLista[indiceAtual - 1] else null
    val proximoEpisodio: EpisodioSalvo? =
        if (indiceAtual >= 0 && indiceAtual < episodiosLista.lastIndex) {
            episodiosLista[indiceAtual + 1]
        } else {
            null
        }

    fun trocarEpisodio(direcao: Int) {
        val vizinho = if (direcao > 0) proximoEpisodio else episodioAnterior
        val urlAnime = animeUrl
        if (vizinho == null || urlAnime.isNullOrBlank() || trocandoEpisodio) {
            return
        }
        contagemProximo = null
        trocandoEpisodio = true
        erroTroca = null
        mostrarControles()
        // Posicao/assistido do episodio atual ficam salvos antes
        // de sair dele (o dispose do player antigo salva de novo).
        salvar()
        escopoTroca.launch {
            try {
                val escolhido = resolverEpisodioVizinho(
                    context = context,
                    fonteId = fonteId,
                    animeUrl = urlAnime,
                    animeTitulo = animeTitulo.orEmpty(),
                    episodio = vizinho,
                    servidorPreferido = servidorPreferido,
                    qualidadePreferida = qualidadePreferida,
                )
                if (escolhido == null) {
                    erroTroca = "Nenhum servidor devolveu vídeo pra " +
                        vizinho.nome.ifBlank { "este episódio" } +
                        ". Volte e escolha o servidor manualmente " +
                        "nos detalhes do anime."
                } else {
                    onTrocarEpisodio(
                        EstadoEpisodioPlayer(
                            uri = escolhido.video.videoUrl.trim().toUri(),
                            titulo = listOfNotNull(
                                animeTitulo?.takeIf { it.isNotBlank() },
                                vizinho.nome.takeIf { it.isNotBlank() },
                            ).joinToString(" - "),
                            headers = escolhido.headers,
                            legendas = escolhido.video.subtitleTracks.map {
                                it.url to it.lang
                            },
                            episodioId = vizinho.id,
                            posicaoInicialMs = vizinho.posicaoMs,
                            servidorPreferido = escolhido.servidor,
                            qualidadePreferida =
                                qualidadeDoVideo(escolhido.video)
                                    ?: qualidadePreferida,
                        ),
                    )
                }
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (e: Throwable) {
                erroTroca = "Não consegui abrir " +
                    vizinho.nome.ifBlank { "este episódio" } + ". " +
                    mensagemErroFonte(e) +
                    "\\nVolte e escolha o servidor manualmente " +
                    "nos detalhes do anime."
            } finally {
                trocandoEpisodio = false
            }
        }
    }
"""
    texto = aplicar(
        texto,
        ancora,
        troca,
        "fun trocarEpisodio(direcao: Int)",
        "player interno: lista e troca de episodio",
    )
    return texto


def corrigir_player_avanco(texto: str) -> str:
    # Fim do episodio no polling: marca assistido (salvar) e abre
    # a contagem cancelavel pro proximo. Vizinho calculado da
    # lista em estado, porque o polling nao recompoe.
    ancora = """                carregando = (motor.getPropertyBoolean("paused-for-cache") ?: false) ||
                    (duracaoMs <= 0 && erroPlayer == null)
"""
    novo = ancora + """                val terminouAgora = duracaoMs > 0 &&
                    motor.getPropertyBoolean("eof-reached") == true
                if (!terminouAgora && duracaoMs > 0 &&
                    posicaoMs < duracaoMs - 15_000
                ) {
                    avancoCancelado = false
                }
                if (terminouAgora && !avancoCancelado &&
                    contagemProximo == null && !trocandoEpisodio &&
                    erroTroca == null
                ) {
                    val indice = episodiosLista.indexOfFirst {
                        it.id == episodioId
                    }
                    if (indice >= 0 && indice < episodiosLista.lastIndex) {
                        salvar()
                        contagemProximo = 5
                        mostrarControles()
                    }
                }
"""
    texto = aplicar(
        texto,
        ancora,
        novo,
        'motor.getPropertyBoolean("eof-reached")',
        "player: fim do episodio abre a contagem",
    )
    # Contagem de 5s cancelavel, igual ao padrao das referencias.
    ancora_aviso = """    LaunchedEffect(aviso) {
        if (aviso != null) {
            delay(900)
            aviso = null
        }
    }
"""
    novo_aviso = ancora_aviso + """
    LaunchedEffect(contagemProximo) {
        val contagem = contagemProximo ?: return@LaunchedEffect
        if (contagem > 0) {
            delay(1000)
            if (contagemProximo == contagem) {
                contagemProximo = contagem - 1
            }
        } else {
            contagemProximo = null
            trocarEpisodio(1)
        }
    }
"""
    texto = aplicar(
        texto,
        ancora_aviso,
        novo_aviso,
        "LaunchedEffect(contagemProximo)",
        "player: contagem do proximo episodio",
    )
    # Botoes anterior/proximo na fileira central, so com vizinho.
    texto = aplicar(
        texto,
        """                    TextButton(onClick = { pular(-10) }) {
                        Text(text = "-10s", color = Color.White)
                    }""",
        """                    if (episodioAnterior != null) {
                        IconButton(
                            onClick = { trocarEpisodio(-1) },
                            enabled = !trocandoEpisodio,
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.SkipPrevious,
                                contentDescription = "Episódio anterior",
                                tint = Color.White,
                                modifier = Modifier.size(40.dp),
                            )
                        }
                    }
                    TextButton(onClick = { pular(-10) }) {
                        Text(text = "-10s", color = Color.White)
                    }""",
        "MaterialSymbols.Rounded.SkipPrevious",
        "player: botao episodio anterior",
    )
    texto = aplicar(
        texto,
        """                    // Pular abertura, padrao dos apps de anime.
                    TextButton(onClick = { pular(85) }) {
                        Text(text = "+85s", color = Color.White)
                    }""",
        """                    // Pular abertura, padrao dos apps de anime.
                    TextButton(onClick = { pular(85) }) {
                        Text(text = "+85s", color = Color.White)
                    }
                    if (proximoEpisodio != null) {
                        IconButton(
                            onClick = { trocarEpisodio(1) },
                            enabled = !trocandoEpisodio,
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.SkipNext,
                                contentDescription = "Próximo episódio",
                                tint = Color.White,
                                modifier = Modifier.size(40.dp),
                            )
                        }
                    }""",
        "MaterialSymbols.Rounded.SkipNext",
        "player: botao proximo episodio",
    )
    # Cartao da contagem, aviso de troca e erro com caminho manual.
    ancora_menu = "        if (menuFaixasAberto) {\n"
    overlays = """        if (trocandoEpisodio) {
            Box(
                modifier = Modifier
                    .align(Alignment.Center)
                    .background(Color(0xAA000000), RoundedCornerShape(12.dp))
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                Text(
                    text = "Buscando episódio...",
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
        contagemProximo?.let { contagem ->
            Column(
                modifier = Modifier
                    .align(Alignment.BottomCenter)
                    .padding(bottom = 110.dp)
                    .background(Color(0xE6171B2B), RoundedCornerShape(16.dp))
                    .padding(horizontal = 20.dp, vertical = 14.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = "Próximo episódio em " + contagem + "s",
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                )
                proximoEpisodio?.nome?.takeIf { it.isNotBlank() }?.let { nome ->
                    Text(text = nome, color = Color(0xFFB9BED6), maxLines = 1)
                }
                Row {
                    TextButton(onClick = { trocarEpisodio(1) }) {
                        Text(text = "Assistir agora", color = Color(0xFF06B6D4))
                    }
                    TextButton(
                        onClick = {
                            contagemProximo = null
                            avancoCancelado = true
                            mostrarControles()
                        },
                    ) {
                        Text(text = "Cancelar", color = Color.White)
                    }
                }
            }
        }
        if (erroTroca != null) {
            AlertDialog(
                onDismissRequest = {
                    erroTroca = null
                    avancoCancelado = true
                    mostrarControles()
                },
                title = { Text(text = "Não consegui trocar de episódio") },
                text = { Text(text = erroTroca.orEmpty()) },
                confirmButton = {
                    TextButton(onClick = onVoltar) {
                        Text(text = "Voltar e escolher manualmente")
                    }
                },
                dismissButton = {
                    TextButton(
                        onClick = {
                            erroTroca = null
                            avancoCancelado = true
                            mostrarControles()
                        },
                    ) {
                        Text(text = "Continuar neste episódio")
                    }
                },
            )
        }

"""
    texto = aplicar(
        texto,
        ancora_menu,
        overlays + ancora_menu,
        "Próximo episódio em ",
        "player: contagem, troca e erro na tela",
    )
    return texto


def corrigir_player() -> None:
    texto = PLAYER.read_text(encoding="utf-8")
    texto = corrigir_player_imports(texto)
    texto = corrigir_player_entrada(texto)
    texto = corrigir_player_tela(texto)
    texto = corrigir_player_interno(texto)
    texto = corrigir_player_avanco(texto)
    PLAYER.write_text(texto, encoding="utf-8")
    print("PlayerActivity.kt: proximo episodio pronto.")


def corrigir_detalhes() -> None:
    texto = DETALHES.read_text(encoding="utf-8")

    # Resolucao compartilhada (AnimeVideos.kt, mesmo pacote):
    # saem os imports que so a busca antiga usava.
    for trecho, rotulo in [
        ("import eu.kanade.tachiyomi.animesource.model.Hoster\n", "Hoster"),
        ("import eu.kanade.tachiyomi.animesource.model.Video\n", "Video"),
        (
            "import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\n",
            "AnimeHttpSource",
        ),
        ("import kotlinx.coroutines.async\n", "async"),
        ("import kotlinx.coroutines.awaitAll\n", "awaitAll"),
        ("import kotlinx.coroutines.coroutineScope\n", "coroutineScope"),
    ]:
        texto = remover(texto, trecho, "", f"detalhes imports: {rotulo}")
    texto = remover(
        texto,
        "private data class VideoEscolhivel(\n"
        "    val servidor: String,\n"
        "    val video: Video,\n"
        ")\n"
        "\n",
        "",
        "detalhes: VideoEscolhivel local (foi pro AnimeVideos)",
    )

    # tocar recebe o escolhivel inteiro (servidor + headers) e
    # passa servidor/qualidade/ordem pro player lembrar na troca.
    texto = aplicar(
        texto,
        "    fun tocar(video: Video, servidor: String) {\n",
        "    fun tocar(escolhivel: VideoEscolhivel) {\n"
        "        val video = escolhivel.video\n"
        "        val servidor = escolhivel.servidor\n",
        "fun tocar(escolhivel: VideoEscolhivel)",
        "detalhes: tocar com o escolhivel",
    )
    texto = aplicar(
        texto,
        "        val atual = carregada ?: return\n        val url = video.videoUrl.trim()\n",
        "        carregada ?: return\n        val url = video.videoUrl.trim()\n",
        "        carregada ?: return\n        val url = video.videoUrl.trim()",
        "detalhes: tocar sem variavel sem uso",
    )
    texto = aplicar(
        texto,
        """        val headers = video.headers ?: (atual.fonte as? AnimeHttpSource)?.headers
        val headersJson = JSONObject()
        headers?.forEach { (nome, valor) ->
            if (!headersJson.has(nome)) headersJson.put(nome, valor)
        }""",
        """        val headersJson = JSONObject()
        escolhivel.headers.forEach { (nome, valor) ->
            if (!headersJson.has(nome)) headersJson.put(nome, valor)
        }""",
        "escolhivel.headers.forEach",
        "detalhes: headers do resolver compartilhado",
    )
    ancora_extras = """            episodioEscolhido?.let { episodio ->
                episodiosSalvos[episodio.url]?.let { salvo ->
                    putExtra(PlayerActivity.EXTRA_EPISODIO_ID, salvo.id)
                    putExtra(PlayerActivity.EXTRA_POSICAO_MS, salvo.posicaoMs)
                }
            }
"""
    texto = aplicar(
        texto,
        ancora_extras,
        ancora_extras
        + """            // Auditoria 6: proximo episodio no player. A lista
            // vem do banco; aqui vao so fonte, anime, servidor e
            // qualidade escolhidos e a ordem exibida. A chave do
            // id da fonte e a mesma do EXTRA_FONTE_ID.
            putExtra("inkverse_player_fonte_id", fonteId)
            putExtra(PlayerActivity.EXTRA_ANIME_URL, anime?.url ?: animeUrl)
            putExtra(PlayerActivity.EXTRA_ANIME_TITULO, anime?.title.orEmpty())
            putExtra(PlayerActivity.EXTRA_SERVIDOR, servidor)
            putExtra(
                PlayerActivity.EXTRA_QUALIDADE,
                qualidadeDoVideo(video) ?: -1,
            )
            putExtra(PlayerActivity.EXTRA_ORDEM_CRESCENTE, ordemCrescente)
""",
        "putExtra(PlayerActivity.EXTRA_SERVIDOR, servidor)",
        "detalhes: extras do proximo episodio",
    )
    texto = aplicar(
        texto,
        "                                                tocar(escolhivel.video, servidor)",
        "                                                tocar(escolhivel)",
        "tocar(escolhivel)",
        "detalhes: folha chama tocar(escolhivel)",
    )

    # Busca de videos vira o resolver compartilhado. O rotulo
    # "no_hoster_list" ja vira nome da fonte dentro dele.
    inicio = "                val encontrados = run {\n"
    fim = "                if (minhaGeracao != geracaoVideos) return@launch\n"
    if "buscarVideosEpisodio(atual, animeAtual, episodio)" in texto:
        print("  ja aplicado: detalhes: busca compartilhada")
    elif inicio in texto and fim in texto:
        antes, resto = texto.split(inicio, 1)
        _, depois = resto.split(fim, 1)
        texto = (
            antes
            + '                // O rotulo "no_hoster_list" ja vira o nome\n'
            + "                // da fonte dentro do resolver compartilhado.\n"
            + "                val encontrados =\n"
            + "                    buscarVideosEpisodio(atual, animeAtual, episodio)\n"
            + fim
            + depois
        )
        print("  aplicando: detalhes: busca compartilhada")
    else:
        print("ERRO: trecho nao encontrado: detalhes: busca compartilhada")
        sys.exit(1)

    DETALHES.write_text(texto, encoding="utf-8")
    print("AnimeDetailsScreen.kt: proximo episodio pronto.")


def corrigir_historico() -> None:
    texto = HISTORICO.read_text(encoding="utf-8")

    for trecho, rotulo in [
        ("import eu.kanade.tachiyomi.animesource.model.Hoster\n", "Hoster"),
        (
            "import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\n",
            "AnimeHttpSource",
        ),
        ("import kotlinx.coroutines.Dispatchers\n", "Dispatchers"),
        ("import kotlinx.coroutines.withContext\n", "withContext"),
    ]:
        texto = remover(texto, trecho, "", f"historico imports: {rotulo}")

    # Retomar usa o resolver compartilhado e a escolha automatica
    # (recomendado da fonte, servidor local so se nao houver outro),
    # lembrando servidor/qualidade pro proximo episodio no player.
    inicio = "                val video = withContext(Dispatchers.IO) {\n"
    fim = "                val intent = Intent(context, PlayerActivity::class.java).apply {\n"
    if "escolherVideoAutomatico(" in texto:
        print("  ja aplicado: historico: resolver compartilhado")
    elif inicio in texto and fim in texto:
        antes, resto = texto.split(inicio, 1)
        _, depois = resto.split(fim, 1)
        meio = """                val escolhido = escolherVideoAutomatico(
                    videos = buscarVideosEpisodio(carregada, anime, episodio),
                    servidorPreferido = null,
                    qualidadePreferida = null,
                    evitarLocal = true,
                ) ?: throw IllegalStateException(
                    "Nenhum servidor devolveu vídeo pra este episódio. " +
                        "Abra o anime e escolha o servidor manualmente.",
                )
                val video = escolhido.video
                val headersJson = JSONObject()
                escolhido.headers.forEach { (nome, valor) ->
                    if (!headersJson.has(nome)) headersJson.put(nome, valor)
                }
                val legendasJson = JSONArray()
                video.subtitleTracks.forEach { legenda ->
                    legendasJson.put(
                        JSONObject().put("url", legenda.url).put("lang", legenda.lang),
                    )
                }
"""
        texto = antes + meio + fim + depois
        print("  aplicando: historico: resolver compartilhado")
    else:
        print("ERRO: trecho nao encontrado: historico: resolver compartilhado")
        sys.exit(1)

    ancora = "                    putExtra(PlayerActivity.EXTRA_POSICAO_MS, item.posicaoMs)\n"
    texto = aplicar(
        texto,
        ancora,
        ancora
        + """                    // Auditoria 6: proximo episodio no player.
                    // A chave do id da fonte e a mesma do
                    // EXTRA_FONTE_ID.
                    putExtra("inkverse_player_fonte_id", item.fonteId)
                    putExtra(PlayerActivity.EXTRA_ANIME_URL, item.animeUrl)
                    putExtra(
                        PlayerActivity.EXTRA_ANIME_TITULO,
                        item.animeTitulo,
                    )
                    putExtra(PlayerActivity.EXTRA_SERVIDOR, escolhido.servidor)
                    putExtra(
                        PlayerActivity.EXTRA_QUALIDADE,
                        qualidadeDoVideo(video) ?: -1,
                    )
""",
        "putExtra(PlayerActivity.EXTRA_SERVIDOR, escolhido.servidor)",
        "historico: extras do proximo episodio",
    )

    HISTORICO.write_text(texto, encoding="utf-8")
    print("AnimeHistorico.kt: proximo episodio pronto.")


def main() -> int:
    for alvo in (PLAYER, DETALHES, HISTORICO):
        if not alvo.exists():
            print(f"ERRO: {alvo} nao encontrado (rode na raiz do repo).")
            return 1
    criar_anime_videos()
    corrigir_player()
    corrigir_detalhes()
    corrigir_historico()
    print("Auditoria 6 pronta: proximo episodio no player.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
