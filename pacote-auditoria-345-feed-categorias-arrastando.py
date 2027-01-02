# Pacote 345 - Feed por categorias,
# arrastando pra reordenar.
#
# "Pronto" dele de 2027-01-02 01:25,
# continuando a fila registrada do
# AniZen (pacote 339): primeira fatia
# do resto do Navegar, Feed por
# categorias arrastando.
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen,
# LICENSE Apache 2.0, adaptar com
# credito): la o Feed tem categorias
# em abas (Global e as criadas pela
# pessoa), tela de gerenciar com
# criar, renomear e excluir categoria,
# mover a busca salva pra outra
# categoria e reordenar arrastando
# pela alca (sh.calvin.reorderable,
# biblioteca que o INKVERSE ja usa
# em categorias e na fila de
# downloads).
#
# Aqui o Feed de buscas salvas (339)
# era uma lista unica, sem categoria
# e sem reordenar: a ordem era a de
# salvar e nao mudava. Entrou, no
# mesmo desenho e guardado no mesmo
# JSON das buscas salvas, sem tabela
# nova: categoria em cada busca salva
# (vazia = Geral, busca antiga cai
# nela sem perder nada), chips Todas,
# Geral e as categorias criadas,
# mover pra categoria pelo menu da
# busca (com criar categoria nova no
# mesmo dialogo), renomear e excluir
# categoria (excluir nao apaga busca
# nenhuma, elas voltam pra Geral) e
# arrastar pela alca no cabecalho do
# grupo pra reordenar dentro da
# categoria aberta, com a ordem
# guardada. O lado manga nao tem Feed
# de buscas salvas e nao muda.
# Backup: a categoria ainda nao vai
# no arquivo de backup, entao busca
# restaurada volta pra Geral; entra
# em fatia propria se ele pedir.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 344\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 344 ainda nao aplicado; abortando sem escrever.")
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


FEED = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeFeed.kt"
)

# 1) Imports: chip de categoria, estado
#    da lista, alca de arrastar e a
#    biblioteca de reordenar que o app
#    ja usa.
editar(
    FEED,
    "import androidx.compose.foundation.lazy.items\n",
    "import androidx.compose.foundation.lazy.items\n"
    "import androidx.compose.foundation.lazy.rememberLazyListState\n",
)
editar(
    FEED,
    "import androidx.compose.material3.DropdownMenuItem\n",
    "import androidx.compose.material3.DropdownMenuItem\n"
    "import androidx.compose.material3.FilterChip\n",
)
editar(
    FEED,
    "import mihon.icons.materialsymbols.rounded.Delete\n",
    "import mihon.icons.materialsymbols.rounded.Delete\n"
    "import mihon.icons.materialsymbols.rounded.DragHandle\n",
)
editar(
    FEED,
    "import org.json.JSONObject\n",
    "import org.json.JSONObject\n"
    "import sh.calvin.reorderable.ReorderableItem\n"
    "import sh.calvin.reorderable.rememberReorderableLazyListState\n",
)

# 2) Categoria na busca salva: vazia e
#    a Geral, igual a Global do AniZen,
#    e busca antiga sem o campo cai
#    nela sem perder nada.
editar(
    FEED,
    """    // Filtros serializados (so no modo "busca"); vazio =
    // sem filtro salvo, busca so pelo termo.
    val filtrosJson: String,
)
""",
    """    // Filtros serializados (so no modo "busca"); vazio =
    // sem filtro salvo, busca so pelo termo.
    val filtrosJson: String,
    // INKVERSE pacote 345: categoria do Feed, igual ao
    // AniZen. Vazia e a Geral; busca salva antiga, sem
    // o campo, cai nela.
    val categoria: String = "",
)
""",
)
editar(
    FEED,
    "    private const val MAXIMO_NOME = 80\n",
    "    private const val MAXIMO_NOME = 80\n"
    "    private const val MAXIMO_CATEGORIA = 40\n",
)
editar(
    FEED,
    """                    filtrosJson = objeto.optString("filtros")
                        .take(MAXIMO_FILTROS_JSON),
                )
""",
    """                    filtrosJson = objeto.optString("filtros")
                        .take(MAXIMO_FILTROS_JSON),
                    categoria = objeto.optString("categoria")
                        .trim().take(MAXIMO_CATEGORIA),
                )
""",
)
editar(
    FEED,
    """                    .put("filtros", salva.filtrosJson.take(MAXIMO_FILTROS_JSON)),
            )
""",
    """                    .put("filtros", salva.filtrosJson.take(MAXIMO_FILTROS_JSON))
                    .put(
                        "categoria",
                        salva.categoria.trim().take(MAXIMO_CATEGORIA),
                    ),
            )
""",
)

# 3) Mover, renomear, excluir categoria
#    e guardar a ordem do arrastar.
#    Excluir categoria nao apaga busca:
#    elas voltam pra Geral.
editar(
    FEED,
    """    fun excluir(context: Context, id: String) {
        guardar(context, carregar(context).filter { it.id != id })
    }
""",
    """    fun excluir(context: Context, id: String) {
        guardar(context, carregar(context).filter { it.id != id })
    }

    // INKVERSE pacote 345: categorias do Feed igual ao
    // AniZen, no mesmo JSON das buscas salvas.
    fun moverParaCategoria(
        context: Context,
        id: String,
        categoria: String,
    ) {
        val destino = categoria.trim().take(MAXIMO_CATEGORIA)
        guardar(
            context,
            carregar(context).map { salva ->
                if (salva.id == id) {
                    salva.copy(categoria = destino)
                } else {
                    salva
                }
            },
        )
    }

    fun renomearCategoria(
        context: Context,
        antiga: String,
        nova: String,
    ) {
        val destino = nova.trim().take(MAXIMO_CATEGORIA)
        if (antiga.isBlank() || destino.isBlank()) return
        guardar(
            context,
            carregar(context).map { salva ->
                if (salva.categoria == antiga) {
                    salva.copy(categoria = destino)
                } else {
                    salva
                }
            },
        )
    }

    // Excluir a categoria nao apaga busca nenhuma: as
    // buscas dela voltam pra Geral.
    fun excluirCategoria(context: Context, categoria: String) {
        if (categoria.isBlank()) return
        guardar(
            context,
            carregar(context).map { salva ->
                if (salva.categoria == categoria) {
                    salva.copy(categoria = "")
                } else {
                    salva
                }
            },
        )
    }

    // Guarda a ordem nova das buscas visiveis da
    // categoria aberta, sem mexer na posicao das
    // buscas das outras categorias.
    fun reordenar(context: Context, idsVisiveisOrdenados: List<String>) {
        val fila = ArrayDeque(idsVisiveisOrdenados)
        val visiveis = idsVisiveisOrdenados.toSet()
        val atuais = carregar(context)
        val porId = atuais.associateBy { it.id }
        guardar(
            context,
            atuais.map { salva ->
                if (salva.id in visiveis) {
                    porId[fila.removeFirst()] ?: salva
                } else {
                    salva
                }
            },
        )
    }
""",
)

# 4) Estado da categoria aberta e dos
#    dialogos de categoria.
editar(
    FEED,
    """    var renomeando by remember { mutableStateOf<BuscaSalvaFeed?>(null) }
    var excluindo by remember { mutableStateOf<BuscaSalvaFeed?>(null) }
""",
    """    var renomeando by remember { mutableStateOf<BuscaSalvaFeed?>(null) }
    var excluindo by remember { mutableStateOf<BuscaSalvaFeed?>(null) }
    // INKVERSE pacote 345: categoria aberta no Feed.
    // Nulo e Todas; vazio e a Geral.
    var categoriaSelecionada by remember {
        mutableStateOf<String?>(null)
    }
    var movendo by remember { mutableStateOf<BuscaSalvaFeed?>(null) }
    var renomeandoCategoria by remember {
        mutableStateOf<String?>(null)
    }
    var excluindoCategoria by remember {
        mutableStateOf<String?>(null)
    }
""",
)
editar(
    FEED,
    """    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp),
    ) {
""",
    """    // INKVERSE pacote 345: categorias na ordem em que
    // foram criadas, igual as abas do AniZen.
    val categoriasFeed = buscas.map { it.categoria }
        .filter { it.isNotBlank() }
        .distinct()
    val buscasVisiveis = when (val aberta = categoriaSelecionada) {
        null -> buscas
        else -> buscas.filter { it.categoria == aberta }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp),
    ) {
""",
)

# 5) Chips das categorias e a contagem
#    so da categoria aberta.
editar(
    FEED,
    """        } else {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    text = buscas.size.toString() +
""",
    """        } else {
            if (categoriasFeed.isNotEmpty()) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    LazyRow(
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier.weight(1f),
                    ) {
                        item(key = "feed-todas") {
                            FilterChip(
                                selected = categoriaSelecionada == null,
                                onClick = { categoriaSelecionada = null },
                                label = {
                                    Text(stringResource(MR.strings.ink_todas))
                                },
                            )
                        }
                        item(key = "feed-geral") {
                            FilterChip(
                                selected = categoriaSelecionada == "",
                                onClick = { categoriaSelecionada = "" },
                                label = {
                                    Text(
                                        stringResource(
                                            MR.strings.ink_feed_geral,
                                        ),
                                    )
                                },
                            )
                        }
                        items(categoriasFeed, key = { it }) { categoria ->
                            FilterChip(
                                selected = categoriaSelecionada == categoria,
                                onClick = {
                                    categoriaSelecionada = categoria
                                },
                                label = { Text(categoria) },
                            )
                        }
                    }
                    val aberta = categoriaSelecionada
                    if (!aberta.isNullOrBlank()) {
                        IconButton(
                            onClick = { renomeandoCategoria = aberta },
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Edit,
                                contentDescription = stringResource(
                                    MR.strings.action_rename_category,
                                ),
                            )
                        }
                        IconButton(
                            onClick = { excluindoCategoria = aberta },
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Delete,
                                contentDescription = stringResource(
                                    MR.strings.ink_excluir_categoria,
                                ),
                            )
                        }
                    }
                }
            }
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    text = buscasVisiveis.size.toString() +
""",
)

# 6) Lista arrastando pela alca, igual
#    ao gerenciar do AniZen: reordenar
#    guarda a ordem na hora.
editar(
    FEED,
    """            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(
                    bottom = contentPadding.calculateBottomPadding() + 16.dp,
                ),
            ) {
                items(buscas, key = { it.id }) { salva ->
                    val fonte = fonteDe(salva)
                    GrupoFeed(
""",
    """            val estadoListaFeed = rememberLazyListState()
            val estadoArrastarFeed = rememberReorderableLazyListState(
                estadoListaFeed,
            ) { de, para ->
                val deIndice = buscasVisiveis.indexOfFirst {
                    it.id == de.key
                }
                val paraIndice = buscasVisiveis.indexOfFirst {
                    it.id == para.key
                }
                if (deIndice != -1 && paraIndice != -1) {
                    val visiveis = buscasVisiveis.toMutableList()
                    visiveis.add(paraIndice, visiveis.removeAt(deIndice))
                    val fila = ArrayDeque(visiveis)
                    val idsVisiveis = visiveis.map { it.id }.toSet()
                    buscas = buscas.map { salva ->
                        if (salva.id in idsVisiveis) {
                            fila.removeFirst()
                        } else {
                            salva
                        }
                    }
                    AnimeFeed.reordenar(
                        context,
                        visiveis.map { it.id },
                    )
                }
            }
            LazyColumn(
                state = estadoListaFeed,
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(
                    bottom = contentPadding.calculateBottomPadding() + 16.dp,
                ),
            ) {
                if (buscasVisiveis.isEmpty()) {
                    item(key = "feed-categoria-vazia") {
                        Text(
                            text = stringResource(
                                MR.strings.ink_feed_categoria_vazia,
                            ),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                            modifier = Modifier.padding(top = 16.dp),
                        )
                    }
                }
                items(buscasVisiveis, key = { it.id }) { salva ->
                    val fonte = fonteDe(salva)
                    ReorderableItem(
                        state = estadoArrastarFeed,
                        key = salva.id,
                    ) {
                    GrupoFeed(
                        arrastar = Modifier.draggableHandle(),
                        onMoverCategoria = { movendo = salva },
""",
)
editar(
    FEED,
    """                        onAbrirAnime = { anime ->
                            AnimeFontes.lembrarAnime(salva.fonteId, anime)
                            navigator.push(
                                AnimeDetailsRoute(salva.fonteId, anime.url),
                            )
                        },
                    )
                }
            }
        }
    }
""",
    """                        onAbrirAnime = { anime ->
                            AnimeFontes.lembrarAnime(salva.fonteId, anime)
                            navigator.push(
                                AnimeDetailsRoute(salva.fonteId, anime.url),
                            )
                        },
                    )
                    }
                }
            }
        }
    }
""",
)

# 7) Dialogos de mover, renomear e
#    excluir categoria.
editar(
    FEED,
    """            dismissButton = {
                TextButton(onClick = { excluindo = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
}

// Uma pagina da busca salva na fonte dela, igual a tela da
""",
    """            dismissButton = {
                TextButton(onClick = { excluindo = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    // INKVERSE pacote 345: mover a busca salva pra
    // outra categoria, com criar categoria nova no
    // mesmo dialogo, igual ao AniZen.
    movendo?.let { salva ->
        var nomeNovaCategoria by remember(salva.id) {
            mutableStateOf("")
        }
        AlertDialog(
            onDismissRequest = { movendo = null },
            title = {
                Text(stringResource(MR.strings.ink_feed_mover_categoria))
            },
            text = {
                Column {
                    TextButton(
                        onClick = {
                            AnimeFeed.moverParaCategoria(
                                context,
                                salva.id,
                                "",
                            )
                            buscas = AnimeFeed.carregar(context)
                            movendo = null
                        },
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Text(stringResource(MR.strings.ink_feed_geral))
                    }
                    categoriasFeed.forEach { categoria ->
                        TextButton(
                            onClick = {
                                AnimeFeed.moverParaCategoria(
                                    context,
                                    salva.id,
                                    categoria,
                                )
                                buscas = AnimeFeed.carregar(context)
                                movendo = null
                            },
                            modifier = Modifier.fillMaxWidth(),
                        ) {
                            Text(categoria)
                        }
                    }
                    Spacer(Modifier.height(12.dp))
                    OutlinedTextField(
                        value = nomeNovaCategoria,
                        onValueChange = { nomeNovaCategoria = it },
                        label = {
                            Text(
                                stringResource(
                                    MR.strings.ink_feed_nova_categoria,
                                ),
                            )
                        },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        val destino = nomeNovaCategoria.trim().take(40)
                        AnimeFeed.moverParaCategoria(
                            context,
                            salva.id,
                            destino,
                        )
                        buscas = AnimeFeed.carregar(context)
                        categoriaSelecionada = destino
                        movendo = null
                    },
                    enabled = nomeNovaCategoria.isNotBlank(),
                ) {
                    Text(stringResource(MR.strings.ink_salvar))
                }
            },
            dismissButton = {
                TextButton(onClick = { movendo = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    renomeandoCategoria?.let { categoria ->
        DialogoNomeBuscaFeed(
            titulo = stringResource(MR.strings.action_rename_category),
            nomeInicial = categoria,
            textoConfirmar = stringResource(MR.strings.ink_salvar),
            descricao = null,
            rotulo = stringResource(MR.strings.ink_feed_nome_categoria),
            onSalvar = { novoNome ->
                AnimeFeed.renomearCategoria(
                    context,
                    categoria,
                    novoNome,
                )
                buscas = AnimeFeed.carregar(context)
                categoriaSelecionada = novoNome.trim().take(40)
                renomeandoCategoria = null
            },
            onFechar = { renomeandoCategoria = null },
        )
    }

    excluindoCategoria?.let { categoria ->
        AlertDialog(
            onDismissRequest = { excluindoCategoria = null },
            title = {
                Text(stringResource(MR.strings.ink_excluir_categoria))
            },
            text = {
                Text(
                    stringResource(
                        MR.strings.ink_feed_excluir_categoria_texto,
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        AnimeFeed.excluirCategoria(context, categoria)
                        buscas = AnimeFeed.carregar(context)
                        categoriaSelecionada = null
                        excluindoCategoria = null
                    },
                ) {
                    Text(stringResource(MR.strings.ink_excluir))
                }
            },
            dismissButton = {
                TextButton(onClick = { excluindoCategoria = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
}

// Uma pagina da busca salva na fonte dela, igual a tela da
""",
)

# 8) Grupo com alca de arrastar e mover
#    pra categoria no menu.
editar(
    FEED,
    """@Composable
private fun GrupoFeed(
    salva: BuscaSalvaFeed,
""",
    """@Composable
private fun GrupoFeed(
    arrastar: Modifier,
    onMoverCategoria: () -> Unit,
    salva: BuscaSalvaFeed,
""",
)
editar(
    FEED,
    """            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = salva.nome,
""",
    """            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.DragHandle,
                contentDescription = stringResource(
                    MR.strings.ink_feed_arrastar_busca,
                ),
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = arrastar.padding(end = 8.dp),
            )
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = salva.nome,
""",
)
editar(
    FEED,
    """                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_excluir_do_feed)) },
""",
    """                    DropdownMenuItem(
                        text = {
                            Text(
                                stringResource(
                                    MR.strings.ink_feed_mover_categoria,
                                ),
                            )
                        },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.BookmarkAdd,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuAberto = false
                            onMoverCategoria()
                        },
                    )
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_excluir_do_feed)) },
""",
)

# 9) Rotulo do dialogo de nome tambem
#    serve pra categoria.
editar(
    FEED,
    """fun DialogoNomeBuscaFeed(
    titulo: String,
    nomeInicial: String,
    textoConfirmar: String,
    descricao: String?,
    onSalvar: (String) -> Unit,
    onFechar: () -> Unit,
) {
""",
    """fun DialogoNomeBuscaFeed(
    titulo: String,
    nomeInicial: String,
    textoConfirmar: String,
    descricao: String?,
    onSalvar: (String) -> Unit,
    onFechar: () -> Unit,
    rotulo: String? = null,
) {
""",
)
editar(
    FEED,
    "                    label = { Text(stringResource(MR.strings.ink_nome_no_feed)) },\n",
    "                    label = {\n"
    "                        Text(\n"
    "                            rotulo\n"
    "                                ?: stringResource(MR.strings.ink_nome_no_feed),\n"
    "                        )\n"
    "                    },\n",
)

# 10) Textos novos nos tres idiomas.
TEXTOS = {
    "i18n/src/commonMain/moko-resources/base/strings.xml": (
        '    <string name="ink_feed_cheio">The Feed is full. Remove a saved search to add another one.</string>\n',
        '    <string name="ink_feed_geral">General</string>\n'
        '    <string name="ink_feed_mover_categoria">Move to category</string>\n'
        '    <string name="ink_feed_nova_categoria">New category</string>\n'
        '    <string name="ink_feed_nome_categoria">Category name</string>\n'
        '    <string name="ink_feed_categoria_vazia">No saved search in this category yet.</string>\n'
        '    <string name="ink_feed_excluir_categoria_texto">The category is removed and its saved searches go back to General. No search is deleted.</string>\n'
        '    <string name="ink_feed_arrastar_busca">Drag to reorder</string>\n',
    ),
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": (
        '    <string name="ink_feed_cheio">O Feed está cheio. Exclua uma busca salva pra adicionar outra.</string>\n',
        '    <string name="ink_feed_geral">Geral</string>\n'
        '    <string name="ink_feed_mover_categoria">Mover pra categoria</string>\n'
        '    <string name="ink_feed_nova_categoria">Nova categoria</string>\n'
        '    <string name="ink_feed_nome_categoria">Nome da categoria</string>\n'
        '    <string name="ink_feed_categoria_vazia">Nenhuma busca salva nesta categoria ainda.</string>\n'
        '    <string name="ink_feed_excluir_categoria_texto">A categoria sai e as buscas salvas dela voltam pra Geral. Nenhuma busca é apagada.</string>\n'
        '    <string name="ink_feed_arrastar_busca">Arrastar pra reordenar</string>\n',
    ),
    "i18n/src/commonMain/moko-resources/pt/strings.xml": (
        '    <string name="ink_feed_cheio">O Feed está cheio. Exclua uma pesquisa guardada para adicionar outra.</string>\n',
        '    <string name="ink_feed_geral">Geral</string>\n'
        '    <string name="ink_feed_mover_categoria">Mover para categoria</string>\n'
        '    <string name="ink_feed_nova_categoria">Nova categoria</string>\n'
        '    <string name="ink_feed_nome_categoria">Nome da categoria</string>\n'
        '    <string name="ink_feed_categoria_vazia">Nenhuma pesquisa guardada nesta categoria ainda.</string>\n'
        '    <string name="ink_feed_excluir_categoria_texto">A categoria sai e as pesquisas guardadas dela voltam para a Geral. Nenhuma pesquisa é apagada.</string>\n'
        '    <string name="ink_feed_arrastar_busca">Arrastar para reordenar</string>\n',
    ),
}
for caminho, (ancora, novos) in TEXTOS.items():
    editar(caminho, ancora, ancora + novos)

# 11) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-FEED-CATEGORIAS-345.md"
doc.parent.mkdir(parents=True, exist_ok=True)
if not doc.exists():
    doc.write_text(
        "# Feed por categorias, arrastando (345)\n"
        "\n"
        "Proximo dele de 2027-01-02, continuando a fila\n"
        "registrada do AniZen (339): Feed por categorias\n"
        "arrastando. AniZen conferido no repositorio\n"
        "(Apache 2.0, adaptar com credito): categorias\n"
        "em abas com a Global, gerenciar com criar,\n"
        "renomear e excluir, mover a busca salva pra\n"
        "outra categoria e reordenar arrastando pela\n"
        "alca (sh.calvin.reorderable, ja usada aqui).\n"
        "\n"
        "Aqui o Feed era lista unica, sem categoria e\n"
        "sem reordenar. Agora: categoria em cada busca\n"
        "salva no mesmo JSON (vazia = Geral, busca\n"
        "antiga cai nela), chips Todas, Geral e as\n"
        "criadas, mover pelo menu da busca com criar\n"
        "categoria nova no mesmo dialogo, renomear e\n"
        "excluir categoria sem apagar busca nenhuma\n"
        "(voltam pra Geral) e arrastar pela alca no\n"
        "cabecalho do grupo, com a ordem guardada e\n"
        "sem mexer nas outras categorias. Manga nao\n"
        "tem Feed de buscas salvas e nao muda.\n"
        "Backup ainda nao leva a categoria: busca\n"
        "restaurada volta pra Geral.\n"
        "\n"
        "Fila do AniZen que ainda falta: capa larga\n"
        "panorama e favoritar em lote na busca global;\n"
        "player com filtros de imagem, Anime4K\n"
        "adaptativo, volume 200%, proporcao\n"
        "personalizada e botoes configuraveis;\n"
        "downloads com gerenciador externo, espaco\n"
        "antes, legenda junto e pre-carregar o\n"
        "proximo; container por aba e vidro fosco;\n"
        "estatisticas de habito, exportar diagnostico\n"
        "e distribuicao de notas.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 345" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 345\n"
        "- Feed por categorias, arrastando pra\n"
        "  reordenar, proximo dele de 2027-01-02\n"
        "  continuando a fila registrada do AniZen\n"
        "  (339). AniZen conferido (Apache 2.0,\n"
        "  credito): categorias em abas com a\n"
        "  Global, criar, renomear e excluir,\n"
        "  mover a busca salva e reordenar\n"
        "  arrastando pela alca. Aqui o Feed era\n"
        "  lista unica, sem categoria e sem\n"
        "  reordenar. Entrou: categoria em cada\n"
        "  busca salva no mesmo JSON (vazia =\n"
        "  Geral, antiga cai nela), chips Todas,\n"
        "  Geral e as criadas, mover pelo menu\n"
        "  com criar categoria nova no dialogo,\n"
        "  renomear e excluir categoria sem\n"
        "  apagar busca (voltam pra Geral) e\n"
        "  arrastar pela alca com a ordem\n"
        "  guardada. Textos novos nos tres\n"
        "  idiomas. Manga sem Feed de buscas\n"
        "  salvas, nao muda. Backup ainda nao\n"
        "  leva a categoria.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O Feed agora tem categorias"
if guarda not in texto:
    item = (
        "- " + guarda + ", igual a organizar em pastas: "
        "crie categorias pras suas buscas salvas, mova cada "
        "busca pra categoria que quiser pelo menu dela e "
        "arraste pela alça pra deixar na ordem que preferir. "
        "Excluir uma categoria não apaga busca nenhuma.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The Feed now has categories" not in texto:
    item = (
        "- The Feed now has categories, like organizing into "
        "folders: create categories for your saved searches, "
        "move each search to the category you want from its "
        "menu and drag by the handle to keep the order you "
        "prefer. Deleting a category deletes no search.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 345 aplicado.")
