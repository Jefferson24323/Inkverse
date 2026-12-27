#!/usr/bin/env python3
# INKVERSE - Layout da area de animes no padrao da referencia (AniZen).
#
# Sobe este arquivo sozinho na raiz do repositorio (nenhum outro
# pacote*.py junto): o workflow "Aplicar pacote" roda, aplica, formata
# e commita, sem compilar. Depois rode o "Montar INKVERSE".
#
# So visual/comportamento de tela, sobre a fase 2b ja funcionando:
# - Tela da fonte: busca que expande ao tocar (sem o campo gigante
#   sempre aberto), alternar grade/lista, chips com icone Popular /
#   Recentes / Filtrar e capas arredondadas com o titulo sobre degrade.
# - Fontes e Extensoes em cartoes arredondados com fundo elevado,
#   mantendo busca, 18+, agrupamento, pin/Fixadas, selos, instalar/
#   atualizar/check e repositorios cadastrados. Em Fontes, "Recentes"
#   abre a fonte ja na listagem de recentes.
# - Detalhes: cabecalho em cartao com generos em selos e episodios em
#   cartoes. Loader, player, detalhes/episodios e o fluxo de manga
#   nao sao tocados; identidade roxo/ciano e barra flutuante ficam.
# Referencia visual adaptada do AniZen (Apache 2.0, credito no README).
# Idempotente: rodar de novo nao duplica nem trava, inclusive a partir
# de estado parcialmente aplicado (cada arquivo/trecho se reconhece).
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"


def ler(caminho):
    arquivo = RAIZ / caminho
    if not arquivo.exists():
        print(f"ERRO: nao achei {caminho} - a fase 2b esta aplicada?")
        sys.exit(1)
    return arquivo, arquivo.read_text(encoding="utf-8")


def salvar(arquivo, texto_original, texto_novo, rotulo):
    if texto_novo != texto_original:
        arquivo.write_text(texto_novo, encoding="utf-8")
        print(f"salvo: {rotulo}")
    else:
        print(f"sem mudanca: {rotulo}")


def trocar(texto, antes, depois, rotulo):
    if depois in texto:
        print(f"ja aplicado: {rotulo}")
        return texto
    if antes not in texto:
        print(f"ERRO: trecho nao encontrado ({rotulo})")
        sys.exit(1)
    print(f"aplicando: {rotulo}")
    return texto.replace(antes, depois, 1)


def trecho(texto, inicio, fim, novo, marcador, rotulo):
    """Substitui de `inicio` ate antes de `fim` (o fim fica)."""
    if marcador in texto:
        print(f"ja aplicado: {rotulo}")
        return texto
    i = texto.find(inicio)
    if i < 0:
        print(f"ERRO: inicio nao encontrado ({rotulo})")
        sys.exit(1)
    j = texto.find(fim, i)
    if j < 0:
        print(f"ERRO: fim nao encontrado ({rotulo})")
        sys.exit(1)
    print(f"aplicando: {rotulo}")
    return texto[:i] + novo + texto[j:]


def import_apos(texto, linha, ancora, rotulo):
    if linha in texto:
        print(f"ja aplicado: {rotulo}")
        return texto
    if ancora not in texto:
        print(f"ERRO: ancora de import nao encontrada ({rotulo})")
        sys.exit(1)
    print(f"aplicando: {rotulo}")
    return texto.replace(ancora, ancora + "\n" + linha, 1)


def rotas():
    caminho = "core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt"
    arquivo, texto = ler(caminho)
    original = texto
    texto = trocar(
        texto,
        "data class AnimeSourceRoute(val sourceId: Long) : NavKey",
        "data class AnimeSourceRoute(\n"
        "    val sourceId: Long,\n"
        "    val recentes: Boolean = false,\n"
        ") : NavKey",
        "rota da fonte aceita abrir em Recentes",
    )
    salvar(arquivo, original, texto, caminho)

    caminho = "app/src/main/java/mihon/core/navigation/AppNavGraph.kt"
    arquivo, texto = ler(caminho)
    original = texto
    texto = trocar(
        texto,
        "        AnimeSourceScreen(route.sourceId)",
        "        AnimeSourceScreen(route.sourceId, route.recentes)",
        "grafo passa a listagem inicial pra tela da fonte",
    )
    salvar(arquivo, original, texto, caminho)


def tela_da_fonte():
    caminho = ANIME + "AnimeSourceScreen.kt"
    arquivo, texto = ler(caminho)
    original = texto

    imports = [
        (
            "import androidx.compose.foundation.BorderStroke",
            "import androidx.compose.foundation.background",
        ),
        (
            "import androidx.compose.foundation.horizontalScroll",
            "import androidx.compose.foundation.clickable",
        ),
        (
            "import androidx.compose.foundation.layout.size",
            "import androidx.compose.foundation.layout.padding",
        ),
        (
            "import androidx.compose.foundation.lazy.LazyColumn",
            "import androidx.compose.foundation.layout.width",
        ),
        (
            "import androidx.compose.foundation.lazy.rememberLazyListState",
            "import androidx.compose.foundation.lazy.LazyColumn",
        ),
        (
            "import androidx.compose.foundation.text.KeyboardActions",
            "import androidx.compose.foundation.shape.RoundedCornerShape",
        ),
        (
            "import androidx.compose.foundation.text.KeyboardOptions",
            "import androidx.compose.foundation.text.KeyboardActions",
        ),
        (
            "import androidx.compose.material3.FilterChipDefaults",
            "import androidx.compose.material3.FilterChip",
        ),
        (
            "import androidx.compose.material3.Surface",
            "import androidx.compose.material3.RadioButton",
        ),
        (
            "import androidx.compose.ui.focus.FocusRequester",
            "import androidx.compose.ui.draw.clip",
        ),
        (
            "import androidx.compose.ui.focus.focusRequester",
            "import androidx.compose.ui.focus.FocusRequester",
        ),
        (
            "import androidx.compose.ui.graphics.Brush",
            "import androidx.compose.ui.focus.focusRequester",
        ),
        (
            "import androidx.compose.ui.graphics.Color",
            "import androidx.compose.ui.graphics.Brush",
        ),
        (
            "import androidx.compose.ui.graphics.vector.ImageVector",
            "import androidx.compose.ui.graphics.Color",
        ),
        (
            "import androidx.compose.ui.text.input.ImeAction",
            "import androidx.compose.ui.text.font.FontWeight",
        ),
        (
            "import mihon.icons.materialsymbols.automirroredroundedfilled.ViewList",
            "import mihon.icons.materialsymbols.automirroredrounded.ArrowBack",
        ),
        (
            "import mihon.icons.materialsymbols.rounded.Close",
            "import mihon.icons.materialsymbols.automirroredroundedfilled.ViewList",
        ),
        (
            "import mihon.icons.materialsymbols.rounded.Schedule",
            "import mihon.icons.materialsymbols.rounded.Refresh",
        ),
        (
            "import mihon.icons.materialsymbols.roundedfilled.Favorite",
            "import mihon.icons.materialsymbols.rounded.Search",
        ),
        (
            "import mihon.icons.materialsymbols.roundedfilled.ViewModule",
            "import mihon.icons.materialsymbols.roundedfilled.Favorite",
        ),
    ]
    for linha, ancora in imports:
        texto = import_apos(texto, linha, ancora, "import " + linha.rsplit(".", 1)[-1])
    texto = trocar(
        texto,
        "import androidx.compose.foundation.background\n"
        "import androidx.compose.foundation.BorderStroke",
        "import androidx.compose.foundation.BorderStroke\n"
        "import androidx.compose.foundation.background",
        "ordem do import BorderStroke",
    )
    texto = trocar(
        texto,
        "import androidx.compose.foundation.lazy.LazyColumn\n"
        "import androidx.compose.foundation.lazy.rememberLazyListState\n"
        "import androidx.compose.foundation.lazy.grid.GridCells\n"
        "import androidx.compose.foundation.lazy.grid.GridItemSpan\n"
        "import androidx.compose.foundation.lazy.grid.LazyVerticalGrid\n"
        "import androidx.compose.foundation.lazy.grid.items\n"
        "import androidx.compose.foundation.lazy.grid.rememberLazyGridState",
        "import androidx.compose.foundation.lazy.LazyColumn\n"
        "import androidx.compose.foundation.lazy.grid.GridCells\n"
        "import androidx.compose.foundation.lazy.grid.GridItemSpan\n"
        "import androidx.compose.foundation.lazy.grid.LazyVerticalGrid\n"
        "import androidx.compose.foundation.lazy.grid.items\n"
        "import androidx.compose.foundation.lazy.grid.rememberLazyGridState\n"
        "import androidx.compose.foundation.lazy.rememberLazyListState",
        "ordem do import rememberLazyListState",
    )

    texto = trocar(
        texto,
        "fun AnimeSourceScreen(fonteId: Long) {",
        "fun AnimeSourceScreen(fonteId: Long, recentesInicial: Boolean = false) {",
        "tela da fonte recebe a listagem inicial",
    )
    texto = trocar(
        texto,
        "    var listagem by remember { mutableStateOf(ListagemAnime.POPULARES) }",
        "    var listagem by remember {\n"
        "        mutableStateOf(\n"
        "            if (recentesInicial) ListagemAnime.RECENTES else ListagemAnime.POPULARES,\n"
        "        )\n"
        "    }\n"
        "    var mostrarBusca by remember { mutableStateOf(false) }\n"
        "    var modoLista by remember { mutableStateOf(false) }\n"
        "    val focoBusca = remember { FocusRequester() }",
        "estado da busca expansivel e do modo lista",
    )
    texto = trocar(
        texto,
        "    val grade = rememberLazyGridState()",
        "    val grade = rememberLazyGridState()\n"
        "    val lista = rememberLazyListState()",
        "estado da lista pra paginacao",
    )

    # Acoes reutilizadas pelo topo e pelos chips.
    texto = trecho(
        texto,
        "    LaunchedEffect(fonteId) {",
        "    // Paginação ao chegar perto do fim da grade.",
        r'''    fun executarBusca() {
        listagem = ListagemAnime.BUSCA
        carregarPagina(proxima = false)
    }

    fun abrirFiltros() {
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

    LaunchedEffect(mostrarBusca) {
        if (mostrarBusca) focoBusca.requestFocus()
    }

    LaunchedEffect(fonteId) {
        if (carregada == null) {
            AnimeFontes.carregar(context)
            carregada = AnimeFontes.fonte(fonteId)
        }
        // "Recentes" da aba Fontes cai pra Populares se a fonte nao
        // suportar listagem de recentes.
        if (listagem == ListagemAnime.RECENTES &&
            carregada?.fonte?.supportsLatest != true
        ) {
            listagem = ListagemAnime.POPULARES
        }
        if (carregada != null && animes.isEmpty()) carregarPagina(proxima = false)
    }

''',
        "fun executarBusca()",
        "acoes de busca/filtros e abertura em Recentes",
    )

    # Paginacao tambem no modo lista.
    texto = trecho(
        texto,
        "    Column(\n        modifier = Modifier\n            .fillMaxSize()\n            .statusBarsPadding(),",
        "        Row(\n            verticalAlignment = Alignment.CenterVertically,\n"
        "            modifier = Modifier\n"
        "                .fillMaxWidth()\n"
        "                .padding(horizontal = 4.dp, vertical = 4.dp),",
        r'''    LaunchedEffect(lista, temProxima) {
        snapshotFlow {
            val info = lista.layoutInfo
            val ultimo = info.visibleItemsInfo.lastOrNull()?.index ?: 0
            ultimo >= info.totalItemsCount - 4 && info.totalItemsCount > 0
        }.distinctUntilChanged().collect { pertoDoFim ->
            if (pertoDoFim && temProxima && !carregando) carregarPagina(proxima = true)
        }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
    ) {
''',
        "LaunchedEffect(lista, temProxima)",
        "paginacao no modo lista",
    )

    # Topo no padrao da referencia: voltar, nome, busca que expande,
    # grade/lista e atualizar; chips Popular / Recentes / Filtrar.
    texto = trecho(
        texto,
        "        Row(\n            verticalAlignment = Alignment.CenterVertically,\n"
        "            modifier = Modifier\n"
        "                .fillMaxWidth()\n"
        "                .padding(horizontal = 4.dp, vertical = 4.dp),",
        "        when {\n            carregando && animes.isEmpty()",
        r'''        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 4.dp, vertical = 4.dp),
        ) {
            IconButton(onClick = { navigator.pop() }) {
                Icon(
                    imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                    contentDescription = "Voltar",
                )
            }
            Text(
                text = carregada?.nome ?: "Fonte de anime",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
            IconButton(onClick = { mostrarBusca = !mostrarBusca }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Search,
                    contentDescription = if (mostrarBusca) {
                        "Fechar busca"
                    } else {
                        "Buscar nesta fonte"
                    },
                    tint = if (mostrarBusca || listagem == ListagemAnime.BUSCA) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurface
                    },
                )
            }
            IconButton(onClick = { modoLista = !modoLista }) {
                Icon(
                    imageVector = if (modoLista) {
                        MaterialSymbols.RoundedFilled.ViewModule
                    } else {
                        MaterialSymbols.AutoMirroredRoundedFilled.ViewList
                    },
                    contentDescription = if (modoLista) {
                        "Ver em grade"
                    } else {
                        "Ver em lista"
                    },
                )
            }
            IconButton(onClick = { carregarPagina(proxima = false) }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Refresh,
                    contentDescription = "Atualizar",
                )
            }
        }

        if (carregada == null && !carregando) {
            Text(
                text = "Esta fonte não está mais carregada. Volte e abra de novo " +
                    "pela aba Fontes.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(16.dp),
            )
            return@Column
        }

        if (mostrarBusca) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                OutlinedTextField(
                    value = busca,
                    onValueChange = { busca = it },
                    placeholder = { Text("Buscar nesta fonte...") },
                    leadingIcon = {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Search,
                            contentDescription = null,
                        )
                    },
                    trailingIcon = {
                        if (busca.isNotEmpty()) {
                            IconButton(onClick = { busca = "" }) {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Close,
                                    contentDescription = "Limpar busca",
                                )
                            }
                        }
                    },
                    singleLine = true,
                    shape = RoundedCornerShape(50),
                    keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                    keyboardActions = KeyboardActions(onSearch = { executarBusca() }),
                    modifier = Modifier
                        .weight(1f)
                        .focusRequester(focoBusca),
                )
                Spacer(Modifier.width(8.dp))
                Button(onClick = { executarBusca() }) {
                    Text("Buscar")
                }
            }
            Spacer(Modifier.height(8.dp))
        }

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            ChipListagemAnime(
                rotulo = "Popular",
                icone = MaterialSymbols.RoundedFilled.Favorite,
                selecionado = listagem == ListagemAnime.POPULARES,
                onClick = {
                    listagem = ListagemAnime.POPULARES
                    carregarPagina(proxima = false)
                },
            )
            if (carregada?.fonte?.supportsLatest == true) {
                ChipListagemAnime(
                    rotulo = "Recentes",
                    icone = MaterialSymbols.Rounded.Schedule,
                    selecionado = listagem == ListagemAnime.RECENTES,
                    onClick = {
                        listagem = ListagemAnime.RECENTES
                        carregarPagina(proxima = false)
                    },
                )
            }
            ChipListagemAnime(
                rotulo = "Filtrar",
                icone = MaterialSymbols.Rounded.FilterList,
                selecionado = listagem == ListagemAnime.BUSCA,
                onClick = { abrirFiltros() },
            )
        }
        Spacer(Modifier.height(8.dp))

''',
        "ChipListagemAnime(",
        "topo e chips da tela da fonte",
    )

    # Grade/lista de capas.
    texto = trecho(
        texto,
        "            else -> {\n                LazyVerticalGrid(",
        "    if (mostrarFiltros) {",
        r'''            else -> {
                if (modoLista) {
                    LazyColumn(
                        state = lista,
                        contentPadding = PaddingValues(
                            start = 16.dp,
                            end = 16.dp,
                            top = 8.dp,
                            bottom = 24.dp,
                        ),
                        verticalArrangement = Arrangement.spacedBy(10.dp),
                        modifier = Modifier.fillMaxSize(),
                    ) {
                        animes.forEach { anime ->
                            item(key = anime.url) {
                                ItemAnimeLista(anime = anime) {
                                    AnimeFontes.lembrarAnime(fonteId, anime)
                                    navigator.push(AnimeDetailsRoute(fonteId, anime.url))
                                }
                            }
                        }
                        if (carregandoMais) {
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
                    }
                } else {
                    LazyVerticalGrid(
                        columns = GridCells.Adaptive(minSize = 150.dp),
                        state = grade,
                        contentPadding = PaddingValues(
                            start = 16.dp,
                            end = 16.dp,
                            top = 8.dp,
                            bottom = 24.dp,
                        ),
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp),
                        modifier = Modifier.fillMaxSize(),
                    ) {
                        items(animes, key = { it.url }) { anime ->
                            ItemAnimeGrade(anime = anime) {
                                AnimeFontes.lembrarAnime(fonteId, anime)
                                navigator.push(AnimeDetailsRoute(fonteId, anime.url))
                            }
                        }
                        if (carregandoMais) {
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
                    }
                }
            }
        }
    }

''',
        "ItemAnimeLista(anime = anime)",
        "grade e lista de capas da fonte",
    )

    # Item da grade com titulo sobre degrade + item da lista + chip.
    texto = trecho(
        texto,
        "@Composable\nprivate fun ItemAnimeGrade(",
        "/** Um filtro da fonte, nos 8 tipos que a API define. */",
        r'''@Composable
private fun ChipListagemAnime(
    rotulo: String,
    icone: ImageVector,
    selecionado: Boolean,
    onClick: () -> Unit,
) {
    FilterChip(
        selected = selecionado,
        onClick = onClick,
        leadingIcon = {
            Icon(
                imageVector = icone,
                contentDescription = null,
                modifier = Modifier.size(FilterChipDefaults.IconSize),
            )
        },
        label = { Text(rotulo) },
    )
}

/** Capa arredondada com o titulo por cima, sobre degrade. */
@Composable
private fun ItemAnimeGrade(anime: SAnime, onClick: () -> Unit) {
    val degradeTitulo = Brush.verticalGradient(
        colors = listOf(
            Color.Transparent,
            Color.Black.copy(alpha = 0.85f),
        ),
    )
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .aspectRatio(0.68f)
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        val capa = anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize(),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(88.dp)
                .align(Alignment.BottomCenter)
                .background(degradeTitulo),
        )
        Text(
            text = anime.title,
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.Bold,
            color = Color.White,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 10.dp, vertical = 10.dp),
        )
    }
}

/** Mesmo anime em lista: cartao com capa pequena e titulo ao lado. */
@Composable
private fun ItemAnimeLista(anime: SAnime, onClick: () -> Unit) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
            width = 1.dp,
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f),
        ),
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(10.dp),
        ) {
            Box(
                modifier = Modifier
                    .size(width = 56.dp, height = 80.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant),
                contentAlignment = Alignment.Center,
            ) {
                val capa = anime.thumbnail_url
                if (!capa.isNullOrBlank()) {
                    AsyncImage(
                        model = capa,
                        contentDescription = anime.title,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    Text(
                        text = anime.title.take(1).uppercase(),
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Spacer(Modifier.width(12.dp))
            Text(
                text = anime.title,
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold,
                maxLines = 3,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
        }
    }
}

''',
        "degradeTitulo",
        "capa com titulo sobre degrade e item de lista",
    )

    salvar(arquivo, original, texto, caminho)


def fontes_e_extensoes():
    caminho = ANIME + "AnimeBrowseTab.kt"
    arquivo, texto = ler(caminho)
    original = texto

    texto = import_apos(
        texto,
        "import androidx.compose.foundation.BorderStroke",
        "import androidx.compose.foundation.Image",
        "import BorderStroke",
    )
    texto = import_apos(
        texto,
        "import androidx.compose.material3.Surface",
        "import androidx.compose.material3.OutlinedTextField",
        "import Surface",
    )
    texto = trocar(
        texto,
        "import androidx.compose.foundation.Image\n"
        "import androidx.compose.foundation.BorderStroke",
        "import androidx.compose.foundation.BorderStroke\n"
        "import androidx.compose.foundation.Image",
        "ordem do import BorderStroke",
    )

    # "Recentes" na lista de fontes abre a fonte ja nos recentes.
    texto = trecho(
        texto,
        "    fun abrirFonte(fonte: FonteAnime) {",
        "    LaunchedEffect(Unit) {\n        if (!estado.iniciou) estado.atualizar(context, escopo)\n    }\n\n"
        "    // Fase 2b: fontes carregadas de verdade",
        r'''    fun abrirFonte(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            navigator.push(AnimeSourceRoute(id))
        } else {
            estado.atualizar(context, escopo)
        }
    }

    fun abrirFonteRecentes(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            navigator.push(AnimeSourceRoute(id, recentes = true))
        } else {
            estado.atualizar(context, escopo)
        }
    }

''',
        "fun abrirFonteRecentes",
        "abrir fonte direto nos Recentes",
    )
    # Os dois pontos que montam o item (Fixadas e por idioma).
    texto = trocar(
        texto,
        "                                onClick = { abrirFonte(fonte) },\n"
        "                            )\n"
        "                        }\n"
        "                    }\n"
        "                    for ((idioma, doIdioma) in demais) {",
        "                                onClick = { abrirFonte(fonte) },\n"
        "                                onRecentes = { abrirFonteRecentes(fonte) },\n"
        "                            )\n"
        "                        }\n"
        "                    }\n"
        "                    for ((idioma, doIdioma) in demais) {",
        "item fixado recebe Recentes",
    )
    texto = trocar(
        texto,
        "                                onClick = { abrirFonte(fonte) },\n"
        "                            )\n"
        "                        }\n"
        "                    }\n"
        "                }\n"
        "            }\n"
        "        }\n"
        "    }\n"
        "}\n"
        "\n"
        "@Composable\n"
        "private fun ItemFonteAnime(",
        "                                onClick = { abrirFonte(fonte) },\n"
        "                                onRecentes = { abrirFonteRecentes(fonte) },\n"
        "                            )\n"
        "                        }\n"
        "                    }\n"
        "                }\n"
        "            }\n"
        "        }\n"
        "    }\n"
        "}\n"
        "\n"
        "@Composable\n"
        "private fun ItemFonteAnime(",
        "item por idioma recebe Recentes",
    )

    # Espacamento entre cartoes nas duas listas.
    texto = trocar(
        texto,
        "                LazyColumn(\n"
        "                    modifier = Modifier.fillMaxSize(),\n"
        "                    contentPadding = PaddingValues(\n"
        "                        bottom = contentPadding.calculateBottomPadding() + 16.dp,\n"
        "                    ),\n"
        "                ) {\n"
        "                    if (fixadas.isNotEmpty()) {",
        "                LazyColumn(\n"
        "                    modifier = Modifier.fillMaxSize(),\n"
        "                    contentPadding = PaddingValues(\n"
        "                        bottom = contentPadding.calculateBottomPadding() + 16.dp,\n"
        "                    ),\n"
        "                    verticalArrangement = Arrangement.spacedBy(8.dp),\n"
        "                ) {\n"
        "                    if (fixadas.isNotEmpty()) {",
        "espacamento entre cartoes de fontes",
    )
    texto = trocar(
        texto,
        "                LazyColumn(\n"
        "                    modifier = Modifier.fillMaxSize(),\n"
        "                    contentPadding = PaddingValues(\n"
        "                        bottom = contentPadding.calculateBottomPadding() + 16.dp,\n"
        "                    ),\n"
        "                ) {\n"
        "                    if (instaladasVisiveis.isNotEmpty()) {",
        "                LazyColumn(\n"
        "                    modifier = Modifier.fillMaxSize(),\n"
        "                    contentPadding = PaddingValues(\n"
        "                        bottom = contentPadding.calculateBottomPadding() + 16.dp,\n"
        "                    ),\n"
        "                    verticalArrangement = Arrangement.spacedBy(8.dp),\n"
        "                ) {\n"
        "                    if (instaladasVisiveis.isNotEmpty()) {",
        "espacamento entre cartoes de extensoes",
    )

    # Fonte em cartao arredondado, com Recentes e pin.
    texto = trecho(
        texto,
        "@Composable\nprivate fun ItemFonteAnime(",
        "@Composable\nprivate fun AnimeExtensoesContent(",
        r'''@Composable
private fun ItemFonteAnime(
    fonte: FonteAnime,
    fixada: Boolean,
    onFixar: () -> Unit,
    onClick: () -> Unit = {},
    onRecentes: () -> Unit = {},
) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
            width = 1.dp,
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f),
        ),
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconeExtensao(
                nome = fonte.nome,
                iconeUrl = fonte.iconeUrl,
                pacoteInstalado = fonte.pacote,
                redondo = true,
            )
            Spacer(Modifier.width(14.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = fonte.nome,
                    style = MaterialTheme.typography.bodyLarge,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = rotuloIdioma(fonte.idioma),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    if (fonte.adulta) {
                        Spacer(Modifier.width(6.dp))
                        SeloAdultoAnime()
                    }
                }
                if (fonte.erro != null) {
                    Text(
                        text = fonte.erro + " Toque para tentar de novo.",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.error,
                    )
                }
            }
            if (fonte.erro == null) {
                TextButton(onClick = onRecentes) {
                    Text("Recentes")
                }
            }
            IconButton(onClick = onFixar) {
                Icon(
                    imageVector = if (fixada) {
                        MaterialSymbols.RoundedFilled.Keep
                    } else {
                        MaterialSymbols.Rounded.Keep
                    },
                    contentDescription = if (fixada) "Desafixar" else "Fixar",
                    tint = if (fixada) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            }
        }
    }
}

''',
        "onRecentes: () -> Unit",
        "fonte em cartao com Recentes e pin",
    )

    # Extensao em cartao arredondado, logica de atualizar intacta.
    texto = trecho(
        texto,
        "@Composable\nprivate fun ItemExtensaoAnime(",
        "@Composable\nprivate fun RepositoriosAnimeContent(",
        r'''@Composable
private fun ItemExtensaoAnime(estado: AnimeCatalogoState, extensao: ExtensaoAnime) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val versaoInstalada = estado.instaladas[extensao.pacote]
    val temAtualizacao = versaoInstalada != null &&
        compararVersoes(extensao.versao, versaoInstalada) > 0
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
            width = 1.dp,
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f),
        ),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconeExtensao(
                nome = extensao.nome,
                iconeUrl = extensao.iconeUrl,
                pacoteInstalado = if (versaoInstalada != null) extensao.pacote else null,
                redondo = false,
            )
            Spacer(Modifier.width(14.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = extensao.nome,
                    style = MaterialTheme.typography.bodyLarge,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Spacer(Modifier.height(3.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    SeloRepositorio(extensao.seloRepositorio)
                    if (extensao.adulta) {
                        Spacer(Modifier.width(6.dp))
                        SeloAdultoAnime()
                    }
                }
                Spacer(Modifier.height(3.dp))
                Text(
                    text = when {
                        temAtualizacao -> rotuloIdioma(extensao.idioma) +
                            " • instalada " + versaoInstalada +
                            " • nova " + extensao.versao
                        versaoInstalada != null -> rotuloIdioma(extensao.idioma) +
                            " • " + versaoInstalada
                        else -> rotuloIdioma(extensao.idioma) +
                            " • " + extensao.versao
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = if (temAtualizacao) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            }
            extensao.siteUrl?.let { site ->
                IconButton(onClick = { abrirSite(context, site) }) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Public,
                        contentDescription = "Abrir site da fonte",
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            when {
                extensao.pacote in estado.baixando -> {
                    Box(
                        modifier = Modifier.size(48.dp),
                        contentAlignment = Alignment.Center,
                    ) {
                        CircularProgressIndicator(modifier = Modifier.size(24.dp))
                    }
                }
                versaoInstalada != null && !temAtualizacao -> {
                    Box(
                        modifier = Modifier.size(48.dp),
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
                            contentDescription = "Instalada",
                            tint = MaterialTheme.colorScheme.primary,
                        )
                    }
                }
                else -> {
                    IconButton(onClick = { estado.instalar(context, escopo, extensao) }) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Download,
                            contentDescription = if (temAtualizacao) {
                                "Atualizar extensão"
                            } else {
                                "Instalar extensão"
                            },
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        }
    }
}

''',
        "SeloAdultoAnime()\n                    }\n                }\n                Spacer(Modifier.height(3.dp))",
        "extensao em cartao arredondado",
    )

    # Titulo de secao respirando sobre os cartoes + selo 18+ em pill.
    texto = trocar(
        texto,
        "        modifier = Modifier.padding(top = 16.dp, bottom = 4.dp),",
        "        modifier = Modifier.padding(top = 14.dp, bottom = 2.dp),",
        "titulo de secao sobre os cartoes",
    )
    texto = trecho(
        texto,
        "@Composable\nprivate fun Botao18(",
        "/**\n * Ícone da extensão:",
        r'''/** Selo 18+ em pill, no padrao dos selos da referencia. */
@Composable
private fun SeloAdultoAnime() {
    Text(
        text = "18+",
        style = MaterialTheme.typography.labelSmall,
        fontWeight = FontWeight.Black,
        color = MaterialTheme.colorScheme.onErrorContainer,
        modifier = Modifier
            .background(
                color = MaterialTheme.colorScheme.errorContainer,
                shape = RoundedCornerShape(8.dp),
            )
            .padding(horizontal = 7.dp, vertical = 2.dp),
    )
}

@Composable
private fun Botao18(ativo: Boolean, onClick: () -> Unit) {
    OutlinedButton(
        onClick = onClick,
        shape = RoundedCornerShape(12.dp),
        colors = ButtonDefaults.outlinedButtonColors(
            containerColor = if (ativo) {
                MaterialTheme.colorScheme.errorContainer
            } else {
                Color.Transparent
            },
        ),
    ) {
        Text(
            text = "18+",
            fontWeight = FontWeight.Bold,
            color = if (ativo) {
                MaterialTheme.colorScheme.onErrorContainer
            } else {
                MaterialTheme.colorScheme.onSurface
            },
        )
    }
}

''',
        "private fun SeloAdultoAnime()",
        "selo 18+ em pill",
    )

    salvar(arquivo, original, texto, caminho)


def detalhes():
    caminho = ANIME + "AnimeDetailsScreen.kt"
    arquivo, texto = ler(caminho)
    original = texto

    texto = import_apos(
        texto,
        "import androidx.compose.foundation.BorderStroke",
        "import androidx.compose.foundation.background",
        "import BorderStroke",
    )
    texto = import_apos(
        texto,
        "import androidx.compose.foundation.layout.FlowRow",
        "import androidx.compose.foundation.layout.Column",
        "import FlowRow",
    )
    texto = import_apos(
        texto,
        "import androidx.compose.foundation.shape.CircleShape",
        "import androidx.compose.foundation.rememberScrollState",
        "import CircleShape",
    )
    texto = import_apos(
        texto,
        "import androidx.compose.material3.Surface",
        "import androidx.compose.material3.ModalBottomSheet",
        "import Surface",
    )
    texto = trocar(
        texto,
        "import androidx.compose.foundation.background\n"
        "import androidx.compose.foundation.BorderStroke",
        "import androidx.compose.foundation.BorderStroke\n"
        "import androidx.compose.foundation.background",
        "ordem do import BorderStroke",
    )

    # Cabecalho em cartao: capa maior, status/fonte e generos em selos.
    texto = trecho(
        texto,
        "@Composable\nprivate fun CabecalhoAnime(",
        "@Composable\nprivate fun CapaMiniatura(",
        r'''@Composable
private fun CabecalhoAnime(anime: SAnime?, nomeFonte: String) {
    if (anime == null) return
    Surface(
        shape = RoundedCornerShape(20.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
            width = 1.dp,
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f),
        ),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Row(modifier = Modifier.fillMaxWidth()) {
                Box(
                    modifier = Modifier
                        .width(124.dp)
                        .aspectRatio(0.68f)
                        .clip(RoundedCornerShape(16.dp))
                        .background(MaterialTheme.colorScheme.surfaceVariant),
                    contentAlignment = Alignment.Center,
                ) {
                    val capa = anime.thumbnail_url
                    if (!capa.isNullOrBlank()) {
                        AsyncImage(
                            model = capa,
                            contentDescription = anime.title,
                            contentScale = ContentScale.Crop,
                            modifier = Modifier.fillMaxSize(),
                        )
                    } else {
                        Text(
                            text = anime.title.take(1).uppercase(),
                            style = MaterialTheme.typography.headlineLarge,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
                Spacer(Modifier.width(16.dp))
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = anime.title,
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                    )
                    val autor = listOfNotNull(
                        anime.author?.takeIf { it.isNotBlank() },
                        anime.artist?.takeIf { it.isNotBlank() && it != anime.author },
                    ).joinToString(", ")
                    if (autor.isNotBlank()) {
                        Spacer(Modifier.height(4.dp))
                        Text(
                            text = autor,
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    val selos = listOf(
                        rotuloStatus(anime.status),
                        nomeFonte,
                    ).filter { it.isNotBlank() }
                    if (selos.isNotEmpty()) {
                        Spacer(Modifier.height(10.dp))
                        FlowRow(
                            horizontalArrangement = Arrangement.spacedBy(6.dp),
                            verticalArrangement = Arrangement.spacedBy(6.dp),
                        ) {
                            selos.forEach { selo ->
                                Text(
                                    text = selo,
                                    style = MaterialTheme.typography.labelMedium,
                                    fontWeight = FontWeight.SemiBold,
                                    color = MaterialTheme.colorScheme.onPrimaryContainer,
                                    modifier = Modifier
                                        .background(
                                            color = MaterialTheme.colorScheme
                                                .primaryContainer,
                                            shape = RoundedCornerShape(50),
                                        )
                                        .padding(horizontal = 10.dp, vertical = 4.dp),
                                )
                            }
                        }
                    }
                    val generos = anime.getGenres().orEmpty()
                    if (generos.isNotEmpty()) {
                        Spacer(Modifier.height(10.dp))
                        FlowRow(
                            horizontalArrangement = Arrangement.spacedBy(6.dp),
                            verticalArrangement = Arrangement.spacedBy(6.dp),
                        ) {
                            generos.forEach { genero ->
                                Text(
                                    text = genero,
                                    style = MaterialTheme.typography.labelMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    modifier = Modifier
                                        .background(
                                            color = MaterialTheme.colorScheme
                                                .surfaceContainerHighest,
                                            shape = RoundedCornerShape(50),
                                        )
                                        .padding(horizontal = 10.dp, vertical = 4.dp),
                                )
                            }
                        }
                    }
                }
            }
            val descricao = anime.description?.takeIf { it.isNotBlank() }
            if (descricao != null) {
                var expandida by remember(anime.url) { mutableStateOf(false) }
                Spacer(Modifier.height(14.dp))
                Text(
                    text = descricao,
                    style = MaterialTheme.typography.bodyMedium,
                    maxLines = if (expandida) Int.MAX_VALUE else 4,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.clickable { expandida = !expandida },
                )
            }
        }
    }
}

''',
        "val selos = listOf(",
        "cabecalho dos detalhes em cartao",
    )

    # Episodio em cartao, com play em circulo.
    texto = trecho(
        texto,
        "@Composable\nprivate fun ItemEpisodio(",
        "private fun rotuloStatus(",
        r'''@Composable
private fun ItemEpisodio(episodio: SEpisode, onClick: () -> Unit) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
            width = 1.dp,
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f),
        ),
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(12.dp),
        ) {
            val miniatura = episodio.preview_url
            Box(
                modifier = Modifier
                    .size(width = 104.dp, height = 60.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant),
                contentAlignment = Alignment.Center,
            ) {
                if (!miniatura.isNullOrBlank()) {
                    AsyncImage(
                        model = miniatura,
                        contentDescription = episodio.name,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    Icon(
                        imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Spacer(Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = episodio.name.ifBlank {
                        if (episodio.episode_number > 0) {
                            "Episódio " + formatarNumero(episodio.episode_number)
                        } else {
                            "Episódio"
                        }
                    },
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                val detalhes = listOfNotNull(
                    episodio.date_upload.takeIf { it > 0 }?.let { formatarData(it) },
                    episodio.scanlator?.takeIf { it.isNotBlank() },
                    if (episodio.fillermark) "filler" else null,
                )
                if (detalhes.isNotEmpty()) {
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = detalhes.joinToString(" • "),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                val resumo = episodio.summary?.takeIf { it.isNotBlank() }
                if (resumo != null) {
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = resumo,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
            Spacer(Modifier.width(10.dp))
            Box(
                modifier = Modifier
                    .size(40.dp)
                    .clip(CircleShape)
                    .background(MaterialTheme.colorScheme.primaryContainer),
                contentAlignment = Alignment.Center,
            ) {
                Icon(
                    imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                    contentDescription = "Assistir",
                    tint = MaterialTheme.colorScheme.onPrimaryContainer,
                )
            }
        }
    }
}

''',
        ".size(40.dp)",
        "episodio em cartao com play em circulo",
    )

    texto = trocar(
        texto,
        "                    contentPadding = "
        "androidx.compose.foundation.layout.PaddingValues(16.dp),\n"
        "                ) {",
        "                    contentPadding = "
        "androidx.compose.foundation.layout.PaddingValues(16.dp),\n"
        "                    verticalArrangement = Arrangement.spacedBy(8.dp),\n"
        "                ) {",
        "espacamento entre cartoes de episodio",
    )

    salvar(arquivo, original, texto, caminho)


def readme():
    caminho = "README.md"
    arquivo, texto = ler(caminho)
    original = texto
    texto = trocar(
        texto,
        "inclusive o visual das telas de fontes, extensões e repositórios de anime",
        "inclusive o visual das telas de fontes, extensões, repositórios, "
        "da fonte aberta e dos detalhes de anime",
        "credito do layout adaptado no README",
    )
    salvar(arquivo, original, texto, caminho)


def main():
    rotas()
    tela_da_fonte()
    fontes_e_extensoes()
    detalhes()
    readme()
    print("Pacote de layout de animes aplicado.")


if __name__ == "__main__":
    main()
