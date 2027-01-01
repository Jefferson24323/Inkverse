# Pacote 306 - episodio sem servidor com motivo
# e saida na folha
# Prints dele de 2027-01-01 17:16 testando a
# versao nova: detalhes na Jav Guru com
# "Buscando episodio..." e detalhes na JavGG
# com a folha aberta em "Nenhum servidor
# devolveu video pra este episodio.", sem
# motivo, sem tentar de novo e sem caminho
# manual.
# Conferido no codigo: servidor preferido
# (298) e qualidade preferida (54) so ordenam,
# nao filtram. O defeito era outro: o erro de
# cada servidor era engolido em silencio no
# resolver compartilhado (timeout, Cloudflare,
# login e erro da fonte viravam lista vazia),
# video sem link tocavel contava como
# encontrado (toque direto caia no erro
# generico e a folha de baixar listava servidor
# morto), e a folha de erro nao oferecia nada.
# Prazo ja existia: chamarFonte corta em 90s
# por chamada, servidores em paralelo.
# Correcao: a busca devolve tambem o motivo em
# portugues (fonte nao listou servidor, nenhum
# servidor respondeu com o erro de verdade,
# respondeu sem video, ou listou servidor sem
# link tocavel); so video tocavel entra na
# lista; fonte que respondeu vazia ganha uma
# nova tentativa automatica (erro/demora nao,
# pra nao dobrar a espera); a folha mostra o
# motivo com Tentar de novo, Abrir na WebView
# e Procurar em outra fonte.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 305" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 305 ainda nao aplicado; abortando sem escrever.")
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


VIDEOS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeVideos.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDetailsScreen.kt"
)

# 1) Resultado com motivo: quem chama a folha
#    sabe por que nao veio video, em portugues,
#    em vez do generico pra tudo.
editar(
    VIDEOS,
    """data class VideoEscolhivel(
    val servidor: String,
    val video: Video,
    val headers: Map<String, String>,
)
""",
    """data class VideoEscolhivel(
    val servidor: String,
    val video: Video,
    val headers: Map<String, String>,
)

// INKVERSE pacote 306: resultado da busca de
// servidores com o motivo quando nao vem
// video. Antes o erro de cada servidor era
// engolido em silencio e tudo virava o mesmo
// "nenhum servidor devolveu video", sem dizer
// se a fonte nao listou servidor, se nenhum
// respondeu (timeout, Cloudflare, login), se
// respondeu sem video ou se listou servidor
// sem link tocavel. podeTentarDeNovo marca o
// caso em que a fonte respondeu rapido e
// vazia: ai vale uma nova tentativa automatica
// sem dobrar espera de erro/demora.
data class ResultadoBuscaVideos(
    val videos: List<VideoEscolhivel>,
    val motivoSemVideo: String?,
    val podeTentarDeNovo: Boolean,
)

// INKVERSE pacote 306: lista de servidores do
// episodio, com a fonte antiga pre-hoster
// caindo pros videos direto do episodio, igual
// era nas duas buscas.
private suspend fun hostersDoEpisodio306(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
): List<Hoster> {
    val fonte = carregada.fonte
    return try {
        chamarFonte { fonte.getHosterList(anime, episodio) }
    } catch (e: IllegalStateException) {
        listOf(
            Hoster(
                hosterName = carregada.nome,
                videoList = chamarFonte {
                    fonte.getVideoList(episodio)
                },
            ),
        )
    }
}

// INKVERSE pacote 306: fecha o resultado so
// com video tocavel e, se nao sobrou nenhum,
// o motivo de verdade em portugues.
private fun fecharResultadoVideos306(
    hosters: List<Hoster>,
    resultados: List<Pair<List<VideoEscolhivel>, Throwable?>>,
): ResultadoBuscaVideos {
    val todos = resultados.flatMap { it.first }
    val tocaveis = todos.filter {
        urlTocavel(it.video.videoUrl)
    }
    if (tocaveis.isNotEmpty()) {
        return ResultadoBuscaVideos(tocaveis, null, false)
    }
    if (todos.isNotEmpty()) {
        return ResultadoBuscaVideos(
            emptyList(),
            "A fonte listou servidor, mas nenhum " +
                "devolveu um link de vídeo tocável " +
                "pra este episódio. Tente de novo, " +
                "abra na WebView ou procure em " +
                "outra fonte.",
            true,
        )
    }
    if (hosters.isEmpty()) {
        return ResultadoBuscaVideos(
            emptyList(),
            "A fonte não listou nenhum servidor " +
                "pra este episódio. Pode ser " +
                "episódio removido, travado por " +
                "conta ou pagamento na fonte, ou a " +
                "fonte mudou. Tente de novo, abra " +
                "na WebView ou procure em outra " +
                "fonte.",
            true,
        )
    }
    val erros = resultados.mapNotNull { it.second }
    if (erros.size == hosters.size && erros.isNotEmpty()) {
        return ResultadoBuscaVideos(
            emptyList(),
            "Nenhum servidor respondeu pra este " +
                "episódio.\\n" +
                mensagemErroFonte(erros.first()),
            false,
        )
    }
    return ResultadoBuscaVideos(
        emptyList(),
        "A fonte respondeu, mas não devolveu " +
            "vídeo pra este episódio. Tente de " +
            "novo, abra na WebView ou procure em " +
            "outra fonte.",
        true,
    )
}
""",
)

# 2) Busca comum passa pelo resultado com
#    motivo; quem so quer a lista continua
#    igual.
editar(
    VIDEOS,
    """suspend fun buscarVideosEpisodio(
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
            async { resolverVideosDoHoster291(carregada, hoster) }
        }.awaitAll().flatten()
    }
}
""",
    """suspend fun buscarVideosEpisodio(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
): List<VideoEscolhivel> =
    buscarVideosEpisodioDetalhado(
        carregada,
        anime,
        episodio,
    ).videos

// INKVERSE pacote 306: mesma busca, devolvendo
// tambem o motivo quando nao vem video.
suspend fun buscarVideosEpisodioDetalhado(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
): ResultadoBuscaVideos = withContext(Dispatchers.IO) {
    val hosters = hostersDoEpisodio306(
        carregada,
        anime,
        episodio,
    )
    val resultados = coroutineScope {
        hosters.map { hoster ->
            async { resolverVideosDoHoster291(carregada, hoster) }
        }.awaitAll()
    }
    fecharResultadoVideos306(hosters, resultados)
}
""",
)

# 3) Resolver de um servidor devolve o erro
#    junto, em vez de engolir em silencio.
editar(
    VIDEOS,
    """): List<VideoEscolhivel> {
    val fonte = carregada.fonte
    val doHoster = try {
        chamarFonte {
            hoster.videoList ?: fonte.getVideoList(hoster)
        }
    } catch (e: CancellationException) {
        throw e
    } catch (e: Throwable) {
        emptyList()
    }
    return doHoster.map { video ->
""",
    """): Pair<List<VideoEscolhivel>, Throwable?> {
    val fonte = carregada.fonte
    var erroHoster: Throwable? = null
    val doHoster = try {
        chamarFonte {
            hoster.videoList ?: fonte.getVideoList(hoster)
        }
    } catch (e: CancellationException) {
        throw e
    } catch (e: Throwable) {
        // INKVERSE pacote 306: o erro deste
        // servidor sobe junto pra folha poder
        // dizer o motivo, em vez de sumir.
        erroHoster = e
        emptyList()
    }
    val videos = doHoster.map { video ->
""",
)
editar(
    VIDEOS,
    """        VideoEscolhivel(
            servidor = hoster.hosterName
                .takeIf {
                    it.isNotBlank() && it != "no_hoster_list"
                } ?: carregada.nome,
            video = resolvido,
            headers = headers,
        )
    }
}
""",
    """        VideoEscolhivel(
            servidor = hoster.hosterName
                .takeIf {
                    it.isNotBlank() && it != "no_hoster_list"
                } ?: carregada.nome,
            video = resolvido,
            headers = headers,
        )
    }
    return videos to erroHoster
}
""",
)

# 4) Busca progressiva idem: parcial so com
#    video tocavel e resultado final com motivo.
editar(
    VIDEOS,
    """suspend fun buscarVideosEpisodioProgressivo(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
    aoChegar: (List<VideoEscolhivel>) -> Unit,
): List<VideoEscolhivel> = withContext(Dispatchers.IO) {
    val fonte = carregada.fonte
    val hosters = try {
        chamarFonte { fonte.getHosterList(anime, episodio) }
    } catch (e: IllegalStateException) {
        // Fonte antiga (pre-hoster): videos direto
        // do episodio, igual a busca comum.
        listOf(
            Hoster(
                hosterName = carregada.nome,
                videoList = chamarFonte { fonte.getVideoList(episodio) },
            ),
        )
    }
    coroutineScope {
        val chegadas = Channel<List<VideoEscolhivel>>(hosters.size)
        hosters.forEach { hoster ->
            launch {
                chegadas.send(
                    resolverVideosDoHoster291(carregada, hoster),
                )
            }
        }
        val acumulados = mutableListOf<VideoEscolhivel>()
        repeat(hosters.size) {
            acumulados += chegadas.receive()
            if (acumulados.isNotEmpty()) {
                aoChegar(acumulados.toList())
            }
        }
        acumulados.toList()
    }
}
""",
    """suspend fun buscarVideosEpisodioProgressivo(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
    aoChegar: (List<VideoEscolhivel>) -> Unit,
): List<VideoEscolhivel> =
    buscarVideosEpisodioProgressivoDetalhado(
        carregada,
        anime,
        episodio,
        aoChegar,
    ).videos

// INKVERSE pacote 306: progressiva devolvendo
// tambem o motivo quando nao vem video, e
// parcial so com video tocavel.
suspend fun buscarVideosEpisodioProgressivoDetalhado(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
    aoChegar: (List<VideoEscolhivel>) -> Unit,
): ResultadoBuscaVideos = withContext(Dispatchers.IO) {
    val hosters = hostersDoEpisodio306(
        carregada,
        anime,
        episodio,
    )
    coroutineScope {
        val chegadas =
            Channel<Pair<List<VideoEscolhivel>, Throwable?>>(
                hosters.size,
            )
        hosters.forEach { hoster ->
            launch {
                chegadas.send(
                    resolverVideosDoHoster291(carregada, hoster),
                )
            }
        }
        val resultados =
            mutableListOf<Pair<List<VideoEscolhivel>, Throwable?>>()
        repeat(hosters.size) {
            resultados += chegadas.receive()
            val parciais = resultados
                .flatMap { it.first }
                .filter { urlTocavel(it.video.videoUrl) }
            if (parciais.isNotEmpty()) {
                aoChegar(parciais)
            }
        }
        fecharResultadoVideos306(hosters, resultados)
    }
}
""",
)

# 5) Detalhes: usa o resultado com motivo e
#    tenta de novo uma vez sozinho quando a
#    fonte respondeu vazia.
editar(
    DETALHES,
    """                val encontrados =
                    buscarVideosEpisodioProgressivo(
                        atual,
                        animeAtual,
                        episodio,
                    ) { parciais ->
                        if (minhaGeracao == geracaoVideos &&
                            modoFolhaBaixar
                        ) {
                            videos = parciais
                        }
                    }
                if (minhaGeracao != geracaoVideos) return@launch
                videos = encontrados
                if (encontrados.isEmpty()) {
                    erroVideos = "Nenhum servidor devolveu vídeo pra este episódio."
                } else if (!baixar) {
""",
    """                val aoChegarParciais:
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
                val encontrados = resultado.videos
                videos = encontrados
                if (encontrados.isEmpty()) {
                    erroVideos = resultado.motivoSemVideo
                        ?: "Nenhum servidor devolveu vídeo pra este episódio."
                } else if (!baixar) {
""",
)
editar(
    DETALHES,
    """                    if (direto != null) {
                        tocar(direto)
                        return@launch
                    }
                    erroVideos = "Nenhum servidor devolveu vídeo pra este episódio."
""",
    """                    if (direto != null) {
                        tocar(direto)
                        return@launch
                    }
                    erroVideos = resultado.motivoSemVideo
                        ?: "Nenhum servidor devolveu vídeo pra este episódio."
""",
)

# 6) Folha de erro com saida: tentar de novo,
#    WebView da fonte e procurar em outra
#    fonte, em vez de so a frase vermelha.
editar(
    DETALHES,
    """                    erroVideos != null && videos.isEmpty() -> {
                        Text(
                            text = erroVideos.orEmpty(),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.error,
                        )
                    }
""",
    """                    erroVideos != null && videos.isEmpty() -> {
                        Text(
                            text = erroVideos.orEmpty(),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.error,
                        )
                        // INKVERSE pacote 306: sem
                        // servidor nao e beco sem
                        // saida: tentar de novo, abrir
                        // a pagina na WebView (login
                        // ou trava da fonte se resolve
                        // la) ou procurar o titulo em
                        // outra fonte instalada.
                        Spacer(Modifier.height(8.dp))
                        FlowRow(
                            horizontalArrangement =
                            Arrangement.spacedBy(8.dp),
                        ) {
                            TextButton(
                                onClick = {
                                    episodioEscolhido?.let {
                                        buscarVideos(
                                            it,
                                            modoFolhaBaixar,
                                        )
                                    }
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings.ink_tentar_de_novo,
                                    ),
                                )
                            }
                            val fonteHttp =
                                carregada?.fonte as? AnimeHttpSource
                            val atual = anime
                            if (fonteHttp != null && atual != null) {
                                TextButton(
                                    onClick = {
                                        val urlWeb = urlWebDoAnime(
                                            fonteHttp,
                                            atual,
                                        )
                                        if (urlWeb == null) {
                                            context.toast(
                                                "Esta fonte não deu o " +
                                                    "endereço da página " +
                                                    "deste anime.",
                                            )
                                        } else {
                                            episodioEscolhido = null
                                            modoFolhaBaixar = false
                                            navigator.push(
                                                WebViewRoute(
                                                    url = urlWeb,
                                                    initialTitle =
                                                    atual.title,
                                                    animeSourceId = fonteId,
                                                ),
                                            )
                                        }
                                    },
                                ) {
                                    Text(
                                        stringResource(
                                            MR.strings
                                                .action_open_in_web_view,
                                        ),
                                    )
                                }
                            }
                            TextButton(
                                onClick = {
                                    val tituloBusca =
                                        anime?.title.orEmpty()
                                    episodioEscolhido = null
                                    modoFolhaBaixar = false
                                    navigator.popToRoot()
                                    resultEventBus
                                        .sendResult<TabEvent>(
                                            TabEvent
                                                .AnimeSearchQuery(
                                                    tituloBusca,
                                                ),
                                        )
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_procurar_outra_fonte,
                                    ),
                                )
                            }
                        }
                    }
""",
)

# 7) Texto novo do botao nos tres idiomas.
for pasta, texto_botao in (
    ("base", "Search another source"),
    ("pt-rBR", "Procurar em outra fonte"),
    ("pt", "Procurar em outra fonte"),
):
    caminho = (
        "i18n/src/commonMain/moko-resources/" +
        pasta +
        "/strings.xml"
    )
    p = raiz / caminho
    conteudo = p.read_text(encoding="utf-8")
    if 'name="ink_procurar_outra_fonte"' not in conteudo:
        ancora = (
            '    <string name="ink_tentar_de_novo">'
        )
        if conteudo.count(ancora) != 1:
            print(f"Ancora de texto nao unica em {caminho}")
            sys.exit(1)
        linha = conteudo[
            conteudo.index(ancora):
            conteudo.index("\n", conteudo.index(ancora)) + 1
        ]
        nova = (
            '    <string name="ink_procurar_outra_fonte">' +
            texto_botao +
            "</string>\n"
        )
        p.write_text(
            conteudo.replace(linha, linha + nova, 1),
            encoding="utf-8",
        )

doc = raiz / "docs/architecture/INKVERSE-SEM-SERVIDOR-MOTIVO-306.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 306 - episodio sem servidor\n\n"
        "Prints de 2027-01-01 17:16: Jav Guru com\n"
        "\"Buscando episodio...\" e JavGG com a folha\n"
        "em \"Nenhum servidor devolveu video pra\n"
        "este episodio.\", sem motivo nem saida.\n\n"
        "Conferido: servidor preferido (298) e\n"
        "qualidade preferida (54) so ordenam, nao\n"
        "filtram. Prazo ja existia (chamarFonte\n"
        "90s por chamada, servidores em paralelo).\n"
        "O defeito: erro de cada servidor engolido\n"
        "em silencio no resolver compartilhado\n"
        "(timeout, Cloudflare, login e erro da\n"
        "fonte viravam lista vazia), video sem\n"
        "link tocavel contando como encontrado e\n"
        "folha de erro sem tentar de novo, WebView\n"
        "ou outra fonte.\n\n"
        "Agora a busca devolve o motivo em\n"
        "portugues (fonte nao listou servidor,\n"
        "nenhum servidor respondeu com o erro de\n"
        "verdade, respondeu sem video, ou listou\n"
        "servidor sem link tocavel), so video\n"
        "tocavel entra na lista, fonte que\n"
        "respondeu vazia ganha uma nova tentativa\n"
        "automatica (erro/demora nao, pra nao\n"
        "dobrar a espera) e a folha oferece Tentar\n"
        "de novo, Abrir na WebView e Procurar em\n"
        "outra fonte. Se a fonte nao tem video\n"
        "mesmo (removido ou travado por conta/\n"
        "pagamento), a tela diz isso e o caminho\n"
        "e WebView ou outra fonte; nenhum pacote\n"
        "cria video que a fonte nao devolve.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Episódio sem servidor agora diz o motivo"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + " na tela, em português: se a fonte não listou "
        "servidor, se nenhum respondeu, se respondeu sem vídeo ou se o "
        "link veio vazio. A folha também ganhou Tentar de novo, Abrir "
        "na WebView e Procurar em outra fonte, em vez de só mostrar o "
        "erro.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- An episode with no server now says why on screen: whether "
        "the source listed no server, none answered, it answered "
        "with no video, or the link came back empty. The sheet also "
        "gained Try again, Open in WebView and Search another "
        "source, instead of only showing the error.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 306" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 306\n"
        "- Episodio sem servidor com motivo e saida:\n"
        "  prints dele de 2027-01-01 17:16 (Jav\n"
        "  Guru buscando, JavGG folha sem servidor\n"
        "  sem motivo nem caminho manual). Servidor\n"
        "  preferido (298) e qualidade preferida\n"
        "  (54) so ordenam, nao filtram; prazo ja\n"
        "  existia (chamarFonte 90s, paralelo). O\n"
        "  erro de cada servidor era engolido em\n"
        "  silencio e video sem link tocavel\n"
        "  contava como encontrado. Agora a busca\n"
        "  devolve o motivo em portugues, so video\n"
        "  tocavel entra, fonte que respondeu vazia\n"
        "  tenta de novo uma vez sozinha e a folha\n"
        "  oferece Tentar de novo, Abrir na\n"
        "  WebView e Procurar em outra fonte\n"
        "  (texto novo nos tres idiomas).\n",
        encoding="utf-8",
    )

print("Pacote 306 aplicado.")
