#!/usr/bin/env python3
# INKVERSE pacote 199 - paridade manga x anime (leva 7):
# extensoes de anime igual as do manga: secao de
# atualizacoes pendentes com Atualizar tudo (so mesma
# assinatura; conflito fica fora da fila), selo de
# contagem na aba Extensoes guardado no aparelho,
# pull-to-refresh, busca rica (nome, pacote, loja,
# idioma, fonte, site, id, varias consultas separadas
# por virgula), segurar pra desinstalar (instalada) ou
# instalar (disponivel) e lojas de anime nas
# Configuracoes com contagem e confirmacao ao excluir.
# Exige a secao do pacote 198 no CHANGELOG; antes dele
# aborta sem escrever nada. Idempotente e convergente
# de estado parcial. Sem migracao, sem apagar dado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()

BROWSE = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt"
FONTES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFontesTab.kt"
EXT = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt"
LOJAS = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeLojasTab.kt"
ROTAS = "core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt"
GRAFO = "app/src/main/java/mihon/core/navigation/AppNavGraph.kt"
CONFIG = (
    "app/src/main/java/eu/kanade/presentation/more/settings/"
    "screen/SettingsBrowseScreen.kt"
)
BASE = "i18n/src/commonMain/moko-resources/base/strings.xml"
PTBR = "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml"
PT = "i18n/src/commonMain/moko-resources/pt/strings.xml"

EDICOES = [
    # --- AnimeBrowseTab: estado, contagem, fila ---
    (
        BROWSE,
        "import androidx.compose.runtime.Composable\n",
        "import androidx.compose.runtime.Composable\n"
        "import androidx.compose.runtime.LaunchedEffect\n",
    ),
    (
        BROWSE,
        "    var mostrarRepositorios by mutableStateOf(false)\n",
        "    var mostrarRepositorios by mutableStateOf(false)\n"
        "\n"
        "    // INKVERSE pacote 199: atualizando sem apagar a\n"
        "    // lista (pull-to-refresh igual ao manga),\n"
        "    // contagem de atualizacoes pendentes pro selo da\n"
        "    // aba e fila do Atualizar tudo (uma por vez,\n"
        "    // porque cada atualizacao abre o instalador do\n"
        "    // Android e a pessoa confirma nele).\n"
        "    var atualizandoCatalogo by mutableStateOf(false)\n"
        "    var contagemAtualizacoesExtensoes by mutableStateOf(0)\n"
        "    var filaAtualizacaoExtensoes by\n"
        "        mutableStateOf<List<ExtensaoAnime>>(emptyList())\n",
    ),
    (
        BROWSE,
        "        iniciou = true\n        carregando = true\n",
        "        iniciou = true\n"
        "        atualizandoCatalogo = true\n"
        "        carregando = extensoes.isEmpty()\n",
    ),
    (
        BROWSE,
        "            carregando = false\n        }\n    }\n",
        "            contagemAtualizacoesExtensoes =\n"
        "                extensoesComAtualizacao().size\n"
        "            context.getSharedPreferences(\n"
        "                PREFS_ANIME,\n"
        "                Context.MODE_PRIVATE,\n"
        "            ).edit()\n"
        "                .putInt(\n"
        "                    \"extensoes_anime_atualizacoes_pendentes\",\n"
        "                    contagemAtualizacoesExtensoes,\n"
        "                )\n"
        "                .apply()\n"
        "            carregando = false\n"
        "            atualizandoCatalogo = false\n"
        "        }\n    }\n",
    ),
    (
        BROWSE,
        "    fun instalar(context: Context, escopo: CoroutineScope, extensao: ExtensaoAnime) {",
        "    // INKVERSE pacote 199: atualizacao pendente de\n"
        "    // verdade e a da mesma assinatura (a escolhida\n"
        "    // no catalogo ja e essa); versao maior so em\n"
        "    // outra loja e conflito e fica fora da fila,\n"
        "    // igual ao manga so oferecer o que atualiza.\n"
        "    fun extensoesComAtualizacao(): List<ExtensaoAnime> {\n"
        "        return extensoes.filter { extensao ->\n"
        "            val instalada = instaladas[extensao.pacote]\n"
        "            instalada != null &&\n"
        "                !extensao.conflitoAssinatura &&\n"
        "                compararVersoes(extensao.versao, instalada) > 0\n"
        "        }\n"
        "    }\n"
        "\n"
        "    // Selo da aba antes do catalogo ler: vale a\n"
        "    // contagem guardada da ultima leitura, igual ao\n"
        "    // extensionUpdatesCount do manga.\n"
        "    fun carregarContagemAtualizacoes(context: Context) {\n"
        "        if (extensoes.isNotEmpty()) return\n"
        "        contagemAtualizacoesExtensoes = context\n"
        "            .getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)\n"
        "            .getInt(\"extensoes_anime_atualizacoes_pendentes\", 0)\n"
        "    }\n"
        "\n"
        "    fun atualizarTodasExtensoes(\n"
        "        context: Context,\n"
        "        escopo: CoroutineScope,\n"
        "    ) {\n"
        "        filaAtualizacaoExtensoes = extensoesComAtualizacao()\n"
        "        processarProximaAtualizacao(context, escopo)\n"
        "    }\n"
        "\n"
        "    // Uma por vez: abre o instalador da proxima quando\n"
        "    // a pessoa volta pra tela (ON_RESUME). Cancelar\n"
        "    // no instalador so pula pra seguinte da fila.\n"
        "    fun processarProximaAtualizacao(\n"
        "        context: Context,\n"
        "        escopo: CoroutineScope,\n"
        "    ) {\n"
        "        if (baixando.isNotEmpty()) return\n"
        "        val proxima = filaAtualizacaoExtensoes.firstOrNull()\n"
        "            ?: return\n"
        "        filaAtualizacaoExtensoes =\n"
        "            filaAtualizacaoExtensoes.drop(1)\n"
        "        instalar(context, escopo, proxima)\n"
        "    }\n"
        "\n"
        "    fun instalar(context: Context, escopo: CoroutineScope, extensao: ExtensaoAnime) {",
    ),
    (
        BROWSE,
        "fun animeExtensionsTab(estado: AnimeCatalogoState): TabContent {\n"
        "    val context = LocalContext.current\n"
        "    val escopo = rememberCoroutineScope()\n"
        "    return TabContent(\n"
        "        titleRes = MR.strings.label_extensions,\n"
        "        searchEnabled = true,",
        "fun animeExtensionsTab(estado: AnimeCatalogoState): TabContent {\n"
        "    val context = LocalContext.current\n"
        "    val escopo = rememberCoroutineScope()\n"
        "    LaunchedEffect(Unit) {\n"
        "        estado.carregarContagemAtualizacoes(context)\n"
        "    }\n"
        "    return TabContent(\n"
        "        titleRes = MR.strings.label_extensions,\n"
        "        badgeNumber = estado.contagemAtualizacoesExtensoes\n"
        "            .takeIf { it > 0 },\n"
        "        searchEnabled = true,",
    ),
    # --- AnimeFontesTab: voltar do instalador segue a fila ---
    (
        FONTES,
        "    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {\n"
        "        estado.recarregarInstaladas(context, escopo)\n"
        "    }",
        "    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {\n"
        "        estado.recarregarInstaladas(context, escopo)\n"
        "        // INKVERSE pacote 199: voltar do instalador\n"
        "        // abre a proxima da fila do Atualizar tudo.\n"
        "        estado.processarProximaAtualizacao(context, escopo)\n"
        "    }",
    ),
    # --- AnimeExtensoesTab: imports ---
    (
        EXT,
        "import androidx.compose.foundation.horizontalScroll\n",
        "import androidx.compose.foundation.combinedClickable\n"
        "import androidx.compose.foundation.horizontalScroll\n",
    ),
    (
        EXT,
        "import androidx.compose.material3.AlertDialog\n",
        "import androidx.compose.material3.AlertDialog\n"
        "import androidx.compose.material3.Button\n",
    ),
    (
        EXT,
        "import tachiyomi.i18n.MR\n",
        "import tachiyomi.i18n.MR\n"
        "import tachiyomi.presentation.core.components.material.PullRefresh\n",
    ),
    # Busca rica igual a do manga (varias consultas por
    # virgula; nome, pacote, loja, idioma, fonte, site, id).
    (
        EXT,
        "    fun combinaBusca(extensao: ExtensaoAnime): Boolean {\n"
        "        return estado.busca.isNullOrBlank() ||\n"
        "            extensao.nome.contains(estado.busca.orEmpty(), ignoreCase = true) ||\n"
        "            extensao.pacote.contains(estado.busca.orEmpty(), ignoreCase = true)\n"
        "    }",
        "    fun combinaBusca(extensao: ExtensaoAnime): Boolean {\n"
        "        val consultas = estado.busca.orEmpty()\n"
        "            .split(\",\")\n"
        "            .map { it.trim() }\n"
        "            .filter { it.isNotBlank() }\n"
        "        if (consultas.isEmpty()) return true\n"
        "        val carregadas = estado.fontesCarregadas.filter {\n"
        "            it.pacote == extensao.pacote\n"
        "        }\n"
        "        return consultas.any { consulta ->\n"
        "            extensao.nome.contains(consulta, ignoreCase = true) ||\n"
        "                extensao.pacote.contains(consulta, ignoreCase = true) ||\n"
        "                extensao.repositorio.contains(\n"
        "                    consulta,\n"
        "                    ignoreCase = true,\n"
        "                ) ||\n"
        "                extensao.seloRepositorio.contains(\n"
        "                    consulta,\n"
        "                    ignoreCase = true,\n"
        "                ) ||\n"
        "                rotuloIdioma(extensao.idioma).contains(\n"
        "                    consulta,\n"
        "                    ignoreCase = true,\n"
        "                ) ||\n"
        "                extensao.siteUrl?.contains(\n"
        "                    consulta,\n"
        "                    ignoreCase = true,\n"
        "                ) == true ||\n"
        "                extensao.fontesDoCatalogo.any { fonte ->\n"
        "                    fonte.nome.contains(consulta, ignoreCase = true) ||\n"
        "                        fonte.id == consulta.toLongOrNull()\n"
        "                } ||\n"
        "                carregadas.any { fonte ->\n"
        "                    fonte.nome.contains(consulta, ignoreCase = true) ||\n"
        "                        fonte.id == consulta.toLongOrNull()\n"
        "                }\n"
        "        }\n"
        "    }",
    ),
    # Pendentes separadas das instaladas, igual ao manga.
    (
        EXT,
        "    val demais = estado.extensoes.filter { extensao ->",
        "    // INKVERSE pacote 199: atualizacoes pendentes em\n"
        "    // secao propria no topo, igual ao manga; conflito\n"
        "    // de assinatura fica na Instalada com o aviso.\n"
        "    val pendentesVisiveis = instaladasVisiveis.filter { extensao ->\n"
        "        val instalada = estado.instaladas[extensao.pacote]\n"
        "        instalada != null &&\n"
        "            !extensao.conflitoAssinatura &&\n"
        "            compararVersoes(extensao.versao, instalada) > 0\n"
        "    }\n"
        "    val instaladasSemPendentes = instaladasVisiveis.filter {\n"
        "        it !in pendentesVisiveis\n"
        "    }\n"
        "    val demais = estado.extensoes.filter { extensao ->",
    ),
    # Pull-to-refresh em volta da lista.
    (
        EXT,
        "            else -> {\n"
        "                LazyColumn(\n"
        "                    modifier = Modifier.fillMaxSize(),",
        "            else -> {\n"
        "                PullRefresh(\n"
        "                    refreshing = estado.atualizandoCatalogo &&\n"
        "                        estado.extensoes.isNotEmpty(),\n"
        "                    enabled = !estado.atualizandoCatalogo,\n"
        "                    onRefresh = { estado.atualizar(context, escopo) },\n"
        "                ) {\n"
        "                LazyColumn(\n"
        "                    modifier = Modifier.fillMaxSize(),",
    ),
    (
        EXT,
        "                    if (instaladasVisiveis.isNotEmpty()) {\n"
        "                        item(key = \"secao-instalada\") { TituloSecao(\"Instalada\") }\n"
        "                        items(\n"
        "                            instaladasVisiveis,\n"
        "                            key = { extensao -> extensao.pacote },\n"
        "                        ) { extensao ->\n"
        "                            ItemExtensaoAnime(\n"
        "                                estado = estado,\n"
        "                                extensao = extensao,\n"
        "                                secaoInstalada = true,\n"
        "                            )\n"
        "                        }\n"
        "                    }",
        "                    if (pendentesVisiveis.isNotEmpty()) {\n"
        "                        item(key = \"secao-pendentes\") {\n"
        "                            Row(\n"
        "                                verticalAlignment =\n"
        "                                Alignment.CenterVertically,\n"
        "                                modifier = Modifier.padding(end = 16.dp),\n"
        "                            ) {\n"
        "                                Box(modifier = Modifier.weight(1f)) {\n"
        "                                    TituloSecao(\n"
        "                                        stringResource(\n"
        "                                            MR.strings.ext_updates_pending,\n"
        "                                        ),\n"
        "                                    )\n"
        "                                }\n"
        "                                Button(\n"
        "                                    onClick = {\n"
        "                                        estado.atualizarTodasExtensoes(\n"
        "                                            context,\n"
        "                                            escopo,\n"
        "                                        )\n"
        "                                    },\n"
        "                                ) {\n"
        "                                    Text(\n"
        "                                        text = stringResource(\n"
        "                                            MR.strings.ext_update_all,\n"
        "                                        ),\n"
        "                                    )\n"
        "                                }\n"
        "                            }\n"
        "                        }\n"
        "                        items(\n"
        "                            pendentesVisiveis,\n"
        "                            key = { extensao ->\n"
        "                                \"pendente-\" + extensao.pacote\n"
        "                            },\n"
        "                        ) { extensao ->\n"
        "                            ItemExtensaoAnime(\n"
        "                                estado = estado,\n"
        "                                extensao = extensao,\n"
        "                                secaoInstalada = true,\n"
        "                            )\n"
        "                        }\n"
        "                    }\n"
        "                    if (instaladasSemPendentes.isNotEmpty()) {\n"
        "                        item(key = \"secao-instalada\") {\n"
        "                            TituloSecao(\n"
        "                                stringResource(MR.strings.ext_installed),\n"
        "                            )\n"
        "                        }\n"
        "                        items(\n"
        "                            instaladasSemPendentes,\n"
        "                            key = { extensao -> extensao.pacote },\n"
        "                        ) { extensao ->\n"
        "                            ItemExtensaoAnime(\n"
        "                                estado = estado,\n"
        "                                extensao = extensao,\n"
        "                                secaoInstalada = true,\n"
        "                            )\n"
        "                        }\n"
        "                    }",
    ),
    (
        EXT,
        "                    if (instaladasVisiveis.isEmpty() && demais.isEmpty()) {",
        "                    if (pendentesVisiveis.isEmpty() &&\n"
        "                        instaladasSemPendentes.isEmpty() &&\n"
        "                        demais.isEmpty()\n"
        "                    ) {",
    ),
    # Fecha o PullRefresh no fim da lista.
    (
        EXT,
        "                                modifier = Modifier.padding(\n"
        "                                    horizontal = 16.dp,\n"
        "                                    vertical = 8.dp,\n"
        "                                ),\n"
        "                            )\n"
        "                        }\n"
        "                    }\n"
        "                }\n"
        "            }\n"
        "        }\n"
        "    }\n"
        "}",
        "                                modifier = Modifier.padding(\n"
        "                                    horizontal = 16.dp,\n"
        "                                    vertical = 8.dp,\n"
        "                                ),\n"
        "                            )\n"
        "                        }\n"
        "                    }\n"
        "                }\n"
        "                }\n"
        "            }\n"
        "        }\n"
        "    }\n"
        "}",
    ),
    # Segurar pra desinstalar/instalar, igual ao manga.
    (
        EXT,
        "    var mostrarConflito by remember { mutableStateOf(false) }",
        "    var mostrarConflito by remember { mutableStateOf(false) }\n"
        "    var mostrarDesinstalar by remember { mutableStateOf(false) }",
    ),
    (
        EXT,
        "    // Linha plana igual as extensoes de manga: sem cartao em",
        "    if (mostrarDesinstalar) {\n"
        "        AlertDialog(\n"
        "            onDismissRequest = { mostrarDesinstalar = false },\n"
        "            title = {\n"
        "                Text(stringResource(MR.strings.ext_confirm_uninstall))\n"
        "            },\n"
        "            text = {\n"
        "                Text(\n"
        "                    text = stringResource(\n"
        "                        MR.strings.ink_desinstalar_extensao_texto,\n"
        "                        extensao.nome,\n"
        "                    ),\n"
        "                )\n"
        "            },\n"
        "            confirmButton = {\n"
        "                TextButton(\n"
        "                    onClick = {\n"
        "                        mostrarDesinstalar = false\n"
        "                        try {\n"
        "                            context.startActivity(\n"
        "                                Intent(\n"
        "                                    Intent.ACTION_DELETE,\n"
        "                                    Uri.parse(\"package:\" + extensao.pacote),\n"
        "                                ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),\n"
        "                            )\n"
        "                        } catch (e: Exception) {\n"
        "                            // Sem tela de desinstalar: a pessoa\n"
        "                            // faz pelas configuracoes do Android.\n"
        "                        }\n"
        "                    },\n"
        "                ) {\n"
        "                    Text(stringResource(MR.strings.ext_uninstall))\n"
        "                }\n"
        "            },\n"
        "            dismissButton = {\n"
        "                TextButton(onClick = { mostrarDesinstalar = false }) {\n"
        "                    Text(stringResource(MR.strings.ink_cancelar))\n"
        "                }\n"
        "            },\n"
        "        )\n"
        "    }\n"
        "    // Linha plana igual as extensoes de manga: sem cartao em",
    ),
    (
        EXT,
        "    Row(\n"
        "        modifier = Modifier\n"
        "            .fillMaxWidth()\n"
        "            .padding(horizontal = 16.dp, vertical = 8.dp),\n"
        "        verticalAlignment = Alignment.CenterVertically,\n"
        "    ) {\n"
        "        IconeExtensao(",
        "    Row(\n"
        "        modifier = Modifier\n"
        "            .fillMaxWidth()\n"
        "            .combinedClickable(\n"
        "                onClick = {},\n"
        "                onLongClick = {\n"
        "                    // INKVERSE pacote 199: segurar igual\n"
        "                    // ao manga - instalada desinstala\n"
        "                    // (com confirmacao), disponivel\n"
        "                    // instala, conflito avisa.\n"
        "                    when {\n"
        "                        versaoInstalada != null ->\n"
        "                            mostrarDesinstalar = true\n"
        "                        extensao.conflitoAssinatura ->\n"
        "                            mostrarConflito = true\n"
        "                        else -> estado.instalar(\n"
        "                            context,\n"
        "                            escopo,\n"
        "                            extensao,\n"
        "                        )\n"
        "                    }\n"
        "                },\n"
        "            )\n"
        "            .padding(horizontal = 16.dp, vertical = 8.dp),\n"
        "        verticalAlignment = Alignment.CenterVertically,\n"
        "    ) {\n"
        "        IconeExtensao(",
    ),
    # --- AnimeLojasTab: voltar das Configuracoes,
    # confirmacao ao excluir, contagem como recurso ---
    (
        LOJAS,
        "import androidx.compose.material3.Button\n",
        "import androidx.compose.material3.AlertDialog\n"
        "import androidx.compose.material3.Button\n",
    ),
    (
        LOJAS,
        "import androidx.compose.material3.OutlinedTextField\n"
        "import androidx.compose.material3.Text\n",
        "import androidx.compose.material3.OutlinedTextField\n"
        "import androidx.compose.material3.Scaffold\n"
        "import androidx.compose.material3.Text\n"
        "import androidx.compose.material3.TextButton\n",
    ),
    (
        LOJAS,
        "import androidx.compose.runtime.Composable\n",
        "import androidx.compose.runtime.Composable\n"
        "import androidx.compose.runtime.LaunchedEffect\n",
    ),
    (
        LOJAS,
        "import mihon.icons.materialsymbols.MaterialSymbols\n",
        "import mihon.core.navigation.LocalNavigator\n"
        "import mihon.icons.materialsymbols.MaterialSymbols\n",
    ),
    (
        LOJAS,
        "internal fun RepositoriosAnimeContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {",
        "internal fun RepositoriosAnimeContent(\n"
        "    estado: AnimeCatalogoState,\n"
        "    contentPadding: PaddingValues,\n"
        "    aoVoltar: (() -> Unit)? = null,\n"
        ") {",
    ),
    (
        LOJAS,
        "                IconButton(onClick = { estado.mostrarRepositorios = false }) {",
        "                IconButton(\n"
        "                    onClick = {\n"
        "                        if (aoVoltar != null) {\n"
        "                            aoVoltar()\n"
        "                        } else {\n"
        "                            estado.mostrarRepositorios = false\n"
        "                        }\n"
        "                    },\n"
        "                ) {",
    ),
    (
        LOJAS,
        "    val oculto = repositorio.indiceUrl in estado.ocultos\n",
        "    val oculto = repositorio.indiceUrl in estado.ocultos\n"
        "    var confirmarRemocao by remember { mutableStateOf(false) }\n"
        "    if (confirmarRemocao) {\n"
        "        AlertDialog(\n"
        "            onDismissRequest = { confirmarRemocao = false },\n"
        "            title = {\n"
        "                Text(stringResource(MR.strings.ink_remover_repositorio))\n"
        "            },\n"
        "            text = {\n"
        "                Text(\n"
        "                    text = stringResource(\n"
        "                        MR.strings.ink_remover_loja_anime_confirmar,\n"
        "                        nome,\n"
        "                    ),\n"
        "                )\n"
        "            },\n"
        "            confirmButton = {\n"
        "                TextButton(\n"
        "                    onClick = {\n"
        "                        confirmarRemocao = false\n"
        "                        estado.removerRepositorio(\n"
        "                            context,\n"
        "                            escopo,\n"
        "                            repositorio,\n"
        "                        )\n"
        "                    },\n"
        "                ) {\n"
        "                    Text(stringResource(MR.strings.action_delete))\n"
        "                }\n"
        "            },\n"
        "            dismissButton = {\n"
        "                TextButton(onClick = { confirmarRemocao = false }) {\n"
        "                    Text(stringResource(MR.strings.ink_cancelar))\n"
        "                }\n"
        "            },\n"
        "        )\n"
        "    }\n",
    ),
    (
        LOJAS,
        "        estado.contagens[repositorio.indiceUrl]?.let { quantidade ->\n"
        "            Text(\n"
        "                text = quantidade.toString() + \" extensões\" +\n"
        "                    if (oculto) \" • oculto do catálogo\" else \"\",",
        "        estado.contagens[repositorio.indiceUrl]?.let { quantidade ->\n"
        "            Text(\n"
        "                text = stringResource(\n"
        "                    MR.strings.ink_extensoes_qtd,\n"
        "                    quantidade.toString(),\n"
        "                ) + if (oculto) {\n"
        "                    \" \\u2022 \" + stringResource(\n"
        "                        MR.strings.ink_loja_oculta_catalogo,\n"
        "                    )\n"
        "                } else {\n"
        "                    \"\"\n"
        "                },",
    ),
    (
        LOJAS,
        "            IconButton(\n"
        "                onClick = { estado.removerRepositorio(context, escopo, repositorio) },\n"
        "            ) {",
        "            IconButton(\n"
        "                onClick = { confirmarRemocao = true },\n"
        "            ) {",
    ),
    # --- Rota e grafo das lojas de anime ---
    (
        ROTAS,
        "@Serializable\ndata object ExtensionStoresRoute : NavKey\n",
        "@Serializable\ndata object ExtensionStoresRoute : NavKey\n"
        "\n"
        "// INKVERSE pacote 199: lojas de extensoes de anime\n"
        "// nas Configuracoes, igual as do manga.\n"
        "@Serializable\n"
        "data object AnimeExtensionStoresRoute : NavKey\n",
    ),
    (
        GRAFO,
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloadsScreen\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloadsScreen\n"
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeLojasConfiguracoesScreen\n",
    ),
    (
        GRAFO,
        "    entry<ExtensionStoresRoute> {\n"
        "        ExtensionStoresScreen()\n"
        "    }\n",
        "    entry<ExtensionStoresRoute> {\n"
        "        ExtensionStoresScreen()\n"
        "    }\n"
        "    entry<AnimeExtensionStoresRoute> {\n"
        "        AnimeLojasConfiguracoesScreen()\n"
        "    }\n",
    ),
    # --- Configuracoes -> Navegar: lojas de anime ---
    (
        CONFIG,
        "import eu.kanade.tachiyomi.util.BuscaAnimePreferencias\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.carregarRepositorios\n"
        "import eu.kanade.tachiyomi.util.BuscaAnimePreferencias\n",
    ),
    (
        CONFIG,
        "import mihon.core.navigation.ExtensionStoresRoute\n",
        "import mihon.core.navigation.AnimeExtensionStoresRoute\n"
        "import mihon.core.navigation.ExtensionStoresRoute\n",
    ),
    (
        CONFIG,
        "        val reposCount by getExtensionStoreCountAsFlow().collectAsState(0)\n",
        "        val reposCount by getExtensionStoreCountAsFlow().collectAsState(0)\n"
        "        // INKVERSE pacote 199: lojas de anime com a\n"
        "        // mesma contagem das lojas de manga.\n"
        "        val reposAnimeCount = carregarRepositorios(context).size\n",
    ),
    (
        CONFIG,
        "                    Preference.PreferenceItem.TextPreference(\n"
        "                        title = stringResource(MR.strings.extensionStores),\n"
        "                        subtitle = pluralStringResource(MR.plurals.num_repos, reposCount.toInt(), reposCount),\n"
        "                        onClick = {\n"
        "                            navigator.push(ExtensionStoresRoute)\n"
        "                        },\n"
        "                    ),\n",
        "                    Preference.PreferenceItem.TextPreference(\n"
        "                        title = stringResource(MR.strings.extensionStores),\n"
        "                        subtitle = pluralStringResource(MR.plurals.num_repos, reposCount.toInt(), reposCount),\n"
        "                        onClick = {\n"
        "                            navigator.push(ExtensionStoresRoute)\n"
        "                        },\n"
        "                    ),\n"
        "                    Preference.PreferenceItem.TextPreference(\n"
        "                        title = stringResource(\n"
        "                            MR.strings.ink_lojas_extensoes_anime,\n"
        "                        ),\n"
        "                        subtitle = pluralStringResource(\n"
        "                            MR.plurals.num_repos,\n"
        "                            reposAnimeCount,\n"
        "                            reposAnimeCount,\n"
        "                        ),\n"
        "                        onClick = {\n"
        "                            navigator.push(AnimeExtensionStoresRoute)\n"
        "                        },\n"
        "                    ),\n",
    ),
    # --- Textos novos nos tres idiomas ---
    (
        BASE,
        "    <string name=\"ink_nao_iniciadas\">Not started</string>\n</resources>",
        "    <string name=\"ink_nao_iniciadas\">Not started</string>\n"
        "    <string name=\"ink_lojas_extensoes_anime\">Anime extension stores</string>\n"
        "    <string name=\"ink_desinstalar_extensao_texto\">Uninstall %1$s? Your library, history and downloads stay on the device.</string>\n"
        "    <string name=\"ink_remover_loja_anime_confirmar\">Remove the %1$s store? Installed extensions and your library stay on the device.</string>\n"
        "    <string name=\"ink_loja_oculta_catalogo\">hidden from the catalog</string>\n"
        "</resources>",
    ),
    (
        PTBR,
        "    <string name=\"ink_nao_iniciadas\">Não iniciadas</string>\n</resources>",
        "    <string name=\"ink_nao_iniciadas\">Não iniciadas</string>\n"
        "    <string name=\"ink_lojas_extensoes_anime\">Lojas de extensões de anime</string>\n"
        "    <string name=\"ink_desinstalar_extensao_texto\">Desinstalar %1$s? Sua biblioteca, seu histórico e seus downloads continuam no aparelho.</string>\n"
        "    <string name=\"ink_remover_loja_anime_confirmar\">Remover a loja %1$s? As extensões instaladas e sua biblioteca continuam no aparelho.</string>\n"
        "    <string name=\"ink_loja_oculta_catalogo\">oculta do catálogo</string>\n"
        "</resources>",
    ),
    (
        PT,
        "    <string name=\"ink_nao_iniciadas\">Não iniciadas</string>\n</resources>",
        "    <string name=\"ink_nao_iniciadas\">Não iniciadas</string>\n"
        "    <string name=\"ink_lojas_extensoes_anime\">Lojas de extensões de anime</string>\n"
        "    <string name=\"ink_desinstalar_extensao_texto\">Desinstalar %1$s? Sua biblioteca, seu histórico e seus downloads continuam no aparelho.</string>\n"
        "    <string name=\"ink_remover_loja_anime_confirmar\">Remover a loja %1$s? As extensões instaladas e sua biblioteca continuam no aparelho.</string>\n"
        "    <string name=\"ink_loja_oculta_catalogo\">oculta do catálogo</string>\n"
        "</resources>",
    ),
]

# Tela das lojas de anime aberta pelas Configuracoes,
# reusando a mesma lista da aba Extensoes.
APENDICES = [
    (
        LOJAS,
        "AnimeLojasConfiguracoesScreen",
        "\n"
        "// INKVERSE pacote 199: lojas de anime nas\n"
        "// Configuracoes -> Navegar, igual as do manga,\n"
        "// reusando a lista da aba Extensoes (adicionar,\n"
        "// ocultar, copiar, contagem e excluir com\n"
        "// confirmacao).\n"
        "@Composable\n"
        "fun AnimeLojasConfiguracoesScreen() {\n"
        "    val context = LocalContext.current\n"
        "    val navigator = LocalNavigator.current\n"
        "    val escopo = rememberCoroutineScope()\n"
        "    val estado = remember { AnimeCatalogoState() }\n"
        "    LaunchedEffect(Unit) {\n"
        "        if (!estado.iniciou) estado.atualizar(context, escopo)\n"
        "    }\n"
        "    Scaffold { contentPadding ->\n"
        "        RepositoriosAnimeContent(\n"
        "            estado = estado,\n"
        "            contentPadding = contentPadding,\n"
        "            aoVoltar = { navigator.pop() },\n"
        "        )\n"
        "    }\n"
        "}\n",
    ),
]

SECAO_CHANGELOG = """
## INKVERSE pacote 199 — paridade mangá x anime (leva 7)

- Extensões de anime igual às do mangá: seção
  Atualizações pendentes no topo com botão Atualizar
  tudo (uma por vez pelo instalador do Android, só
  mesma assinatura; versão maior só em outra loja
  continua na Instalada com o aviso de conflito),
  selo com a contagem de pendentes na aba Extensões
  guardado no aparelho, puxar pra baixo atualiza o
  catálogo sem apagar a lista e busca rica (nome,
  pacote, loja, idioma, fonte, site e id, várias
  consultas separadas por vírgula).
- Segurar uma extensão igual ao mangá: instalada
  desinstala com confirmação (biblioteca, histórico
  e downloads ficam), disponível instala e conflito
  de assinatura avisa.
- Lojas de anime nas Configurações -> Navegar, com
  contagem igual à das lojas de mangá, reusando a
  lista da aba Extensões; excluir loja agora pede
  confirmação e a contagem de extensões da loja
  virou texto de idioma. Textos novos nos três
  idiomas. Sem migração, sem apagar dado, função,
  biblioteca, histórico ou progresso.
"""

NOVIDADE_PT = (
    "- Extensões de anime igual às dos mangás: quem tem "
    "atualização esperando agora fica numa seção "
    "\"Atualizações pendentes\" no topo, com botão "
    "Atualizar tudo (uma por vez, confirmando no "
    "instalador do Android) e selo com a quantidade na "
    "aba Extensões. Puxar a lista pra baixo atualiza o "
    "catálogo, a busca acha por nome, loja, idioma, "
    "fonte ou site, e segurar uma extensão instalada "
    "desinstala com confirmação. As lojas de anime "
    "também entraram em Configurações → Navegar, com a "
    "quantidade de lojas, e excluir uma loja agora "
    "pede confirmação.\n"
)

NOVIDADE_EN = (
    "- Anime extensions just like manga: extensions with "
    "an update waiting now sit in an \"Updates pending\" "
    "section at the top, with an Update all button (one "
    "at a time, confirming in the Android installer) and "
    "a badge with the count on the Extensions tab. "
    "Pulling the list down refreshes the catalog, search "
    "finds by name, store, language, source or site, and "
    "long-pressing an installed extension uninstalls it "
    "with confirmation. Anime stores also joined "
    "Settings → Browse, with the store count, and "
    "deleting a store now asks for confirmation.\n"
)


def main() -> int:
    changelog = RAIZ / "CHANGELOG.md"
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "## INKVERSE pacote 198" not in texto_changelog:
        print(
            "Pacote 199 abortado: a secao do pacote 198 "
            "ainda nao esta no CHANGELOG. Nada foi escrito."
        )
        return 1

    arquivos = {}

    def ler(caminho):
        if caminho not in arquivos:
            arquivos[caminho] = (RAIZ / caminho).read_text(
                encoding="utf-8"
            )
        return arquivos[caminho]

    for caminho, antigo, novo in EDICOES:
        texto = ler(caminho)
        ocorrencias = texto.count(antigo)
        if novo in texto:
            # Ja aplicado (o texto novo de varias edicoes
            # contem o antigo como trecho; sem esta ordem
            # rodar de novo duplicaria a edicao).
            continue
        elif ocorrencias == 1:
            arquivos[caminho] = texto.replace(antigo, novo, 1)
        else:
            print(
                "Pacote 199 abortado: ancora nao unica ou "
                "ausente em " + caminho + ": " + antigo[:80]
            )
            return 1

    for caminho, marcador, acrescimo in APENDICES:
        texto = ler(caminho)
        if marcador not in texto:
            arquivos[caminho] = texto.rstrip("\n") + "\n" + acrescimo

    if "## INKVERSE pacote 199" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        if novidades.count("### O que melhorou\n") != 1:
            print("Pacote 199 abortado: NOVIDADES sem ancora pt.")
            return 1
        novidades = novidades.replace(
            "### O que melhorou\n",
            "### O que melhorou\n" + NOVIDADE_PT,
            1,
        )
    if NOVIDADE_EN not in novidades:
        if novidades.count("### What improved\n") != 1:
            print("Pacote 199 abortado: NOVIDADES sem ancora en.")
            return 1
        novidades = novidades.replace(
            "### What improved\n",
            "### What improved\n" + NOVIDADE_EN,
            1,
        )
    arquivos["NOVIDADES.md"] = novidades

    for caminho, texto in arquivos.items():
        (RAIZ / caminho).write_text(texto, encoding="utf-8")
    print(
        "Pacote 199 aplicado: extensoes de anime com "
        "pendentes, atualizar tudo, selo, busca rica e "
        "lojas nas Configuracoes."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
