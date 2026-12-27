#!/usr/bin/env python3
"""INKVERSE: robustez anti-crash do anime (auditoria 2026-12-27).

Sobe DEPOIS dos pacotes de repositorios e servidor local; nao mexe em
PlayerActivity.kt nem AnimeBrowseTab.kt e evita os trechos que o
servidor local altera (bloqueio localhost, EXTRA_FONTE_ID). O bloco
dos hosters aceita o estado com ou sem o rotulo "no_hoster_list".

Corrige, so em AnimeExtensionLoader/AnimeSourceScreen/
AnimeDetailsScreen:
1. Chave duplicada em episodios/temporadas/animes: listas passam por
   distinctBy(url) ao chegar e a chave do episodio vira so a url.
2. Episodio/temporada/anime sem name/url/title (lateinit) crashava
   composicao e ordenacao: sanitizacao na recepcao (descarta sem url,
   preenche nome/titulo que falta).
3. AnimeFontes.carregar sem try: falha vira lista vazia + erro
   legivel em portugues, e a proxima chamada tenta de novo.
4. Getter de extensao na composicao (name/lang/supportsLatest/
   getGenres) lancando LinkageError: nome/idioma/recents sao lidos
   uma vez, com runCatching, na carga; getGenres idem na tela.
5. Corrida de respostas velhas: contador de geracao + Job cancelado
   nas duas telas; CancellationException e relancada, nunca virando
   mensagem de erro. Videos do episodio A nao aparecem nem tocam no
   episodio B (geracao propria + cancelar ao fechar a folha).
6. Timeout generoso (60s) nas chamadas de fonte; hosters buscados
   em paralelo, erro isolado por servidor.
7. Erro de paginacao visivel com "Tentar de novo"; cancelar filtros
   restaura os estados de antes de abrir a folha.
8. mensagemErroFonte: mensagem principal em portugues, sem
   e.message cru; detalhe tecnico em linha separada.

Idempotente e tolerante a estado parcial. Nao desfaz biblioteca,
historico, layout, MPV nem servidor local.
"""

from pathlib import Path
import sys

BASE = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime"
LOADER = Path(BASE + "/AnimeExtensionLoader.kt")
FONTE = Path(BASE + "/AnimeSourceScreen.kt")
DETALHES = Path(BASE + "/AnimeDetailsScreen.kt")


def aplicar(texto, antigo, novo, marcador, rotulo):
    if marcador in texto:
        print(f"  ja aplicado: {rotulo}")
        return texto
    if antigo not in texto:
        print(f"ERRO: trecho nao encontrado: {rotulo}")
        sys.exit(1)
    print(f"  aplicando: {rotulo}")
    return texto.replace(antigo, novo, 1)


def aplicar_variantes(texto, antigos, novo, marcador, rotulo):
    """Como aplicar, mas aceita o trecho em mais de um estado."""
    if marcador in texto:
        print(f"  ja aplicado: {rotulo}")
        return texto
    for antigo in antigos:
        if antigo in texto:
            print(f"  aplicando: {rotulo}")
            return texto.replace(antigo, novo, 1)
    print(f"ERRO: trecho nao encontrado: {rotulo}")
    sys.exit(1)


def corrigir_loader() -> None:
    texto = LOADER.read_text(encoding="utf-8")

    texto = aplicar(
        texto,
        "import eu.kanade.tachiyomi.animesource.model.SAnime\n",
        "import eu.kanade.tachiyomi.animesource.model.SAnime\n"
        "import eu.kanade.tachiyomi.animesource.model.SEpisode\n",
        "model.SEpisode",
        "loader: import SEpisode",
    )
    texto = aplicar(
        texto,
        "import kotlinx.coroutines.Dispatchers\n",
        "import kotlinx.coroutines.CancellationException\n"
        "import kotlinx.coroutines.Dispatchers\n",
        "coroutines.CancellationException",
        "loader: import CancellationException",
    )
    texto = aplicar(
        texto,
        "import kotlinx.coroutines.withContext\n",
        "import kotlinx.coroutines.withContext\n"
        "import kotlinx.coroutines.withTimeout\n",
        "coroutines.withTimeout",
        "loader: import withTimeout",
    )

    # Item 4: getters da extensao lidos uma vez, com rede de seguranca.
    texto = aplicar(
        texto,
        """/** Uma fonte de anime já carregada, pronta pra abrir. */
data class FonteAnimeCarregada(
    val fonte: AnimeSource,
    val pacote: String,
    val adulta: Boolean,
) {
    val id: Long get() = fonte.id
    val nome: String get() = fonte.name
    val idioma: String get() = fonte.lang
}
""",
        """/** Uma fonte de anime já carregada, pronta pra abrir. */
data class FonteAnimeCarregada(
    val fonte: AnimeSource,
    val pacote: String,
    val adulta: Boolean,
) {
    // Nome/idioma/recents sao lidos uma unica vez, aqui na carga e
    // com rede de seguranca: getter de extensao quebrada pode lancar
    // LinkageError, e isso nao pode acontecer no meio da composicao.
    val id: Long = runCatching { fonte.id }
        .getOrElse { pacote.hashCode().toLong() }
    val nome: String = runCatching { fonte.name }.getOrNull()
        ?.takeIf { it.isNotBlank() }
        ?: pacote.substringAfterLast('.')
    val idioma: String = runCatching { fonte.lang }.getOrNull().orEmpty()
    val suportaRecentes: Boolean = runCatching { fonte.supportsLatest }
        .getOrDefault(false)
}
""",
        "val suportaRecentes",
        "loader: nome/idioma/recents seguros na carga",
    )

    # Item 3: carregar nunca lanca; falha vira erro legivel.
    texto = aplicar(
        texto,
        """    suspend fun carregar(context: Context, forcar: Boolean = false) {
        mutex.withLock {
            val pacotes = withContext(Dispatchers.IO) { pacotesDeAnime(context) }
            val chave = pacotes.joinToString("|") { it.pacote + "@" + it.versaoCodigo }
            if (carregou && !forcar && chave == chaveCache) return
            val (novasFontes, novosErros) = withContext(Dispatchers.IO) {
                carregarPacotes(context, pacotes)
            }
            fontes = novasFontes.sortedBy { it.nome.lowercase() }
            erros = novosErros.sortedBy { it.nome.lowercase() }
            chaveCache = chave
            carregou = true
        }
    }
""",
        """    suspend fun carregar(context: Context, forcar: Boolean = false) {
        mutex.withLock {
            try {
                val pacotes = withContext(Dispatchers.IO) { pacotesDeAnime(context) }
                val chave = pacotes.joinToString("|") {
                    it.pacote + "@" + it.versaoCodigo
                }
                if (carregou && !forcar && chave == chaveCache) return
                val (novasFontes, novosErros) = withContext(Dispatchers.IO) {
                    carregarPacotes(context, pacotes)
                }
                fontes = novasFontes.sortedBy { it.nome.lowercase() }
                erros = novosErros.sortedBy { it.nome.lowercase() }
                chaveCache = chave
                carregou = true
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                // Nunca crashar quem chamou: lista vazia + motivo
                // legivel, e carregou=false pra proxima chamada
                // tentar de novo em vez de ficar preso no erro.
                fontes = emptyList()
                erros = listOf(
                    ErroExtensaoAnime(
                        pacote = "",
                        nome = "Extensões de anime",
                        motivo = "Não consegui carregar as extensões de anime. " +
                            "Tente de novo; se continuar, reinicie o INKVERSE.",
                        detalhe = e.javaClass.simpleName + ": " + (e.message ?: ""),
                    ),
                )
                carregou = false
            }
        }
    }
""",
        "Não consegui carregar as extensões de anime",
        "loader: carregar com try/catch e erro legivel",
    )

    # Item 8 + ajudantes dos itens 2 e 6.
    texto = aplicar(
        texto,
        """/** Mensagem curta em português pra erro vindo de dentro da fonte. */
fun mensagemErroFonte(e: Throwable): String = when (e) {
    is LinkageError, is NoSuchMethodError, is AbstractMethodError,
    is NoClassDefFoundError,
    -> "Esta fonte não é compatível com esta versão do INKVERSE. " +
        "Tente atualizar a extensão."
    is java.net.UnknownHostException, is java.net.SocketTimeoutException,
    is java.io.IOException,
    -> "Falha de conexão com a fonte. Confira a internet e tente de novo."
    else -> e.message?.takeIf { it.isNotBlank() }
        ?: "A fonte devolveu um erro sem explicação. Tente de novo."
}
""",
        """/**
 * Mensagem em português pra erro vindo de dentro da fonte. A
 * mensagem principal nunca e o e.message cru (costuma vir em ingles
 * e tecnico); ele vai separado, como detalhe tecnico.
 */
fun mensagemErroFonte(e: Throwable): String {
    val principal = when (e) {
        is LinkageError, is NoSuchMethodError, is AbstractMethodError,
        is NoClassDefFoundError,
        -> "Esta fonte não é compatível com esta versão do INKVERSE. " +
            "Tente atualizar a extensão."
        is kotlinx.coroutines.TimeoutCancellationException ->
            "A fonte demorou demais pra responder. Tente de novo."
        is java.net.UnknownHostException, is java.net.SocketTimeoutException,
        is java.io.IOException,
        -> "Falha de conexão com a fonte. Confira a internet e tente de novo."
        else -> "A fonte devolveu um erro. Tente de novo; se continuar, " +
            "tente outra fonte ou atualize a extensão."
    }
    val detalhe = (e.javaClass.simpleName + ": " + (e.message ?: ""))
        .replace("\\n", " ")
        .trim()
        .take(200)
    return principal + "\\nDetalhe técnico: " + detalhe
}

/**
 * Chamada de fonte com timeout generoso: fonte travada nao pode
 * deixar a tela carregando pra sempre. O trabalho bloqueante pode
 * continuar em segundo plano, mas o resultado e descartado.
 */
suspend fun <T> chamarFonte(bloco: suspend () -> T): T =
    withTimeout(60_000) { bloco() }

/**
 * Garante url/title inicializados num anime vindo da fonte (sao
 * lateinit na API; fonte que nao preenche crashava a composicao).
 */
fun sanitizarAnime(anime: SAnime, urlPadrao: String): SAnime {
    runCatching { anime.url }
        .onFailure { runCatching { anime.url = urlPadrao } }
    runCatching { anime.title }
        .onFailure { runCatching { anime.title = "" } }
    return anime
}

/** Descarta anime sem url, preenche titulo que falta e deduplica. */
fun sanitizarAnimes(lista: List<SAnime>): List<SAnime> =
    lista.filter { anime ->
        runCatching { anime.url.isNotBlank() }.getOrDefault(false)
    }.onEach { anime ->
        val titulo = runCatching { anime.title }.getOrNull()
        if (titulo.isNullOrBlank()) {
            runCatching { anime.title = "Sem título" }
        }
    }.distinctBy { it.url }

/** Descarta temporada sem url, preenche titulo que falta e deduplica. */
fun sanitizarTemporadas(lista: List<SAnime>): List<SAnime> =
    lista.filter { temporada ->
        runCatching { temporada.url.isNotBlank() }.getOrDefault(false)
    }.onEach { temporada ->
        val titulo = runCatching { temporada.title }.getOrNull()
        if (titulo.isNullOrBlank()) {
            runCatching { temporada.title = "Temporada" }
        }
    }.distinctBy { it.url }

/**
 * Descarta episodio sem url (sem url nao da pra assistir nem salvar
 * posicao), preenche nome que falta e deduplica pela url, pra chave
 * da lista nunca repetir.
 */
fun sanitizarEpisodios(lista: List<SEpisode>): List<SEpisode> =
    lista.filter { episodio ->
        runCatching { episodio.url.isNotBlank() }.getOrDefault(false)
    }.onEach { episodio ->
        val nome = runCatching { episodio.name }.getOrNull()
        if (nome.isNullOrBlank()) {
            val numero = runCatching { episodio.episode_number }
                .getOrDefault(-1f)
            runCatching {
                episodio.name = if (numero > 0) {
                    "Episódio " + if (numero % 1f == 0f) {
                        numero.toInt().toString()
                    } else {
                        numero.toString()
                    }
                } else {
                    "Episódio"
                }
            }
        }
    }.distinctBy { it.url }
""",
        "fun sanitizarEpisodios",
        "loader: mensagem em PT + timeout + sanitizacao",
    )

    LOADER.write_text(texto, encoding="utf-8")
    print("AnimeExtensionLoader.kt: robustez pronta.")


def corrigir_fonte() -> None:
    texto = FONTE.read_text(encoding="utf-8")

    texto = aplicar(
        texto,
        "import kotlinx.coroutines.Dispatchers\n",
        "import kotlinx.coroutines.CancellationException\n"
        "import kotlinx.coroutines.Dispatchers\n"
        "import kotlinx.coroutines.Job\n",
        "coroutines.CancellationException",
        "fonte: imports de cancelamento",
    )
    texto = aplicar(
        texto,
        "    var mostrarFiltros by remember { mutableStateOf(false) }\n",
        "    var mostrarFiltros by remember { mutableStateOf(false) }\n"
        "    // Estados dos filtros antes de abrir a folha: cancelar\n"
        "    // restaura, em vez de aplicar sem querer.\n"
        "    var estadosFiltrosAntes by remember {\n"
        "        mutableStateOf<List<Pair<AnimeFilter<*>, Any?>>?>(null)\n"
        "    }\n",
        "estadosFiltrosAntes",
        "fonte: snapshot dos filtros",
    )
    texto = aplicar(
        texto,
        """    var erro by remember { mutableStateOf<String?>(null) }
    val grade = rememberLazyGridState()
""",
        """    var erro by remember { mutableStateOf<String?>(null) }
    var erroPaginacao by remember { mutableStateOf<String?>(null) }
    // Geracao + Job: resposta velha (busca anterior, pagina antiga)
    // nunca sobrescreve a listagem atual.
    var geracao by remember { mutableStateOf(0) }
    var tarefa by remember { mutableStateOf<Job?>(null) }
    val grade = rememberLazyGridState()
""",
        "erroPaginacao",
        "fonte: estado de paginacao e geracao",
    )

    # Itens 5, 6, 7: carregarPagina com geracao, timeout e erro de
    # paginacao visivel.
    texto = aplicar(
        texto,
        """    fun carregarPagina(proxima: Boolean) {
        val atual = carregada ?: return
        if (proxima) {
            if (carregandoMais || !temProxima) return
            carregandoMais = true
        } else {
            carregando = true
            erro = null
        }
        val paginaAlvo = if (proxima) pagina + 1 else 1
        val modo = listagem
        val texto = busca.trim()
        escopo.launch {
            try {
                val resultado = withContext(Dispatchers.IO) {
                    val fonte = atual.fonte
                    when (modo) {
                        ListagemAnime.POPULARES -> fonte.getPopularAnime(paginaAlvo)
                        ListagemAnime.RECENTES -> fonte.getLatestUpdates(paginaAlvo)
                        ListagemAnime.BUSCA -> {
                            val lista = filtros ?: fonte.getFilterList().also { filtros = it }
                            // Com texto, filtro placeholder (só Header/Separator)
                            // é descartado, como no AniZen.
                            val uteis = if (texto.isNotBlank()) {
                                AnimeFilterList(
                                    lista.filter {
                                        it !is AnimeFilter.Header &&
                                            it !is AnimeFilter.Separator
                                    },
                                )
                            } else {
                                lista
                            }
                            fonte.getSearchAnime(paginaAlvo, texto, uteis)
                        }
                    }
                }
                val novos = resultado.animes
                animes = if (proxima) {
                    (animes + novos).distinctBy { it.url }
                } else {
                    novos.distinctBy { it.url }
                }
                pagina = paginaAlvo
                temProxima = resultado.hasNextPage && novos.isNotEmpty()
                erro = null
            } catch (e: Exception) {
                if (!proxima) {
                    animes = emptyList()
                    erro = mensagemErroFonte(e)
                }
            } catch (e: LinkageError) {
                if (!proxima) {
                    animes = emptyList()
                    erro = mensagemErroFonte(e)
                }
            }
            carregando = false
            carregandoMais = false
        }
    }
""",
        """    fun carregarPagina(proxima: Boolean) {
        val atual = carregada ?: return
        if (proxima) {
            if (carregandoMais || !temProxima) return
            carregandoMais = true
            erroPaginacao = null
        } else {
            // Listagem nova cancela a anterior: a resposta velha
            // nao pode sobrescrever esta.
            geracao++
            tarefa?.cancel()
            carregando = true
            erro = null
            erroPaginacao = null
        }
        val minhaGeracao = geracao
        val paginaAlvo = if (proxima) pagina + 1 else 1
        val modo = listagem
        val texto = busca.trim()
        val filtrosAtuais = filtros
        tarefa = escopo.launch {
            try {
                val (resultado, filtrosObtidos) = chamarFonte {
                    withContext(Dispatchers.IO) {
                        val fonte = atual.fonte
                        when (modo) {
                            ListagemAnime.POPULARES ->
                                fonte.getPopularAnime(paginaAlvo) to null
                            ListagemAnime.RECENTES ->
                                fonte.getLatestUpdates(paginaAlvo) to null
                            ListagemAnime.BUSCA -> {
                                val lista = filtrosAtuais ?: fonte.getFilterList()
                                // Com texto, filtro placeholder (só
                                // Header/Separator) é descartado,
                                // como no AniZen.
                                val uteis = if (texto.isNotBlank()) {
                                    AnimeFilterList(
                                        lista.filter {
                                            it !is AnimeFilter.Header &&
                                                it !is AnimeFilter.Separator
                                        },
                                    )
                                } else {
                                    lista
                                }
                                fonte.getSearchAnime(paginaAlvo, texto, uteis) to lista
                            }
                        }
                    }
                }
                if (minhaGeracao != geracao) return@launch
                if (filtros == null && filtrosObtidos != null) {
                    filtros = filtrosObtidos
                }
                val novos = sanitizarAnimes(resultado.animes)
                animes = if (proxima) {
                    (animes + novos).distinctBy { it.url }
                } else {
                    novos
                }
                pagina = paginaAlvo
                temProxima = resultado.hasNextPage && novos.isNotEmpty()
                erro = null
                erroPaginacao = null
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                if (minhaGeracao != geracao) return@launch
                if (proxima) {
                    // Erro de paginacao aparece, com tentar de novo,
                    // em vez de a lista simplesmente parar.
                    erroPaginacao = mensagemErroFonte(e)
                } else {
                    animes = emptyList()
                    erro = mensagemErroFonte(e)
                }
            } finally {
                if (minhaGeracao == geracao) {
                    carregando = false
                    carregandoMais = false
                }
            }
        }
    }
""",
        "minhaGeracao",
        "fonte: geracao, timeout e erro de paginacao",
    )

    # Item 7: abrir filtros guarda snapshot; getFilterList com
    # timeout e sem engolir cancelamento.
    texto = aplicar(
        texto,
        """    fun abrirFiltros() {
        escopo.launch {
            if (filtros == null) {
                filtros = withContext(Dispatchers.IO) {
                    try {
                        carregada?.fonte?.getFilterList()
                    } catch (e: Throwable) {
                        AnimeFilterList()
                    }
                }
            }
            mostrarFiltros = true
        }
    }
""",
        """    fun abrirFiltros() {
        escopo.launch {
            if (filtros == null) {
                filtros = try {
                    chamarFonte {
                        withContext(Dispatchers.IO) {
                            carregada?.fonte?.getFilterList()
                        }
                    }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Throwable) {
                    AnimeFilterList()
                }
            }
            estadosFiltrosAntes = filtros?.let { fotografarFiltros(it) }
            mostrarFiltros = true
        }
    }
""",
        "fotografarFiltros(it)",
        "fonte: abrir filtros com snapshot e timeout",
    )

    # Item 4: supportsLatest lido na carga, nao na composicao.
    texto = aplicar(
        texto,
        """        if (listagem == ListagemAnime.RECENTES &&
            carregada?.fonte?.supportsLatest != true
        ) {
""",
        """        if (listagem == ListagemAnime.RECENTES &&
            carregada?.suportaRecentes != true
        ) {
""",
        "carregada?.suportaRecentes != true",
        "fonte: recentes seguro na abertura",
    )
    texto = aplicar(
        texto,
        "            if (carregada?.fonte?.supportsLatest == true) {\n",
        "            if (carregada?.suportaRecentes == true) {\n",
        "carregada?.suportaRecentes == true",
        "fonte: recentes seguro no chip",
    )

    # Item 7: rodape de erro de paginacao (lista e grade).
    texto = aplicar(
        texto,
        """                        if (carregandoMais) {
                            item(key = "carregando-mais") {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
""",
        """                        if (carregandoMais) {
                            item(key = "carregando-mais") {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
                        erroPaginacao?.let { mensagem ->
                            item(key = "erro-paginacao") {
                                Column(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    horizontalAlignment = Alignment.CenterHorizontally,
                                ) {
                                    Text(
                                        text = mensagem,
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme.error,
                                    )
                                    Spacer(Modifier.height(8.dp))
                                    Button(
                                        onClick = { carregarPagina(proxima = true) },
                                    ) {
                                        Text("Tentar de novo")
                                    }
                                }
                            }
                        }
""",
        'item(key = "erro-paginacao")',
        "fonte: erro de paginacao na lista",
    )
    texto = aplicar(
        texto,
        """                        if (carregandoMais) {
                            item(span = { GridItemSpan(maxLineSpan) }) {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
""",
        """                        if (carregandoMais) {
                            item(span = { GridItemSpan(maxLineSpan) }) {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
                        erroPaginacao?.let { mensagem ->
                            item(
                                key = "erro-paginacao",
                                span = { GridItemSpan(maxLineSpan) },
                            ) {
                                Column(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    horizontalAlignment = Alignment.CenterHorizontally,
                                ) {
                                    Text(
                                        text = mensagem,
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme.error,
                                    )
                                    Spacer(Modifier.height(8.dp))
                                    Button(
                                        onClick = { carregarPagina(proxima = true) },
                                    ) {
                                        Text("Tentar de novo")
                                    }
                                }
                            }
                        }
""",
        'key = "erro-paginacao",\n                                span',
        "fonte: erro de paginacao na grade",
    )

    # Item 7: cancelar restaura; filtrar confirma.
    texto = aplicar(
        texto,
        """                    TextButton(onClick = { mostrarFiltros = false }) {
                        Text("Cancelar")
                    }
""",
        """                    TextButton(
                        onClick = {
                            estadosFiltrosAntes?.let { restaurarFiltros(it) }
                            estadosFiltrosAntes = null
                            mostrarFiltros = false
                        },
                    ) {
                        Text("Cancelar")
                    }
""",
        "restaurarFiltros(it)",
        "fonte: cancelar filtros restaura estados",
    )
    texto = aplicar(
        texto,
        """                    Button(
                        onClick = {
                            mostrarFiltros = false
                            listagem = ListagemAnime.BUSCA
                            carregarPagina(proxima = false)
                        },
                    ) {
                        Text("Filtrar")
                    }
""",
        """                    Button(
                        onClick = {
                            estadosFiltrosAntes = null
                            mostrarFiltros = false
                            listagem = ListagemAnime.BUSCA
                            carregarPagina(proxima = false)
                        },
                    ) {
                        Text("Filtrar")
                    }
""",
        "estadosFiltrosAntes = null\n                            mostrarFiltros = false\n                            listagem",
        "fonte: filtrar confirma estados",
    )

    # Ajudantes do snapshot, antes de LinhaFiltro.
    texto = aplicar(
        texto,
        "/** Um filtro da fonte, nos 8 tipos que a API define. */\n",
        """/**
 * Fotografa o estado de cada filtro (inclusive filhos de Group),
 * pra folha de filtros poder cancelar sem aplicar. Copiar os
 * filtros em si nao da: sao subclasses abstratas da extensao.
 */
private fun fotografarFiltros(
    filtros: List<AnimeFilter<*>>,
): List<Pair<AnimeFilter<*>, Any?>> {
    val foto = mutableListOf<Pair<AnimeFilter<*>, Any?>>()
    for (filtro in filtros) {
        foto += filtro to filtro.state
        val filhos = (filtro as? AnimeFilter.Group<*>)?.state
        @Suppress("UNCHECKED_CAST")
        (filhos as? List<AnimeFilter<*>>)?.let { foto += fotografarFiltros(it) }
    }
    return foto
}

private fun restaurarFiltros(foto: List<Pair<AnimeFilter<*>, Any?>>) {
    for ((filtro, estado) in foto) {
        @Suppress("UNCHECKED_CAST")
        (filtro as AnimeFilter<Any?>).state = estado
    }
}

/** Um filtro da fonte, nos 8 tipos que a API define. */
""",
        "private fun fotografarFiltros",
        "fonte: ajudantes de snapshot de filtros",
    )

    FONTE.write_text(texto, encoding="utf-8")
    print("AnimeSourceScreen.kt: robustez pronta.")


def corrigir_detalhes() -> None:
    texto = DETALHES.read_text(encoding="utf-8")

    texto = aplicar(
        texto,
        "import kotlinx.coroutines.Dispatchers\n"
        "import kotlinx.coroutines.launch\n",
        "import kotlinx.coroutines.CancellationException\n"
        "import kotlinx.coroutines.Dispatchers\n"
        "import kotlinx.coroutines.Job\n"
        "import kotlinx.coroutines.async\n"
        "import kotlinx.coroutines.awaitAll\n"
        "import kotlinx.coroutines.coroutineScope\n"
        "import kotlinx.coroutines.launch\n",
        "coroutines.coroutineScope",
        "detalhes: imports de cancelamento e paralelo",
    )
    texto = aplicar(
        texto,
        "    var anime by remember { mutableStateOf(AnimeFontes.animeVisto(fonteId, animeUrl)) }\n",
        "    var anime by remember {\n"
        "        mutableStateOf(\n"
        "            AnimeFontes.animeVisto(fonteId, animeUrl)\n"
        "                ?.let { sanitizarAnime(it, animeUrl) },\n"
        "        )\n"
        "    }\n",
        "sanitizarAnime(it, animeUrl)",
        "detalhes: anime visto sanitizado",
    )
    texto = aplicar(
        texto,
        """    var carregandoVideos by remember { mutableStateOf(false) }
    var erroVideos by remember { mutableStateOf<String?>(null) }
""",
        """    var carregandoVideos by remember { mutableStateOf(false) }
    var erroVideos by remember { mutableStateOf<String?>(null) }
    // Geracao + Job: resposta velha nao sobrescreve a atual, e
    // video do episodio A nunca aparece nem toca no episodio B.
    var geracao by remember { mutableStateOf(0) }
    var tarefa by remember { mutableStateOf<Job?>(null) }
    var geracaoVideos by remember { mutableStateOf(0) }
    var tarefaVideos by remember { mutableStateOf<Job?>(null) }
""",
        "geracaoVideos",
        "detalhes: estado de geracao",
    )

    # Itens 2, 5, 6: carregar com geracao, timeout e sanitizacao.
    texto = aplicar(
        texto,
        """    fun carregar() {
        val atual = carregada ?: return
        carregando = true
        erro = null
        escopo.launch {
            try {
                val base = anime ?: SAnime.create().apply {
                    url = animeUrl
                    title = ""
                }
                val resultado: Triple<SAnime, List<SEpisode>, List<SAnime>> =
                    withContext(Dispatchers.IO) {
""",
        """    fun carregar() {
        val atual = carregada ?: return
        geracao++
        tarefa?.cancel()
        val minhaGeracao = geracao
        carregando = true
        erro = null
        tarefa = escopo.launch {
            try {
                val base = anime ?: SAnime.create().apply {
                    url = animeUrl
                    title = ""
                }
                val resultado: Triple<SAnime, List<SEpisode>, List<SAnime>> =
                    chamarFonte {
                        withContext(Dispatchers.IO) {
""",
        "val minhaGeracao = geracao",
        "detalhes: carregar com geracao e timeout (abertura)",
    )
    texto = aplicar(
        texto,
        """                            } else {
                                Triple(atualizacao.anime, atualizacao.episodes, emptyList<SAnime>())
                            }
                        }
                    }
                anime = resultado.first
                episodios = resultado.second
                temporadas = resultado.third
""",
        """                            } else {
                                Triple(atualizacao.anime, atualizacao.episodes, emptyList<SAnime>())
                            }
                        }
                        }
                    }
                if (minhaGeracao != geracao) return@launch
                anime = sanitizarAnime(resultado.first, animeUrl)
                episodios = sanitizarEpisodios(resultado.second)
                temporadas = sanitizarTemporadas(resultado.third)
""",
        "episodios = sanitizarEpisodios(resultado.second)",
        "detalhes: carregar sanitiza ao receber",
    )
    # Banco recebe a lista ja sanitizada/deduplicada.
    texto = aplicar(
        texto,
        """                        anime = resultado.first,
                        episodios = resultado.second,
""",
        """                        anime = anime ?: resultado.first,
                        episodios = episodios,
""",
        "episodios = episodios,",
        "detalhes: banco recebe lista sanitizada",
    )
    texto = aplicar(
        texto,
        """            } catch (e: Exception) {
                erro = mensagemErroFonte(e)
            } catch (e: LinkageError) {
                erro = mensagemErroFonte(e)
            }
            carregando = false
        }
    }
""",
        """            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                if (minhaGeracao == geracao) {
                    erro = mensagemErroFonte(e)
                }
            } finally {
                if (minhaGeracao == geracao) {
                    carregando = false
                }
            }
        }
    }
""",
        "if (minhaGeracao == geracao) {\n                    carregando = false",
        "detalhes: carregar relanca cancelamento",
    )

    # Itens 5 e 6: buscarVideos com geracao propria e timeout.
    texto = aplicar(
        texto,
        """    fun buscarVideos(episodio: SEpisode) {
        val atual = carregada ?: return
        val animeAtual = anime ?: return
        episodioEscolhido = episodio
        videos = emptyList()
        erroVideos = null
        carregandoVideos = true
        escopo.launch {
            try {
                val encontrados = withContext(Dispatchers.IO) {
                    val fonte = atual.fonte
                    val hosters = try {
                        fonte.getHosterList(animeAtual, episodio)
                    } catch (e: IllegalStateException) {
                        // Fonte antiga (pré-hoster): vídeos direto do episódio.
                        listOf(
                            Hoster(
                                hosterName = atual.nome,
                                videoList = fonte.getVideoList(episodio),
                            ),
                        )
                    }
""",
        """    fun buscarVideos(episodio: SEpisode) {
        val atual = carregada ?: return
        val animeAtual = anime ?: return
        // Episodio novo cancela a busca do anterior: video do
        // episodio A nao aparece (nem toca/grava) no episodio B.
        geracaoVideos++
        tarefaVideos?.cancel()
        val minhaGeracao = geracaoVideos
        episodioEscolhido = episodio
        videos = emptyList()
        erroVideos = null
        carregandoVideos = true
        tarefaVideos = escopo.launch {
            try {
                val encontrados = chamarFonte {
                    withContext(Dispatchers.IO) {
                        val fonte = atual.fonte
                        val hosters = try {
                            fonte.getHosterList(animeAtual, episodio)
                        } catch (e: IllegalStateException) {
                            // Fonte antiga (pré-hoster): vídeos direto
                            // do episódio.
                            listOf(
                                Hoster(
                                    hosterName = atual.nome,
                                    videoList = fonte.getVideoList(episodio),
                                ),
                            )
                        }
""",
        "val minhaGeracao = geracaoVideos",
        "detalhes: buscarVideos com geracao e timeout",
    )

    # Item 6: hosters em paralelo. Aceita o estado com ou sem o
    # rotulo "no_hoster_list" do pacote do servidor local, e o
    # resultado final mantem o rotulo tratado nos dois casos.
    loop_antigo = """                    val lista = mutableListOf<VideoEscolhivel>()
                    for (hoster in hosters) {
                        val doHoster = try {
                            hoster.videoList ?: fonte.getVideoList(hoster)
                        } catch (e: Exception) {
                            // Erro isolado por servidor: os outros continuam.
                            emptyList()
                        } catch (e: LinkageError) {
                            emptyList()
                        }
                        for (video in doHoster) {
                            val resolvido = if (!video.initialized &&
                                fonte is AnimeHttpSource
                            ) {
                                try {
                                    fonte.resolveVideo(video) ?: video
                                } catch (e: Exception) {
                                    video
                                }
                            } else {
                                video
                            }
                            lista += VideoEscolhivel(
                                servidor = hoster.hosterName.ifBlank { atual.nome },
                                video = resolvido,
                            )
                        }
                    }
                    lista
"""
    loop_antigo_servidor = loop_antigo.replace(
        "                                servidor = hoster.hosterName.ifBlank { atual.nome },",
        """                                servidor = hoster.hosterName
                                    .takeIf { it.isNotBlank() && it != "no_hoster_list" }
                                    ?: atual.nome,""",
    )
    texto = aplicar_variantes(
        texto,
        [loop_antigo_servidor, loop_antigo],
        """                        // Servidores em paralelo, cada um com seu
                        // timeout e erro isolado: um servidor lento
                        // ou quebrado nao trava os outros.
                        coroutineScope {
                            hosters.map { hoster ->
                                async {
                                    val doHoster = try {
                                        chamarFonte {
                                            hoster.videoList
                                                ?: fonte.getVideoList(hoster)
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
                                        VideoEscolhivel(
                                            servidor = hoster.hosterName
                                                .takeIf {
                                                    it.isNotBlank() &&
                                                        it != "no_hoster_list"
                                                } ?: atual.nome,
                                            video = resolvido,
                                        )
                                    }
                                }
                            }.awaitAll().flatten()
                        }
                    }
""",
        "hosters.map { hoster ->",
        "detalhes: hosters em paralelo com timeout",
    )

    texto = aplicar(
        texto,
        """                videos = encontrados
                if (encontrados.isEmpty()) {
                    erroVideos = "Nenhum servidor devolveu vídeo pra este episódio."
                }
            } catch (e: Exception) {
                erroVideos = mensagemErroFonte(e)
            } catch (e: LinkageError) {
                erroVideos = mensagemErroFonte(e)
            }
            carregandoVideos = false
        }
    }
""",
        """                if (minhaGeracao != geracaoVideos) return@launch
                videos = encontrados
                if (encontrados.isEmpty()) {
                    erroVideos = "Nenhum servidor devolveu vídeo pra este episódio."
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                if (minhaGeracao == geracaoVideos) {
                    erroVideos = mensagemErroFonte(e)
                }
            } finally {
                if (minhaGeracao == geracaoVideos) {
                    carregandoVideos = false
                }
            }
        }
    }
""",
        "if (minhaGeracao != geracaoVideos) return@launch",
        "detalhes: buscarVideos relanca cancelamento",
    )

    # Item 1: chave do episodio so a url (lista ja deduplicada).
    texto = aplicar(
        texto,
        """                        items(
                            episodiosOrdenados,
                            key = { it.url + "|" + it.name },
                        ) { episodio ->
""",
        """                        items(
                            episodiosOrdenados,
                            key = { it.url },
                        ) { episodio ->
""",
        "key = { it.url },\n                        ) { episodio ->",
        "detalhes: chave do episodio sem duplicar",
    )

    # Item 4: getGenres pode lancar; nunca na composicao sem rede.
    texto = aplicar(
        texto,
        "                    val generos = anime.getGenres().orEmpty()\n",
        "                    val generos = runCatching { anime.getGenres() }\n"
        "                        .getOrNull().orEmpty()\n",
        "runCatching { anime.getGenres() }",
        "detalhes: generos com rede de seguranca",
    )

    # Item 5: fechar a folha cancela a busca de videos em andamento.
    texto = aplicar(
        texto,
        "        ModalBottomSheet(onDismissRequest = { episodioEscolhido = null }) {\n",
        """        ModalBottomSheet(
            onDismissRequest = {
                geracaoVideos++
                tarefaVideos?.cancel()
                carregandoVideos = false
                episodioEscolhido = null
            },
        ) {
""",
        "tarefaVideos?.cancel()",
        "detalhes: fechar folha cancela busca de videos",
    )

    DETALHES.write_text(texto, encoding="utf-8")
    print("AnimeDetailsScreen.kt: robustez pronta.")


def main() -> int:
    for caminho in (LOADER, FONTE, DETALHES):
        if not caminho.exists():
            print(f"ERRO: nao achei {caminho} (rode na raiz do repo)")
            return 1
    corrigir_loader()
    corrigir_fonte()
    corrigir_detalhes()
    print("Pacote auditoria 1 (robustez anti-crash) aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
