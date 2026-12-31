#!/usr/bin/env python3
# INKVERSE pacote 230 - Etapa 5 listas e
# acompanhamento locais por tipo (ultima fatia).
# Tela Minhas listas reusando status local do
# monitoramento (50) e assistir depois (91), regra
# de filme so quero assistir/assistido, sem simular
# sync com a conta por ultimo, sem substituir
# extensao, sem fonte embutida, sem scraping e sem
# tela falsa. Exige a secao do pacote 229 no
# CHANGELOG e aborta sem escrever antes dele.
import pathlib
import re
import sys

RAIZ = pathlib.Path.cwd()

NOVOS = {'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/ListasPlay.kt': 'package eu.kanade.tachiyomi.ui.browse.anime\n\nimport androidx.compose.foundation.background\nimport androidx.compose.foundation.clickable\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Box\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.PaddingValues\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.Spacer\nimport androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.size\nimport androidx.compose.foundation.layout.statusBarsPadding\nimport androidx.compose.foundation.layout.width\nimport androidx.compose.foundation.lazy.LazyColumn\nimport androidx.compose.foundation.lazy.LazyRow\nimport androidx.compose.foundation.lazy.items\nimport androidx.compose.foundation.shape.RoundedCornerShape\nimport androidx.compose.material3.DropdownMenu\nimport androidx.compose.material3.DropdownMenuItem\nimport androidx.compose.material3.FilterChip\nimport androidx.compose.material3.Icon\nimport androidx.compose.material3.IconButton\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.Text\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableIntStateOf\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.draw.clip\nimport androidx.compose.ui.layout.ContentScale\nimport androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.text.font.FontWeight\nimport androidx.compose.ui.text.style.TextOverflow\nimport androidx.compose.ui.unit.dp\nimport app.inkverse.feature.watch.WatchContentType\nimport coil3.compose.AsyncImage\nimport eu.kanade.presentation.theme.LocalAppLayout\nimport eu.kanade.presentation.theme.cantoCapa\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.launch\nimport kotlinx.coroutines.withContext\nimport mihon.core.navigation.AnimeDetailsRoute\nimport mihon.core.navigation.LocalNavigator\nimport mihon.icons.materialsymbols.MaterialSymbols\nimport mihon.icons.materialsymbols.rounded.Close\nimport mihon.icons.materialsymbols.rounded.KeyboardArrowLeft\nimport mihon.icons.materialsymbols.rounded.MoreVert\nimport tachiyomi.i18n.MR\nimport tachiyomi.presentation.core.i18n.stringResource\n\n// INKVERSE pacote 230 (Etapa 5, ultima fatia): listas\n// e acompanhamento locais por tipo, reusando o status\n// local do monitoramento (pacote 50) e o assistir\n// depois (pacote 91), sem duplicar biblioteca nem\n// categorias. Tudo fica no aparelho: com a conta por\n// ultimo, nenhuma sincronizacao e simulada. A extensao\n// de anime atual declara LEGACY_ANIME (pacote 226),\n// entao os itens de hoje sao do tipo Anime; filme,\n// serie e dorama aparecem quando uma fonte declarar\n// o tipo, sem tela falsa.\ninternal data class ItemListaPlay(\n    val id: Long,\n    val fonteId: Long,\n    val url: String,\n    val titulo: String,\n    val capa: String?,\n    val status: String,\n)\n\n// Listas de cada tipo: serie, anime e dorama tem as\n// cinco; filme so quero assistir e assistido, porque\n// nao tem episodio pra estar assistindo ou pausado.\ninternal fun listasDoTipo(tipo: WatchContentType?): List<String> {\n    return if (tipo == WatchContentType.MOVIE) {\n        listOf("planejado", "completado")\n    } else {\n        listOf(\n            "planejado",\n            "assistindo",\n            "pausado",\n            "completado",\n            "abandonado",\n        )\n    }\n}\n\n@Composable\ninternal fun rotuloListaPlay(\n    status: String,\n    tipo: WatchContentType?,\n): String {\n    return stringResource(\n        when (status) {\n            "assistindo" -> MR.strings.ink_lista_assistindo\n            "pausado" -> MR.strings.ink_lista_pausado\n            "completado" -> if (tipo == WatchContentType.MOVIE) {\n                MR.strings.ink_lista_assistido\n            } else {\n                MR.strings.ink_lista_concluido\n            }\n            "abandonado" -> MR.strings.ink_lista_abandonado\n            else -> MR.strings.ink_lista_quero_assistir\n        },\n    )\n}\n\n@Composable\nfun MinhasListasPlayScreen() {\n    val context = LocalContext.current\n    val navigator = LocalNavigator.current\n    val escopo = rememberCoroutineScope()\n    var tipo by remember {\n        mutableStateOf<WatchContentType?>(null)\n    }\n    var itens by remember {\n        mutableStateOf<List<ItemListaPlay>>(emptyList())\n    }\n    var recarregar by remember { mutableIntStateOf(0) }\n\n    LaunchedEffect(recarregar) {\n        itens = withContext(Dispatchers.IO) {\n            runCatching {\n                val porChave = linkedMapOf<String, ItemListaPlay>()\n                AnimeMonitoramento.todosStatus(context)\n                    .forEach { (fonteId, url, status) ->\n                        val salvo = AnimeBanco\n                            .animeDetalheSalvo(context, fonteId, url)\n                            ?: return@forEach\n                        porChave[fonteId.toString() + "|" + url] =\n                            ItemListaPlay(\n                                id = salvo.id,\n                                fonteId = fonteId,\n                                url = url,\n                                titulo = salvo.titulo,\n                                capa = salvo.capa,\n                                status = status,\n                            )\n                    }\n                // Quero assistir junta o assistir depois\n                // existente, sem duplicar quem ja tem o\n                // status planejado no monitoramento.\n                AnimeBanco.assistirDepois(context, limite = 500)\n                    .forEach { depois ->\n                        val chave = depois.fonteId.toString() +\n                            "|" + depois.url\n                        if (chave !in porChave) {\n                            porChave[chave] = ItemListaPlay(\n                                id = depois.id,\n                                fonteId = depois.fonteId,\n                                url = depois.url,\n                                titulo = depois.titulo,\n                                capa = depois.capa,\n                                status = "planejado",\n                            )\n                        }\n                    }\n                porChave.values.sortedBy { it.titulo.lowercase() }\n            }.getOrDefault(emptyList())\n        }\n    }\n\n    Column(\n        modifier = Modifier\n            .fillMaxSize()\n            .statusBarsPadding(),\n    ) {\n        Row(\n            verticalAlignment = Alignment.CenterVertically,\n            modifier = Modifier\n                .fillMaxWidth()\n                .padding(start = 8.dp, end = 16.dp, top = 8.dp),\n        ) {\n            IconButton(onClick = { navigator.pop() }) {\n                Icon(\n                    MaterialSymbols.Rounded.KeyboardArrowLeft,\n                    contentDescription =\n                        stringResource(MR.strings.ink_voltar),\n                )\n            }\n            Column(modifier = Modifier.padding(start = 8.dp)) {\n                Text(\n                    text = stringResource(MR.strings.ink_minhas_listas),\n                    style = MaterialTheme.typography.headlineSmall,\n                    fontWeight = FontWeight.Bold,\n                    maxLines = 1,\n                    overflow = TextOverflow.Ellipsis,\n                )\n                Text(\n                    text = stringResource(MR.strings.ink_listas_local),\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n        }\n        LazyRow(\n            horizontalArrangement = Arrangement.spacedBy(8.dp),\n            contentPadding = PaddingValues(\n                horizontal = 16.dp,\n                vertical = 12.dp,\n            ),\n        ) {\n            item {\n                FilterChip(\n                    selected = tipo == null,\n                    onClick = { tipo = null },\n                    label = {\n                        Text(stringResource(MR.strings.ink_todos))\n                    },\n                )\n            }\n            items(\n                listOf(\n                    WatchContentType.MOVIE,\n                    WatchContentType.SERIES,\n                    WatchContentType.ANIME,\n                    WatchContentType.DRAMA,\n                ),\n            ) { tipoChip ->\n                FilterChip(\n                    selected = tipo == tipoChip,\n                    onClick = { tipo = tipoChip },\n                    label = { Text(rotuloTipoPlay(tipoChip)) },\n                )\n            }\n        }\n        // Hoje toda fonte instalada declara so Anime\n        // (LEGACY_ANIME); outro tipo mostra o aviso\n        // honesto em vez de lista inventada.\n        if (tipo != null && tipo != WatchContentType.ANIME) {\n            Text(\n                text = stringResource(\n                    MR.strings.ink_play_sem_fonte_categoria,\n                ),\n                style = MaterialTheme.typography.bodyMedium,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n                modifier = Modifier.padding(horizontal = 16.dp),\n            )\n            return@Column\n        }\n        val listas = listasDoTipo(tipo)\n        val visiveis = itens.filter { it.status in listas }\n        if (visiveis.isEmpty()) {\n            Text(\n                text = stringResource(MR.strings.ink_listas_vazia),\n                style = MaterialTheme.typography.bodyMedium,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n                modifier = Modifier.padding(horizontal = 16.dp),\n            )\n            return@Column\n        }\n        LazyColumn(\n            contentPadding = PaddingValues(\n                start = 16.dp,\n                end = 16.dp,\n                bottom = 24.dp,\n            ),\n            verticalArrangement = Arrangement.spacedBy(4.dp),\n        ) {\n            listas.forEach { status ->\n                val daLista = visiveis.filter { it.status == status }\n                if (daLista.isEmpty()) return@forEach\n                item(key = "lista-" + status) {\n                    Text(\n                        text = rotuloListaPlay(status, tipo) +\n                            " (" + daLista.size + ")",\n                        style = MaterialTheme.typography.titleMedium,\n                        fontWeight = FontWeight.Bold,\n                        modifier = Modifier.padding(\n                            top = 16.dp,\n                            bottom = 8.dp,\n                        ),\n                    )\n                }\n                items(\n                    daLista,\n                    key = { it.fonteId.toString() + "|" + it.url },\n                ) { item ->\n                    LinhaListaPlay(\n                        item = item,\n                        listas = listas,\n                        tipo = tipo,\n                        onAbrir = {\n                            navigator.push(\n                                AnimeDetailsRoute(item.fonteId, item.url),\n                            )\n                        },\n                        onMover = { novoStatus ->\n                            escopo.launch {\n                                withContext(Dispatchers.IO) {\n                                    runCatching {\n                                        AnimeMonitoramento.salvar(\n                                            context,\n                                            item.fonteId,\n                                            item.url,\n                                            novoStatus,\n                                            AnimeMonitoramento.nota(\n                                                context,\n                                                item.fonteId,\n                                                item.url,\n                                            ),\n                                        )\n                                        if (novoStatus != "planejado") {\n                                            AnimeBanco\n                                                .removerAssistirDepois(\n                                                    context,\n                                                    item.id,\n                                                )\n                                        }\n                                    }\n                                }\n                                recarregar++\n                            }\n                        },\n                        onTirar = {\n                            escopo.launch {\n                                withContext(Dispatchers.IO) {\n                                    runCatching {\n                                        AnimeMonitoramento.salvar(\n                                            context,\n                                            item.fonteId,\n                                            item.url,\n                                            "",\n                                            AnimeMonitoramento.nota(\n                                                context,\n                                                item.fonteId,\n                                                item.url,\n                                            ),\n                                        )\n                                        AnimeBanco.removerAssistirDepois(\n                                            context,\n                                            item.id,\n                                        )\n                                    }\n                                }\n                                recarregar++\n                            }\n                        },\n                    )\n                }\n            }\n        }\n    }\n}\n\n@Composable\nprivate fun LinhaListaPlay(\n    item: ItemListaPlay,\n    listas: List<String>,\n    tipo: WatchContentType?,\n    onAbrir: () -> Unit,\n    onMover: (String) -> Unit,\n    onTirar: () -> Unit,\n) {\n    var menuAberto by remember { mutableStateOf(false) }\n    Row(\n        verticalAlignment = Alignment.CenterVertically,\n        modifier = Modifier\n            .fillMaxWidth()\n            .clickable(onClick = onAbrir)\n            .padding(vertical = 6.dp),\n    ) {\n        Box(\n            modifier = Modifier\n                .width(48.dp)\n                .height(68.dp)\n                .clip(\n                    RoundedCornerShape(\n                        LocalAppLayout.current.cantoCapa,\n                    ),\n                )\n                .background(MaterialTheme.colorScheme.surfaceVariant),\n            contentAlignment = Alignment.Center,\n        ) {\n            if (!item.capa.isNullOrBlank()) {\n                AsyncImage(\n                    model = item.capa,\n                    contentDescription = item.titulo,\n                    contentScale = ContentScale.Crop,\n                    modifier = Modifier.fillMaxSize(),\n                )\n            } else {\n                Text(\n                    text = item.titulo.take(1).uppercase(),\n                    color =\n                        MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n        }\n        Spacer(Modifier.width(12.dp))\n        Text(\n            text = item.titulo,\n            style = MaterialTheme.typography.bodyLarge,\n            maxLines = 2,\n            overflow = TextOverflow.Ellipsis,\n            modifier = Modifier.weight(1f),\n        )\n        Box {\n            IconButton(onClick = { menuAberto = true }) {\n                Icon(\n                    imageVector = MaterialSymbols.Rounded.MoreVert,\n                    contentDescription = null,\n                    tint = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n            DropdownMenu(\n                expanded = menuAberto,\n                onDismissRequest = { menuAberto = false },\n            ) {\n                listas.filter { it != item.status }\n                    .forEach { destino ->\n                        DropdownMenuItem(\n                            text = {\n                                Text(rotuloListaPlay(destino, tipo))\n                            },\n                            onClick = {\n                                menuAberto = false\n                                onMover(destino)\n                            },\n                        )\n                    }\n                DropdownMenuItem(\n                    text = {\n                        Text(\n                            stringResource(\n                                MR.strings.ink_tirar_da_lista,\n                            ),\n                        )\n                    },\n                    leadingIcon = {\n                        Icon(\n                            imageVector =\n                                MaterialSymbols.Rounded.Close,\n                            contentDescription = null,\n                        )\n                    },\n                    onClick = {\n                        menuAberto = false\n                        onTirar()\n                    },\n                )\n            }\n        }\n    }\n}\n', 'docs/architecture/INKVERSE-PLAY-EXTENSIONS-230.md': '# INKVERSE Play — listas e acompanhamento locais (pacote 230)\n\nUltima fatia da Etapa 5 (fila do pacote 229), conta\npor ultimo: listas e acompanhamento locais por tipo,\nsem simular sincronizacao.\n\n## O que ja existia e foi reusado\n\n- Status local do monitoramento (pacote 50):\n  assistindo, completado, pausado, planejado e\n  abandonado guardados no aparelho, com nota.\n- Assistir depois (pacote 91), categorias, pastas,\n  biblioteca, historico, downloads e backup do anime.\n- Contrato do Play (pacote 226) e selos de tipo dos\n  pacotes 227-229. A extensao de anime atual declara\n  `LEGACY_ANIME`: so ANIME, sem presumir filme, serie\n  ou dorama.\n\n## O que o 230 fez\n\n- Tela Minhas listas (Mais): quero assistir (status\n  planejado + assistir depois, sem duplicar),\n  assistindo, pausado, concluido e abandonado,\n  agrupados com contagem, chips por tipo\n  (Todos/Filme/Serie/Anime/Dorama) e menu pra mover\n  de lista ou tirar, preservando a nota. Tocar abre\n  a ficha existente.\n- Regra por tipo pronta no contrato da tela: filme\n  so tem quero assistir e assistido; serie, anime e\n  dorama tem as cinco listas. Tipo sem fonte que o\n  declare mostra o aviso honesto ja existente, sem\n  lista inventada.\n- `AnimeMonitoramento.todosStatus` enumera o status\n  local ja guardado, sem tabela nova nem migracao.\n\nNenhuma extensao existente substituida, nenhuma fonte\nembutida, nenhum scraping, nenhuma tela falsa, nenhum\ndado tocado. Sem migracao. Com o 230 fecha a Etapa 5;\nconta/sincronizacao segue por ultimo (decisao do\nJefferson em 2026-12-31), e as Etapas 3/4 seguem\nbloqueadas atras dela.\n'}

EDICOES = {'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeMonitoramento.kt': [('            .apply()\n    }\n}\n\n@Composable\nfun DialogoMonitoramentoAnime(', '            .apply()\n    }\n\n    // INKVERSE pacote 230 (Etapa 5): todo o status\n    // local ja guardado, pra tela Minhas listas\n    // agrupar por lista sem tabela nova. Chave\n    // status:<fonteId>|<url>; url pode ter |, entao\n    // separa so no primeiro.\n    fun todosStatus(\n        context: Context,\n    ): List<Triple<Long, String, String>> {\n        return prefs(context).all.entries.mapNotNull {\n            (chave, valor) ->\n            if (!chave.startsWith("status:")) {\n                return@mapNotNull null\n            }\n            val status = valor as? String ?: return@mapNotNull null\n            if (status.isBlank()) return@mapNotNull null\n            val resto = chave.removePrefix("status:")\n            val fonteId = resto.substringBefore("|")\n                .toLongOrNull() ?: return@mapNotNull null\n            val url = resto.substringAfter("|", "")\n            if (url.isBlank()) return@mapNotNull null\n            Triple(fonteId, url, status)\n        }\n    }\n}\n\n@Composable\nfun DialogoMonitoramentoAnime(')], 'core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt': [('// INKVERSE: fila e episodios baixados de anime (offline).\n@Serializable\ndata object AnimeDownloadsRoute : NavKey\n', '// INKVERSE: fila e episodios baixados de anime (offline).\n@Serializable\ndata object AnimeDownloadsRoute : NavKey\n\n// INKVERSE pacote 230 (Etapa 5): Minhas listas do Play,\n// listas e acompanhamento locais por tipo.\n@Serializable\ndata object MinhasListasPlayRoute : NavKey\n')], 'app/src/main/java/mihon/core/navigation/AppNavGraph.kt': [('import eu.kanade.tachiyomi.ui.browse.anime.DiagnosticoScreen\n', 'import eu.kanade.tachiyomi.ui.browse.anime.DiagnosticoScreen\nimport eu.kanade.tachiyomi.ui.browse.anime.MinhasListasPlayScreen\n'), ('    entry<AnimeDownloadsRoute> {\n        AnimeDownloadsScreen()\n    }\n', '    entry<AnimeDownloadsRoute> {\n        AnimeDownloadsScreen()\n    }\n    entry<MinhasListasPlayRoute> {\n        MinhasListasPlayScreen()\n    }\n')], 'app/src/main/java/eu/kanade/presentation/more/MoreScreen.kt': [('    onClickAnimeDownloads: () -> Unit,\n', '    onClickAnimeDownloads: () -> Unit,\n    onClickMinhasListas: () -> Unit,\n'), ('            item {\n                TextPreferenceWidget(\n                    cartaoNeon = principal,\n                    title = stringResource(MR.strings.categories),', '            item {\n                TextPreferenceWidget(\n                    cartaoNeon = principal,\n                    title = stringResource(MR.strings.ink_minhas_listas),\n                    subtitle = stringResource(MR.strings.ink_listas_local),\n                    icon = MaterialSymbols.AutoMirroredRounded.Label,\n                    onPreferenceClick = onClickMinhasListas,\n                )\n            }\n            item {\n                TextPreferenceWidget(\n                    cartaoNeon = principal,\n                    title = stringResource(MR.strings.categories),')], 'app/src/main/java/eu/kanade/tachiyomi/ui/more/MoreTab.kt': [('import mihon.core.navigation.LocalNavigator\n', 'import mihon.core.navigation.LocalNavigator\nimport mihon.core.navigation.MinhasListasPlayRoute\n'), ('        onClickAnimeDownloads = { navigator.push(AnimeDownloadsRoute) },\n', '        onClickAnimeDownloads = { navigator.push(AnimeDownloadsRoute) },\n        onClickMinhasListas = {\n            navigator.push(MinhasListasPlayRoute)\n        },\n')]}

TEXTOS = {'i18n/src/commonMain/moko-resources/base/strings.xml': [('ink_minhas_listas', 'My lists'), ('ink_lista_quero_assistir', 'Want to watch'), ('ink_lista_assistindo', 'Watching'), ('ink_lista_pausado', 'Paused'), ('ink_lista_concluido', 'Completed'), ('ink_lista_abandonado', 'Dropped'), ('ink_lista_assistido', 'Watched'), ('ink_listas_local', 'Local lists, on this device'), ('ink_listas_vazia', 'Nothing in your lists yet. Set a status in the title page monitoring or mark want to watch later.')], 'i18n/src/commonMain/moko-resources/pt/strings.xml': [('ink_minhas_listas', 'Minhas listas'), ('ink_lista_quero_assistir', 'Quero assistir'), ('ink_lista_assistindo', 'Assistindo'), ('ink_lista_pausado', 'Pausado'), ('ink_lista_concluido', 'Concluído'), ('ink_lista_abandonado', 'Abandonado'), ('ink_lista_assistido', 'Assistido'), ('ink_listas_local', 'Listas locais, neste aparelho'), ('ink_listas_vazia', 'Nada nas suas listas ainda. Defina um status no monitoramento da ficha ou marque quero assistir depois.')], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': [('ink_minhas_listas', 'Minhas listas'), ('ink_lista_quero_assistir', 'Quero assistir'), ('ink_lista_assistindo', 'Assistindo'), ('ink_lista_pausado', 'Pausado'), ('ink_lista_concluido', 'Concluído'), ('ink_lista_abandonado', 'Abandonado'), ('ink_lista_assistido', 'Assistido'), ('ink_listas_local', 'Listas locais, neste aparelho'), ('ink_listas_vazia', 'Nada nas suas listas ainda. Defina um status no monitoramento da ficha ou marque quero assistir depois.')]}


NOVIDADE_PT = (
    "- Minhas listas chegou no Mais: quero assistir, "
    "assistindo, pausado, concluído e abandonado, "
    "agrupados por tipo e guardados no aparelho.\n"
)
NOVIDADE_EN = (
    "- My lists arrived in More: want to watch, "
    "watching, paused, completed and dropped, "
    "grouped by type and kept on this device.\n"
)

SECAO_CHANGELOG = """
## INKVERSE pacote 230 — Etapa 5 listas locais por tipo

Ultima fatia da Etapa 5 (fila do pacote 229): tela
Minhas listas no Mais agrupando quero assistir
(status planejado do monitoramento + assistir
depois, sem duplicar), assistindo, pausado,
concluido e abandonado, com chips por tipo
(Todos/Filme/Serie/Anime/Dorama), mover de lista e
tirar preservando a nota, e tocar abrindo a ficha
existente. Regra por tipo: filme so quero assistir
e assistido; serie, anime e dorama as cinco listas.
Tipo sem fonte que o declare mostra o aviso honesto
existente, sem lista inventada — a extensao de anime
atual declara `LEGACY_ANIME`. Tudo local, sem
simular sincronizacao com a conta por ultimo
(decisao do Jefferson em 2026-12-31). Nenhuma
extensao existente substituida, nenhuma fonte
embutida, nenhum scraping, nenhuma tela falsa,
nenhum dado tocado. Sem migracao; NOVIDADES anotado
pt+en. Com o 230 fecha a Etapa 5.
"""


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def novidades(texto):
    if "Minhas listas chegou" in texto:
        return texto
    texto = re.sub(
        r"<!-- ate-pacote: \d+ -->",
        "<!-- ate-pacote: 230 -->",
        texto,
        count=1,
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n",
            "## Português\n\n" + NOVIDADE_PT,
            1,
        )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n",
            "## English\n\n" + NOVIDADE_EN,
            1,
        )
    return texto


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 229" not in texto_changelog:
        print(
            "Pacote 230 aguardando: o pacote 229 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 229."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 230 abortado: arquivo novo ja "
                    "existe diferente: " + caminho
                )
                return 1
            continue
        arquivos[caminho] = conteudo

    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            if novo in texto:
                continue
            if texto.count(antigo) != 1:
                print(
                    "Pacote 230 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    for caminho, pares in TEXTOS.items():
        texto = ler(caminho)
        for nome, valor in pares:
            if 'name="' + nome + '"' in texto:
                continue
            linha = [
                linha
                for linha in texto.splitlines()
                if "ink_play_sem_fonte_categoria" in linha
            ]
            if len(linha) != 1:
                print(
                    "Pacote 230 abortado: ancora de texto "
                    "nao unica em " + caminho
                )
                return 1
            texto = texto.replace(
                linha[0],
                linha[0]
                + '\n    <string name="'
                + nome
                + '">'
                + valor
                + "</string>",
                1,
            )
        arquivos[caminho] = texto

    arquivos["NOVIDADES.md"] = novidades(ler("NOVIDADES.md"))

    if "## INKVERSE pacote 230" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print("Pacote 230 aplicado: listas locais por tipo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
