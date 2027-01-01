# Pacote 310 - pesquisa nao some ao clicar e
# voltar, em tudo que e pesquisar.
# Relato dele de 2027-01-01 18:02: pesquisando
# uma fonte na aba Animes, ao clicar pra ver e
# voltar, o texto sumia e tinha que escrever de
# novo; pediu corrigir em tudo que e pesquisar.
# Causa: o estado do Navegar de animes morava
# em remember local do BrowseTab e era
# descartado ao abrir a fonte; na volta nascia
# vazio. O mesmo remember local segurava a
# busca da Biblioteca e do Historico de animes
# e a busca de anime dentro do Migrar.
# Correcao no padrao dos pacotes 266 e 276:
# estado segurado pelo ViewModel da entrada de
# navegacao. Ja estavam certos e nao mudaram:
# fonte de anime (266), busca global e unica
# (276), Biblioteca, Historico, Extensoes,
# busca global, fonte e Migrar do manga (todos
# em ViewModel). No Historico de manga o texto
# ja ficava no ViewModel, mas o campo nascia
# fechado na volta; agora abre com o texto.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 309" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 309 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)

ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
EDICOES = [
    # Navegar de animes: import do ViewModel.
    (
        ANIME + "AnimeBrowseTab.kt",
        "import androidx.compose.ui.platform.LocalContext\n",
        "import androidx.compose.ui.platform.LocalContext\n"
        "import androidx.lifecycle.ViewModel\n",
        "import androidx.lifecycle.ViewModel\n",
    ),
    # Busca de anime dentro do Migrar no estado.
    (
        ANIME + "AnimeBrowseTab.kt",
        "    // INKVERSE (auditoria 62): busca da aba Migrar.\n"
        "    var buscaMigrar by mutableStateOf<String?>(null)\n",
        "    // INKVERSE (auditoria 62): busca da aba Migrar.\n"
        "    var buscaMigrar by mutableStateOf<String?>(null)\n\n"
        "    // INKVERSE pacote 310: busca do anime dentro\n"
        "    // da fonte escolhida no Migrar, no estado\n"
        "    // segurado, nao em remember local.\n"
        "    val buscaAnimeMigrar = mutableStateOf(\"\")\n",
        "val buscaAnimeMigrar = mutableStateOf",
    ),
    # ViewModel que segura o catalogo de animes.
    (
        ANIME + "AnimeBrowseTab.kt",
        "@Composable\nfun animeSourcesTab(estado: AnimeCatalogoState): TabContent {",
        "// INKVERSE pacote 310: estado do Navegar de\n"
        "// animes fora do composable, segurado pelo\n"
        "// ViewModel da entrada (padrao do 266).\n"
        "// Antes morava em remember local do\n"
        "// BrowseTab: abrir uma fonte descartava a\n"
        "// pesquisa de Fontes, Extensoes e Migrar, e\n"
        "// na volta tinha que escrever de novo.\n"
        "class AnimeCatalogoViewModel : ViewModel() {\n"
        "    val estado = AnimeCatalogoState()\n"
        "}\n\n"
        "@Composable\nfun animeSourcesTab(estado: AnimeCatalogoState): TabContent {",
        "class AnimeCatalogoViewModel : ViewModel()",
    ),
    # BrowseTab usa o ViewModel, nao remember.
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt",
        "import androidx.compose.runtime.getValue\n"
        "import androidx.compose.runtime.remember\n"
        "import androidx.compose.runtime.setValue\n"
        "import androidx.compose.ui.platform.LocalContext\n"
        "import androidx.lifecycle.compose.collectAsStateWithLifecycle\n",
        "import androidx.compose.runtime.getValue\n"
        "import androidx.compose.runtime.setValue\n"
        "import androidx.compose.ui.platform.LocalContext\n"
        "import androidx.lifecycle.compose.collectAsStateWithLifecycle\n"
        "import androidx.lifecycle.viewmodel.compose.viewModel\n",
        "import androidx.lifecycle.viewmodel.compose.viewModel\n",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeCatalogoState\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeCatalogoViewModel\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeCatalogoViewModel\n",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt",
        "    val animeEstado = remember { AnimeCatalogoState() }\n",
        "    // INKVERSE pacote 310: estado segurado pelo\n"
        "    // ViewModel da entrada; voltar de uma fonte\n"
        "    // mantem a pesquisa escrita.\n"
        "    val animeEstado = viewModel<AnimeCatalogoViewModel>().estado\n",
        "viewModel<AnimeCatalogoViewModel>().estado",
    ),
    # Migrar: busca do anime sai do remember local.
    (
        ANIME + "AnimeMigrarTab.kt",
        "    var buscaAnime by remember { mutableStateOf(\"\") }\n",
        "    // INKVERSE pacote 310: busca segurada no\n"
        "    // estado do catalogo, nao em remember local.\n"
        "    var buscaAnime by estado.buscaAnimeMigrar\n",
        "var buscaAnime by estado.buscaAnimeMigrar",
    ),
    # Biblioteca de animes: imports do ViewModel.
    (
        ANIME + "AnimeBiblioteca.kt",
        "import androidx.lifecycle.Lifecycle\n"
        "import androidx.lifecycle.compose.LifecycleEventEffect\n"
        "import androidx.navigation3.runtime.result.ResultEffect\n",
        "import androidx.lifecycle.Lifecycle\n"
        "import androidx.lifecycle.ViewModel\n"
        "import androidx.lifecycle.compose.LifecycleEventEffect\n"
        "import androidx.lifecycle.viewmodel.compose.viewModel\n"
        "import androidx.navigation3.runtime.result.ResultEffect\n",
        "import androidx.lifecycle.viewmodel.compose.viewModel\n",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        "@OptIn(ExperimentalMaterial3Api::class)\n"
        "@Composable\n"
        "private fun BibliotecaAnimesContent() {",
        "// INKVERSE pacote 310: busca da Biblioteca de\n"
        "// animes segurada pelo ViewModel da entrada\n"
        "// (padrao do 266): abrir um anime e voltar\n"
        "// mantem o texto escrito e o campo aberto.\n"
        "private class BibliotecaAnimesBuscaViewModel : ViewModel() {\n"
        "    val buscaAberta = mutableStateOf(false)\n"
        "    val busca = mutableStateOf(\"\")\n"
        "}\n\n"
        "@OptIn(ExperimentalMaterial3Api::class)\n"
        "@Composable\n"
        "private fun BibliotecaAnimesContent() {",
        "private class BibliotecaAnimesBuscaViewModel",
    ),
    (
        ANIME + "AnimeBiblioteca.kt",
        "    var buscaAberta by remember { mutableStateOf(false) }\n"
        "    var busca by remember { mutableStateOf(\"\") }\n",
        "    val buscaVm: BibliotecaAnimesBuscaViewModel = viewModel()\n"
        "    var buscaAberta by buscaVm.buscaAberta\n"
        "    var busca by buscaVm.busca\n",
        "var buscaAberta by buscaVm.buscaAberta",
    ),
    # Historico de animes: imports do ViewModel.
    (
        ANIME + "AnimeHistorico.kt",
        "import androidx.lifecycle.Lifecycle\n"
        "import androidx.lifecycle.compose.LifecycleEventEffect\n"
        "import coil3.compose.AsyncImage\n",
        "import androidx.lifecycle.Lifecycle\n"
        "import androidx.lifecycle.ViewModel\n"
        "import androidx.lifecycle.compose.LifecycleEventEffect\n"
        "import androidx.lifecycle.viewmodel.compose.viewModel\n"
        "import coil3.compose.AsyncImage\n",
        "import androidx.lifecycle.viewmodel.compose.viewModel\n",
    ),
    (
        ANIME + "AnimeHistorico.kt",
        "@Composable\nfun HistoricoAnimesContent() {",
        "// INKVERSE pacote 310: busca do Historico de\n"
        "// animes segurada pelo ViewModel da entrada\n"
        "// (padrao do 266): abrir um anime e voltar\n"
        "// mantem o texto escrito e o campo aberto.\n"
        "private class HistoricoAnimesBuscaViewModel : ViewModel() {\n"
        "    val buscaAberta = mutableStateOf(false)\n"
        "    val busca = mutableStateOf(\"\")\n"
        "}\n\n"
        "@Composable\nfun HistoricoAnimesContent() {",
        "private class HistoricoAnimesBuscaViewModel",
    ),
    (
        ANIME + "AnimeHistorico.kt",
        "    var buscaAberta by remember { mutableStateOf(false) }\n"
        "    var busca by remember { mutableStateOf(\"\") }\n",
        "    val buscaVm: HistoricoAnimesBuscaViewModel = viewModel()\n"
        "    var buscaAberta by buscaVm.buscaAberta\n"
        "    var busca by buscaVm.busca\n",
        "var buscaAberta by buscaVm.buscaAberta",
    ),
    # Migrar um anime: filtro de fonte sobrevive.
    (
        ANIME + "AnimeMigracao.kt",
        "import androidx.compose.runtime.rememberCoroutineScope\n"
        "import androidx.compose.runtime.setValue\n",
        "import androidx.compose.runtime.rememberCoroutineScope\n"
        "import androidx.compose.runtime.saveable.rememberSaveable\n"
        "import androidx.compose.runtime.setValue\n",
        "import androidx.compose.runtime.saveable.rememberSaveable\n",
    ),
    (
        ANIME + "AnimeMigracao.kt",
        "    var filtroFonte by remember { mutableStateOf(\"\") }\n",
        "    // INKVERSE pacote 310: filtro de fonte\n"
        "    // guardado, nao some ao sair e voltar.\n"
        "    var filtroFonte by rememberSaveable { mutableStateOf(\"\") }\n",
        "var filtroFonte by rememberSaveable",
    ),
    # Migrar em lote: filtro de fonte sobrevive.
    (
        ANIME + "AnimeMigracaoLote.kt",
        "import androidx.compose.runtime.rememberCoroutineScope\n"
        "import androidx.compose.runtime.setValue\n",
        "import androidx.compose.runtime.rememberCoroutineScope\n"
        "import androidx.compose.runtime.saveable.rememberSaveable\n"
        "import androidx.compose.runtime.setValue\n",
        "import androidx.compose.runtime.saveable.rememberSaveable\n",
    ),
    (
        ANIME + "AnimeMigracaoLote.kt",
        "    var filtroFonte by remember { mutableStateOf(\"\") }\n",
        "    // INKVERSE pacote 310: filtro de fonte\n"
        "    // guardado, nao some ao sair e voltar.\n"
        "    var filtroFonte by rememberSaveable { mutableStateOf(\"\") }\n",
        "var filtroFonte by rememberSaveable",
    ),
    # Historico de manga: campo abre com o texto
    # que ja estava guardado no ViewModel.
    (
        "app/src/main/java/eu/kanade/presentation/history/HistoryScreen.kt",
        "import androidx.compose.runtime.remember\n"
        "import androidx.compose.runtime.setValue\n",
        "import androidx.compose.runtime.remember\n"
        "import androidx.compose.runtime.saveable.rememberSaveable\n"
        "import androidx.compose.runtime.setValue\n",
        "import androidx.compose.runtime.saveable.rememberSaveable\n",
    ),
    (
        "app/src/main/java/eu/kanade/presentation/history/HistoryScreen.kt",
        "    val principal = LocalAppLayout.current == AppLayout.INKVERSE\n"
        "    var buscaAberta by remember { mutableStateOf(false) }\n",
        "    val principal = LocalAppLayout.current == AppLayout.INKVERSE\n"
        "    // INKVERSE pacote 310: o texto ja ficava no\n"
        "    // ViewModel, mas o campo nascia fechado na\n"
        "    // volta dos detalhes; agora abre com ele.\n"
        "    var buscaAberta by rememberSaveable {\n"
        "        mutableStateOf(!state.searchQuery.isNullOrEmpty())\n"
        "    }\n",
        "mutableStateOf(!state.searchQuery.isNullOrEmpty())",
    ),
]

for caminho_rel, antigo, novo, guarda in EDICOES:
    caminho = raiz / caminho_rel
    texto = caminho.read_text(encoding="utf-8")
    if guarda in texto:
        continue
    if texto.count(antigo) != 1:
        print("Ancora nao unica em " + caminho_rel)
        sys.exit(1)
    caminho.write_text(texto.replace(antigo, novo), encoding="utf-8")

doc = raiz / "docs/architecture/INKVERSE-PESQUISA-NAO-SOME-310.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 310 - pesquisa nao some\n"
        "# ao clicar e voltar\n\n"
        "Jefferson relatou em 2027-01-01 18:02 que,\n"
        "pesquisando uma fonte na aba Animes, ao\n"
        "clicar pra ver e voltar o texto sumia e\n"
        "tinha que escrever de novo, e pediu\n"
        "corrigir em tudo que e pesquisar.\n\n"
        "Causa: o estado do Navegar de animes\n"
        "(pesquisa de Fontes, Extensoes e Migrar)\n"
        "morava em remember local do BrowseTab e\n"
        "era descartado ao abrir a fonte. O mesmo\n"
        "remember local segurava a busca da\n"
        "Biblioteca e do Historico de animes e a\n"
        "busca de anime dentro do Migrar. No\n"
        "Historico de manga o texto ja ficava no\n"
        "ViewModel, mas o campo nascia fechado.\n\n"
        "Correcao no padrao dos pacotes 266 e 276:\n"
        "estado segurado pelo ViewModel da entrada\n"
        "de navegacao; filtro de fonte do Migrar\n"
        "(um e em lote) guardado com\n"
        "rememberSaveable; campo do Historico de\n"
        "manga abrindo com o texto guardado.\n\n"
        "Ja estavam certos e nao mudaram: fonte de\n"
        "anime (266), busca global e unica (276) e,\n"
        "no manga, Biblioteca, Historico,\n"
        "Extensoes, busca global, fonte aberta e\n"
        "Migrar, todos com estado em ViewModel.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Pesquisar e voltar agora mantém o que você escreveu"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": pesquisou uma fonte, um anime ou um "
        "mangá, clicou pra ver e voltou, a pesquisa continua lá, "
        "sem precisar escrever de novo. Vale no Navegar, na "
        "Biblioteca, no Histórico e no Migrar, nos mangás e "
        "nos animes.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Searching and coming back now keeps what you typed: "
        "search for a source, an anime or a manga, tap to open "
        "it and come back, and your search is still there, with "
        "no need to type it again. It works in Browse, Library, "
        "History and Migrate, for both manga and anime.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 310" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 310\n"
        "- Pesquisa nao some ao clicar e voltar,\n"
        "  em tudo que e pesquisar (relato dele de\n"
        "  2027-01-01 18:02, fonte na aba Animes).\n"
        "  Causa: estado do Navegar de animes em\n"
        "  remember local do BrowseTab, descartado\n"
        "  ao abrir a fonte; mesmo remember local\n"
        "  na busca da Biblioteca e do Historico\n"
        "  de animes e na busca de anime do\n"
        "  Migrar. Correcao no padrao 266/276:\n"
        "  ViewModel da entrada segurando o\n"
        "  estado; filtro de fonte do Migrar (um\n"
        "  e em lote) com rememberSaveable; campo\n"
        "  do Historico de manga abrindo com o\n"
        "  texto que ja estava no ViewModel. Ja\n"
        "  certos sem mudanca: fonte de anime\n"
        "  (266), busca global/unica (276) e o\n"
        "  manga em ViewModel (Biblioteca,\n"
        "  Historico, Extensoes, global, fonte,\n"
        "  Migrar).\n",
        encoding="utf-8",
    )

print("Pacote 310 aplicado.")
