# Pacote 320 - play comecando mais rapido.
# Ele relatou em 2027-01-01 20:34 que tocar
# num episodio demorou uns 40s pra comecar, e
# pediu: "E possivel carregar em 10s".
#
# Causa: o toque direto (pacote 259, maior
# qualidade primeiro) esperava TODOS os
# servidores responderem antes de entrar,
# mesmo com a busca progressiva do 291 ja
# recebendo os rapidos primeiro. Cada chamada
# a fonte tem prazo de 90s, entao um servidor
# lento segurava o play inteiro, e dentro de
# cada servidor os videos resolviam um atras
# do outro.
#
# Correcao, sem mudar a escolha dele: o toque
# direto decide numa janela curta. Chegou
# servidor preferido, qualidade preferida ou
# 1080p, entra na hora. Chegou outro video
# tocavel, espera ate 2,5s a mais por um
# melhor, com teto de 8s desde o toque; depois
# entra no melhor que respondeu e cancela o
# resto. Folha HQ e posicao nao mudam: as
# alternativas que responderam vao junto, como
# antes. Videos de um mesmo servidor resolvem
# em paralelo. A tela de carregando diz o que
# esta acontecendo: buscando, fonte demorando
# ou servidor respondeu entrando.
#
# Limite honesto: se a fonte demora pra listar
# os servidores ou nenhum responde, nao ha
# video pra tocar e a espera continua sendo da
# fonte e da internet dele; o app nao inventa
# servidor. Baixar continua esperando a lista
# inteira, pra folha mostrar tudo.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 319" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 319 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


VIDEOS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeVideos.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeDetailsScreen.kt"
)

# 1) Imports da janela de decisao.
editar(
    VIDEOS,
    "import kotlinx.coroutines.launch\n"
    "import kotlinx.coroutines.withContext\n",
    "import kotlinx.coroutines.launch\n"
    "import kotlinx.coroutines.supervisorScope\n"
    "import kotlinx.coroutines.withContext\n"
    "import kotlinx.coroutines.withTimeoutOrNull\n",
)

# 2) Videos de um mesmo servidor resolvem em
#    paralelo, nao um atras do outro.
editar(
    VIDEOS,
    """    val videos = doHoster.map { video ->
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
    return videos to erroHoster
""",
    """    // INKVERSE pacote 320: videos do mesmo
    // servidor resolvem em paralelo; um atras
    // do outro somava a demora de cada qualidade
    // antes do play comecar.
    val videos = coroutineScope {
        doHoster.map { video ->
            async {
                val resolvido = if (!video.initialized &&
                    fonte is AnimeHttpSource
                ) {
                    try {
                        chamarFonte {
                            fonte.resolveVideo(video)
                        } ?: video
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
                    if (nome !in headers) {
                        headers[nome] = valor
                    }
                }
                VideoEscolhivel(
                    servidor = hoster.hosterName
                        .takeIf {
                            it.isNotBlank() &&
                                it != "no_hoster_list"
                        } ?: carregada.nome,
                    video = resolvido,
                    headers = headers,
                )
            }
        }.awaitAll()
    }
    return videos to erroHoster
""",
)

# 3) Busca rapida do toque direto: janela curta
#    de decisao em vez de esperar todos.
editar(
    VIDEOS,
    """/**
 * Lista completa de servidores/qualidades do episodio
""",
    """// INKVERSE pacote 320: busca rapida do toque
// direto, mirando o play em ate uns 10s. Antes
// ele esperava todos os servidores responderem
// (cada chamada com prazo de 90s) e um servidor
// lento segurava o comeco por dezenas de
// segundos, mesmo com servidor rapido ja
// respondido. Agora: chegou o que ele prefere
// (suficiente), entra na hora; chegou outro
// video tocavel, espera ate 2,5s a mais por um
// melhor, com teto de 8s desde o comeco da
// busca, e entra no melhor que respondeu,
// cancelando o resto. Sem nenhum tocavel ainda,
// continua esperando: ai a demora e da fonte e
// da internet, nao ha video pra tocar. As
// alternativas que responderam vao junto pra
// folha HQ e pra queda, como antes.
suspend fun buscarVideosEpisodioRapidoDetalhado(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
    aoChegar: (List<VideoEscolhivel>) -> Unit,
    suficiente: (List<VideoEscolhivel>) -> Boolean,
): ResultadoBuscaVideos = withContext(Dispatchers.IO) {
    val hosters = hostersDoEpisodio306(
        carregada,
        anime,
        episodio,
    )
    if (hosters.isEmpty()) {
        return@withContext fecharResultadoVideos306(
            hosters,
            emptyList(),
        )
    }
    supervisorScope {
        val chegadas =
            Channel<Pair<List<VideoEscolhivel>, Throwable?>>(
                hosters.size,
            )
        val tarefas = hosters.map { hoster ->
            launch {
                chegadas.send(
                    resolverVideosDoHoster291(carregada, hoster),
                )
            }
        }
        val resultados =
            mutableListOf<Pair<List<VideoEscolhivel>, Throwable?>>()
        val inicioMs = System.currentTimeMillis()
        var primeiroTocavelMs: Long? = null
        try {
            while (resultados.size < hosters.size) {
                val tocaveis = resultados
                    .flatMap { it.first }
                    .filter { urlTocavel(it.video.videoUrl) }
                if (tocaveis.isEmpty()) {
                    resultados += chegadas.receive()
                } else {
                    if (suficiente(tocaveis)) break
                    val agoraMs = System.currentTimeMillis()
                    val limiteMs = minOf(
                        inicioMs + 8_000,
                        (primeiroTocavelMs ?: agoraMs) + 2_500,
                    )
                    val esperaMs = limiteMs - agoraMs
                    if (esperaMs <= 0) break
                    val chegada = withTimeoutOrNull(esperaMs) {
                        chegadas.receive()
                    } ?: break
                    resultados += chegada
                }
                val parciais = resultados
                    .flatMap { it.first }
                    .filter { urlTocavel(it.video.videoUrl) }
                if (parciais.isNotEmpty()) {
                    if (primeiroTocavelMs == null) {
                        primeiroTocavelMs =
                            System.currentTimeMillis()
                    }
                    aoChegar(parciais)
                }
            }
        } finally {
            tarefas.forEach { it.cancel() }
        }
        fecharResultadoVideos306(hosters, resultados)
    }
}

/**
 * Lista completa de servidores/qualidades do episodio
""",
)

# 4) Estado da tela de carregando nos detalhes.
editar(
    DETALHES,
    "import kotlinx.coroutines.launch\n",
    "import kotlinx.coroutines.delay\n"
    "import kotlinx.coroutines.launch\n",
)
editar(
    DETALHES,
    "    var carregandoVideos by remember { mutableStateOf(false) }\n",
    "    var carregandoVideos by remember { mutableStateOf(false) }\n"
    "    // INKVERSE pacote 320: o que a tela de\n"
    "    // carregando do toque direto esta dizendo.\n"
    "    var servidoresResponderam by remember {\n"
    "        mutableStateOf(0)\n"
    "    }\n"
    "    var fonteDemorandoBusca by remember {\n"
    "        mutableStateOf(false)\n"
    "    }\n",
)

# 5) Toque direto usa a busca rapida; baixar
#    continua esperando a lista inteira.
editar(
    DETALHES,
    """        episodioEscolhido = episodio
        videos = emptyList()
        erroVideos = null
        carregandoVideos = true
""",
    """        episodioEscolhido = episodio
        videos = emptyList()
        erroVideos = null
        servidoresResponderam = 0
        fonteDemorandoBusca = false
        carregandoVideos = true
""",
)
editar(
    DETALHES,
    """                // INKVERSE pacote 291: servidores
                // chegando aos poucos na folha de
                // baixar; o toque direto continua
                // esperando a lista final pra entrar
                // na maior qualidade (pacote 259).
                val aoChegarParciais:
                    (List<VideoEscolhivel>) -> Unit = { parciais ->
                        if (minhaGeracao == geracaoVideos &&
                            modoFolhaBaixar
                        ) {
                            videos = parciais
                        }
                    }
                var resultado =
                    buscarVideosEpisodioProgressivoDetalhado(
                        atual,
                        animeAtual,
                        episodio,
                        aoChegarParciais,
                    )
                if (minhaGeracao != geracaoVideos) return@launch
                // INKVERSE pacote 306: fonte que
                // respondeu vazia ganha uma nova
                // tentativa automatica; erro ou
                // demora nao, pra nao dobrar a
                // espera de quem ja esperou.
                if (resultado.videos.isEmpty() &&
                    resultado.podeTentarDeNovo
                ) {
                    resultado =
                        buscarVideosEpisodioProgressivoDetalhado(
                            atual,
                            animeAtual,
                            episodio,
                            aoChegarParciais,
                        )
                    if (minhaGeracao != geracaoVideos) {
                        return@launch
                    }
                }
""",
    """                // INKVERSE pacote 291: servidores
                // chegando aos poucos na folha de
                // baixar. INKVERSE pacote 320: o
                // toque direto nao espera mais todos
                // os servidores pra entrar na maior
                // qualidade (259); decide numa janela
                // curta e entra no melhor que
                // respondeu, mirando o play em ate
                // uns 10s. Baixar continua esperando
                // a lista inteira pra folha mostrar
                // tudo.
                val aoChegarParciais:
                    (List<VideoEscolhivel>) -> Unit = { parciais ->
                        if (minhaGeracao == geracaoVideos) {
                            servidoresResponderam =
                                parciais.size
                            if (modoFolhaBaixar) {
                                videos = parciais
                            }
                        }
                    }
                suspend fun buscarUmaVez():
                    ResultadoBuscaVideos {
                    if (baixar) {
                        return buscarVideosEpisodioProgressivoDetalhado(
                            atual,
                            animeAtual,
                            episodio,
                            aoChegarParciais,
                        )
                    }
                    val servidorPref =
                        servidorPreferidoDaFonte(
                            context,
                            atual.pacote,
                        )
                    val qualidadePref =
                        qualidadePreferidaDaFonte(
                            context,
                            atual.pacote,
                        )
                    return buscarVideosEpisodioRapidoDetalhado(
                        atual,
                        animeAtual,
                        episodio,
                        aoChegarParciais,
                    ) { parciais ->
                        // Chegou o que ele prefere, ou
                        // 1080p: entra na hora, sem
                        // esperar servidor lento.
                        (servidorPref != null &&
                            parciais.any {
                                it.servidor.equals(
                                    servidorPref,
                                    ignoreCase = true,
                                )
                            }) ||
                            (qualidadePref != null &&
                                parciais.any {
                                    (qualidadeDoVideo(
                                        it.video,
                                    ) ?: 0) >= qualidadePref
                                }) ||
                            parciais.any {
                                (qualidadeDoVideo(
                                    it.video,
                                ) ?: 0) >= 1080
                            }
                    }
                }
                var resultado = buscarUmaVez()
                if (minhaGeracao != geracaoVideos) return@launch
                // INKVERSE pacote 306: fonte que
                // respondeu vazia ganha uma nova
                // tentativa automatica; erro ou
                // demora nao, pra nao dobrar a
                // espera de quem ja esperou.
                if (resultado.videos.isEmpty() &&
                    resultado.podeTentarDeNovo
                ) {
                    resultado = buscarUmaVez()
                    if (minhaGeracao != geracaoVideos) {
                        return@launch
                    }
                }
""",
)

# 6) Carregando dizendo o que esta acontecendo.
editar(
    DETALHES,
    """    // INKVERSE pacote 259: buscando servidores pro
    // toque direto, sem folha no caminho.
    if (carregandoVideos && !modoFolhaBaixar) {
""",
    """    // INKVERSE pacote 320: passou de 6s sem
    // servidor responder, a tela diz que a fonte
    // esta demorando, sem ficar muda.
    LaunchedEffect(carregandoVideos, modoFolhaBaixar) {
        if (carregandoVideos && !modoFolhaBaixar) {
            delay(6_000)
            if (servidoresResponderam == 0) {
                fonteDemorandoBusca = true
            }
        }
    }

    // INKVERSE pacote 259: buscando servidores pro
    // toque direto, sem folha no caminho.
    if (carregandoVideos && !modoFolhaBaixar) {
""",
)
editar(
    DETALHES,
    """                Text(
                    text = stringResource(MR.strings.ink_buscando_episodio),
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                )
""",
    """                Text(
                    text = stringResource(
                        when {
                            servidoresResponderam > 0 ->
                                MR.strings
                                    .ink_servidor_respondeu_entrando
                            fonteDemorandoBusca ->
                                MR.strings
                                    .ink_fonte_demorando_busca
                            else ->
                                MR.strings.ink_buscando_episodio
                        },
                    ),
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                )
""",
)

# 7) Textos novos, tres idiomas.
for caminho, linhas in [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '    <string name="ink_servidor_respondeu_entrando">'
        "A server answered, starting playback...</string>\n"
        '    <string name="ink_fonte_demorando_busca">'
        "The source is taking long to answer...</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '    <string name="ink_servidor_respondeu_entrando">'
        "Um servidor respondeu, entrando no play...</string>\n"
        '    <string name="ink_fonte_demorando_busca">'
        "A fonte está demorando pra responder...</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        '    <string name="ink_servidor_respondeu_entrando">'
        "Um servidor respondeu, a entrar no play...</string>\n"
        '    <string name="ink_fonte_demorando_busca">'
        "A fonte está a demorar a responder...</string>\n",
    ),
]:
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if "ink_servidor_respondeu_entrando" not in texto:
        pos = texto.find("ink_buscando_episodio")
        if pos < 0:
            print(f"Ancora de strings nao achada em {caminho}")
            sys.exit(1)
        fim = texto.find("\n", pos) + 1
        p.write_text(texto[:fim] + linhas + texto[fim:], encoding="utf-8")

# 8) Documento da correcao.
doc = raiz / "docs/architecture/INKVERSE-PLAY-RAPIDO-320.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Play comecando mais rapido (320)\n"
        "\n"
        "Ele relatou que tocar num episodio demorou\n"
        "uns 40s pra comecar e pediu carregar em\n"
        "ate uns 10s.\n"
        "\n"
        "Causa: o toque direto esperava todos os\n"
        "servidores responderem antes de entrar na\n"
        "maior qualidade, mesmo com a busca\n"
        "progressiva recebendo os rapidos primeiro.\n"
        "Cada chamada a fonte tem prazo de 90s, um\n"
        "servidor lento segurava o play, e os videos\n"
        "de um mesmo servidor resolviam em fila.\n"
        "\n"
        "Correcao: janela curta de decisao. Chegou\n"
        "servidor ou qualidade preferidos, ou 1080p,\n"
        "entra na hora. Chegou outro tocavel, espera\n"
        "ate 2,5s a mais por um melhor, com teto de\n"
        "8s, e entra no melhor que respondeu,\n"
        "cancelando o resto. Videos do mesmo servidor\n"
        "resolvem em paralelo. A tela de carregando\n"
        "diz buscando, fonte demorando ou servidor\n"
        "respondeu. Folha HQ, posicao e baixar nao\n"
        "mudam.\n"
        "\n"
        "Limite honesto: fonte que demora pra listar\n"
        "servidores, ou nenhum servidor respondendo,\n"
        "continua dependendo da fonte e da internet;\n"
        "sem video tocavel nao ha play pra comecar.\n",
        encoding="utf-8",
    )

# 9) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O episódio começa a tocar bem mais rápido"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": tocar num episódio não "
        "espera mais todos os servidores responderem; "
        "entra no melhor que respondeu dentro de uma "
        "janela curta, e a tela diz o que está "
        "acontecendo enquanto carrega.\n",
        1,
    )
if "The episode starts playing much faster" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The episode starts playing much faster: "
        "tapping an episode no longer waits for every "
        "server to answer; it starts with the best one "
        "that answered within a short window, and the "
        "loading screen says what is happening.\n",
        1,
    )
texto = texto.replace("enquanto carrega.\n\n\n", "enquanto carrega.\n\n")
texto = texto.replace("what is happening.\n\n\n", "what is happening.\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 320" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 320\n"
        "- Play comecando mais rapido: toque direto\n"
        "  demorava uns 40s porque esperava todos os\n"
        "  servidores responderem (prazo de 90s por\n"
        "  chamada) pra entrar na maior qualidade, e\n"
        "  os videos de um servidor resolviam em fila.\n"
        "  Janela curta de decisao mirando uns 10s:\n"
        "  preferido ou 1080p entra na hora, outro\n"
        "  tocavel espera ate 2,5s por um melhor com\n"
        "  teto de 8s e entra no melhor que respondeu,\n"
        "  cancelando o resto. Videos do mesmo servidor\n"
        "  em paralelo; carregando diz buscando, fonte\n"
        "  demorando ou servidor respondeu, textos\n"
        "  novos nos tres idiomas. Folha HQ, posicao e\n"
        "  baixar nao mudam. Fonte que nao responde\n"
        "  continua dependendo dela e da internet.\n",
        encoding="utf-8",
    )

print("Pacote 320 aplicado.")
