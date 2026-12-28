#!/usr/bin/env python3
# INKVERSE - auditoria 31: busca global de animes.
#
# Item da lista de paridade: procurar o mesmo anime em todas as
# fontes instaladas de uma vez, igual ao AniZen/Aniyomi
# (Apache 2.0, comportamento adaptado com credito no README).
# Entrada: botao "Busca global em todas as fontes" no topo de
# Navegar -> Animes -> Fontes. Tela nova AnimeBuscaGlobal.kt:
# campo de busca, resultados agrupados por fonte com capa e
# titulo (traducao automatica do pacote 24), carregando/erro
# por fonte em portugues, no maximo 4 fontes ao mesmo tempo,
# timeout de 60s por fonte (chamarFonte), cancelar ao sair ou
# ao buscar de novo, fonte oculta pelo filtro fica de fora e
# fonte 18+ so entra com o interruptor ligado. Tocar na capa
# abre os detalhes de sempre.
# Idempotente e de estado parcialmente aplicado: rodar de novo
# nao duplica nada. Nao compila aqui; a compilacao real e no
# Montar INKVERSE.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
PASTA_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
)
NAVEGAR = RAIZ / (PASTA_ANIME + "AnimeBrowseTab.kt")
BUSCA_GLOBAL = RAIZ / (PASTA_ANIME + "AnimeBuscaGlobal.kt")
README = RAIZ / "README.md"

CONTEUDO_BUSCA_GLOBAL = 'package eu.kanade.tachiyomi.ui.browse.anime\n\nimport androidx.activity.compose.BackHandler\nimport androidx.compose.foundation.background\nimport androidx.compose.foundation.clickable\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Box\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.PaddingValues\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.Spacer\nimport androidx.compose.foundation.layout.aspectRatio\nimport androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.size\nimport androidx.compose.foundation.layout.width\nimport androidx.compose.foundation.lazy.LazyColumn\nimport androidx.compose.foundation.lazy.LazyRow\nimport androidx.compose.foundation.lazy.items\nimport androidx.compose.foundation.shape.RoundedCornerShape\nimport androidx.compose.foundation.text.KeyboardActions\nimport androidx.compose.foundation.text.KeyboardOptions\nimport androidx.compose.material3.Button\nimport androidx.compose.material3.ButtonDefaults\nimport androidx.compose.material3.CircularProgressIndicator\nimport androidx.compose.material3.Icon\nimport androidx.compose.material3.IconButton\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.OutlinedTextField\nimport androidx.compose.material3.Switch\nimport androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.DisposableEffect\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.draw.clip\nimport androidx.compose.ui.focus.FocusRequester\nimport androidx.compose.ui.focus.focusRequester\nimport androidx.compose.ui.graphics.Brush\nimport androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.layout.ContentScale\nimport androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.text.font.FontWeight\nimport androidx.compose.ui.text.input.ImeAction\nimport androidx.compose.ui.text.style.TextOverflow\nimport androidx.compose.ui.unit.dp\nimport coil3.compose.AsyncImage\nimport eu.kanade.tachiyomi.animesource.model.AnimeFilter\nimport eu.kanade.tachiyomi.animesource.model.AnimeFilterList\nimport eu.kanade.tachiyomi.animesource.model.SAnime\nimport eu.kanade.tachiyomi.util.TraducaoAutomatica\nimport kotlinx.coroutines.CancellationException\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.Job\nimport kotlinx.coroutines.async\nimport kotlinx.coroutines.awaitAll\nimport kotlinx.coroutines.coroutineScope\nimport kotlinx.coroutines.launch\nimport kotlinx.coroutines.sync.Semaphore\nimport kotlinx.coroutines.sync.withPermit\nimport kotlinx.coroutines.withContext\nimport mihon.core.navigation.AnimeDetailsRoute\nimport mihon.core.navigation.AnimeSourceRoute\nimport mihon.core.navigation.LocalNavigator\nimport mihon.icons.materialsymbols.MaterialSymbols\nimport mihon.icons.materialsymbols.automirroredrounded.ArrowBack\nimport mihon.icons.materialsymbols.rounded.Close\nimport mihon.icons.materialsymbols.rounded.Search\n\n// INKVERSE - Busca global de animes (auditoria 31).\n//\n// Mesmo lugar e comportamento da busca global do AniZen/Aniyomi\n// (Apache 2.0, adaptado): um toque em Navegar -> Animes -> Fontes\n// abre esta tela, que procura o mesmo texto em todas as fontes\n// instaladas e agrupa os resultados por fonte, cada fonte com o\n// seu carregando/erro sem derrubar as outras. Fonte oculta pelo\n// filtro de fontes nao entra, e fonte 18+ so entra com o\n// interruptor ligado. Tocar numa capa abre os detalhes de sempre.\n\nprivate data class ResultadoBuscaGlobal(\n    val fonte: FonteAnimeCarregada,\n    val animes: List<SAnime> = emptyList(),\n    val erro: String? = null,\n    val carregando: Boolean = true,\n)\n\n// No maximo 4 fontes buscando ao mesmo tempo: com dezenas de\n// extensoes instaladas, disparar tudo de uma vez trava a rede e\n// as proprias fontes. As outras esperam a vez na fila.\nprivate const val FONTES_AO_MESMO_TEMPO = 4\n\n// Teto por fonte na fileira de capas; o resto fica na fonte,\n// pelo botao "Abrir fonte" do cabecalho do grupo.\nprivate const val RESULTADOS_POR_FONTE = 30\n\n@Composable\nfun AnimeBuscaGlobalContent(\n    estado: AnimeCatalogoState,\n    contentPadding: PaddingValues,\n) {\n    val context = LocalContext.current\n    val navigator = LocalNavigator.current\n    val escopo = rememberCoroutineScope()\n    val focoBusca = remember { FocusRequester() }\n\n    var busca by remember { mutableStateOf("") }\n    var termoBuscado by remember { mutableStateOf("") }\n    var incluirAdultas by remember {\n        mutableStateOf(estado.soAdultasFontes)\n    }\n    var resultados by remember {\n        mutableStateOf<List<ResultadoBuscaGlobal>>(emptyList())\n    }\n    var buscando by remember { mutableStateOf(false) }\n    var tarefa by remember { mutableStateOf<Job?>(null) }\n    var geracao by remember { mutableStateOf(0) }\n\n    fun voltar() {\n        tarefa?.cancel()\n        estado.mostrarBuscaGlobal = false\n    }\n\n    fun abrirAnime(fonte: FonteAnimeCarregada, anime: SAnime) {\n        AnimeFontes.lembrarAnime(fonte.id, anime)\n        navigator.push(AnimeDetailsRoute(fonte.id, anime.url))\n    }\n\n    fun executarBusca(textoAlvo: String, incluirAdultasAlvo: Boolean) {\n        val texto = textoAlvo.trim()\n        if (texto.isBlank()) return\n        // Busca nova cancela a anterior: resposta velha nunca\n        // sobrescreve o resultado da busca atual.\n        geracao++\n        val minhaGeracao = geracao\n        tarefa?.cancel()\n        termoBuscado = texto\n        val fontes = estado.fontesCarregadas.filter { carregada ->\n            val chave = "fonte:" + carregada.id\n            chave !in estado.fontesDesativadas &&\n                carregada.pacote !in estado.fontesDesativadas &&\n                (incluirAdultasAlvo || !carregada.adulta)\n        }\n        resultados = fontes.map { ResultadoBuscaGlobal(fonte = it) }\n        buscando = fontes.isNotEmpty()\n        if (fontes.isEmpty()) return\n        tarefa = escopo.launch {\n            try {\n                val permissoes = Semaphore(FONTES_AO_MESMO_TEMPO)\n                coroutineScope {\n                    fontes.map { carregada ->\n                        async {\n                            permissoes.withPermit {\n                                val resultado = try {\n                                    val pagina = chamarFonte {\n                                        withContext(Dispatchers.IO) {\n                                            val fonte = carregada.fonte\n                                            val filtros = try {\n                                                fonte.getFilterList()\n                                            } catch (e: Throwable) {\n                                                AnimeFilterList()\n                                            }\n                                            // Com texto, filtro so de\n                                            // cabecalho/separador sai,\n                                            // igual a tela da fonte.\n                                            val uteis = AnimeFilterList(\n                                                filtros.filter {\n                                                    it !is AnimeFilter.Header &&\n                                                        it !is AnimeFilter.Separator\n                                                },\n                                            )\n                                            fonte.getSearchAnime(\n                                                1,\n                                                texto,\n                                                uteis,\n                                            )\n                                        }\n                                    }\n                                    ResultadoBuscaGlobal(\n                                        fonte = carregada,\n                                        animes = sanitizarAnimes(\n                                            pagina.animes,\n                                        ).take(RESULTADOS_POR_FONTE),\n                                        carregando = false,\n                                    )\n                                } catch (e: CancellationException) {\n                                    throw e\n                                } catch (e: Throwable) {\n                                    ResultadoBuscaGlobal(\n                                        fonte = carregada,\n                                        erro = mensagemErroFonte(e)\n                                            .substringBefore("\\n"),\n                                        carregando = false,\n                                    )\n                                }\n                                if (minhaGeracao == geracao) {\n                                    resultados = resultados.map {\n                                        if (it.fonte.id == carregada.id) {\n                                            resultado\n                                        } else {\n                                            it\n                                        }\n                                    }\n                                }\n                            }\n                        }\n                    }.awaitAll()\n                }\n            } catch (e: CancellationException) {\n                throw e\n            } finally {\n                if (minhaGeracao == geracao) {\n                    buscando = false\n                }\n            }\n        }\n    }\n\n    LaunchedEffect(Unit) {\n        focoBusca.requestFocus()\n        if (estado.fontesCarregadas.isEmpty()) {\n            estado.carregandoFontes = true\n            AnimeFontes.carregar(context)\n            estado.fontesCarregadas = AnimeFontes.fontes\n            estado.errosFontes = AnimeFontes.erros\n            estado.carregandoFontes = false\n        }\n    }\n\n    // Sair da tela cancela a busca: nada continua pedindo rede\n    // por uma tela que ja fechou.\n    DisposableEffect(Unit) {\n        onDispose { tarefa?.cancel() }\n    }\n\n    BackHandler { voltar() }\n\n    val prontas = resultados.count { !it.carregando }\n    val comResultado = resultados.count { it.animes.isNotEmpty() }\n\n    Column(\n        modifier = Modifier\n            .fillMaxSize()\n            .padding(horizontal = 16.dp),\n    ) {\n        Row(\n            modifier = Modifier.fillMaxWidth(),\n            verticalAlignment = Alignment.CenterVertically,\n        ) {\n            IconButton(onClick = { voltar() }) {\n                Icon(\n                    imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,\n                    contentDescription = "Voltar",\n                )\n            }\n            Column(modifier = Modifier.weight(1f)) {\n                Text(\n                    text = "Busca global",\n                    style = MaterialTheme.typography.titleLarge,\n                    fontWeight = FontWeight.Bold,\n                    color = MaterialTheme.colorScheme.onSurface,\n                )\n                Text(\n                    text = "Em todas as fontes de anime instaladas",\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n        }\n        Spacer(Modifier.height(8.dp))\n        Row(verticalAlignment = Alignment.CenterVertically) {\n            OutlinedTextField(\n                value = busca,\n                onValueChange = { busca = it },\n                placeholder = { Text("Nome do anime...") },\n                leadingIcon = {\n                    Icon(\n                        imageVector = MaterialSymbols.Rounded.Search,\n                        contentDescription = null,\n                    )\n                },\n                trailingIcon = if (busca.isNotEmpty()) {\n                    {\n                        IconButton(onClick = { busca = "" }) {\n                            Icon(\n                                imageVector = MaterialSymbols.Rounded.Close,\n                                contentDescription = "Limpar",\n                            )\n                        }\n                    }\n                } else {\n                    null\n                },\n                singleLine = true,\n                shape = RoundedCornerShape(50),\n                keyboardOptions = KeyboardOptions(\n                    imeAction = ImeAction.Search,\n                ),\n                keyboardActions = KeyboardActions(\n                    onSearch = { executarBusca(busca, incluirAdultas) },\n                ),\n                modifier = Modifier\n                    .weight(1f)\n                    .focusRequester(focoBusca),\n            )\n            Spacer(Modifier.width(8.dp))\n            Button(\n                onClick = { executarBusca(busca, incluirAdultas) },\n                shape = RoundedCornerShape(50),\n                colors = ButtonDefaults.buttonColors(\n                    containerColor = Color.Transparent,\n                ),\n                modifier = Modifier.background(\n                    brush = Brush.horizontalGradient(\n                        listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),\n                    ),\n                    shape = RoundedCornerShape(50),\n                ),\n            ) {\n                Text(text = "Buscar", color = Color.White)\n            }\n        }\n        Row(\n            modifier = Modifier.fillMaxWidth(),\n            verticalAlignment = Alignment.CenterVertically,\n        ) {\n            Text(\n                text = "Incluir fontes 18+",\n                style = MaterialTheme.typography.bodyMedium,\n                color = MaterialTheme.colorScheme.onSurface,\n                modifier = Modifier.weight(1f),\n            )\n            Switch(\n                checked = incluirAdultas,\n                onCheckedChange = { novo ->\n                    incluirAdultas = novo\n                    if (termoBuscado.isNotBlank()) {\n                        executarBusca(termoBuscado, novo)\n                    }\n                },\n            )\n        }\n        when {\n            estado.carregandoFontes &&\n                estado.fontesCarregadas.isEmpty() -> {\n                Spacer(Modifier.height(16.dp))\n                Row(verticalAlignment = Alignment.CenterVertically) {\n                    CircularProgressIndicator(\n                        modifier = Modifier.size(20.dp),\n                    )\n                    Spacer(Modifier.width(12.dp))\n                    Text(\n                        text = "Carregando fontes instaladas...",\n                        style = MaterialTheme.typography.bodyMedium,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                    )\n                }\n            }\n            estado.fontesCarregadas.isEmpty() -> {\n                Spacer(Modifier.height(16.dp))\n                Text(\n                    text = "Nenhuma fonte de anime instalada ainda. " +\n                        "Instale uma na aba Extensões, aqui do lado, " +\n                        "e volte pra buscar em todas de uma vez.",\n                    style = MaterialTheme.typography.bodyMedium,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n            termoBuscado.isBlank() -> {\n                Spacer(Modifier.height(16.dp))\n                Text(\n                    text = "Digite o nome e toque em Buscar: o " +\n                        "INKVERSE procura em " +\n                        estado.fontesCarregadas.size.toString() +\n                        " fonte(s) instalada(s) ao mesmo tempo e " +\n                        "agrupa o resultado por fonte. Fonte " +\n                        "oculta pelo filtro de fontes fica de fora.",\n                    style = MaterialTheme.typography.bodyMedium,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n            resultados.isEmpty() -> {\n                Spacer(Modifier.height(16.dp))\n                Text(\n                    text = "Nenhuma fonte entrou nesta busca: as " +\n                        "instaladas estão ocultas pelo filtro de " +\n                        "fontes ou são 18+ com o interruptor " +\n                        "desligado.",\n                    style = MaterialTheme.typography.bodyMedium,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n            else -> {\n                Spacer(Modifier.height(4.dp))\n                Row(verticalAlignment = Alignment.CenterVertically) {\n                    Text(\n                        text = if (buscando) {\n                            "Buscando \\"" + termoBuscado + "\\" em " +\n                                resultados.size.toString() +\n                                " fonte(s)... " + prontas.toString() +\n                                " pronta(s)"\n                        } else {\n                            "\\"" + termoBuscado + "\\": resultado em " +\n                                comResultado.toString() + " de " +\n                                resultados.size.toString() + " fonte(s)"\n                        },\n                        style = MaterialTheme.typography.bodySmall,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                        modifier = Modifier.weight(1f),\n                    )\n                    if (buscando) {\n                        TextButton(\n                            onClick = {\n                                geracao++\n                                tarefa?.cancel()\n                                buscando = false\n                                resultados = resultados.map {\n                                    if (it.carregando) {\n                                        it.copy(\n                                            carregando = false,\n                                            erro = "Busca cancelada.",\n                                        )\n                                    } else {\n                                        it\n                                    }\n                                }\n                            },\n                        ) {\n                            Text("Cancelar")\n                        }\n                    }\n                }\n                LazyColumn(\n                    modifier = Modifier.fillMaxSize(),\n                    contentPadding = PaddingValues(\n                        bottom = contentPadding\n                            .calculateBottomPadding() + 16.dp,\n                    ),\n                ) {\n                    items(\n                        resultados,\n                        key = { it.fonte.id },\n                    ) { resultado ->\n                        GrupoBuscaGlobal(\n                            resultado = resultado,\n                            onAbrirFonte = {\n                                estado.ultimaFonteId = resultado.fonte.id\n                                AnimeFontes.registrarUltimaFonte(\n                                    context,\n                                    resultado.fonte.id,\n                                )\n                                navigator.push(\n                                    AnimeSourceRoute(resultado.fonte.id),\n                                )\n                            },\n                            onAbrirAnime = { anime ->\n                                abrirAnime(resultado.fonte, anime)\n                            },\n                        )\n                    }\n                }\n            }\n        }\n    }\n}\n\n@Composable\nprivate fun GrupoBuscaGlobal(\n    resultado: ResultadoBuscaGlobal,\n    onAbrirFonte: () -> Unit,\n    onAbrirAnime: (SAnime) -> Unit,\n) {\n    val fonte = resultado.fonte\n    Column(modifier = Modifier.fillMaxWidth()) {\n        Row(\n            modifier = Modifier\n                .fillMaxWidth()\n                .padding(top = 16.dp, bottom = 8.dp),\n            verticalAlignment = Alignment.CenterVertically,\n        ) {\n            Column(modifier = Modifier.weight(1f)) {\n                Text(\n                    text = fonte.nome,\n                    style = MaterialTheme.typography.titleMedium,\n                    fontWeight = FontWeight.SemiBold,\n                    maxLines = 1,\n                    overflow = TextOverflow.Ellipsis,\n                    color = MaterialTheme.colorScheme.onSurface,\n                )\n                Text(\n                    text = rotuloIdiomaBusca(fonte.idioma) +\n                        if (fonte.adulta) " \\u2022 18+" else "",\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n            TextButton(onClick = onAbrirFonte) {\n                Text("Abrir fonte")\n            }\n        }\n        when {\n            resultado.carregando -> {\n                Row(verticalAlignment = Alignment.CenterVertically) {\n                    CircularProgressIndicator(\n                        modifier = Modifier.size(18.dp),\n                    )\n                    Spacer(Modifier.width(10.dp))\n                    Text(\n                        text = "Buscando nesta fonte...",\n                        style = MaterialTheme.typography.bodySmall,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                    )\n                }\n            }\n            resultado.erro != null -> {\n                Text(\n                    text = resultado.erro,\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.error,\n                )\n            }\n            resultado.animes.isEmpty() -> {\n                Text(\n                    text = "Nenhum resultado nesta fonte.",\n                    style = MaterialTheme.typography.bodySmall,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n            else -> {\n                LazyRow(\n                    horizontalArrangement = Arrangement.spacedBy(8.dp),\n                ) {\n                    items(\n                        resultado.animes,\n                        key = { it.url },\n                    ) { anime ->\n                        CapaBuscaGlobal(\n                            anime = anime,\n                            onClick = { onAbrirAnime(anime) },\n                        )\n                    }\n                }\n            }\n        }\n    }\n}\n\n@Composable\nprivate fun CapaBuscaGlobal(anime: SAnime, onClick: () -> Unit) {\n    val degradeTitulo = Brush.verticalGradient(\n        colors = listOf(\n            Color.Transparent,\n            Color.Black.copy(alpha = 0.85f),\n        ),\n    )\n    Box(\n        modifier = Modifier\n            .width(112.dp)\n            .aspectRatio(0.68f)\n            .clip(RoundedCornerShape(16.dp))\n            .background(MaterialTheme.colorScheme.surfaceVariant)\n            .clickable(onClick = onClick),\n        contentAlignment = Alignment.Center,\n    ) {\n        val capa = anime.thumbnail_url\n        if (!capa.isNullOrBlank()) {\n            AsyncImage(\n                model = capa,\n                contentDescription = anime.title,\n                contentScale = ContentScale.Crop,\n                modifier = Modifier.fillMaxSize(),\n            )\n        } else {\n            Text(\n                text = anime.title.take(1).uppercase(),\n                style = MaterialTheme.typography.headlineLarge,\n                fontWeight = FontWeight.Bold,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n            )\n        }\n        Box(\n            modifier = Modifier\n                .fillMaxWidth()\n                .height(72.dp)\n                .align(Alignment.BottomCenter)\n                .background(degradeTitulo),\n        )\n        Text(\n            text = TraducaoAutomatica.textoTraduzido(anime.title),\n            style = MaterialTheme.typography.bodySmall,\n            fontWeight = FontWeight.Bold,\n            color = Color.White,\n            maxLines = 2,\n            overflow = TextOverflow.Ellipsis,\n            modifier = Modifier\n                .align(Alignment.BottomStart)\n                .padding(horizontal = 8.dp, vertical = 8.dp),\n        )\n    }\n}\n\nprivate fun rotuloIdiomaBusca(idioma: String): String = when (idioma) {\n    "all" -> "Múltiplos"\n    "pt-BR", "pt" -> "Português"\n    "en" -> "Inglês"\n    "es" -> "Espanhol"\n    "ja" -> "Japonês"\n    "ko" -> "Coreano"\n    "zh" -> "Chinês"\n    "" -> "Idioma da fonte"\n    else -> idioma.uppercase()\n}\n'

# 1. Interruptor da tela no estado compartilhado das abas.
ANCORA_ESTADO = (
    "    var mostrarFiltroExtensoes by mutableStateOf(false)\n"
)
NOVO_ESTADO = ANCORA_ESTADO + (
    "    var mostrarBuscaGlobal by mutableStateOf(false)\n"
)

# 2. A aba Fontes troca o conteudo pela tela de busca global,
# do mesmo jeito que ja troca pela tela de filtrar fontes.
ANCORA_TELA = (
    "    if (estado.mostrarFiltroFontes) {\n"
    "        FiltroFontesAnimeContent(\n"
    "            estado = estado,\n"
    "            fontes = fontes,\n"
    "            contentPadding = contentPadding,\n"
    "        )\n"
    "        return\n"
    "    }\n"
)
NOVA_TELA = ANCORA_TELA + (
    "\n"
    "    if (estado.mostrarBuscaGlobal) {\n"
    "        AnimeBuscaGlobalContent(\n"
    "            estado = estado,\n"
    "            contentPadding = contentPadding,\n"
    "        )\n"
    "        return\n"
    "    }\n"
)

# 3. Botao de entrada logo abaixo da linha de pesquisa das
# fontes, visivel sem abrir menu nenhum.
ANCORA_BOTAO = (
    "        if (estado.carregandoFontes) {\n"
    "            Spacer(Modifier.height(8.dp))\n"
    "            Text(\n"
    "                text = \"Carregando fontes instaladas...\",\n"
)
NOVO_BOTAO = (
    "        Spacer(Modifier.height(8.dp))\n"
    "        Button(\n"
    "            onClick = { estado.mostrarBuscaGlobal = true },\n"
    "            shape = RoundedCornerShape(50),\n"
    "            colors = ButtonDefaults.buttonColors(\n"
    "                containerColor = Color.Transparent,\n"
    "            ),\n"
    "            modifier = Modifier\n"
    "                .fillMaxWidth()\n"
    "                .background(\n"
    "                    brush = Brush.horizontalGradient(\n"
    "                        listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),\n"
    "                    ),\n"
    "                    shape = RoundedCornerShape(50),\n"
    "                ),\n"
    "        ) {\n"
    "            Icon(\n"
    "                imageVector = MaterialSymbols.Rounded.Search,\n"
    "                contentDescription = null,\n"
    "                tint = Color.White,\n"
    "            )\n"
    "            Spacer(Modifier.width(8.dp))\n"
    "            Text(\n"
    "                text = \"Busca global em todas as fontes\",\n"
    "                color = Color.White,\n"
    "                fontWeight = FontWeight.Bold,\n"
    "            )\n"
    "        }\n"
) + ANCORA_BOTAO

# 4. Credito no README: a busca global entra na lista do que
# veio da referencia AniZen/Aniyomi.
ANCORA_README = "da fonte aberta e dos detalhes de anime"
NOVO_README = (
    "da fonte aberta, dos detalhes de anime e da busca global"
)


def aplicar(texto, ancora, novo, rotulo, falhas):
    if novo in texto:
        print("ja aplicado: " + rotulo)
        return texto
    if ancora in texto:
        print("aplicado: " + rotulo)
        return texto.replace(ancora, novo, 1)
    print("aviso: trecho nao encontrado: " + rotulo, file=sys.stderr)
    falhas.append(rotulo)
    return texto


def main() -> int:
    falhas = []
    if not NAVEGAR.exists():
        print("erro: AnimeBrowseTab.kt nao encontrado", file=sys.stderr)
        return 1
    texto = NAVEGAR.read_text(encoding="utf-8")
    texto = aplicar(
        texto, ANCORA_ESTADO, NOVO_ESTADO,
        "estado da busca global", falhas,
    )
    texto = aplicar(
        texto, ANCORA_TELA, NOVA_TELA,
        "tela de busca global na aba Fontes", falhas,
    )
    texto = aplicar(
        texto, ANCORA_BOTAO, NOVO_BOTAO,
        "botao de busca global", falhas,
    )
    NAVEGAR.write_text(texto, encoding="utf-8")

    if BUSCA_GLOBAL.exists() and (
        BUSCA_GLOBAL.read_text(encoding="utf-8") == CONTEUDO_BUSCA_GLOBAL
    ):
        print("ja aplicado: AnimeBuscaGlobal.kt")
    else:
        BUSCA_GLOBAL.write_text(
            CONTEUDO_BUSCA_GLOBAL, encoding="utf-8",
        )
        print("aplicado: AnimeBuscaGlobal.kt")

    if README.exists():
        readme = README.read_text(encoding="utf-8")
        readme = aplicar(
            readme, ANCORA_README, NOVO_README,
            "credito da busca global no README", falhas,
        )
        README.write_text(readme, encoding="utf-8")
    else:
        print("aviso: README.md nao encontrado", file=sys.stderr)
        falhas.append("README")

    if falhas:
        print(
            "terminou com avisos: " + ", ".join(falhas),
            file=sys.stderr,
        )
        return 1
    print("pacote 31 pronto: busca global de animes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
