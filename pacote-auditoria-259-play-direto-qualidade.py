# Pacote 259 - episodio entra direto no play na maior
# qualidade, troca de servidor/qualidade dentro do
# player pelo botao HQ.
# Pedido dele (2027-01-01 03:07, prints da folha
# "Escolha o servidor e a qualidade", do player com
# seta no HQ e da folha Qualities): "Queira que ja
# entrasse direto no play e la a pessoa pode escolher
# como na outra foto"; perguntado qual toca primeiro,
# "Tocar direto sempre na maior qualidade".
# O que ja existia: folha de servidores nos detalhes
# (tocar e baixar), escolha automatica lembrando
# servidor/qualidade, qualidade preferida da fonte e
# padrao, qualidade automatica pela internet (164,
# desligada por padrao) e troca de servidor ao trocar
# de episodio. Nada trocava servidor/qualidade dentro
# do player, e o toque normal parava na folha.
# Agora: toque normal busca os servidores e entra
# direto na maior qualidade (resolucao, depois
# bitrate, depois recomendado da fonte); a folha dos
# detalhes continua pro baixar e como caminho manual
# se nenhum servidor devolver video. Dentro do player
# o botao HQ abre a folha de qualidades/servidores
# (resolucao e bitrate quando a fonte da, atual
# destacada) e trocar mantem a posicao. Se a maior
# qualidade falhar ao tocar, cai pra proxima
# alternativa sem travar na tela de erro, uma por
# vez, sem repetir as ja tentadas.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 258" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 258 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def editar_com_guarda(caminho, guarda, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if guarda in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def novo_arquivo(caminho, conteudo):
    p = raiz / caminho
    if p.exists():
        if p.read_text(encoding="utf-8") == conteudo:
            return
        print(f"Arquivo existente diferente: {caminho}")
        sys.exit(1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


VIDEOS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeVideos.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDetailsScreen.kt"
)
ENTRADA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "PlayerEntrada.kt"
)
AJUDANTES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "PlayerAjudantes.kt"
)
PLAYER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "PlayerActivity.kt"
)

# 1) Ordenacao por maior qualidade e lista completa
# do episodio atual pro player (folha HQ e queda pra
# proxima alternativa quando a maior falha).
editar(
    VIDEOS,
    """/**
 * Resolve o episodio vizinho pro player: carrega a fonte se
""",
    """// INKVERSE pacote 259: maior qualidade primeiro
// (resolucao, depois bitrate, depois o recomendado
// da fonte; torrent por ultimo no empate). E a ordem
// do toque direto nos detalhes, da folha HQ do
// player e da queda pra proxima quando uma falha.
fun ordenarVideosMaiorQualidade(
    videos: List<VideoEscolhivel>,
): List<VideoEscolhivel> {
    return videos
        .filter { urlTocavel(it.video.videoUrl) }
        .sortedWith(
            compareByDescending<VideoEscolhivel> {
                qualidadeDoVideo(it.video) ?: -1
            }.thenByDescending {
                it.video.bitrate ?: -1
            }.thenByDescending {
                it.video.preferred
            }.thenBy {
                if (usaTorrent(it)) 1 else 0
            },
        )
}

/**
 * Lista completa de servidores/qualidades do episodio
 * em exibicao, maior qualidade primeiro. Pro botao HQ
 * do player e pra queda automatica quando o servidor
 * atual falha; vazio se a fonte nao estiver instalada
 * ou nenhum servidor devolver video tocavel.
 */
suspend fun listarVideosEpisodioAtual(
    context: Context,
    fonteId: Long,
    animeUrl: String,
    animeTitulo: String,
    episodio: EpisodioSalvo,
): List<VideoEscolhivel> {
    if (AnimeFontes.fonte(fonteId) == null) {
        AnimeFontes.carregar(context)
    }
    val carregada = AnimeFontes.fonte(fonteId) ?: return emptyList()
    val anime = SAnime.create().apply {
        url = animeUrl
        title = animeTitulo
    }
    val episodioFonte = SEpisode.create().apply {
        url = episodio.url
        name = episodio.nome
        episode_number = episodio.numero.toFloat()
    }
    return ordenarVideosMaiorQualidade(
        buscarVideosEpisodio(carregada, anime, episodioFonte),
    )
}

/**
 * Resolve o episodio vizinho pro player: carrega a fonte se
""",
)

# 2) Detalhes: alternativas vao junto pro player, pra
# folha HQ abrir na hora e a queda pra proxima nao
# precisar buscar de novo na fonte.
editar(
    DETALHES,
    """            putExtra(
                PlayerActivity.EXTRA_QUALIDADE,
                qualidadeDoVideo(video) ?: -1,
            )
            putExtra(PlayerActivity.EXTRA_ORDEM_CRESCENTE, ordemCrescente)
""",
    """            putExtra(
                PlayerActivity.EXTRA_QUALIDADE,
                qualidadeDoVideo(video) ?: -1,
            )
            putExtra(PlayerActivity.EXTRA_ORDEM_CRESCENTE, ordemCrescente)
            // INKVERSE pacote 259: alternativas do
            // episodio pro botao HQ do player e pra
            // queda automatica se a maior falhar.
            putExtra(
                PlayerActivity.EXTRA_ALTERNATIVAS,
                alternativasVideosJson(videos),
            )
""",
)

# 3) Detalhes: toque normal entra direto na maior
# qualidade, sem parar na folha. Baixar continua na
# folha; sem video nenhum, a folha mostra o erro e o
# caminho manual continua existindo.
editar(
    DETALHES,
    """                videos = encontrados
                if (encontrados.isEmpty()) {
                    erroVideos = "Nenhum servidor devolveu vídeo pra este episódio."
                }
""",
    """                videos = encontrados
                if (encontrados.isEmpty()) {
                    erroVideos = "Nenhum servidor devolveu vídeo pra este episódio."
                } else if (!baixar) {
                    // INKVERSE pacote 259: toque normal
                    // entra direto no play, maior
                    // qualidade primeiro; trocar e na
                    // folha HQ dentro do player.
                    val direto = ordenarVideosMaiorQualidade(
                        encontrados,
                    ).firstOrNull()
                    if (direto != null) {
                        tocar(direto)
                        return@launch
                    }
                    erroVideos = "Nenhum servidor devolveu vídeo pra este episódio."
                }
""",
)

# 4) Folha dos detalhes so pro baixar ou pro erro;
# enquanto busca pro toque direto, aviso de busca.
editar(
    DETALHES,
    """    if (episodioEscolhido != null) {
        ModalBottomSheet(
            onDismissRequest = {
                episodioEscolhido = null
                modoFolhaBaixar = false
            },
        ) {
""",
    """    // INKVERSE pacote 259: buscando servidores pro
    // toque direto, sem folha no caminho.
    if (carregandoVideos && !modoFolhaBaixar) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(Color(0x99000000)),
            contentAlignment = Alignment.Center,
        ) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                CircularProgressIndicator()
                Spacer(Modifier.height(12.dp))
                Text(
                    text = stringResource(MR.strings.ink_buscando_episodio),
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
    }

    if (
        episodioEscolhido != null &&
        (modoFolhaBaixar || erroVideos != null)
    ) {
        ModalBottomSheet(
            onDismissRequest = {
                episodioEscolhido = null
                modoFolhaBaixar = false
            },
        ) {
""",
)

# 5) JSON das alternativas, no mesmo formato dos
# outros extras do player.
editar(
    DETALHES,
    """// Servidor/qualidade lembrados: o de baixar manda, e o de
""",
    """// INKVERSE pacote 259: alternativas do episodio em
// JSON pro player (folha HQ e queda automatica).
// Leitura defensiva do outro lado: formato estranho
// vira lista vazia e o episodio toca igual.
private fun alternativasVideosJson(
    lista: List<VideoEscolhivel>,
): String {
    val ordenadas = ordenarVideosMaiorQualidade(lista)
    val resultado = JSONArray()
    ordenadas.forEach { escolhivel ->
        val video = escolhivel.video
        val headersJson = JSONObject()
        escolhivel.headers.forEach { (nome, valor) ->
            if (!headersJson.has(nome)) {
                headersJson.put(nome, valor)
            }
        }
        val legendasJson = JSONArray()
        video.subtitleTracks.forEach { legenda ->
            legendasJson.put(
                JSONObject()
                    .put("url", legenda.url)
                    .put("lang", legenda.lang),
            )
        }
        resultado.put(
            JSONObject()
                .put("servidor", escolhivel.servidor)
                .put("titulo", video.videoTitle)
                .put("url", video.videoUrl.trim())
                .put("resolucao", qualidadeDoVideo(video) ?: -1)
                .put("bitrate", video.bitrate ?: -1)
                .put("preferido", video.preferred)
                .put("headers", headersJson.toString())
                .put("legendas", legendasJson.toString())
                .put("audios", audiosDoVideoJson(video))
                .put("mpvArgs", mpvArgsDoVideoJson(video))
                .put("timestamps", timestampsDoVideoJson(video)),
        )
    }
    return resultado.toString()
}

// Servidor/qualidade lembrados: o de baixar manda, e o de
""",
)

# 6) Estado do player carrega alternativas e as urls
# ja tentadas (queda automatica nao repete).
editar(
    ENTRADA,
    """/** Episodio em exibicao no player (auditoria 6). */
internal data class EstadoEpisodioPlayer(
""",
    """// INKVERSE pacote 259: alternativa de
// servidor/qualidade do episodio em exibicao, pra
// folha HQ e pra queda automatica quando uma falha.
internal data class AlternativaVideoPlayer(
    val servidor: String,
    val titulo: String,
    val url: String,
    val resolucao: Int?,
    val bitrate: Int?,
    val preferido: Boolean,
    val headers: Map<String, String>,
    val legendas: List<Pair<String, String>>,
    val audios: List<Pair<String, String>>,
    val mpvArgs: List<Pair<String, String>>,
    val timestamps: List<Triple<Double, Double, String>>,
)

/** Episodio em exibicao no player (auditoria 6). */
internal data class EstadoEpisodioPlayer(
""",
)
editar(
    ENTRADA,
    """    val servidorPreferido: String?,
    val qualidadePreferida: Int?,
)
""",
    """    val servidorPreferido: String?,
    val qualidadePreferida: Int?,
    val alternativas: List<AlternativaVideoPlayer> = emptyList(),
    val urlsTentadas: Set<String> = emptySet(),
)
""",
)
editar(
    ENTRADA,
    """    servidorPreferido: String? = null,
    qualidadePreferida: Int? = null,
    ordemCrescente: Boolean = true,
    fonteId: Long = -1L,
    onVoltar: () -> Unit,
) {
""",
    """    servidorPreferido: String? = null,
    qualidadePreferida: Int? = null,
    alternativasIniciais: List<AlternativaVideoPlayer> = emptyList(),
    ordemCrescente: Boolean = true,
    fonteId: Long = -1L,
    onVoltar: () -> Unit,
) {
""",
)
editar(
    ENTRADA,
    """                    servidorPreferido = servidorPreferido,
                    qualidadePreferida = qualidadePreferida,
                )
            },
        )
    }
""",
    """                    servidorPreferido = servidorPreferido,
                    qualidadePreferida = qualidadePreferida,
                    alternativas = alternativasIniciais,
                )
            },
        )
    }
""",
)
editar(
    ENTRADA,
    """                    servidorPreferido = estadoAtual.servidorPreferido,
                    qualidadePreferida = estadoAtual.qualidadePreferida,
                    ordemCrescente = ordemCrescente,
""",
    """                    servidorPreferido = estadoAtual.servidorPreferido,
                    qualidadePreferida = estadoAtual.qualidadePreferida,
                    alternativas = estadoAtual.alternativas,
                    urlsTentadas = estadoAtual.urlsTentadas,
                    ordemCrescente = ordemCrescente,
""",
)

# 7) Leitura defensiva das alternativas do Intent.
editar(
    AJUDANTES,
    """// Destino do pulo pelos tempos da fonte: so vale se a
""",
    """// INKVERSE pacote 259: alternativas de
// servidor/qualidade vindas dos detalhes. Formato
// estranho vira lista vazia; a folha HQ busca na
// fonte quando nao veio nada.
internal fun lerAlternativas(
    json: String?,
): List<AlternativaVideoPlayer> {
    if (json.isNullOrBlank()) return emptyList()
    return try {
        val lista = JSONArray(json)
        (0 until lista.length()).mapNotNull { indice ->
            val item = lista.optJSONObject(indice)
                ?: return@mapNotNull null
            val url = item.optString("url").trim()
            if (url.isBlank() || url == "null") {
                null
            } else {
                AlternativaVideoPlayer(
                    servidor = item.optString("servidor"),
                    titulo = item.optString("titulo"),
                    url = url,
                    resolucao = item.optInt("resolucao", -1)
                        .takeIf { it > 0 },
                    bitrate = item.optInt("bitrate", -1)
                        .takeIf { it > 0 },
                    preferido = item.optBoolean("preferido"),
                    headers = lerHeaders(
                        item.optString("headers"),
                    ),
                    legendas = lerLegendas(
                        item.optString("legendas"),
                    ),
                    audios = lerLegendas(
                        item.optString("audios"),
                    ),
                    mpvArgs = lerMpvArgs(
                        item.optString("mpvArgs"),
                    ),
                    timestamps = lerTimestamps(
                        item.optString("timestamps"),
                    ),
                )
            }
        }
    } catch (e: Exception) {
        emptyList()
    }
}

// Destino do pulo pelos tempos da fonte: so vale se a
""",
)

# 8) Player: extra novo, imports e parametros.
editar(
    PLAYER,
    """import eu.kanade.tachiyomi.ui.browse.anime.baixarProximosTresAutomatico
""",
    """import eu.kanade.tachiyomi.ui.browse.anime.VideoEscolhivel
import eu.kanade.tachiyomi.ui.browse.anime.audiosDoVideoJson
import eu.kanade.tachiyomi.ui.browse.anime.baixarProximosTresAutomatico
import eu.kanade.tachiyomi.ui.browse.anime.listarVideosEpisodioAtual
""",
)
editar(
    PLAYER,
    """import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
""",
    """import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
import eu.kanade.tachiyomi.ui.browse.anime.mpvArgsDoVideoJson
""",
)
editar(
    PLAYER,
    """import eu.kanade.tachiyomi.ui.browse.anime.resolverEpisodioVizinho
""",
    """import eu.kanade.tachiyomi.ui.browse.anime.resolverEpisodioVizinho
import eu.kanade.tachiyomi.ui.browse.anime.timestampsDoVideoJson
""",
)
editar(
    PLAYER,
    """        val ordemCrescenteInicial =
            intent?.getBooleanExtra(EXTRA_ORDEM_CRESCENTE, true) ?: true
""",
    """        val ordemCrescenteInicial =
            intent?.getBooleanExtra(EXTRA_ORDEM_CRESCENTE, true) ?: true
        val alternativasIniciais =
            lerAlternativas(intent?.getStringExtra(EXTRA_ALTERNATIVAS))
""",
)
editar(
    PLAYER,
    """                        servidorPreferido = servidorInicial,
                        qualidadePreferida = qualidadeInicial,
                        ordemCrescente = ordemCrescenteInicial,
""",
    """                        servidorPreferido = servidorInicial,
                        qualidadePreferida = qualidadeInicial,
                        alternativasIniciais = alternativasIniciais,
                        ordemCrescente = ordemCrescenteInicial,
""",
)
editar(
    PLAYER,
    """        const val EXTRA_ORDEM_CRESCENTE = "inkverse_player_ordem_crescente"
""",
    """        const val EXTRA_ORDEM_CRESCENTE = "inkverse_player_ordem_crescente"
        const val EXTRA_ALTERNATIVAS = "inkverse_player_alternativas"
""",
)
editar(
    PLAYER,
    """    servidorPreferido: String? = null,
    qualidadePreferida: Int? = null,
    ordemCrescente: Boolean = true,
    onTrocarEpisodio: (EstadoEpisodioPlayer) -> Unit = {},
""",
    """    servidorPreferido: String? = null,
    qualidadePreferida: Int? = null,
    alternativas: List<AlternativaVideoPlayer> = emptyList(),
    urlsTentadas: Set<String> = emptySet(),
    ordemCrescente: Boolean = true,
    onTrocarEpisodio: (EstadoEpisodioPlayer) -> Unit = {},
""",
)

# 9) Estado da folha HQ.
editar(
    PLAYER,
    """    var menuMaisAberto by remember { mutableStateOf(false) }
""",
    """    var menuMaisAberto by remember { mutableStateOf(false) }
    // INKVERSE pacote 259: folha HQ de
    // servidores/qualidades dentro do player.
    var menuQualidadeAberto by remember { mutableStateOf(false) }
    var alternativasQualidade by remember(uri) {
        mutableStateOf(alternativas)
    }
    var carregandoQualidade by remember(uri) {
        mutableStateOf(false)
    }
    var erroQualidade by remember(uri) {
        mutableStateOf<String?>(null)
    }
    var tentandoOutroServidor by remember(uri) {
        mutableStateOf(false)
    }
""",
)

# 10) Trocar de servidor/qualidade mantendo posicao,
# buscar alternativas quando nao vieram dos detalhes
# e cair pra proxima quando a atual falha.
editar(
    PLAYER,
    """    fun trocarEpisodio(direcao: Int) {
        val vizinho = if (direcao > 0) proximoEpisodio else episodioAnterior
        if (vizinho != null) trocarParaEpisodio(vizinho)
    }
""",
    """    fun trocarEpisodio(direcao: Int) {
        val vizinho = if (direcao > 0) proximoEpisodio else episodioAnterior
        if (vizinho != null) trocarParaEpisodio(vizinho)
    }

    // INKVERSE pacote 259: troca servidor/qualidade
    // do mesmo episodio mantendo a posicao; as urls
    // tentadas vao junto pra queda automatica nao
    // repetir a que ja falhou.
    fun trocarVideo(alternativa: AlternativaVideoPlayer) {
        if (alternativa.url == uri.toString()) return
        menuQualidadeAberto = false
        manterCastHolder[0] = castAtivo
        salvar()
        onTrocarEpisodio(
            EstadoEpisodioPlayer(
                uri = alternativa.url.toUri(),
                titulo = titulo,
                headers = alternativa.headers,
                legendas = alternativa.legendas,
                audios = alternativa.audios,
                mpvArgs = alternativa.mpvArgs,
                timestamps = alternativa.timestamps,
                episodioId = episodioId,
                // Compensa o voltar-ao-retomar da
                // abertura: trocar mantem a posicao.
                posicaoInicialMs = maxOf(
                    posicaoMs,
                    posicaoInicialMs.coerceAtLeast(0L),
                ) + configPlayer.voltarAoRetomarSegundos * 1000L,
                servidorPreferido = alternativa.servidor,
                qualidadePreferida = alternativa.resolucao
                    ?: qualidadePreferida,
                alternativas = alternativasQualidade
                    .ifEmpty { alternativas },
                urlsTentadas = urlsTentadas +
                    uri.toString() + alternativa.url,
            ),
        )
    }

    fun alternativaDeVideo(
        escolhivel: VideoEscolhivel,
    ): AlternativaVideoPlayer {
        val video = escolhivel.video
        return AlternativaVideoPlayer(
            servidor = escolhivel.servidor,
            titulo = video.videoTitle,
            url = video.videoUrl.trim(),
            resolucao = qualidadeDoVideo(video),
            bitrate = video.bitrate,
            preferido = video.preferred,
            headers = escolhivel.headers,
            legendas = video.subtitleTracks.map {
                it.url to it.lang
            },
            audios = lerLegendas(audiosDoVideoJson(video)),
            mpvArgs = lerMpvArgs(mpvArgsDoVideoJson(video)),
            timestamps = lerTimestamps(
                timestampsDoVideoJson(video),
            ),
        )
    }

    // Alternativas do episodio atual: as que vieram
    // dos detalhes; sem elas (Historico, Continuar,
    // troca de episodio), busca na fonte agora.
    suspend fun buscarAlternativas(
    ): List<AlternativaVideoPlayer> {
        if (alternativasQualidade.isNotEmpty()) {
            return alternativasQualidade
        }
        val urlAnime = animeUrl
        val episodioAtual = episodiosLista.firstOrNull {
            it.id == episodioId
        }
        if (urlAnime.isNullOrBlank() || episodioAtual == null ||
            fonteId < 0
        ) {
            return emptyList()
        }
        val encontradas = listarVideosEpisodioAtual(
            context = context,
            fonteId = fonteId,
            animeUrl = urlAnime,
            animeTitulo = animeTitulo.orEmpty(),
            episodio = episodioAtual,
        ).map { alternativaDeVideo(it) }
        if (encontradas.isNotEmpty()) {
            alternativasQualidade = encontradas
        }
        return encontradas
    }

    fun abrirFolhaQualidade() {
        menuQualidadeAberto = true
        mostrarControles()
        if (alternativasQualidade.isNotEmpty() ||
            carregandoQualidade
        ) {
            return
        }
        carregandoQualidade = true
        erroQualidade = null
        escopoTroca.launch {
            try {
                val encontradas = buscarAlternativas()
                if (encontradas.isEmpty()) {
                    erroQualidade = context.stringResource(
                        MR.strings.ink_nenhuma_qualidade_encontrada,
                    )
                }
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (e: Throwable) {
                erroQualidade = mensagemErroFonte(e)
            } finally {
                carregandoQualidade = false
            }
        }
    }

    // INKVERSE pacote 259: se o servidor/qualidade
    // atual falhar ao tocar, cai pra proxima
    // alternativa (maior qualidade primeiro) sem
    // travar na tela de erro. Sem alternativa nova,
    // o erro continua na tela como antes.
    LaunchedEffect(erroPlayer, uri) {
        if (erroPlayer == null || destruido || castAtivo) {
            return@LaunchedEffect
        }
        tentandoOutroServidor = true
        aviso = context.stringResource(
            MR.strings.ink_tentando_outro_servidor,
        )
        try {
            val lista = buscarAlternativas()
            val proxima = lista.firstOrNull {
                it.url != uri.toString() &&
                    it.url !in urlsTentadas
            }
            if (proxima != null) {
                aviso = context.stringResource(
                    MR.strings.ink_tentando_outro_servidor,
                )
                trocarVideo(proxima)
            } else {
                tentandoOutroServidor = false
            }
        } catch (e: kotlinx.coroutines.CancellationException) {
            throw e
        } catch (e: Throwable) {
            tentandoOutroServidor = false
        }
    }
""",
)

# stringResource de Context dentro de corrotina
# precisa de receptor (licao do 255/256).
editar(
    PLAYER,
    "import tachiyomi.presentation.core.i18n.stringResource\n",
    "import tachiyomi.core.common.i18n.stringResource\n" +
    "import tachiyomi.presentation.core.i18n.stringResource\n",
)

# 11) Botao HQ no topo, ao lado do transmitir.
editar(
    PLAYER,
    """                    BotaoTransmitirTv(controladorCast)
                    // INKVERSE (auditoria 68): topo
                    // enxuto igual a Netflix; PiP e
                    // girar tela em Mais opcoes.
""",
    """                    BotaoTransmitirTv(controladorCast)
                    // INKVERSE pacote 259: botao HQ de
                    // servidores/qualidades, igual ao
                    // print dele.
                    if (alternativas.isNotEmpty() || fonteId >= 0) {
                        Box(
                            modifier = Modifier
                                .size(48.dp)
                                .clickable { abrirFolhaQualidade() },
                            contentAlignment = Alignment.Center,
                        ) {
                            Text(
                                text = "HQ",
                                color = Color.White,
                                fontWeight = FontWeight.Bold,
                                style = MaterialTheme
                                    .typography.titleMedium,
                            )
                        }
                    }
                    // INKVERSE (auditoria 68): topo
                    // enxuto igual a Netflix; PiP e
                    // girar tela em Mais opcoes.
""",
)

# 12) Folha de qualidades/servidores.
editar(
    PLAYER,
    """        // INKVERSE streaming (auditoria 11): audio/legendas e
        // episodios em folha inferior, no lugar do dialogo antigo.
        if (menuFaixasAberto) {
""",
    """        // INKVERSE pacote 259: folha HQ com
        // servidores/qualidades, maior primeiro,
        // atual destacada; trocar mantem a posicao.
        if (menuQualidadeAberto) {
            ModalBottomSheet(
                onDismissRequest = {
                    menuQualidadeAberto = false
                    mostrarControles()
                },
                containerColor = Color(0xFF171B2B),
                contentColor = Color.White,
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .verticalScroll(rememberScrollState())
                        .padding(horizontal = 20.dp, vertical = 8.dp),
                ) {
                    Text(
                        text = stringResource(MR.strings.ink_qualidades),
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                    )
                    Spacer(Modifier.height(12.dp))
                    when {
                        carregandoQualidade -> {
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(24.dp),
                                contentAlignment = Alignment.Center,
                            ) {
                                CircularProgressIndicator(
                                    color = Color(0xFF06B6D4),
                                )
                            }
                            Text(
                                text = stringResource(
                                    MR.strings.ink_buscando_qualidades,
                                ),
                                color = Color(0xFFB9BED6),
                            )
                        }
                        erroQualidade != null &&
                            alternativasQualidade.isEmpty() -> {
                            Text(
                                text = erroQualidade.orEmpty(),
                                color = Color(0xFFB9BED6),
                            )
                        }
                        else -> {
                            alternativasQualidade
                                .sortedWith(
                                    compareByDescending<
                                        AlternativaVideoPlayer
                                    > { it.resolucao ?: -1 }
                                        .thenByDescending {
                                            it.bitrate ?: -1
                                        }
                                        .thenByDescending {
                                            it.preferido
                                        },
                                )
                                .forEach { alternativa ->
                                    val atual =
                                        alternativa.url ==
                                            uri.toString()
                                    val rotuloQualidade =
                                        alternativa.resolucao
                                            ?.let { it.toString() + "p" }
                                    val rotuloBitrate =
                                        alternativa.bitrate?.let {
                                            valor ->
                                            when {
                                                valor >= 100_000 -> {
                                                    val mbps =
                                                        valor / 1_000_000.0
                                                    String.format(
                                                        java.util.Locale(
                                                            "pt",
                                                            "BR",
                                                        ),
                                                        "%.2f Mbps",
                                                        mbps,
                                                    )
                                                }
                                                valor >= 1_000 ->
                                                    (valor / 1_000)
                                                        .toString() +
                                                        " kbps"
                                                else ->
                                                    valor.toString() +
                                                        " kbps"
                                            }
                                        }
                                    val extras = listOfNotNull(
                                        rotuloQualidade,
                                        rotuloBitrate,
                                        if (atual) {
                                            stringResource(
                                                MR.strings
                                                    .ink_qualidade_atual,
                                            )
                                        } else {
                                            null
                                        },
                                    )
                                    Column(
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .clickable(
                                                enabled = !atual,
                                            ) {
                                                trocarVideo(
                                                    alternativa,
                                                )
                                            }
                                            .padding(vertical = 10.dp),
                                    ) {
                                        Text(
                                            text = listOf(
                                                alternativa.servidor,
                                                alternativa.titulo,
                                            ).filter {
                                                it.isNotBlank()
                                            }.joinToString(" - "),
                                            color = if (atual) {
                                                Color(0xFF06B6D4)
                                            } else {
                                                Color.White
                                            },
                                            fontWeight = if (atual) {
                                                FontWeight.Bold
                                            } else {
                                                FontWeight.Normal
                                            },
                                            style = MaterialTheme
                                                .typography.bodyLarge,
                                        )
                                        if (extras.isNotEmpty()) {
                                            Text(
                                                text = extras
                                                    .joinToString(" - "),
                                                color = Color(
                                                    0xFFB9BED6,
                                                ),
                                                style = MaterialTheme
                                                    .typography
                                                    .bodyMedium,
                                            )
                                        }
                                    }
                                }
                        }
                    }
                    Spacer(Modifier.height(24.dp))
                }
            }
        }

        // INKVERSE streaming (auditoria 11): audio/legendas e
        // episodios em folha inferior, no lugar do dialogo antigo.
        if (menuFaixasAberto) {
""",
)

# 13) Tela de erro so depois de tentar as outras.
editar(
    PLAYER,
    """        if (erroPlayer != null) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color(0xE6090B12))
""",
    """        if (erroPlayer != null && !tentandoOutroServidor) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color(0xE6090B12))
""",
)

# 14) Textos novos nos tres idiomas.
TEXTOS = {
    "i18n/src/commonMain/moko-resources/base/strings.xml": [
        ("ink_qualidades", "Qualities"),
        ("ink_buscando_qualidades", "Looking for qualities..."),
        (
            "ink_nenhuma_qualidade_encontrada",
            "No other quality found for this episode.",
        ),
        ("ink_qualidade_atual", "current"),
        (
            "ink_tentando_outro_servidor",
            "This server failed; trying the next one...",
        ),
    ],
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": [
        ("ink_qualidades", "Qualidades"),
        ("ink_buscando_qualidades", "Buscando qualidades..."),
        (
            "ink_nenhuma_qualidade_encontrada",
            "Nenhuma outra qualidade encontrada pra este episódio.",
        ),
        ("ink_qualidade_atual", "atual"),
        (
            "ink_tentando_outro_servidor",
            "Este servidor falhou; tentando o próximo...",
        ),
    ],
    "i18n/src/commonMain/moko-resources/pt/strings.xml": [
        ("ink_qualidades", "Qualidades"),
        ("ink_buscando_qualidades", "A procurar qualidades..."),
        (
            "ink_nenhuma_qualidade_encontrada",
            "Nenhuma outra qualidade encontrada para este episódio.",
        ),
        ("ink_qualidade_atual", "atual"),
        (
            "ink_tentando_outro_servidor",
            "Este servidor falhou; a tentar o próximo...",
        ),
    ],
}
for caminho, textos in TEXTOS.items():
    p = raiz / caminho
    conteudo = p.read_text(encoding="utf-8")
    for nome, valor in textos:
        if f'name="{nome}"' in conteudo:
            continue
        linha = f'    <string name="{nome}">{valor}</string>\n'
        if conteudo.count("</resources>") != 1:
            print(f"Ancora nao unica ou ausente em {caminho}")
            sys.exit(1)
        conteudo = conteudo.replace(
            "</resources>",
            linha + "</resources>",
        )
    p.write_text(conteudo, encoding="utf-8")

# 15) Doc, CHANGELOG e NOVIDADES com guarda.
novo_arquivo(
    "docs/architecture/INKVERSE-PLAY-DIRETO-QUALIDADE-259.md",
    """# INKVERSE pacote 259 - play direto na maior qualidade

Pedido do Jefferson (2027-01-01, prints da folha de
servidores, do player com seta no HQ e da folha
Qualities): tocar no episodio entra direto no play,
sem a folha "Escolha o servidor e a qualidade", ja
na maior qualidade; dentro do player a pessoa troca
servidor/qualidade pelo botao HQ.

## O que ja existia

- Folha de servidores nos detalhes (tocar e baixar).
- Escolha automatica lembrando servidor/qualidade,
  qualidade preferida da fonte e padrao.
- Qualidade automatica pela internet (pacote 164,
  desligada por padrao).
- Troca de servidor ao trocar de episodio.

## O que mudou

- Toque normal nos detalhes busca os servidores e
  entra direto no player na maior qualidade
  (resolucao, depois bitrate, depois recomendado).
- A folha dos detalhes continua pro baixar e como
  caminho manual se nenhum servidor devolver video.
- As alternativas do episodio vao junto pro player;
  sem elas (Historico, Continuar, troca de episodio)
  a folha HQ busca na fonte na hora.
- Botao HQ no topo do player abre a folha de
  qualidades/servidores, maior primeiro, com
  resolucao e bitrate quando a fonte da e a atual
  destacada; trocar mantem a posicao do episodio.
- Se o servidor/qualidade atual falhar ao tocar, o
  player cai pra proxima alternativa sem travar na
  tela de erro, sem repetir as ja tentadas. Sem
  alternativa nova, o erro continua como antes.

Sem migracao, nada apagado. Textos novos nos tres
idiomas. Validacao: Aplicar pacote verde + Montar +
aparelho (toque direto na maior, folha HQ trocando
mantendo a posicao, servidor que falha caindo pro
proximo).
""",
)

editar_com_guarda(
    "CHANGELOG.md",
    "## INKVERSE pacote 259",
    "## INKVERSE pacote 258\n",
    """## INKVERSE pacote 259

Episodio entra direto no play na maior qualidade e
troca de servidor/qualidade dentro do player pelo
botao HQ (pedido dele de 2027-01-01 com prints da
folha de servidores, do HQ e da folha Qualities;
"ja entrasse direto no play", maior qualidade
primeiro). Toque normal nao para mais na folha dos
detalhes (ela continua pro baixar e pro erro sem
video); alternativas vao junto pro player ou sao
buscadas na fonte; folha HQ lista maior primeiro
com resolucao/bitrate e atual destacada, trocar
mantem a posicao; servidor que falha cai pra
proxima alternativa sem repetir as tentadas.
Textos novos nos tres idiomas, doc novo
INKVERSE-PLAY-DIRETO-QUALIDADE-259.md, NOVIDADES
anotado pt+en. Sem migracao, nada apagado.

## INKVERSE pacote 258
""",
)

editar_com_guarda(
    "NOVIDADES.md",
    "entra direto no play",
    "## Português\n",
    """## Português

- Tocar num episódio agora entra direto no play, já
  na maior qualidade, sem parar pra escolher servidor.
  Dentro do player, o botão HQ troca servidor e
  qualidade mantendo onde você estava; se um servidor
  falhar, o app tenta o próximo sozinho.

""",
)
editar_com_guarda(
    "NOVIDADES.md",
    "goes straight into playback",
    "## English\n",
    """## English

- Tapping an episode now goes straight into playback,
  already at the highest quality, without stopping to
  pick a server. Inside the player, the HQ button
  switches server and quality keeping your place; if
  a server fails, the app tries the next one on its
  own.

""",
)

print("Pacote 259 aplicado.")
