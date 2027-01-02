# Pacote 333 - Atualizacoes 100% igual ao AniZen.
# Correcao dele em 2027-01-01 23:21, com o link
# do AniZen: "Faca 100% igual a parte da
# atualizacao, parece que voce ta criando algo
# novo a base do site, si esse novo fosse bem
# feito eu nao iria ta pedindo pra ficar mudando
# direto".
#
# Estudado no repositorio do AniZen antes de
# mexer (LICENSE conferido: Apache 2.0, adaptado
# com credito). O que estava diferente: a tela
# de anime era desenho inventado - chips de
# filtro na tela, Limpar tudo no cabecalho, dia
# com contagem, item alto com titulo de duas
# linhas, pilula de selo, linha "Encontrado em"
# e quatro botoes; sem agrupar por anime, sem
# selecao no toque longo e vazio customizado.
# A tela de manga ja era igual (mesma familia
# Mihon/Aniyomi), so tinha o cabecalho inventado
# "Animes (n)" do pacote 330.
#
# Entrou: cabecalho com filtro, calendario e
# atualizar; filtro em dialogo; ultima
# atualizacao dentro da lista; dia sem contagem
# (ListGroupHeader); item do AniZen (cartao,
# 96dp lider e 48dp seguintes, capa so no
# lider, titulo de uma linha, ponto de nao
# visto + episodio/capitulo, so o baixar a
# direita), agrupado por anime/manga no dia
# com expandir; selecao no toque longo com
# menu embaixo (marcar, baixar, tirar, fechar);
# vazio igual (information_no_recent); selo do
# lado como texto pequeno, sem pilula. Contador
# e zerar ao ver nao mudam (321/322/330).
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 332" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 332 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def trocar(texto, velho, novo, nome):
    if (novo and novo in texto) or (not novo and velho not in texto):
        return texto
    if texto.count(velho) != 1:
        print("Ancora nao unica ou ausente: " + nome)
        sys.exit(1)
    return texto.replace(velho, novo, 1)


def regiao(texto, inicio, fim, novo, nome):
    if novo in texto:
        return texto
    a = texto.find(inicio)
    b = texto.find(fim)
    if a < 0 or b < 0 or b <= a:
        print("Regiao nao achada: " + nome)
        sys.exit(1)
    return texto[:a] + novo + texto[b:]


FUNC_NOVA = '''@Composable
fun AtualizacoesAnimesContent(
    onVoltar: (() -> Unit)? = null,
    onCalendario: (() -> Unit)? = null,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    val estado by AnimeAtualizador.estado.collectAsState()
    var atualizações by remember {
        mutableStateOf<List<AtualizacaoAnimeSalva>>(emptyList())
    }
    // INKVERSE pacote 330: manga e anime na
    // mesma lista de Atualizacoes, igual dos
    // dois lados, sem mandar pra outro lugar.
    var atualizacoesMangas by remember {
        mutableStateOf<List<UpdatesWithRelations>>(emptyList())
    }
    var baixadosMangasIds by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    val updatesViewModel = metroViewModel<UpdatesViewModel>()
    var carregou by remember { mutableStateOf(false) }
    var recarregar by remember { mutableIntStateOf(0) }
    var mostrarDialogo by remember { mutableStateOf(false) }
    var totalBiblioteca by remember { mutableIntStateOf(0) }
    var totalAssistindo by remember { mutableIntStateOf(0) }
    // INKVERSE pacote 196 (paridade manga x anime):
    // filtros das Atualizacoes igual aos do manga
    // (baixados, comecados, categoria), guardados no
    // aparelho. Categoria protegida nao aparece no
    // filtro, pra nao vazar nem o nome dela aqui.
    val prefsAtualizacoes = remember {
        context.getSharedPreferences(
            "inkverse_anime",
            Context.MODE_PRIVATE,
        )
    }
    var filtro by remember {
        mutableIntStateOf(
            prefsAtualizacoes
                .getInt("atualizacoes_filtro", 0)
                .coerceIn(0, 3),
        )
    }
    var categoriaFiltro by remember {
        mutableStateOf<Long?>(
            prefsAtualizacoes
                .getLong("atualizacoes_categoria", -1L)
                .takeIf { it >= 0 },
        )
    }
    var categorias by remember {
        mutableStateOf<List<CategoriaAnime>>(emptyList())
    }
    var atribuicoes by remember {
        mutableStateOf<Map<Long, Set<Long>>>(emptyMap())
    }
    var baixadosIds by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var totalReal by remember { mutableStateOf(0L) }
    var processandoId by remember { mutableStateOf<Long?>(null) }
    var mostrarFiltro by remember { mutableStateOf(false) }
    var expandidos by remember {
        mutableStateOf<Set<String>>(emptySet())
    }
    var selecionados by remember {
        mutableStateOf<Set<String>>(emptySet())
    }
    val textoNaFila = stringResource(MR.strings.ink_na_fila_pra_baixar_toque)
    // INKVERSE pacote 325: ultima atualizacao
    // da biblioteca no topo, igual a de manga.
    val ultimaAtualizacao = remember(recarregar, estado.rodando) {
        prefsAtualizacoes.getLong(
            "ultima_atualizacao_biblioteca",
            0L,
        )
    }

    // INKVERSE pacote 322: ver zera o numero.
    // Abrir a tela zera a parte de anime, igual
    // ao manga, e se a atualizacao termina com
    // a tela aberta zera de novo, porque ele
    // esta vendo a lista. A lista nao apaga.
    LaunchedEffect(estado.rodando) {
        if (!estado.rodando) {
            SeloAtualizacoesAnime.limpar(context)
            // INKVERSE pacote 330: ele esta vendo
            // os dois lados aqui, entao o numero
            // de manga tambem zera.
            context.appGraph.libraryPreferences
                .newUpdatesCount.set(0)
        }
    }
    LaunchedEffect(recarregar, estado.rodando) {
        val lista = runCatching { AnimeBanco.atualizações(context) }
            .getOrDefault(emptyList())
        atualizações = lista
        totalReal = runCatching {
            AnimeBanco.totalAtualizacoes(context)
        }.getOrDefault(lista.size.toLong())
        val bloqueadas = categoriasBloqueadas(context)
        categorias = runCatching { AnimeBanco.categorias(context) }
            .getOrDefault(emptyList())
            .filter { it.id !in bloqueadas }
        atribuicoes = runCatching {
            AnimeBanco.atribuicoesBiblioteca(context)
        }.getOrDefault(emptyMap())
        baixadosIds = withContext(Dispatchers.IO) {
            lista.filter { item ->
                AnimeDownloads.baixado(
                    context,
                    item.fonteId,
                    item.animeUrl,
                    item.episodioUrl,
                ) != null
            }.map { it.episodioId }.toSet()
        }
        // INKVERSE pacote 330: capitulos novos
        // de manga entram na mesma lista, com a
        // mesma janela de tres meses da tela de
        // manga.
        val mangasNovos = runCatching {
            context.appGraph.getUpdates.subscribe(
                Instant.fromEpochMilliseconds(
                    System.currentTimeMillis() -
                        90L * 24 * 60 * 60 * 1000,
                ),
                unread = null,
                started = null,
                bookmarked = null,
                hideExcludedScanlators = false,
                includedCategories = emptyList(),
                excludedCategories = emptyList(),
            ).first()
        }.getOrDefault(emptyList())
        atualizacoesMangas = mangasNovos
        baixadosMangasIds = mangasNovos.filter { item ->
            context.appGraph.downloadManager
                .isChapterDownloaded(
                    item.chapterName,
                    item.scanlator,
                    item.chapterUrl,
                    item.mangaTitle,
                    item.sourceId,
                )
        }.map { it.chapterId }.toSet()
        carregou = true
    }
    val filtradas = remember(
        atualizações,
        filtro,
        categoriaFiltro,
        atribuicoes,
        baixadosIds,
    ) {
        atualizações.filter { item ->
            val passaFiltro = when (filtro) {
                1 -> item.episodioId in baixadosIds
                2 -> item.comecado
                3 -> !item.comecado
                else -> true
            }
            val categoriaEscolhida = categoriaFiltro
            val passaCategoria = categoriaEscolhida == null ||
                categoriaEscolhida in
                atribuicoes[item.animeId].orEmpty()
            passaFiltro && passaCategoria
        }
    }
    // INKVERSE pacote 330: o mesmo filtro vale
    // pros capitulos de manga da lista junta.
    val filtradasMangas = remember(
        atualizacoesMangas,
        filtro,
        baixadosMangasIds,
    ) {
        atualizacoesMangas.filter { item ->
            when (filtro) {
                1 -> item.chapterId in baixadosMangasIds
                2 -> item.lastPageRead > 0 && !item.read
                3 -> item.lastPageRead == 0 && !item.read
                else -> true
            }
        }
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }

    if (mostrarDialogo) {
        DialogoAtualizarBibliotecaAnimes(
            totalBiblioteca = totalBiblioteca,
            totalAssistindo = totalAssistindo,
            onFechar = { mostrarDialogo = false },
            onConfirmar = { somenteAssistindo ->
                mostrarDialogo = false
                AnimeAtualizador.iniciar(
                    context,
                    somenteAssistindo,
                )
            },
        )
    }

    // INKVERSE pacote 333: tela de Atualizacoes
    // 100% igual a do AniZen (Apache 2.0, adaptado
    // com credito): cabecalho com filtro, calendario
    // e atualizar; filtro em dialogo, nao em chips;
    // ultima atualizacao dentro da lista; dia sem
    // contagem; item agrupado por anime/manga com
    // expandir; selecao no toque longo com menu
    // embaixo. Nada de desenho inventado.
    if (mostrarFiltro) {
        AlertDialog(
            onDismissRequest = { mostrarFiltro = false },
            title = {
                Text(stringResource(MR.strings.action_filter))
            },
            text = {
                Column {
                    listOf(
                        0 to stringResource(MR.strings.ink_todos),
                        1 to stringResource(
                            MR.strings.ink_so_baixados,
                        ),
                        2 to stringResource(
                            MR.strings.ink_iniciados,
                        ),
                        3 to stringResource(
                            MR.strings.ink_nao_iniciados,
                        ),
                    ).forEach { (valor, rotulo) ->
                        Row(
                            verticalAlignment =
                            Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    filtro = valor
                                    prefsAtualizacoes.edit()
                                        .putInt(
                                            "atualizacoes_filtro",
                                            valor,
                                        )
                                        .apply()
                                }
                                .padding(vertical = 10.dp),
                        ) {
                            Text(
                                text = rotulo,
                                modifier = Modifier.weight(1f),
                            )
                            if (filtro == valor) {
                                Icon(
                                    MaterialSymbols.Rounded.Check,
                                    contentDescription = null,
                                    tint = MaterialTheme
                                        .colorScheme.primary,
                                )
                            }
                        }
                    }
                    if (categorias.isNotEmpty()) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_categorias,
                            ),
                            style = MaterialTheme.typography
                                .titleSmall,
                            modifier = Modifier.padding(
                                top = 12.dp,
                                bottom = 4.dp,
                            ),
                        )
                        Row(
                            verticalAlignment =
                            Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    categoriaFiltro = null
                                    prefsAtualizacoes.edit()
                                        .putLong(
                                            "atualizacoes_categoria",
                                            -1L,
                                        )
                                        .apply()
                                }
                                .padding(vertical = 10.dp),
                        ) {
                            Text(
                                text = stringResource(
                                    MR.strings.ink_todos,
                                ),
                                modifier = Modifier.weight(1f),
                            )
                            if (categoriaFiltro == null) {
                                Icon(
                                    MaterialSymbols.Rounded.Check,
                                    contentDescription = null,
                                    tint = MaterialTheme
                                        .colorScheme.primary,
                                )
                            }
                        }
                        categorias.forEach { categoria ->
                            Row(
                                verticalAlignment =
                                Alignment.CenterVertically,
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable {
                                        categoriaFiltro =
                                            categoria.id
                                        prefsAtualizacoes.edit()
                                            .putLong(
                                                "atualizacoes_categoria",
                                                categoria.id,
                                            )
                                            .apply()
                                    }
                                    .padding(vertical = 10.dp),
                            ) {
                                Text(
                                    text = categoria.nome,
                                    modifier = Modifier.weight(1f),
                                )
                                if (categoriaFiltro ==
                                    categoria.id
                                ) {
                                    Icon(
                                        MaterialSymbols
                                            .Rounded.Check,
                                        contentDescription = null,
                                        tint = MaterialTheme
                                            .colorScheme.primary,
                                    )
                                }
                            }
                        }
                    }
                    if (atualizações.isNotEmpty()) {
                        TextButton(
                            onClick = {
                                mostrarFiltro = false
                                escopo.launch {
                                    runCatching {
                                        AnimeBanco
                                            .limparAtualizacoes(
                                                context,
                                            )
                                    }
                                    SeloAtualizacoesAnime
                                        .limpar(context)
                                    recarregar++
                                }
                            },
                        ) {
                            Text(
                                stringResource(
                                    MR.strings.ink_limpar_tudo,
                                ),
                            )
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(
                    onClick = { mostrarFiltro = false },
                ) {
                    Text(stringResource(MR.strings.ink_fechar))
                }
            },
        )
    }

    Column(modifier = Modifier.fillMaxSize()) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .padding(start = 8.dp, end = 4.dp, top = 8.dp),
        ) {
            if (onVoltar != null) {
                IconButton(onClick = onVoltar) {
                    Icon(
                        MaterialSymbols.Rounded.KeyboardArrowLeft,
                        contentDescription = stringResource(
                            MR.strings
                                .ink_voltar_pra_biblioteca,
                        ),
                    )
                }
            }
            Text(
                text = stringResource(
                    MR.strings.label_recent_updates,
                ),
                style = MaterialTheme.typography.headlineSmall,
                modifier = Modifier.padding(start = 8.dp),
            )
            Spacer(Modifier.weight(1f))
            IconButton(onClick = { mostrarFiltro = true }) {
                Icon(
                    MaterialSymbols.Rounded.FilterList,
                    contentDescription = stringResource(
                        MR.strings.action_filter,
                    ),
                    tint = if (
                        filtro != 0 || categoriaFiltro != null
                    ) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurface
                    },
                )
            }
            if (onCalendario != null) {
                IconButton(onClick = onCalendario) {
                    Icon(
                        MaterialSymbols.Rounded.CalendarMonth,
                        contentDescription = stringResource(
                            MR.strings
                                .ink_calendario_de_lancamentos,
                        ),
                    )
                }
            }
            IconButton(
                onClick = {
                    escopo.launch {
                        totalBiblioteca = runCatching {
                            AnimeBanco
                                .bibliotecaAtualizacaoTotal(
                                    context,
                                    somenteAssistindo = false,
                                )
                        }.getOrDefault(0L).toInt()
                        totalAssistindo = runCatching {
                            AnimeBanco
                                .bibliotecaAtualizacaoTotal(
                                    context,
                                    somenteAssistindo = true,
                                )
                        }.getOrDefault(0L).toInt()
                        mostrarDialogo = true
                    }
                },
            ) {
                Icon(
                    MaterialSymbols.Rounded.Refresh,
                    contentDescription = stringResource(
                        MR.strings.ink_atualizar_biblioteca,
                    ),
                )
            }
        }
        BannerAtualizacaoAnimes()
        AvisoNotificacoesDesligadas()
        Box(modifier = Modifier.weight(1f)) {
            PullRefresh(
                refreshing = estado.rodando,
                enabled = !estado.rodando,
                onRefresh = {
                    AnimeAtualizador.iniciar(context, false)
                    recarregar++
                },
            ) {
                if (carregou && filtradas.isEmpty() &&
                    filtradasMangas.isEmpty()
                ) {
                    if (atualizações.isEmpty() &&
                        atualizacoesMangas.isEmpty()
                    ) {
                        EmptyScreen(
                            stringRes = MR.strings
                                .information_no_recent,
                        )
                    } else {
                        Column(
                            modifier = Modifier.fillMaxSize(),
                            horizontalAlignment =
                            Alignment.CenterHorizontally,
                        ) {
                            Box(modifier = Modifier.weight(1f)) {
                                EmptyScreen(
                                    stringRes = MR.strings
                                        .information_no_recent,
                                )
                            }
                            TextButton(
                                onClick = {
                                    filtro = 0
                                    categoriaFiltro = null
                                    prefsAtualizacoes.edit()
                                        .putInt(
                                            "atualizacoes_filtro",
                                            0,
                                        )
                                        .putLong(
                                            "atualizacoes_categoria",
                                            -1L,
                                        )
                                        .apply()
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings.ink_mostrar_todos,
                                    ),
                                )
                            }
                        }
                    }
                } else {
                    val grupos = filtradas.groupBy { item ->
                        inicioDoDiaAtualizacao(item.encontradoEm)
                    }
                    val gruposMangas =
                        filtradasMangas.groupBy { item ->
                            inicioDoDiaAtualizacao(
                                item.dateFetch
                                    .toEpochMilliseconds(),
                            )
                        }
                    val dias = (grupos.keys + gruposMangas.keys)
                        .distinct()
                        .sortedDescending()
                    LazyColumn(
                        modifier = Modifier.fillMaxSize(),
                    ) {
                        if (ultimaAtualizacao > 0L) {
                            item(key = "ultima-atualizacao") {
                                Box(
                                    modifier = Modifier.padding(
                                        horizontal = 16.dp,
                                        vertical = 8.dp,
                                    ),
                                ) {
                                    Text(
                                        text = stringResource(
                                            MR.strings
                                                .updates_last_update_info,
                                            relativeTimeSpanString(
                                                ultimaAtualizacao,
                                            ),
                                        ),
                                        fontStyle = FontStyle.Italic,
                                    )
                                }
                            }
                        }
                        dias.forEach { dia ->
                            val itens = grupos[dia].orEmpty()
                            val itensMangas =
                                gruposMangas[dia].orEmpty()
                            item(key = "dia-" + dia) {
                                ListGroupHeader(
                                    text = rotuloDiaAtualizacao(
                                        dia,
                                    ),
                                )
                            }
                            itens.groupBy { it.animeId }
                                .values.forEach { grupo ->
                                    val lider = grupo.first()
                                    val chave =
                                        "anime-" + dia + "-" +
                                            lider.animeId
                                    val expandido =
                                        chave in expandidos
                                    val visiveis = if (
                                        expandido
                                    ) {
                                        grupo
                                    } else {
                                        grupo.take(1)
                                    }
                                    items(
                                        visiveis,
                                        key = {
                                            "anime-" + it.episodioId
                                        },
                                    ) { item ->
                                        LinhaAtualizacaoAnime(
                                            item = item,
                                            baixado = item
                                                .episodioId in
                                                baixadosIds,
                                            processando =
                                            processandoId ==
                                                item.episodioId,
                                            lider = item ==
                                                lider,
                                            expansivel =
                                            grupo.size > 1 &&
                                                item == lider,
                                            expandido = expandido,
                                            selecionado =
                                            "anime-" +
                                                item.episodioId in
                                                selecionados,
                                            onAlternarExpandir = {
                                                expandidos = if (
                                                    expandido
                                                ) {
                                                    expandidos - chave
                                                } else {
                                                    expandidos + chave
                                                }
                                            },
                                            onLongo = {
                                                val id = "anime-" +
                                                    item.episodioId
                                                selecionados = if (
                                                    id in selecionados
                                                ) {
                                                    selecionados - id
                                                } else {
                                                    selecionados + id
                                                }
                                            },
                                            onAbrir = {
                                                AnimeFontes
                                                    .lembrarAnime(
                                                        item.fonteId,
                                                        SAnime.create()
                                                            .apply {
                                                                url = item
                                                                    .animeUrl
                                                                title =
                                                                    item
                                                                        .animeTitulo
                                                                thumbnail_url =
                                                                    item
                                                                        .capa
                                                            },
                                                    )
                                                navigator.push(
                                                    AnimeDetailsRoute(
                                                        item.fonteId,
                                                        item.animeUrl,
                                                    ),
                                                )
                                            },
                                            onAssistir = {
                                                if (
                                                    selecionados
                                                        .isNotEmpty()
                                                ) {
                                                    val id =
                                                        "anime-" +
                                                            item
                                                                .episodioId
                                                    selecionados =
                                                        if (
                                                            id in
                                                            selecionados
                                                        ) {
                                                            selecionados -
                                                                id
                                                        } else {
                                                            selecionados +
                                                                id
                                                        }
                                                } else if (
                                                    processandoId ==
                                                    null
                                                ) {
                                                    processandoId =
                                                        item.episodioId
                                                    escopo.launch {
                                                        val erro =
                                                            retomarEpisodioSalvo(
                                                                context,
                                                                HistoricoAnimeSalvo(
                                                                    animeId = item.animeId,
                                                                    fonteId = item.fonteId,
                                                                    animeUrl = item.animeUrl,
                                                                    animeTitulo = item.animeTitulo,
                                                                    capa = item.capa,
                                                                    episodioId = item.episodioId,
                                                                    episodioUrl = item.episodioUrl,
                                                                    episodioNome = item.episodioNome,
                                                                    episodioNumero = item.episodioNumero,
                                                                    episodioMiniatura = null,
                                                                    posicaoMs = 0L,
                                                                    duracaoMs = 0L,
                                                                    assistidoEm = 0L,
                                                                ),
                                                            )
                                                        if (
                                                            erro != null
                                                        ) {
                                                            context
                                                                .toast(
                                                                    erro,
                                                                )
                                                        }
                                                        processandoId =
                                                            null
                                                        recarregar++
                                                    }
                                                }
                                            },
                                            onBaixar = {
                                                if (
                                                    processandoId ==
                                                    null
                                                ) {
                                                    processandoId =
                                                        item.episodioId
                                                    escopo.launch {
                                                        val erro =
                                                            baixarAtualizacaoAnime(
                                                                context,
                                                                item,
                                                            )
                                                        context.toast(
                                                            erro
                                                                ?: textoNaFila,
                                                        )
                                                        processandoId =
                                                            null
                                                        recarregar++
                                                    }
                                                }
                                            },
                                            onMarcarVisto = {
                                                escopo.launch {
                                                    runCatching {
                                                        AnimeBanco
                                                            .marcarAssistido(
                                                                context,
                                                                item
                                                                    .episodioId,
                                                                true,
                                                            )
                                                        AnimeBanco
                                                            .removerAtualizacao(
                                                                context,
                                                                item
                                                                    .episodioId,
                                                            )
                                                    }
                                                    recarregar++
                                                }
                                            },
                                            onRemover = {
                                                escopo.launch {
                                                    runCatching {
                                                        AnimeBanco
                                                            .removerAtualizacao(
                                                                context,
                                                                item
                                                                    .episodioId,
                                                            )
                                                    }
                                                    recarregar++
                                                }
                                            },
                                        )
                                    }
                                }
                            itensMangas.groupBy { it.mangaId }
                                .values.forEach { grupo ->
                                    val lider = grupo.first()
                                    val chave =
                                        "manga-" + dia + "-" +
                                            lider.mangaId
                                    val expandido =
                                        chave in expandidos
                                    val visiveis = if (
                                        expandido
                                    ) {
                                        grupo
                                    } else {
                                        grupo.take(1)
                                    }
                                    items(
                                        visiveis,
                                        key = {
                                            "manga-" + it.chapterId
                                        },
                                    ) { item ->
                                        LinhaAtualizacaoManga(
                                            item = item,
                                            baixado = item
                                                .chapterId in
                                                baixadosMangasIds,
                                            lider = item == lider,
                                            expansivel =
                                            grupo.size > 1 &&
                                                item == lider,
                                            expandido = expandido,
                                            selecionado =
                                            "manga-" +
                                                item.chapterId in
                                                selecionados,
                                            onAlternarExpandir = {
                                                expandidos = if (
                                                    expandido
                                                ) {
                                                    expandidos - chave
                                                } else {
                                                    expandidos + chave
                                                }
                                            },
                                            onLongo = {
                                                val id = "manga-" +
                                                    item.chapterId
                                                selecionados = if (
                                                    id in selecionados
                                                ) {
                                                    selecionados - id
                                                } else {
                                                    selecionados + id
                                                }
                                            },
                                            onAbrir = {
                                                navigator.push(
                                                    MangaRoute(
                                                        item.mangaId,
                                                    ),
                                                )
                                            },
                                            onLer = {
                                                if (
                                                    selecionados
                                                        .isNotEmpty()
                                                ) {
                                                    val id =
                                                        "manga-" +
                                                            item
                                                                .chapterId
                                                    selecionados =
                                                        if (
                                                            id in
                                                            selecionados
                                                        ) {
                                                            selecionados -
                                                                id
                                                        } else {
                                                            selecionados +
                                                                id
                                                        }
                                                } else {
                                                    context
                                                        .startActivity(
                                                            ReaderActivity
                                                                .newIntent(
                                                                    context,
                                                                    item
                                                                        .mangaId,
                                                                    item
                                                                        .chapterId,
                                                                ),
                                                        )
                                                }
                                            },
                                            onBaixar = {
                                                updatesViewModel
                                                    .downloadChapters(
                                                        listOf(
                                                            UpdatesItem(
                                                                update =
                                                                item,
                                                                downloadStateProvider = {
                                                                    Download
                                                                        .State
                                                                        .NOT_DOWNLOADED
                                                                },
                                                                downloadProgressProvider = {
                                                                    0
                                                                },
                                                            ),
                                                        ),
                                                        ChapterDownloadAction
                                                            .START,
                                                    )
                                                recarregar++
                                            },
                                            onMarcarLido = {
                                                updatesViewModel
                                                    .markUpdatesRead(
                                                        listOf(
                                                            UpdatesItem(
                                                                update =
                                                                item,
                                                                downloadStateProvider = {
                                                                    Download
                                                                        .State
                                                                        .NOT_DOWNLOADED
                                                                },
                                                                downloadProgressProvider = {
                                                                    0
                                                                },
                                                            ),
                                                        ),
                                                        true,
                                                    )
                                                recarregar++
                                            },
                                        )
                                    }
                                }
                        }
                    }
                }
            }
        }
        if (selecionados.isNotEmpty()) {
            Surface(
                color = MaterialTheme.colorScheme
                    .surfaceContainer,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement =
                    Arrangement.SpaceEvenly,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 4.dp),
                ) {
                    Text(
                        text = selecionados.size.toString(),
                        style = MaterialTheme.typography
                            .titleMedium,
                    )
                    IconButton(
                        onClick = {
                            val animes = atualizações.filter {
                                "anime-" + it.episodioId in
                                    selecionados
                            }
                            val mangas =
                                atualizacoesMangas.filter {
                                    "manga-" + it.chapterId in
                                        selecionados
                                }
                            escopo.launch {
                                animes.forEach { item ->
                                    runCatching {
                                        AnimeBanco.marcarAssistido(
                                            context,
                                            item.episodioId,
                                            true,
                                        )
                                        AnimeBanco
                                            .removerAtualizacao(
                                                context,
                                                item.episodioId,
                                            )
                                    }
                                }
                                if (mangas.isNotEmpty()) {
                                    updatesViewModel
                                        .markUpdatesRead(
                                            mangas.map { item ->
                                                UpdatesItem(
                                                    update = item,
                                                    downloadStateProvider = {
                                                        Download.State
                                                            .NOT_DOWNLOADED
                                                    },
                                                    downloadProgressProvider = {
                                                        0
                                                    },
                                                )
                                            },
                                            true,
                                        )
                                }
                                selecionados = emptySet()
                                recarregar++
                            }
                        },
                    ) {
                        Icon(
                            MaterialSymbols.Rounded.Check,
                            contentDescription = stringResource(
                                MR.strings
                                    .ink_marcar_como_assistido,
                            ),
                        )
                    }
                    IconButton(
                        onClick = {
                            val animes = atualizações.filter {
                                "anime-" + it.episodioId in
                                    selecionados
                            }
                            val mangas =
                                atualizacoesMangas.filter {
                                    "manga-" + it.chapterId in
                                        selecionados
                                }
                            escopo.launch {
                                animes.forEach { item ->
                                    baixarAtualizacaoAnime(
                                        context,
                                        item,
                                    )
                                }
                                if (mangas.isNotEmpty()) {
                                    updatesViewModel
                                        .downloadChapters(
                                            mangas.map { item ->
                                                UpdatesItem(
                                                    update = item,
                                                    downloadStateProvider = {
                                                        Download.State
                                                            .NOT_DOWNLOADED
                                                    },
                                                    downloadProgressProvider = {
                                                        0
                                                    },
                                                )
                                            },
                                            ChapterDownloadAction.START,
                                        )
                                }
                                context.toast(textoNaFila)
                                selecionados = emptySet()
                                recarregar++
                            }
                        },
                    ) {
                        Icon(
                            MaterialSymbols.Rounded.Download,
                            contentDescription = stringResource(
                                MR.strings.ink_baixar_episodio,
                            ),
                        )
                    }
                    IconButton(
                        onClick = {
                            val animes = atualizações.filter {
                                "anime-" + it.episodioId in
                                    selecionados
                            }
                            escopo.launch {
                                animes.forEach { item ->
                                    runCatching {
                                        AnimeBanco
                                            .removerAtualizacao(
                                                context,
                                                item.episodioId,
                                            )
                                    }
                                }
                                selecionados = emptySet()
                                recarregar++
                            }
                        },
                    ) {
                        Icon(
                            MaterialSymbols.Rounded.Delete,
                            contentDescription = stringResource(
                                MR.strings
                                    .ink_tirar_das_atualizacoes,
                            ),
                        )
                    }
                    IconButton(
                        onClick = { selecionados = emptySet() },
                    ) {
                        Icon(
                            MaterialSymbols.Rounded.Close,
                            contentDescription = stringResource(
                                MR.strings.ink_fechar,
                            ),
                        )
                    }
                }
            }
        }
    }
}
'''

LINHAS_NOVAS = '''// INKVERSE pacote 333: linha de Atualizacoes
// igual a do AniZen (Apache 2.0, adaptado com
// credito): cartao surfaceContainerLow, 96dp no
// lider e 48dp nos seguintes do mesmo anime,
// capa so no lider, titulo de uma linha, ponto
// de nao visto + episodio, e so o baixar a
// direita. Toque assiste/le, capa abre, toque
// longo seleciona. O selo do lado vira texto
// pequeno depois do episodio, sem pilula.
@Composable
internal fun LinhaAtualizacaoAnime(
    item: AtualizacaoAnimeSalva,
    baixado: Boolean,
    processando: Boolean,
    onAbrir: () -> Unit,
    onAssistir: () -> Unit,
    onBaixar: () -> Unit,
    onMarcarVisto: () -> Unit,
    onRemover: () -> Unit,
    lider: Boolean = true,
    expansivel: Boolean = false,
    expandido: Boolean = false,
    selecionado: Boolean = false,
    onAlternarExpandir: () -> Unit = {},
    onLongo: () -> Unit = {},
) {
    Surface(
        modifier = Modifier
            .padding(horizontal = 12.dp)
            .padding(top = 4.dp, bottom = 4.dp)
            .fillMaxWidth(),
        shape = MaterialTheme.shapes.large,
        color = if (selecionado) {
            MaterialTheme.colorScheme.secondaryContainer
        } else {
            MaterialTheme.colorScheme.surfaceContainerLow
        },
        tonalElevation = 2.dp,
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .combinedClickable(
                    enabled = !processando,
                    onClick = onAssistir,
                    onLongClick = onLongo,
                )
                .height(if (lider) 96.dp else 48.dp)
                .padding(
                    horizontal = 16.dp,
                    vertical = if (lider) 8.dp else 0.dp,
                ),
        ) {
            if (lider) {
                Box(
                    modifier = Modifier
                        .fillMaxHeight()
                        .width(56.dp)
                        .clip(RoundedCornerShape(8.dp))
                        .background(
                            MaterialTheme.colorScheme
                                .surfaceVariant,
                        )
                        .clickable(onClick = onAbrir),
                    contentAlignment = Alignment.Center,
                ) {
                    if (!item.capa.isNullOrBlank()) {
                        AsyncImage(
                            model = item.capa,
                            contentDescription = item.animeTitulo,
                            contentScale = ContentScale.Crop,
                            modifier = Modifier.fillMaxSize(),
                        )
                    } else {
                        Text(
                            text = item.animeTitulo
                                .take(1)
                                .uppercase(),
                            style = MaterialTheme.typography
                                .titleLarge,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                }
            } else {
                Spacer(Modifier.width(56.dp))
            }
            Column(
                modifier = Modifier
                    .padding(start = 16.dp, end = 8.dp)
                    .weight(1f),
                verticalArrangement = Arrangement.Center,
            ) {
                if (lider) {
                    Text(
                        text = TraducaoAutomatica
                            .textoTraduzido(item.animeTitulo),
                        style = MaterialTheme.typography
                            .bodyMedium,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        imageVector = MaterialSymbols
                            .RoundedFilled.Circle,
                        contentDescription = null,
                        modifier = Modifier
                            .height(8.dp)
                            .padding(end = 4.dp),
                        tint = MaterialTheme.colorScheme.primary,
                    )
                    Text(
                        text = item.episodioNome.ifBlank {
                            stringResource(
                                MR.strings.ink_episodio_novo,
                            )
                        },
                        style = MaterialTheme.typography
                            .bodySmall,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(
                            weight = 1f,
                            fill = false,
                        ),
                    )
                    Text(
                        text = " • " + stringResource(
                            MR.strings.ink_anime,
                        ),
                        style = MaterialTheme.typography
                            .bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                        maxLines = 1,
                    )
                }
            }
            if (expansivel) {
                IconButton(onClick = onAlternarExpandir) {
                    Icon(
                        if (expandido) {
                            MaterialSymbols.Rounded
                                .KeyboardArrowLeft
                        } else {
                            MaterialSymbols.Rounded
                                .KeyboardArrowDown
                        },
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.primary,
                    )
                }
            }
            IconButton(
                onClick = onBaixar,
                enabled = !processando && !baixado,
            ) {
                Icon(
                    if (baixado) {
                        MaterialSymbols.Rounded.Check
                    } else {
                        MaterialSymbols.Rounded.Download
                    },
                    contentDescription = stringResource(
                        MR.strings.ink_baixar_episodio,
                    ),
                )
            }
        }
    }
}

// INKVERSE pacote 333: capitulo de manga na
// mesma linha do AniZen, igual ao episodio:
// capa so no lider, titulo de uma linha, ponto
// de nao lido + capitulo, so o baixar a direita.
@Composable
private fun LinhaAtualizacaoManga(
    item: UpdatesWithRelations,
    baixado: Boolean,
    onAbrir: () -> Unit,
    onLer: () -> Unit,
    onBaixar: () -> Unit,
    onMarcarLido: () -> Unit,
    lider: Boolean = true,
    expansivel: Boolean = false,
    expandido: Boolean = false,
    selecionado: Boolean = false,
    onAlternarExpandir: () -> Unit = {},
    onLongo: () -> Unit = {},
) {
    Surface(
        modifier = Modifier
            .padding(horizontal = 12.dp)
            .padding(top = 4.dp, bottom = 4.dp)
            .fillMaxWidth(),
        shape = MaterialTheme.shapes.large,
        color = if (selecionado) {
            MaterialTheme.colorScheme.secondaryContainer
        } else {
            MaterialTheme.colorScheme.surfaceContainerLow
        },
        tonalElevation = 2.dp,
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .combinedClickable(
                    onClick = onLer,
                    onLongClick = onLongo,
                )
                .height(if (lider) 96.dp else 48.dp)
                .padding(
                    horizontal = 16.dp,
                    vertical = if (lider) 8.dp else 0.dp,
                ),
        ) {
            if (lider) {
                MangaCover.Book(
                    data = item.coverData,
                    contentDescription = item.mangaTitle,
                    modifier = Modifier
                        .fillMaxHeight()
                        .width(56.dp),
                    onClick = onAbrir,
                )
            } else {
                Spacer(Modifier.width(56.dp))
            }
            Column(
                modifier = Modifier
                    .padding(start = 16.dp, end = 8.dp)
                    .weight(1f),
                verticalArrangement = Arrangement.Center,
            ) {
                if (lider) {
                    Text(
                        text = TraducaoAutomatica
                            .textoTraduzido(item.mangaTitle),
                        style = MaterialTheme.typography
                            .bodyMedium,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    if (!item.read) {
                        Icon(
                            imageVector = MaterialSymbols
                                .RoundedFilled.Circle,
                            contentDescription = null,
                            modifier = Modifier
                                .height(8.dp)
                                .padding(end = 4.dp),
                            tint = MaterialTheme.colorScheme
                                .primary,
                        )
                    }
                    Text(
                        text = item.chapterName,
                        style = MaterialTheme.typography
                            .bodySmall,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(
                            weight = 1f,
                            fill = false,
                        ),
                    )
                    Text(
                        text = " • " + stringResource(
                            MR.strings.ink_manga,
                        ),
                        style = MaterialTheme.typography
                            .bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                        maxLines = 1,
                    )
                }
            }
            if (expansivel) {
                IconButton(onClick = onAlternarExpandir) {
                    Icon(
                        if (expandido) {
                            MaterialSymbols.Rounded
                                .KeyboardArrowLeft
                        } else {
                            MaterialSymbols.Rounded
                                .KeyboardArrowDown
                        },
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.primary,
                    )
                }
            }
            IconButton(
                onClick = onBaixar,
                enabled = !baixado,
            ) {
                Icon(
                    if (baixado) {
                        MaterialSymbols.Rounded.Check
                    } else {
                        MaterialSymbols.Rounded.Download
                    },
                    contentDescription = stringResource(
                        MR.strings.ink_baixar_capitulo,
                    ),
                )
            }
        }
    }
}
'''

alvo = raiz / "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAtualizacoes.kt"
texto = alvo.read_text(encoding="utf-8")
for velho, novo, nome in (
    (
        "import androidx.compose.foundation.clickable\n",
        "import androidx.compose.foundation.clickable\n"
        "import androidx.compose.foundation.combinedClickable\n",
        "import combinedClickable",
    ),
    (
        "import androidx.compose.material3.MaterialTheme\n",
        "import androidx.compose.material3.MaterialTheme\n"
        "import androidx.compose.material3.Surface\n",
        "import Surface",
    ),
    (
        "import mihon.icons.materialsymbols.rounded.Download\n",
        "import mihon.icons.materialsymbols.rounded.Download\n"
        "import mihon.icons.materialsymbols.rounded.FilterList\n"
        "import mihon.icons.materialsymbols.rounded.KeyboardArrowDown\n",
        "import FilterList",
    ),
    (
        "import mihon.icons.materialsymbols.roundedfilled.PlayArrow\n",
        "import mihon.icons.materialsymbols.roundedfilled.Circle\n",
        "import Circle",
    ),
    (
        "import androidx.compose.foundation.layout.PaddingValues\n",
        "",
        "import PaddingValues fora",
    ),
    (
        "import mihon.icons.materialsymbols.rounded.Book\n",
        "",
        "import Book fora",
    ),
    (
        "import tachiyomi.presentation.core.components.material.PullRefresh\n",
        "import tachiyomi.presentation.core.components.ListGroupHeader\n"
        "import tachiyomi.presentation.core.components.material.PullRefresh\n"
        "import tachiyomi.presentation.core.screens.EmptyScreen\n",
        "import ListGroupHeader",
    ),
    (
        "                1 -> AtualizacoesAnimesContent()\n",
        "                1 -> AtualizacoesAnimesContent(\n"
        "                    onCalendario = { aba = 2 },\n"
        "                )\n",
        "calendario no cabecalho",
    ),
):
    texto = trocar(texto, velho, novo, nome)
texto = regiao(
    texto,
    "@Composable\nfun AtualizacoesAnimesContent(",
    "\nprivate fun inicioDoDiaAtualizacao",
    FUNC_NOVA,
    "tela de atualizacoes de anime",
)
texto = regiao(
    texto,
    "@Composable\ninternal fun LinhaAtualizacaoAnime(",
    "\nprivate fun formatarQuandoAtualizacao",
    LINHAS_NOVAS,
    "linhas de atualizacoes",
)
alvo.write_text(texto, encoding="utf-8")

# Manga: fora o cabecalho inventado "Animes (n)".
alvo2 = raiz / "app/src/main/java/eu/kanade/presentation/updates/UpdatesScreen.kt"
texto2 = alvo2.read_text(encoding="utf-8")
cabecalho = (
    "                            if (animeItems.isNotEmpty()) {\n"
    "                                item(key = \"anime-header\") {\n"
)
if cabecalho in texto2:
    a = texto2.index(cabecalho)
    b = texto2.index("                                items(\n", a)
    texto2 = (
        texto2[:a]
        + "                            if (animeItems.isNotEmpty()) {\n"
        + texto2[b:]
    )
    alvo2.write_text(texto2, encoding="utf-8")

doc = raiz / "docs/architecture/INKVERSE-ATUALIZACOES-ANIZEN-333.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 333 - Atualizacoes igual ao AniZen\n\n"
        "Correcao dele em 2027-01-01 23:21, com o link do\n"
        "AniZen: fazer 100% igual a parte da atualizacao,\n"
        "sem criar desenho novo a partir dos prints.\n\n"
        "Estudado no repositorio do AniZen (LICENSE\n"
        "conferido: Apache 2.0, adaptado com credito):\n"
        "UpdatesScreen, UpdatesUiItem, UpdatesTab,\n"
        "UpdatesFilterDialog e o contador da barra.\n\n"
        "O que estava diferente: a tela de anime era\n"
        "desenho inventado (chips de filtro na tela,\n"
        "Limpar tudo no cabecalho, dia com contagem,\n"
        "item alto com titulo de duas linhas, pilula de\n"
        "selo, linha Encontrado em, quatro botoes, sem\n"
        "agrupar por anime, sem selecao no toque longo,\n"
        "vazio customizado) e a de manga tinha o\n"
        "cabecalho inventado Animes (n) do pacote 330.\n\n"
        "Agora: cabecalho com filtro, calendario e\n"
        "atualizar; filtro em dialogo; ultima atualizacao\n"
        "dentro da lista; dia sem contagem; item do\n"
        "AniZen agrupado por anime/manga com expandir;\n"
        "selecao no toque longo com menu embaixo; vazio\n"
        "igual; selo do lado como texto pequeno. O\n"
        "contador na barra e o numero sumindo ao abrir\n"
        "a aba ja eram iguais e nao mudaram.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A aba Atualizações agora é igual à do AniZen"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": cabeçalho com filtro, calendário "
        "e atualizar, episódios e capítulos agrupados por "
        "anime e mangá com expandir, e seleção segurando "
        "o item, nos dois lados.\n",
        1,
    )
if "The Updates tab now matches AniZen" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The Updates tab now matches AniZen: header with "
        "filter, calendar and refresh, episodes and "
        "chapters grouped by anime and manga with "
        "expand, and long-press selection, on both sides.\n",
        1,
    )
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 333" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 333\n"
        "- Atualizacoes 100% igual ao AniZen, correcao\n"
        "  dele em 2027-01-01 com o link do AniZen\n"
        "  (LICENSE conferido: Apache 2.0, adaptado\n"
        "  com credito). A tela de anime era desenho\n"
        "  inventado; agora cabecalho com filtro,\n"
        "  calendario e atualizar, filtro em dialogo,\n"
        "  ultima atualizacao dentro da lista, dia sem\n"
        "  contagem, item do AniZen agrupado por\n"
        "  anime/manga com expandir, selecao no toque\n"
        "  longo com menu embaixo, vazio igual e selo\n"
        "  do lado como texto pequeno. Fora o\n"
        "  cabecalho inventado Animes (n) do manga.\n"
        "  Contador e zerar ao ver nao mudam.\n",
        encoding="utf-8",
    )

print("Pacote 333 aplicado.")
