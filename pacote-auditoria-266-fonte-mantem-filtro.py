#!/usr/bin/env python3
# INKVERSE pacote 266: voltar dos detalhes nao
# reinicia a fonte aberta. Relato dele de
# 2027-01-01: "quando to em uma fonte pesquisando
# quando filtro pra achar uma coisa que procuro eu
# clico no que eu quero e quando volto dps que
# clicei ele reiniciar e preciso colocar o filtro
# de novo".
# Causa: a tela da fonte de anime guardava tudo
# (listagem, busca, filtros, animes carregados,
# pagina, selecao) em remember local do
# composable. Ao abrir os detalhes, a tela sai da
# composicao e o remember e descartado; na volta,
# a tela nascia do zero e recarregava a primeira
# pagina sem busca nem filtro. O lado manga ja
# guardava no BrowseSourceViewModel, que sobrevive
# na pilha de navegacao, conferido.
# Correcao: o estado da fonte de anime mora num
# AnimeFonteEstado segurado por um ViewModel da
# entrada de navegacao (o mesmo mecanismo do
# manga), e as cargas rodam no viewModelScope, sem
# morrer ao abrir os detalhes. Voltar mantem
# busca, filtros, paginas carregadas e rolagem;
# sair da fonte de vez descarta o estado, como
# antes. Sem texto novo, sem migracao.
# Sobre o 265, sem desfazer pacote anterior.
# Idempotente e convergente de parcial.
import pathlib
import sys

DOC = """# INKVERSE — fonte mantem busca e filtro (pacote 266)

Relato do Jefferson em 2027-01-01: "quando to em
uma fonte pesquisando quando filtro pra achar uma
coisa que procuro eu clico no que eu quero e
quando volto dps que clicei ele reiniciar e
preciso colocar o filtro de novo".

## Causa

- A tela da fonte de anime guardava o estado
  inteiro em `remember` local do composable:
  listagem (Popular/Recentes/busca), texto da
  busca, filtros da fonte com os estados
  aplicados, animes carregados, pagina, selecao e
  o resto.
- Ao tocar num titulo, os detalhes entram na
  pilha e a tela da fonte sai da composicao; o
  `remember` e descartado. Na volta, a tela
  nascia do zero: Popular pagina 1, sem busca,
  sem filtro, sem rolagem.
- As cargas rodavam no escopo do composable, que
  tambem morre ao sair da tela: pagina carregando
  ao abrir um titulo era cancelada.
- O lado manga ja estava certo, conferido: busca,
  filtros e listagem moram no
  `BrowseSourceViewModel`, e o ViewModel da
  entrada de navegacao sobrevive enquanto a tela
  esta na pilha. A rolagem da grade usa o estado
  salvavel padrao.

## Correcao

- Novo `AnimeFonteEstado` com os mesmos campos,
  segurado por `AnimeFonteEstadoViewModel`, um
  ViewModel comum da entrada de navegacao (sem
  registro no grafo de injecao, sem dependencia
  nova: `lifecycle-viewmodel-compose` ja esta no
  app). A tela le e escreve nos mesmos nomes, por
  delegacao.
- Cargas e acoes da tela rodam no
  `viewModelScope`: abrir os detalhes nao cancela
  a pagina que estava carregando.
- Voltar dos detalhes mantem listagem, busca,
  filtros aplicados, paginas ja carregadas,
  selecao e posicao da grade/lista, sem
  recarregar do zero. Sair da fonte de vez (a
  entrada sai da pilha) descarta o estado e abrir
  de novo comeca limpo, como antes. Duas entradas
  da mesma fonte empilhadas tem estados
  separados.
- O que e so da folha aberta continua local:
  folha de filtros aberta e a foto dos estados
  pra cancelar.
- Mesma classe de erro conferida fora da fonte:
  busca global de anime e busca unica ainda
  guardam estado em `remember` local e reiniciam
  ao voltar dos detalhes; ficam registradas pra
  proxima leva, sem misturar neste pacote. A
  busca global de manga ja tem ViewModel.
- Sem texto novo de tela, sem migracao, nada
  apagado.
"""

CHANGELOG = """
## INKVERSE pacote 266

Voltar dos detalhes nao reinicia a fonte aberta,
relato dele de 2027-01-01 ("quando volto dps que
clicei ele reiniciar e preciso colocar o filtro
de novo"). Causa: a tela da fonte de anime
guardava listagem, busca, filtros, animes e
pagina em remember local, descartado ao abrir os
detalhes. Correcao: estado num AnimeFonteEstado
segurado por ViewModel da entrada de navegacao,
igual ao manga (BrowseSourceViewModel ja
sobrevivia, conferido), cargas no viewModelScope
sem cancelar ao sair da tela. Voltar mantem
busca, filtros, paginas carregadas e rolagem;
sair da fonte descarta. Busca global de anime e
busca unica com o mesmo padrao registradas pra
proxima leva. Doc novo
INKVERSE-FONTE-MANTEM-FILTRO-266.md, NOVIDADES
anotado pt+en. Sem texto novo, sem migracao.
"""

NOV_PT = "- Dentro de uma fonte de anime, tocar num\n  título e voltar não reinicia mais a listagem:\n  a busca, os filtros que você aplicou, as\n  páginas já carregadas e a posição ficam como\n  estavam, sem precisar filtrar tudo de novo.\n"
NOV_EN = "- Inside an anime source, opening a title and\n  going back no longer restarts the listing:\n  your search, the filters you applied, the\n  pages already loaded and your position stay\n  as they were, with no need to filter all over\n  again.\n"

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-OCULTOS-CARREGA-PROXIMA-265.md"
if not GATE.exists():
    print("Pacote 265 ainda nao aplicado; abortando sem escrever.")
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
    gravar(caminho, texto.replace(antigo, novo))


FONTE_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeSourceScreen.kt"
)

# 1. Imports: estados de rolagem como classe e o
# ViewModel comum da entrada de navegacao. Os
# rememberLazy*State saem (rolagem mora no estado).
trocar(
    FONTE_ANIME,
    "import androidx.compose.foundation.lazy.LazyColumn\n",
    "import androidx.compose.foundation.lazy.LazyColumn\n"
    "import androidx.compose.foundation.lazy.LazyListState\n",
    "import androidx.compose.foundation.lazy.LazyListState",
)
trocar(
    FONTE_ANIME,
    "import androidx.compose.foundation.lazy.grid.GridItemSpan\n",
    "import androidx.compose.foundation.lazy.grid.GridItemSpan\n"
    "import androidx.compose.foundation.lazy.grid.LazyGridState\n",
    "import androidx.compose.foundation.lazy.grid.LazyGridState",
)
trocar(
    FONTE_ANIME,
    "import androidx.compose.foundation.lazy.grid.rememberLazyGridState\n"
    "import androidx.compose.foundation.lazy.rememberLazyListState\n",
    "",
    "AnimeFonteEstadoViewModel",
)
trocar(
    FONTE_ANIME,
    "import androidx.compose.ui.unit.dp\n",
    "import androidx.compose.ui.unit.dp\n"
    "import androidx.lifecycle.ViewModel\n"
    "import androidx.lifecycle.viewModelScope\n"
    "import androidx.lifecycle.viewmodel.compose.viewModel\n"
    "import androidx.lifecycle.viewmodel.initializer\n"
    "import androidx.lifecycle.viewmodel.viewModelFactory\n",
    "import androidx.lifecycle.viewmodel.viewModelFactory",
)

# 2. Estado da fonte fora do composable, segurado
# pelo ViewModel da entrada: sobrevive a ida pros
# detalhes e a volta, igual ao manga.
trocar(
    FONTE_ANIME,
    "private enum class ListagemAnime { POPULARES, RECENTES, BUSCA }\n",
    """private enum class ListagemAnime { POPULARES, RECENTES, BUSCA }

// INKVERSE pacote 266: estado da fonte aberta fora
// do composable. Antes morava em remember local e
// era descartado ao abrir os detalhes; na volta a
// listagem reiniciava sem busca nem filtro. Agora
// mora aqui, segurado pelo ViewModel da entrada de
// navegacao, igual ao BrowseSourceViewModel do
// manga: voltar mantem busca, filtros, paginas
// carregadas e rolagem; sair da fonte de vez
// descarta o estado.
private class AnimeFonteEstado(
    fonteId: Long,
    recentesInicial: Boolean,
    buscaInicial: String?,
    buscasSalvas: List<BuscaSalvaFeed>,
) {
    val carregada = mutableStateOf(AnimeFontes.fonte(fonteId))
    val listagem = mutableStateOf(
        when {
            !buscaInicial.isNullOrBlank() -> ListagemAnime.BUSCA
            recentesInicial -> ListagemAnime.RECENTES
            else -> ListagemAnime.POPULARES
        },
    )
    val mostrarBusca = mutableStateOf(!buscaInicial.isNullOrBlank())
    val modoLista = mutableStateOf(false)
    val busca = mutableStateOf(buscaInicial.orEmpty())
    val filtros = mutableStateOf<AnimeFilterList?>(null)
    val animes = mutableStateOf<List<SAnime>>(emptyList())
    val pagina = mutableStateOf(0)
    val temProxima = mutableStateOf(false)
    val carregando = mutableStateOf(true)
    val carregandoMais = mutableStateOf(false)
    val erro = mutableStateOf<String?>(null)
    val erroPaginacao = mutableStateOf<String?>(null)
    val geracao = mutableStateOf(0)
    val tarefa = mutableStateOf<Job?>(null)
    val grade = LazyGridState()
    val lista = LazyListState()
    val selecionados = mutableStateOf<Set<String>>(emptySet())
    val buscasSalvasFonte = mutableStateOf(buscasSalvas)
    val versaoSelo = mutableStateOf(0)
    val mostrarOcultosBiblioteca = mutableStateOf(false)
    val paginasAutomaticasOcultas = mutableStateOf(0)
}

private class AnimeFonteEstadoViewModel(
    val estado: AnimeFonteEstado,
) : ViewModel()
""",
    "private class AnimeFonteEstado(",
)

# 3. A tela pega o estado do ViewModel e as cargas
# rodam no viewModelScope, sem morrer ao abrir os
# detalhes.
trocar(
    FONTE_ANIME,
    "    val escopo = rememberCoroutineScope()\n",
    """    // INKVERSE pacote 266: estado segurado pelo
    // ViewModel da entrada; o escopo e o dele, pra
    // carga nao cancelar ao abrir os detalhes.
    val estadoVm: AnimeFonteEstadoViewModel = viewModel(
        factory = viewModelFactory {
            initializer {
                AnimeFonteEstadoViewModel(
                    AnimeFonteEstado(
                        fonteId = fonteId,
                        recentesInicial = recentesInicial,
                        buscaInicial = buscaInicial,
                        buscasSalvas = AnimeFeed
                            .carregar(context.applicationContext)
                            .filter { it.fonteId == fonteId },
                    ),
                )
            }
        },
    )
    val estado = estadoVm.estado
    val escopo = estadoVm.viewModelScope
""",
    "val estadoVm: AnimeFonteEstadoViewModel",
)

# 4. Declaracoes locais viram delegacao pro estado
# segurado, mesmos nomes e mesmo comportamento.
trocar(
    FONTE_ANIME,
    """    var carregada by remember { mutableStateOf(AnimeFontes.fonte(fonteId)) }
    var listagem by remember {
        mutableStateOf(
            when {
                !buscaInicial.isNullOrBlank() -> ListagemAnime.BUSCA
                recentesInicial -> ListagemAnime.RECENTES
                else -> ListagemAnime.POPULARES
            },
        )
    }
    var mostrarBusca by remember {
        mutableStateOf(!buscaInicial.isNullOrBlank())
    }
    var modoLista by remember { mutableStateOf(false) }
    val focoBusca = remember { FocusRequester() }
    var busca by remember { mutableStateOf(buscaInicial.orEmpty()) }
    var filtros by remember { mutableStateOf<AnimeFilterList?>(null) }
""",
    """    var carregada by estado.carregada
    var listagem by estado.listagem
    var mostrarBusca by estado.mostrarBusca
    var modoLista by estado.modoLista
    val focoBusca = remember { FocusRequester() }
    var busca by estado.busca
    var filtros by estado.filtros
""",
    "var carregada by estado.carregada",
)
trocar(
    FONTE_ANIME,
    """    var animes by remember { mutableStateOf<List<SAnime>>(emptyList()) }
    var pagina by remember { mutableStateOf(0) }
    var temProxima by remember { mutableStateOf(false) }
    var carregando by remember { mutableStateOf(true) }
    var carregandoMais by remember { mutableStateOf(false) }
    var erro by remember { mutableStateOf<String?>(null) }
    var erroPaginacao by remember { mutableStateOf<String?>(null) }
    // Geracao + Job: resposta velha (busca anterior, pagina antiga)
    // nunca sobrescreve a listagem atual.
    var geracao by remember { mutableStateOf(0) }
    var tarefa by remember { mutableStateOf<Job?>(null) }
    val grade = rememberLazyGridState()
    val lista = rememberLazyListState()
""",
    """    var animes by estado.animes
    var pagina by estado.pagina
    var temProxima by estado.temProxima
    var carregando by estado.carregando
    var carregandoMais by estado.carregandoMais
    var erro by estado.erro
    var erroPaginacao by estado.erroPaginacao
    // Geracao + Job: resposta velha (busca anterior, pagina antiga)
    // nunca sobrescreve a listagem atual.
    var geracao by estado.geracao
    var tarefa by estado.tarefa
    val grade = estado.grade
    val lista = estado.lista
""",
    "var animes by estado.animes",
)
trocar(
    FONTE_ANIME,
    "    var selecionados by remember { mutableStateOf<Set<String>>(emptySet()) }\n",
    "    var selecionados by estado.selecionados\n",
    "var selecionados by estado.selecionados",
)
trocar(
    FONTE_ANIME,
    """    var buscasSalvasFonte by remember {
        mutableStateOf(
            AnimeFeed.carregar(context)
                .filter { it.fonteId == fonteId },
        )
    }
""",
    "    var buscasSalvasFonte by estado.buscasSalvasFonte\n",
    "var buscasSalvasFonte by estado.buscasSalvasFonte",
)
trocar(
    FONTE_ANIME,
    "    var versaoSelo by remember { mutableStateOf(0) }\n",
    "    var versaoSelo by estado.versaoSelo\n",
    "var versaoSelo by estado.versaoSelo",
)
trocar(
    FONTE_ANIME,
    """    var mostrarOcultosBiblioteca by remember {
        mutableStateOf(false)
    }
""",
    "    var mostrarOcultosBiblioteca by estado.mostrarOcultosBiblioteca\n",
    "by estado.mostrarOcultosBiblioteca",
)
trocar(
    FONTE_ANIME,
    """    var paginasAutomaticasOcultas by remember {
        mutableStateOf(0)
    }
""",
    "    var paginasAutomaticasOcultas by estado.paginasAutomaticasOcultas\n",
    "by estado.paginasAutomaticasOcultas",
)

# 5. Doc, CHANGELOG e NOVIDADES com guarda, sem
# ancorar no topo mutavel (licao da correcao 253).
gravar(
    "docs/architecture/INKVERSE-FONTE-MANTEM-FILTRO-266.md",
    DOC,
)
if "## INKVERSE pacote 266" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "não reinicia mais a listagem" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "no longer restarts the listing" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 266 aplicado.")
