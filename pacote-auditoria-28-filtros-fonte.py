# INKVERSE - pacote-auditoria-28-filtros-fonte
#
# Folha de filtros da fonte de anime igual a do AniZen. Relato
# dele (2026-12-28): "O meu filtra nao esta aparecendo as
# categorias que nem o AniZen".
#
# Causa: Select/Sort eram um OutlinedTextField somente leitura
# com clickable no modifier e um DropdownMenu flutuante. O
# campo somente leitura consome o toque (foco/selecao), entao
# a lista nem sempre abria; quando abria, cobria os outros
# campos e podia sair cortada dentro da folha.
#
# Agora, igual ao AniZen:
# - Tocar em qualquer campo Select/Sort abre as opcoes
#   expandidas dentro da propria folha, rolaveis quando a
#   lista e longa, com a opcao atual marcada (radio + negrito
#   na cor do app); tocar numa opcao escolhe e fecha.
# - Redefinir/salvar/Filtrar ficam fixos no topo da folha e
#   os filtros rolam embaixo: a lista aberta nao esconde o
#   rodape nem os outros campos.
# - Sort ganhou a opcao "Padrao da fonte" pra limpar a
#   ordenacao sem redefinir tudo; tocar de novo na mesma
#   opcao continua invertendo a direcao.
# - Vale tambem pros filhos de Group (Generos expansivel):
#   CheckBox/TriState/Text ja eram inline e continuam.
# - Traducao automatica dos rotulos/opcoes (pacote 24)
#   continua valendo nas opcoes abertas. Aplicar/Redefinir/
#   salvar/fechar sem filtrar desfazendo, como ja era.
# - Lado manga conferido: a folha de filtros dele ja usa o
#   ExposedDropdownMenuBox do componente SelectItem, sem o
#   defeito; nao foi mexida.
#
# Construido sobre os pacotes 11 a 27; aplicar depois do 27,
# um de cada vez (o workflow roda os pacote*.py da raiz em
# ordem alfabetica). Idempotente: rodar de novo nao duplica
# nem quebra, inclusive de estado parcialmente aplicado.
# Nao compila aqui; a compilacao real e no Montar INKVERSE.

import pathlib
import sys

RAIZ = pathlib.Path.cwd()

ARQUIVOS = {
    "fonte": "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt",
}

textos = {}
for chave, caminho in ARQUIVOS.items():
    alvo = RAIZ / caminho
    if not alvo.exists():
        print(caminho, "nao encontrado; rode na raiz do repositorio.")
        sys.exit(1)
    textos[chave] = alvo.read_text(encoding="utf-8")

originais = dict(textos)


def trocar(chave, antigo, novo, rotulo, vezes=1):
    if novo in textos[chave]:
        print("ja aplicado:", rotulo)
        return
    if antigo not in textos[chave]:
        print("AVISO: trecho nao encontrado:", rotulo)
        return
    textos[chave] = textos[chave].replace(antigo, novo, vezes)
    print("aplicado:", rotulo)


trocar(
    "fonte",
    'import androidx.compose.foundation.layout.fillMaxSize\n',
    'import androidx.compose.foundation.layout.fillMaxHeight\nimport androidx.compose.foundation.layout.fillMaxSize\n',
    'import fillMaxHeight',
)

trocar(
    "fonte",
    'import androidx.compose.foundation.layout.height\n',
    'import androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.heightIn\n',
    'import heightIn',
)

trocar(
    "fonte",
    'import androidx.compose.material3.OutlinedTextField\n',
    'import androidx.compose.material3.OutlinedTextField\nimport androidx.compose.material3.RadioButton\n',
    'import RadioButton',
)

trocar(
    "fonte",
    '            Column(\n                modifier = Modifier\n                    .fillMaxWidth()\n                    .verticalScroll(rememberScrollState())\n                    .padding(horizontal = 16.dp, vertical = 8.dp),\n            ) {\n                val lista = filtros\n                var versaoFiltros by remember { mutableStateOf(0) }\n                // Rotulos e opcoes da fonte traduzidos em lote\n                // (Sort/Category/Tag em chines/ingles viram\n                // portugues); enquanto nao chega, fica o original.\n                val contextoFiltro = LocalContext.current\n                var traducoesFiltro by remember {\n                    mutableStateOf<Map<String, String>>(emptyMap())\n                }\n                LaunchedEffect(lista) {\n                    if (!lista.isNullOrEmpty()) {\n                        traducoesFiltro = TraducaoAutomatica.traduzirVarios(\n                            contextoFiltro,\n                            textosDosFiltros(lista),\n                        )\n                    }\n                }\n                if (lista.isNullOrEmpty()) {\n                    Text(\n                        text = "Esta fonte não oferece filtros.",\n                        style = MaterialTheme.typography.bodyMedium,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                    )\n                } else {\n                    // key() remonta as linhas ao redefinir, pra os\n                    // campos mostrarem o estado limpo.\n                    androidx.compose.runtime.key(versaoFiltros) {\n                        lista.forEach { filtro -> LinhaFiltro(filtro, traducoesFiltro) }\n                    }\n                }\n                Spacer(Modifier.height(16.dp))\n                // Rodape do print: Redefinir a esquerda, salvar e\n                // Filtrar em pilula a direita.\n                Row(\n                    modifier = Modifier.fillMaxWidth(),\n                    verticalAlignment = Alignment.CenterVertically,\n                ) {\n                    TextButton(\n                        onClick = {\n                            lista?.let { redefinirFiltros(it) }\n                            versaoFiltros++\n                        },\n                    ) {\n                        Text("Redefinir")\n                    }\n                    Spacer(Modifier.weight(1f))\n                    IconButton(\n                        onClick = {\n                            estadosFiltrosAntes = null\n                            mostrarFiltros = false\n                            listagem = ListagemAnime.BUSCA\n                            carregarPagina(proxima = false)\n                        },\n                    ) {\n                        Icon(\n                            imageVector = MaterialSymbols.Rounded.Save,\n                            contentDescription = "Salvar filtros e filtrar",\n                        )\n                    }\n                    Button(\n                        onClick = {\n                            estadosFiltrosAntes = null\n                            mostrarFiltros = false\n                            listagem = ListagemAnime.BUSCA\n                            carregarPagina(proxima = false)\n                        },\n                        shape = RoundedCornerShape(50),\n                    ) {\n                        Text("Filtrar")\n                    }\n                }\n                Spacer(Modifier.height(24.dp))\n            }\n',
    '            // Folha igual a do AniZen: Redefinir/salvar/Filtrar\n            // fixos no topo e os filtros rolando embaixo, pra lista\n            // de opcoes aberta nao esconder o rodape.\n            Column(\n                modifier = Modifier\n                    .fillMaxWidth()\n                    .fillMaxHeight(0.9f)\n                    .padding(horizontal = 16.dp),\n            ) {\n                val lista = filtros\n                var versaoFiltros by remember { mutableStateOf(0) }\n                // Rotulos e opcoes da fonte traduzidos em lote\n                // (Sort/Category/Tag em chines/ingles viram\n                // portugues); enquanto nao chega, fica o original.\n                val contextoFiltro = LocalContext.current\n                var traducoesFiltro by remember {\n                    mutableStateOf<Map<String, String>>(emptyMap())\n                }\n                LaunchedEffect(lista) {\n                    if (!lista.isNullOrEmpty()) {\n                        traducoesFiltro = TraducaoAutomatica.traduzirVarios(\n                            contextoFiltro,\n                            textosDosFiltros(lista),\n                        )\n                    }\n                }\n                Row(\n                    modifier = Modifier.fillMaxWidth(),\n                    verticalAlignment = Alignment.CenterVertically,\n                ) {\n                    TextButton(\n                        onClick = {\n                            lista?.let { redefinirFiltros(it) }\n                            versaoFiltros++\n                        },\n                    ) {\n                        Text("Redefinir")\n                    }\n                    Spacer(Modifier.weight(1f))\n                    IconButton(\n                        onClick = {\n                            estadosFiltrosAntes = null\n                            mostrarFiltros = false\n                            listagem = ListagemAnime.BUSCA\n                            carregarPagina(proxima = false)\n                        },\n                    ) {\n                        Icon(\n                            imageVector = MaterialSymbols.Rounded.Save,\n                            contentDescription = "Salvar filtros e filtrar",\n                        )\n                    }\n                    Button(\n                        onClick = {\n                            estadosFiltrosAntes = null\n                            mostrarFiltros = false\n                            listagem = ListagemAnime.BUSCA\n                            carregarPagina(proxima = false)\n                        },\n                        shape = RoundedCornerShape(50),\n                    ) {\n                        Text("Filtrar")\n                    }\n                }\n                HorizontalDivider()\n                Column(\n                    modifier = Modifier\n                        .fillMaxWidth()\n                        .weight(1f)\n                        .verticalScroll(rememberScrollState())\n                        .padding(vertical = 8.dp),\n                ) {\n                    if (lista.isNullOrEmpty()) {\n                        Text(\n                            text = "Esta fonte não oferece filtros.",\n                            style = MaterialTheme.typography.bodyMedium,\n                            color = MaterialTheme.colorScheme.onSurfaceVariant,\n                        )\n                    } else {\n                        // key() remonta as linhas ao redefinir, pra os\n                        // campos mostrarem o estado limpo.\n                        androidx.compose.runtime.key(versaoFiltros) {\n                            lista.forEach { filtro ->\n                                LinhaFiltro(filtro, traducoesFiltro)\n                            }\n                        }\n                    }\n                    Spacer(Modifier.height(24.dp))\n                }\n            }\n',
    'folha de filtros com cabecalho fixo no topo',
)

trocar(
    "fonte",
    '        is AnimeFilter.Select<*> -> {\n            var selecionado by remember(filtro) { mutableStateOf(filtro.state) }\n            var aberto by remember(filtro) { mutableStateOf(false) }\n            Box(modifier = Modifier.padding(vertical = 4.dp)) {\n                OutlinedTextField(\n                    value = t(\n                        filtro.values.getOrNull(selecionado)?.toString() ?: "",\n                    ),\n                    onValueChange = {},\n                    readOnly = true,\n                    label = { Text(t(filtro.name)) },\n                    trailingIcon = {\n                        Icon(\n                            imageVector = if (aberto) {\n                                MaterialSymbols.Rounded.KeyboardArrowUp\n                            } else {\n                                MaterialSymbols.Rounded.KeyboardArrowDown\n                            },\n                            contentDescription = null,\n                        )\n                    },\n                    singleLine = true,\n                    modifier = Modifier\n                        .fillMaxWidth()\n                        .clickable { aberto = true },\n                )\n                DropdownMenu(\n                    expanded = aberto,\n                    onDismissRequest = { aberto = false },\n                ) {\n                    filtro.values.forEachIndexed { indice, valor ->\n                        DropdownMenuItem(\n                            text = { Text(t(valor.toString())) },\n                            onClick = {\n                                selecionado = indice\n                                filtro.state = indice\n                                aberto = false\n                            },\n                        )\n                    }\n                }\n            }\n        }\n',
    '        is AnimeFilter.Select<*> -> {\n            var selecionado by remember(filtro) { mutableStateOf(filtro.state) }\n            var aberto by remember(filtro) { mutableStateOf(false) }\n            CampoFiltroComOpcoes(\n                rotulo = t(filtro.name),\n                valorAtual = t(\n                    filtro.values.getOrNull(selecionado)?.toString() ?: "",\n                ),\n                aberto = aberto,\n                onAlternar = { aberto = !aberto },\n                opcoes = filtro.values.map { t(it.toString()) },\n                indiceSelecionado = selecionado,\n                onEscolher = { indice ->\n                    selecionado = indice\n                    filtro.state = indice\n                    aberto = false\n                },\n            )\n        }\n',
    'Select com opcoes expandidas na folha',
)

trocar(
    "fonte",
    '        is AnimeFilter.Sort -> {\n            var selecao by remember(filtro) { mutableStateOf(filtro.state) }\n            var aberto by remember(filtro) { mutableStateOf(false) }\n            Box(modifier = Modifier.padding(vertical = 4.dp)) {\n                OutlinedTextField(\n                    value = selecao?.let { atual ->\n                        filtro.values.getOrNull(atual.index)\n                            ?.let {\n                                t(it) + if (atual.ascending) " \\u2191" else " \\u2193"\n                            }\n                    } ?: "Padrão da fonte",\n                    onValueChange = {},\n                    readOnly = true,\n                    label = { Text(t(filtro.name)) },\n                    trailingIcon = {\n                        Icon(\n                            imageVector = if (aberto) {\n                                MaterialSymbols.Rounded.KeyboardArrowUp\n                            } else {\n                                MaterialSymbols.Rounded.KeyboardArrowDown\n                            },\n                            contentDescription = null,\n                        )\n                    },\n                    singleLine = true,\n                    modifier = Modifier\n                        .fillMaxWidth()\n                        .clickable { aberto = true },\n                )\n                DropdownMenu(\n                    expanded = aberto,\n                    onDismissRequest = { aberto = false },\n                ) {\n                    filtro.values.forEachIndexed { indice, valor ->\n                        DropdownMenuItem(\n                            text = {\n                                Text(\n                                    t(valor) + when {\n                                        selecao?.index != indice -> ""\n                                        selecao?.ascending == true -> " \\u2191"\n                                        else -> " \\u2193"\n                                    },\n                                )\n                            },\n                            onClick = {\n                                // Tocar de novo na mesma opcao inverte\n                                // a direcao, como antes.\n                                val atual = selecao\n                                val nova = if (atual?.index == indice) {\n                                    AnimeFilter.Sort.Selection(\n                                        indice,\n                                        !atual.ascending,\n                                    )\n                                } else {\n                                    AnimeFilter.Sort.Selection(indice, true)\n                                }\n                                selecao = nova\n                                filtro.state = nova\n                                aberto = false\n                            },\n                        )\n                    }\n                }\n            }\n        }\n',
    '        is AnimeFilter.Sort -> {\n            var selecao by remember(filtro) { mutableStateOf(filtro.state) }\n            var aberto by remember(filtro) { mutableStateOf(false) }\n            CampoFiltroComOpcoes(\n                rotulo = t(filtro.name),\n                valorAtual = selecao?.let { atual ->\n                    filtro.values.getOrNull(atual.index)\n                        ?.let {\n                            t(it) + if (atual.ascending) " \\u2191" else " \\u2193"\n                        }\n                } ?: "Padrão da fonte",\n                aberto = aberto,\n                onAlternar = { aberto = !aberto },\n                opcoes = listOf("Padrão da fonte") +\n                    filtro.values.mapIndexed { indice, valor ->\n                        t(valor) + when {\n                            selecao?.index != indice -> ""\n                            selecao?.ascending == true -> " \\u2191"\n                            else -> " \\u2193"\n                        }\n                    },\n                indiceSelecionado = (selecao?.index ?: -1) + 1,\n                onEscolher = { indice ->\n                    if (indice == 0) {\n                        selecao = null\n                        filtro.state = null\n                    } else {\n                        // Tocar de novo na mesma opcao inverte a\n                        // direcao, como antes.\n                        val real = indice - 1\n                        val atual = selecao\n                        val nova = if (atual?.index == real) {\n                            AnimeFilter.Sort.Selection(real, !atual.ascending)\n                        } else {\n                            AnimeFilter.Sort.Selection(real, true)\n                        }\n                        selecao = nova\n                        filtro.state = nova\n                    }\n                    aberto = false\n                },\n            )\n        }\n',
    'Sort com opcoes expandidas na folha',
)

trocar(
    "fonte",
    '/** Um filtro da fonte, nos 8 tipos que a API define. */\n',
    '/**\n * Campo Select/Sort da folha de filtros: tocar abre as opcoes\n * expandidas dentro da propria folha, igual ao AniZen, com a\n * opcao atual marcada; tocar numa opcao escolhe e fecha. Antes\n * era um menu flutuante aberto por clickable num campo somente\n * leitura, que consome o toque: a lista nem sempre abria e,\n * quando abria, cobria os outros campos.\n */\n@Composable\nprivate fun CampoFiltroComOpcoes(\n    rotulo: String,\n    valorAtual: String,\n    aberto: Boolean,\n    onAlternar: () -> Unit,\n    opcoes: List<String>,\n    indiceSelecionado: Int,\n    onEscolher: (Int) -> Unit,\n) {\n    Box(modifier = Modifier.padding(vertical = 4.dp)) {\n        OutlinedTextField(\n            value = valorAtual,\n            onValueChange = {},\n            readOnly = true,\n            label = { Text(rotulo) },\n            trailingIcon = {\n                Icon(\n                    imageVector = if (aberto) {\n                        MaterialSymbols.Rounded.KeyboardArrowUp\n                    } else {\n                        MaterialSymbols.Rounded.KeyboardArrowDown\n                    },\n                    contentDescription = null,\n                )\n            },\n            singleLine = true,\n            modifier = Modifier.fillMaxWidth(),\n        )\n        // O campo somente leitura consome o toque (foco/selecao);\n        // esta camada transparente por cima e quem recebe o clique.\n        Box(\n            modifier = Modifier\n                .matchParentSize()\n                .clickable { onAlternar() },\n        )\n    }\n    if (aberto) {\n        Surface(\n            shape = RoundedCornerShape(12.dp),\n            color = MaterialTheme.colorScheme.surfaceContainerLow,\n            modifier = Modifier\n                .fillMaxWidth()\n                .padding(top = 4.dp, bottom = 8.dp),\n        ) {\n            Column(\n                modifier = Modifier\n                    .heightIn(max = 320.dp)\n                    .verticalScroll(rememberScrollState()),\n            ) {\n                opcoes.forEachIndexed { indice, opcao ->\n                    val atual = indice == indiceSelecionado\n                    Row(\n                        verticalAlignment = Alignment.CenterVertically,\n                        modifier = Modifier\n                            .fillMaxWidth()\n                            .clickable { onEscolher(indice) }\n                            .padding(horizontal = 12.dp, vertical = 10.dp),\n                    ) {\n                        RadioButton(selected = atual, onClick = null)\n                        Spacer(Modifier.width(8.dp))\n                        Text(\n                            text = opcao,\n                            style = MaterialTheme.typography.bodyMedium,\n                            fontWeight = if (atual) {\n                                FontWeight.Bold\n                            } else {\n                                FontWeight.Normal\n                            },\n                            color = if (atual) {\n                                MaterialTheme.colorScheme.primary\n                            } else {\n                                MaterialTheme.colorScheme.onSurface\n                            },\n                            modifier = Modifier.weight(1f),\n                        )\n                    }\n                }\n            }\n        }\n    }\n}\n\n/** Um filtro da fonte, nos 8 tipos que a API define. */\n',
    'componente CampoFiltroComOpcoes',
)

for chave, caminho in ARQUIVOS.items():
    if textos[chave] != originais[chave]:
        (RAIZ / caminho).write_text(textos[chave], encoding="utf-8")
        print("gravado:", caminho)

print("Pronto. Rode o Montar INKVERSE e confira os filtros da fonte.")
