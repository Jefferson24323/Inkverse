#!/usr/bin/env python3
# INKVERSE pacote 276: busca global de anime e
# busca unica no formato da busca de manga,
# dos prints anotados dele de 2027-01-01:
# "Quando abrir a lupa unica pra ir ser assim
# o formato" (campo Pesquisar no topo, chips
# Fixado / Todas / Ha resultados) e "Quando
# apertar em pesquisa, fique assim" (progresso
# 11/30, lista por fonte com idioma e seta,
# carregando, nenhum resultado e erro).
# Regra dele: tudo que pega no manga pega no
# anime.
# Conferido no codigo: os chips, o progresso
# em texto, a lista por fonte e os estados ja
# existiam (163, 171, 201); o formato era
# outro (titulo + subtitulo, campo em pilula
# com botao Buscar, tres fileiras de chips
# antes dos do manga, progresso so em texto,
# "Abrir fonte" em texto no grupo). E o estado
# morava em remember local: abrir um anime e
# voltar perdia busca, filtros, resultados e
# posicao (item da fila do plano 2027).
# O erro cru em ingles do print (fonte
# Donghua no Sekai) vinha do lado manga da
# busca unica, que mostrava e.message direto;
# o lado anime ja traduzia (mensagemErroFonte).
# O que entra:
# - topo igual ao manga reusando a mesma barra
#   de pesquisa dele (voltar + Pesquisar... +
#   X, Enter busca), sem titulo nem botao
#   Buscar;
# - linha de progresso com prontas/total e
#   Cancelar enquanto busca, igual ao print;
# - chips Fixado / Todas / Ha resultados logo
#   abaixo do campo, com divisor; os chips
#   proprios do anime (categoria do Play,
#   dublado/legendado) e da busca unica
#   (Todos/Mangas/Animes) continuam abaixo;
# - grupo da fonte com seta pra abrir a fonte,
#   carregando no centro e erro com icone e
#   mensagem em portugues nos dois lados;
# - estado segurado pelo ViewModel da entrada
#   (padrao do 266): voltar dos detalhes
#   mantem busca, filtros, resultados e
#   posicao, e a busca continua rodando.
# Sobre o 275, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Busca global igual ao manga
# (pacote 276)

Prints anotados do Jefferson em 2027-01-01:
"Quando abrir a lupa unica pra ir ser assim o
formato" sobre a busca de manga aberta (campo
Pesquisar no topo, chips Fixado / Todas / Ha
resultados) e "Quando apertar em pesquisa,
fique assim" sobre a busca rodando (progresso
11/30, lista por fonte com idioma e seta,
carregando, "Nenhum resultado encontrado" e
um erro cru em ingles de uma fonte).

## O que ja existia (nao refeito)

- Busca global de anime (163) e busca unica
  manga+anime (171), agrupadas por fonte com
  carregando/erro por fonte sem derrubar as
  outras, prazo por fonte (269) e pagina toda
  oculta carregando a proxima (265).
- Chips Fixado/Todas com escolha guardada e
  Ha resultados na mesma preferencia do manga
  (201), filtro dublado/legendado (103),
  categorias do Play (228) e ocultar o que ja
  esta na biblioteca (192).
- Erro do lado anime ja em portugues pela
  mensagemErroFonte.

## O que faltava e entrou

- Formato: titulo + subtitulo, campo em
  pilula com botao Buscar e tres fileiras de
  chips antes dos chips do manga. Agora o
  topo reusa a mesma barra de pesquisa do
  manga (voltar, Pesquisar..., X; Enter
  busca), com linha de progresso
  prontas/total e Cancelar, chips Fixado /
  Todas / Ha resultados logo abaixo e
  divisor. Chips proprios do anime e da
  busca unica continuam abaixo do divisor:
  sao funcoes sem equivalente no print.
- Grupo da fonte: seta pra abrir a fonte no
  lugar do texto "Abrir fonte", carregando
  no centro e erro com icone.
- Erro cru: o lado manga da busca unica
  mostrava a mensagem tecnica da fonte direto
  na tela (o erro em ingles do print). Agora
  passa pela mesma traducao do lado anime:
  mensagem clara em portugues, sem esconder
  que a fonte falhou.
- Estado ao voltar: busca, filtros,
  resultados e posicao moravam em remember
  local e sumiam ao abrir um anime e voltar.
  Agora moram em estado segurado pelo
  ViewModel da entrada de navegacao, padrao
  do pacote 266 e do manga; a busca continua
  rodando enquanto a pessoa olha os detalhes
  e so cancela ao sair da tela de vez ou no
  Cancelar. Fecha o item da fila do plano
  2027 "busca global de anime e busca unica
  mantendo busca/filtros/posicao".
"""

CHANGELOG = """
## INKVERSE pacote 276
- Busca global de anime e busca unica no
  formato da busca de manga (prints dele):
  barra de pesquisa do manga no topo, linha
  de progresso prontas/total com Cancelar,
  chips Fixado/Todas/Ha resultados logo
  abaixo com divisor, grupo da fonte com
  seta, carregando no centro e erro com
  icone. Erro do lado manga da busca unica
  nao sai mais cru em ingles: mesma mensagem
  em portugues do lado anime. Estado das
  duas buscas segurado pelo ViewModel da
  entrada (padrao 266): voltar dos detalhes
  mantem busca, filtros, resultados e
  posicao.
"""

RAIZ = pathlib.Path.cwd()
GATE = (
    RAIZ
    / "docs/architecture/INKVERSE-NAVEGAR-ANIME-IGUAL-MANGA-275.md"
)
if not GATE.exists():
    print("Pacote 275 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


def trocar_entre(caminho, inicio, fim, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(inicio) != 1 or texto.count(fim) != 1:
        print("Ancora de trecho nao unica em " + caminho)
        sys.exit(1)
    i = texto.index(inicio)
    j = texto.index(fim)
    if j < i:
        print("Trecho invertido em " + caminho)
        sys.exit(1)
    gravar(caminho, texto[:i] + novo + texto[j + len(fim):])


ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBuscaGlobal.kt"
)
UNIFICADA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "BuscaUnificada.kt"
)

# 1) Anime: imports da barra do manga, do
# progresso e do estado segurado (266).
trocar(
    ANIME,
    "import androidx.compose.foundation.lazy.LazyColumn\n",
    "import androidx.compose.foundation.lazy.LazyColumn\n"
    "import androidx.compose.foundation.lazy.LazyListState\n",
    "import androidx.compose.foundation.lazy.LazyListState",
)
trocar(
    ANIME,
    "import androidx.compose.material3.FilterChip\n",
    "import androidx.compose.material3.FilterChip\n"
    "import androidx.compose.material3.HorizontalDivider\n",
    "import androidx.compose.material3.HorizontalDivider",
)
trocar(
    ANIME,
    "import androidx.compose.material3.IconButton\n",
    "import androidx.compose.material3.IconButton\n"
    "import androidx.compose.material3.LinearProgressIndicator\n",
    "import androidx.compose.material3.LinearProgressIndicator",
)
trocar(
    ANIME,
    "import androidx.compose.ui.unit.dp\n",
    "import androidx.compose.ui.unit.dp\n"
    "import androidx.lifecycle.ViewModel\n"
    "import androidx.lifecycle.viewModelScope\n"
    "import androidx.lifecycle.viewmodel.compose.viewModel\n"
    "import androidx.lifecycle.viewmodel.initializer\n"
    "import androidx.lifecycle.viewmodel.viewModelFactory\n",
    "import androidx.lifecycle.ViewModel",
)
trocar(
    ANIME,
    "import eu.kanade.tachiyomi.animesource.model.SAnime\n",
    "import eu.kanade.tachiyomi.animesource.model.SAnime\n"
    "import eu.kanade.presentation.components.SearchToolbar\n",
    "import eu.kanade.presentation.components.SearchToolbar",
)
trocar(
    ANIME,
    "import mihon.icons.materialsymbols.automirroredrounded.ArrowBack\n",
    "import mihon.icons.materialsymbols.automirroredrounded.ArrowForward\n",
    "automirroredrounded.ArrowForward",
)
trocar(
    ANIME,
    "import mihon.icons.materialsymbols.rounded.DoneAll\n",
    "import mihon.icons.materialsymbols.rounded.DoneAll\n"
    "import mihon.icons.materialsymbols.rounded.Error\n",
    "import mihon.icons.materialsymbols.rounded.Error",
)

# 2) Anime: estado fora do composable, segurado
# pelo ViewModel da entrada (padrao 266).
trocar(
    ANIME,
    "@Composable\nfun AnimeBuscaGlobalScreen",
    """// INKVERSE pacote 276: estado da busca global
// fora do composable, segurado pelo ViewModel
// da entrada de navegacao (padrao do 266 e do
// manga): abrir um anime e voltar mantem busca,
// filtros, resultados e posicao, e a busca
// continua rodando nos detalhes.
private class AnimeBuscaGlobalEstado(
    termoInicial: String,
    filtroAudioInicial: Int,
    somenteFixadasInicial: Boolean,
    somenteComResultadoInicial: Boolean,
) {
    val busca = mutableStateOf(termoInicial)
    val termoBuscado = mutableStateOf("")
    val filtroAudio = mutableStateOf(filtroAudioInicial)
    val somenteFixadas = mutableStateOf(somenteFixadasInicial)
    val somenteComResultado =
        mutableStateOf(somenteComResultadoInicial)
    val tipoPlay = mutableStateOf<WatchContentType?>(null)
    val resultados =
        mutableStateOf<List<ResultadoBuscaGlobal>>(emptyList())
    val buscando = mutableStateOf(false)
    val tarefa = mutableStateOf<Job?>(null)
    val geracao = mutableStateOf(0)
    val iniciado = mutableStateOf(false)
    val lista = LazyListState()
}

private class AnimeBuscaGlobalEstadoViewModel(
    val estado: AnimeBuscaGlobalEstado,
) : ViewModel()

@Composable
fun AnimeBuscaGlobalScreen""",
    "private class AnimeBuscaGlobalEstado(",
)

# 3) Anime: ligacao do estado na tela.
trocar_entre(
    ANIME,
    "    val escopo = rememberCoroutineScope()\n",
    "    var geracao by remember { mutableStateOf(0) }\n",
    """    // INKVERSE pacote 276: estado segurado pelo
    // ViewModel da entrada; o escopo e o dele,
    // pra busca nao cancelar ao abrir detalhes.
    val estadoVm: AnimeBuscaGlobalEstadoViewModel = viewModel(
        factory = viewModelFactory {
            initializer {
                val appContext = context.applicationContext
                AnimeBuscaGlobalEstadoViewModel(
                    AnimeBuscaGlobalEstado(
                        termoInicial = estado
                            .termoBuscaGlobalPendente.orEmpty(),
                        filtroAudioInicial =
                            FiltroAudioAnime.ler(appContext),
                        somenteFixadasInicial =
                            BuscaAnimePreferencias
                                .somenteFixadas(appContext),
                        somenteComResultadoInicial =
                            appContext.appGraph
                                .sourcePreferences
                                .globalSearchFilterState.get(),
                    ),
                )
            }
        },
    )
    val estadoBusca = estadoVm.estado
    val escopo = estadoVm.viewModelScope

    var busca by estadoBusca.busca
    var termoBuscado by estadoBusca.termoBuscado
    // INKVERSE pacote 163: o interruptor saiu daqui e foi pra
    // Configuracoes -> Navegar, ja ativado; a busca so le a
    // preferencia guardada.
    val incluirAdultas = remember {
        BuscaAnimePreferencias.incluirFontes18(context)
    }
    var filtroAudio by estadoBusca.filtroAudio
    var somenteFixadas by estadoBusca.somenteFixadas
    var somenteComResultado by estadoBusca.somenteComResultado
    var tipoPlay by estadoBusca.tipoPlay
    var resultados by estadoBusca.resultados
    var buscando by estadoBusca.buscando
    var tarefa by estadoBusca.tarefa
    var geracao by estadoBusca.geracao
""",
    "val estadoVm: AnimeBuscaGlobalEstadoViewModel",
)

# 4) Anime: inicio uma vez so e sem cancelar ao
# sair da composicao (detalhes por cima).
trocar(
    ANIME,
    """    LaunchedEffect(Unit) {
        focoBusca.requestFocus()
""",
    """    LaunchedEffect(Unit) {
        if (estadoBusca.iniciado.value) {
            return@LaunchedEffect
        }
        estadoBusca.iniciado.value = true
""",
    "estadoBusca.iniciado.value = true",
)
trocar(
    ANIME,
    """    // Sair da tela cancela a busca: nada continua pedindo rede
    // por uma tela que ja fechou.
    DisposableEffect(Unit) {
        onDispose { tarefa?.cancel() }
    }

""",
    """    // INKVERSE pacote 276: sair pros detalhes nao
    // cancela mais a busca; ela cancela ao voltar
    // de vez (voltar) ou no Cancelar do progresso.

""",
    "sair pros detalhes nao",
)

# 5) Anime: topo igual ao manga (barra de
# pesquisa dele, progresso, chips e divisor);
# chips proprios do anime abaixo do divisor.
trocar_entre(
    ANIME,
    "        Row(\n"
    "            modifier = Modifier.fillMaxWidth(),\n"
    "            verticalAlignment = Alignment.CenterVertically,\n"
    "        ) {\n"
    "            IconButton(onClick = { voltar() }) {\n",
    """        Text(
            text = stringResource(
                MR.strings.ink_filtro_audio_explicacao,
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(top = 4.dp),
        )
""",
    """        // INKVERSE pacote 276: topo igual ao da
        // busca de manga, reusando a mesma barra
        // de pesquisa dele (print dele).
        SearchToolbar(
            searchQuery = busca,
            onChangeSearchQuery = { busca = it.orEmpty() },
            onSearch = { executarBusca(it, incluirAdultas) },
            onClickCloseSearch = { voltar() },
            navigateUp = { voltar() },
        )
        if (buscando && resultados.isNotEmpty()) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.padding(top = 4.dp),
            ) {
                LinearProgressIndicator(
                    progress = {
                        prontas / resultados.size.toFloat()
                    },
                    modifier = Modifier.weight(1f),
                )
                Spacer(Modifier.width(8.dp))
                Text(
                    text = prontas.toString() + " / " +
                        resultados.size.toString(),
                    style = MaterialTheme.typography.bodySmall,
                    color =
                        MaterialTheme.colorScheme.onSurfaceVariant,
                )
                TextButton(
                    onClick = {
                        geracao++
                        tarefa?.cancel()
                        buscando = false
                        resultados = resultados.map {
                            if (it.carregando) {
                                it.copy(
                                    carregando = false,
                                    erro = "Busca cancelada.",
                                )
                            } else {
                                it
                            }
                        }
                    },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            }
        }
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier.padding(top = 4.dp),
        ) {
            FilterChip(
                selected = somenteFixadas,
                onClick = {
                    somenteFixadas = true
                    BuscaAnimePreferencias
                        .definirSomenteFixadas(context, true)
                    if (termoBuscado.isNotBlank()) {
                        executarBusca(termoBuscado, incluirAdultas)
                    }
                },
                label = { Text(stringResource(MR.strings.pinned_sources)) },
                leadingIcon = {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Keep,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp),
                    )
                },
            )
            FilterChip(
                selected = !somenteFixadas,
                onClick = {
                    somenteFixadas = false
                    BuscaAnimePreferencias
                        .definirSomenteFixadas(context, false)
                    if (termoBuscado.isNotBlank()) {
                        executarBusca(termoBuscado, incluirAdultas)
                    }
                },
                label = { Text(stringResource(MR.strings.all)) },
                leadingIcon = {
                    Icon(
                        imageVector =
                        MaterialSymbols.Rounded.DoneAll,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp),
                    )
                },
            )
            FilterChip(
                selected = somenteComResultado,
                onClick = {
                    somenteComResultado = !somenteComResultado
                    context.appGraph.sourcePreferences
                        .globalSearchFilterState
                        .set(somenteComResultado)
                },
                label = { Text(stringResource(MR.strings.has_results)) },
                leadingIcon = {
                    Icon(
                        imageVector =
                        MaterialSymbols.Rounded.FilterList,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp),
                    )
                },
            )
        }
        HorizontalDivider(modifier = Modifier.padding(top = 4.dp))
        // INKVERSE pacote 228 (Etapa 5): chips de
        // categoria do Play; trocar a categoria
        // refaz a busca so nas fontes compativeis.
        LazyRow(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier.padding(top = 4.dp),
        ) {
            item {
                FilterChip(
                    selected = tipoPlay == null,
                    onClick = {
                        tipoPlay = null
                        if (termoBuscado.isNotBlank()) {
                            executarBusca(
                                termoBuscado,
                                incluirAdultas,
                                null,
                            )
                        }
                    },
                    label = {
                        Text(
                            stringResource(
                                MR.strings.ink_todos,
                            ),
                        )
                    },
                )
            }
            items(
                listOf(
                    WatchContentType.MOVIE,
                    WatchContentType.SERIES,
                    WatchContentType.ANIME,
                    WatchContentType.DRAMA,
                ),
            ) { tipo ->
                FilterChip(
                    selected = tipoPlay == tipo,
                    onClick = {
                        tipoPlay = tipo
                        if (termoBuscado.isNotBlank()) {
                            executarBusca(
                                termoBuscado,
                                incluirAdultas,
                                tipo,
                            )
                        }
                    },
                    label = {
                        Text(rotuloTipoPlay(tipo))
                    },
                )
            }
        }
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier.padding(top = 4.dp),
        ) {
            listOf(
                MR.strings.ink_todos,
                MR.strings.ink_dublado,
                MR.strings.ink_legendado,
            ).forEachIndexed { indice, rotulo ->
                FilterChip(
                    selected = filtroAudio == indice,
                    onClick = {
                        filtroAudio = indice
                        FiltroAudioAnime.salvar(context, indice)
                    },
                    label = { Text(stringResource(rotulo)) },
                )
            }
        }
        Text(
            text = stringResource(
                MR.strings.ink_filtro_audio_explicacao,
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(top = 4.dp),
        )
""",
    "topo igual ao da",
)

# 6) Anime: resumo sem repetir progresso nem
# cancelar (ja estao no topo) e lista com
# posicao guardada.
trocar_entre(
    ANIME,
    "                Spacer(Modifier.height(4.dp))\n"
    "                Row(verticalAlignment = Alignment.CenterVertically) {\n",
    "                LazyColumn(\n"
    "                    modifier = Modifier.fillMaxSize(),\n",
    """                if (!buscando) {
                    Spacer(Modifier.height(4.dp))
                    Text(
                        text = "\\"" + termoBuscado +
                            "\\": resultado em " +
                            comResultado.toString() + " de " +
                            resultados.size.toString() +
                            " fonte(s)",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
                LazyColumn(
                    state = estadoBusca.lista,
                    modifier = Modifier.fillMaxSize(),
""",
    "state = estadoBusca.lista",
)

# 7) Anime: grupo com seta, carregando no
# centro e erro com icone (print dele).
trocar(
    ANIME,
    """            TextButton(onClick = onAbrirFonte) {
                Text(stringResource(MR.strings.ink_abrir_fonte))
            }
""",
    """            IconButton(onClick = onAbrirFonte) {
                Icon(
                    imageVector =
                        MaterialSymbols.AutoMirroredRounded
                            .ArrowForward,
                    contentDescription =
                        stringResource(MR.strings.ink_abrir_fonte),
                )
            }
""",
    "AutoMirroredRounded\n                            .ArrowForward",
)
trocar(
    ANIME,
    """            resultado.carregando -> {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(18.dp),
                    )
                    Spacer(Modifier.width(10.dp))
                    Text(
                        text = stringResource(MR.strings.ink_buscando_nesta_fonte),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            resultado.erro != null -> {
                Text(
                    text = resultado.erro,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.error,
                )
            }
""",
    """            resultado.carregando -> {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 12.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(24.dp),
                    )
                }
            }
            resultado.erro != null -> {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.padding(vertical = 8.dp),
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Error,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        text = resultado.erro,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.error,
                    )
                }
            }
""",
    "MaterialSymbols.Rounded.Error",
)

# 8) Busca unica: imports iguais aos do anime.
trocar(
    UNIFICADA,
    "import androidx.compose.foundation.lazy.LazyColumn\n",
    "import androidx.compose.foundation.lazy.LazyColumn\n"
    "import androidx.compose.foundation.lazy.LazyListState\n",
    "import androidx.compose.foundation.lazy.LazyListState",
)
trocar(
    UNIFICADA,
    "import androidx.compose.material3.FilterChip\n",
    "import androidx.compose.material3.FilterChip\n"
    "import androidx.compose.material3.HorizontalDivider\n",
    "import androidx.compose.material3.HorizontalDivider",
)
trocar(
    UNIFICADA,
    "import androidx.compose.material3.IconButton\n",
    "import androidx.compose.material3.IconButton\n"
    "import androidx.compose.material3.LinearProgressIndicator\n",
    "import androidx.compose.material3.LinearProgressIndicator",
)
trocar(
    UNIFICADA,
    "import androidx.compose.ui.unit.dp\n",
    "import androidx.compose.ui.unit.dp\n"
    "import androidx.lifecycle.ViewModel\n"
    "import androidx.lifecycle.viewModelScope\n"
    "import androidx.lifecycle.viewmodel.compose.viewModel\n"
    "import androidx.lifecycle.viewmodel.initializer\n"
    "import androidx.lifecycle.viewmodel.viewModelFactory\n",
    "import androidx.lifecycle.ViewModel",
)
trocar(
    UNIFICADA,
    "import eu.kanade.tachiyomi.source.Source\n",
    "import eu.kanade.presentation.components.SearchToolbar\n"
    "import eu.kanade.tachiyomi.source.Source\n",
    "import eu.kanade.presentation.components.SearchToolbar",
)
trocar(
    UNIFICADA,
    "import mihon.icons.materialsymbols.automirroredrounded.ArrowBack\n",
    "import mihon.icons.materialsymbols.automirroredrounded.ArrowForward\n"
    "import mihon.icons.materialsymbols.rounded.DoneAll\n"
    "import mihon.icons.materialsymbols.rounded.Error\n"
    "import mihon.icons.materialsymbols.rounded.FilterList\n"
    "import mihon.icons.materialsymbols.rounded.Keep\n",
    "automirroredrounded.ArrowForward",
)

# 9) Busca unica: estado segurado (padrao 266).
trocar(
    UNIFICADA,
    "@Composable\nfun BuscaUnificadaScreen(",
    """// INKVERSE pacote 276: estado da busca unica
// fora do composable, segurado pelo ViewModel
// da entrada (padrao do 266): voltar dos
// detalhes mantem busca, filtros, resultados e
// posicao, igual a busca global de anime.
private class BuscaUnificadaEstado(
    termoInicial: String,
    midiaInicial: Int,
    filtroAudioInicial: Int,
    somenteFixadasInicial: Boolean,
    somenteComResultadoInicial: Boolean,
) {
    val busca = mutableStateOf(termoInicial)
    val termoBuscado = mutableStateOf("")
    val midia = mutableIntStateOf(midiaInicial)
    val filtroAudio = mutableIntStateOf(filtroAudioInicial)
    val somenteFixadas = mutableStateOf(somenteFixadasInicial)
    val somenteComResultado =
        mutableStateOf(somenteComResultadoInicial)
    val resultados =
        mutableStateOf<List<ResultadoBuscaUnificada>>(emptyList())
    val buscando = mutableStateOf(false)
    val carregandoFontes = mutableStateOf(true)
    val totalFontes = mutableIntStateOf(0)
    val tarefa = mutableStateOf<Job?>(null)
    val geracao = mutableIntStateOf(0)
    val iniciado = mutableStateOf(false)
    val lista = LazyListState()
}

private class BuscaUnificadaEstadoViewModel(
    val estado: BuscaUnificadaEstado,
) : ViewModel()

@Composable
fun BuscaUnificadaScreen(""",
    "private class BuscaUnificadaEstado(",
)
trocar_entre(
    UNIFICADA,
    "    val escopo = rememberCoroutineScope()\n",
    "    var geracao by remember { mutableIntStateOf(0) }\n",
    """    // INKVERSE pacote 276: estado segurado pelo
    // ViewModel da entrada; o escopo e o dele.
    val estadoVm: BuscaUnificadaEstadoViewModel = viewModel(
        factory = viewModelFactory {
            initializer {
                val appContext = context.applicationContext
                BuscaUnificadaEstadoViewModel(
                    BuscaUnificadaEstado(
                        termoInicial = termoInicial,
                        midiaInicial = midiaInicial,
                        filtroAudioInicial =
                            FiltroAudioAnime.ler(appContext),
                        somenteFixadasInicial =
                            BuscaAnimePreferencias
                                .somenteFixadas(appContext),
                        somenteComResultadoInicial =
                            appContext.appGraph
                                .sourcePreferences
                                .globalSearchFilterState.get(),
                    ),
                )
            }
        },
    )
    val estadoBusca = estadoVm.estado
    val escopo = estadoVm.viewModelScope

    var busca by estadoBusca.busca
    var termoBuscado by estadoBusca.termoBuscado
    var midia by estadoBusca.midia
    val incluirAdultas = remember {
        BuscaAnimePreferencias.incluirFontes18(context)
    }
    var filtroAudio by estadoBusca.filtroAudio
    var somenteFixadas by estadoBusca.somenteFixadas
    var somenteComResultado by estadoBusca.somenteComResultado
    var resultados by estadoBusca.resultados
    var buscando by estadoBusca.buscando
    var carregandoFontes by estadoBusca.carregandoFontes
    var totalFontes by estadoBusca.totalFontes
    var tarefa by estadoBusca.tarefa
    var geracao by estadoBusca.geracao
""",
    "val estadoVm: BuscaUnificadaEstadoViewModel",
)
trocar(
    UNIFICADA,
    """    LaunchedEffect(Unit) {
        focoBusca.requestFocus()
""",
    """    LaunchedEffect(Unit) {
        if (estadoBusca.iniciado.value) {
            return@LaunchedEffect
        }
        estadoBusca.iniciado.value = true
""",
    "estadoBusca.iniciado.value = true",
)
trocar(
    UNIFICADA,
    """    DisposableEffect(Unit) {
        onDispose { tarefa?.cancel() }
    }

""",
    """    // INKVERSE pacote 276: sair pros detalhes nao
    // cancela a busca; cancela ao voltar de vez
    // ou no Cancelar do progresso.

""",
    "sair pros detalhes nao",
)

# 10) Busca unica: erro do lado manga em
# portugues, sem mensagem tecnica crua.
trocar(
    UNIFICADA,
    """        base.copy(
            erro = (e.message ?: "Erro ao buscar nesta fonte.")
                .substringBefore("\\n"),
            carregando = false,
        )
""",
    """        base.copy(
            // INKVERSE pacote 276: mesma mensagem
            // em portugues do lado anime, sem o
            // erro tecnico cru em ingles na tela.
            erro = mensagemErroFonte(e).substringBefore("\\n"),
            carregando = false,
        )
""",
    "mesma mensagem",
)

# 11) Busca unica: topo igual ao manga; chips
# de midia e audio abaixo do divisor.
trocar_entre(
    UNIFICADA,
    "            Row(\n"
    "                modifier = Modifier.fillMaxWidth(),\n"
    "                verticalAlignment = Alignment.CenterVertically,\n"
    "            ) {\n"
    "                IconButton(\n",
    """                Text(
                    text = stringResource(
                        MR.strings.ink_filtro_audio_explicacao,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(top = 4.dp),
                )
            }
""",
    """            // INKVERSE pacote 276: topo igual ao
            // da busca de manga (print dele).
            SearchToolbar(
                searchQuery = busca,
                onChangeSearchQuery = { busca = it.orEmpty() },
                onSearch = { executarBusca(it) },
                onClickCloseSearch = {
                    tarefa?.cancel()
                    navigator.pop()
                },
                navigateUp = {
                    tarefa?.cancel()
                    navigator.pop()
                },
            )
            if (buscando && resultados.isNotEmpty()) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.padding(top = 4.dp),
                ) {
                    LinearProgressIndicator(
                        progress = {
                            prontas / resultados.size.toFloat()
                        },
                        modifier = Modifier.weight(1f),
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        text = prontas.toString() + " / " +
                            resultados.size.toString(),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                    TextButton(
                        onClick = {
                            geracao++
                            tarefa?.cancel()
                            buscando = false
                            resultados = resultados.map {
                                if (it.carregando) {
                                    it.copy(
                                        carregando = false,
                                        erro = "Busca cancelada.",
                                    )
                                } else {
                                    it
                                }
                            }
                        },
                    ) {
                        Text(
                            stringResource(MR.strings.ink_cancelar),
                        )
                    }
                }
            }
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier.padding(top = 4.dp),
            ) {
                FilterChip(
                    selected = somenteFixadas,
                    onClick = {
                        somenteFixadas = true
                        BuscaAnimePreferencias
                            .definirSomenteFixadas(context, true)
                        if (termoBuscado.isNotBlank()) {
                            executarBusca(termoBuscado)
                        }
                    },
                    label = {
                        Text(
                            stringResource(
                                MR.strings.pinned_sources,
                            ),
                        )
                    },
                    leadingIcon = {
                        Icon(
                            imageVector =
                                MaterialSymbols.Rounded.Keep,
                            contentDescription = null,
                            modifier = Modifier.size(18.dp),
                        )
                    },
                )
                FilterChip(
                    selected = !somenteFixadas,
                    onClick = {
                        somenteFixadas = false
                        BuscaAnimePreferencias
                            .definirSomenteFixadas(context, false)
                        if (termoBuscado.isNotBlank()) {
                            executarBusca(termoBuscado)
                        }
                    },
                    label = {
                        Text(stringResource(MR.strings.all))
                    },
                    leadingIcon = {
                        Icon(
                            imageVector =
                                MaterialSymbols.Rounded.DoneAll,
                            contentDescription = null,
                            modifier = Modifier.size(18.dp),
                        )
                    },
                )
                FilterChip(
                    selected = somenteComResultado,
                    onClick = {
                        somenteComResultado =
                            !somenteComResultado
                        context.appGraph.sourcePreferences
                            .globalSearchFilterState
                            .set(somenteComResultado)
                    },
                    label = {
                        Text(
                            stringResource(
                                MR.strings.has_results,
                            ),
                        )
                    },
                    leadingIcon = {
                        Icon(
                            imageVector =
                                MaterialSymbols.Rounded.FilterList,
                            contentDescription = null,
                            modifier = Modifier.size(18.dp),
                        )
                    },
                )
            }
            HorizontalDivider(
                modifier = Modifier.padding(top = 4.dp),
            )
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier.padding(top = 4.dp),
            ) {
                listOf(
                    MIDIA_TODOS to MR.strings.ink_todos,
                    MIDIA_MANGA to MR.strings.ink_mangas,
                    MIDIA_ANIME to MR.strings.ink_animes,
                ).forEach { (valor, rotulo) ->
                    FilterChip(
                        selected = midia == valor,
                        onClick = { midia = valor },
                        label = {
                            Text(stringResource(rotulo))
                        },
                    )
                }
            }
            if (midia != MIDIA_MANGA) {
                Row(
                    horizontalArrangement =
                        Arrangement.spacedBy(8.dp),
                ) {
                    listOf(
                        MR.strings.ink_todos,
                        MR.strings.ink_dublado,
                        MR.strings.ink_legendado,
                    ).forEachIndexed { indice, rotulo ->
                        FilterChip(
                            selected = filtroAudio == indice,
                            onClick = {
                                filtroAudio = indice
                                FiltroAudioAnime
                                    .salvar(context, indice)
                            },
                            label = {
                                Text(stringResource(rotulo))
                            },
                        )
                    }
                }
                Text(
                    text = stringResource(
                        MR.strings.ink_filtro_audio_explicacao,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme
                        .onSurfaceVariant,
                    modifier = Modifier.padding(top = 4.dp),
                )
            }
""",
    "topo igual ao",
)

# 12) Busca unica: resumo sem repetir progresso
# e lista com posicao guardada.
trocar_entre(
    UNIFICADA,
    "                    Spacer(Modifier.height(4.dp))\n"
    "                    Row(verticalAlignment = Alignment.CenterVertically) {\n",
    "                    LazyColumn(\n"
    "                        modifier = Modifier.fillMaxSize(),\n",
    """                    if (!buscando) {
                        Spacer(Modifier.height(4.dp))
                        Text(
                            text = "\\"" + termoBuscado +
                                "\\": resultado em " +
                                comResultado.toString() +
                                " de " +
                                resultadosFiltrados.size
                                    .toString() + " fonte(s)",
                            style = MaterialTheme.typography
                                .bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                    LazyColumn(
                        state = estadoBusca.lista,
                        modifier = Modifier.fillMaxSize(),
""",
    "state = estadoBusca.lista",
)

# 13) Busca unica: grupo com seta, carregando
# no centro e erro com icone.
trocar(
    UNIFICADA,
    """            TextButton(onClick = onAbrirFonte) {
                Text(stringResource(MR.strings.ink_abrir_fonte))
            }
""",
    """            IconButton(onClick = onAbrirFonte) {
                Icon(
                    imageVector =
                        MaterialSymbols.AutoMirroredRounded
                            .ArrowForward,
                    contentDescription =
                        stringResource(MR.strings.ink_abrir_fonte),
                )
            }
""",
    "AutoMirroredRounded\n                            .ArrowForward",
)
trocar(
    UNIFICADA,
    """            resultado.carregando -> {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(18.dp),
                    )
                    Spacer(Modifier.width(10.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_buscando_nesta_fonte,
                        ),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            resultado.erro != null -> {
                Text(
                    text = resultado.erro,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.error,
                )
            }
""",
    """            resultado.carregando -> {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 12.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(24.dp),
                    )
                }
            }
            resultado.erro != null -> {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.padding(vertical = 8.dp),
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Error,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        text = resultado.erro,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.error,
                    )
                }
            }
""",
    "MaterialSymbols.Rounded.Error",
)


# 14) Imports que o topo novo aposentou saem
# dos dois arquivos (getValue/setValue ficam:
# sao da delegacao by estado).
for arquivo in (ANIME, UNIFICADA):
    texto = ler(arquivo)
    for imp in (
        "import androidx.compose.foundation.text.KeyboardActions\n",
        "import androidx.compose.foundation.text.KeyboardOptions\n",
        "import androidx.compose.material3.Button\n",
        "import androidx.compose.material3.ButtonDefaults\n",
        "import androidx.compose.material3.OutlinedTextField\n",
        "import androidx.compose.runtime.DisposableEffect\n",
        "import androidx.compose.runtime.rememberCoroutineScope\n",
        "import androidx.compose.ui.focus.FocusRequester\n",
        "import androidx.compose.ui.focus.focusRequester\n",
        "import androidx.compose.ui.text.input.ImeAction\n",
        "import mihon.icons.materialsymbols.rounded.Close\n",
        "import mihon.icons.materialsymbols.rounded.Search\n",
    ):
        texto = texto.replace(imp, "", 1)
    gravar(arquivo, texto)

# 15) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-BUSCA-GLOBAL-IGUAL-MANGA-276.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 276" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "busca de animes ficou igual" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- A busca de animes ficou igual a de\n"
        "  mangas: campo Pesquisar no topo, chips\n"
        "  Fixado, Todas e Ha resultados, progresso\n"
        "  da busca e seta pra abrir a fonte. Erro\n"
        "  de fonte agora vem explicado em\n"
        "  portugues, e voltar de um anime mantem\n"
        "  a busca, os filtros e a posicao.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Anime search now matches manga search:\n"
        "  search field at the top, Pinned, All and\n"
        "  Has results chips, search progress and\n"
        "  an arrow to open the source. Source\n"
        "  errors are now explained in plain\n"
        "  language, and coming back from an anime\n"
        "  keeps your search, filters and position.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 276 aplicado.")
