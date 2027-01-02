# Pacote 344 - Atualizacoes sem sobrepor
# os dois lados nem piscar.
#
# Video dele de 2027-01-02 na aba
# Atualizacoes: "Da bugando essa parte".
# Trocando entre os chips Mangas e
# Animes durante a atualizacao da
# biblioteca, os cartoes de anime ficam
# deslocados por cima das linhas de
# manga, textos misturados, a tela
# piscando entre os lados e o progresso
# aparecendo e sumindo, com a rodinha
# girando por cima da lista.
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen, LICENSE
# Apache 2.0, adaptar com credito): la a
# Atualizacoes e uma lista so, sem
# animacao de posicao nos itens
# (Modifier puro no UpdatesUiItem) e sem
# dois lados desenhando juntos.
#
# Causas aqui, juntas: os itens de manga
# tinham animacao de posicao
# (animateItem) na mesma lista em que os
# cartoes altos de anime entram depois,
# carregados a parte ao trocar de chip;
# as linhas de manga deslizavam por
# baixo dos cartoes e a animacao
# recomecava a cada recarga durante a
# atualizacao, entao nunca assentava.
# Trocar de chip destruia a lista do
# outro lado, que voltava vazia e
# enchia de novo. No lado anime, a
# recarga gravava a lista em pedacos,
# redesenhando com dado parcial a cada
# achado novo, e o puxar pra atualizar
# ficava girando por cima da lista a
# rodada inteira, mesmo com a faixa de
# progresso ja mostrando o andamento.
#
# Entrou: sem animacao de posicao nos
# itens de Atualizacoes, igual ao
# AniZen; a lista de anime do lado
# manga e a lista junta do lado anime
# ficam guardadas fora da tela, entao
# trocar de chip mostra a lista na
# hora, sem voltar vazia e encher por
# cima; cada lado entra com chave
# propria, um sai antes de o outro
# entrar; a recarga do lado anime grava
# tudo de uma vez so, sem redesenho
# parcial; a rodinha de puxar nao gira
# mais por cima da lista durante a
# rodada, quem mostra o progresso e a
# faixa. Lista junta igual ao AniZen
# (330/333) e contador sumindo ao
# abrir (322) nao mudam.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 343\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 343 ainda nao aplicado; abortando sem escrever.")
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


UI_ITEM = (
    "app/src/main/java/eu/kanade/presentation/"
    "updates/UpdatesUiItem.kt"
)
TELA_MANGA = (
    "app/src/main/java/eu/kanade/presentation/"
    "updates/UpdatesScreen.kt"
)
ABA_MANGA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "updates/UpdatesTab.kt"
)
HISTORICO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeHistorico.kt"
)
ATUALIZACOES_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeAtualizacoes.kt"
)

# 1) Sem animacao de posicao nos itens,
#    igual ao AniZen: com os cartoes
#    altos de anime entrando na mesma
#    lista, as linhas de manga
#    deslizavam por baixo deles e a
#    animacao recomecava a cada recarga
#    durante a atualizacao.
editar(
    UI_ITEM,
    """    item(key = "updates-lastUpdated") {
        UpdatesLastUpdatedHeader(
            lastUpdated = lastUpdated,
            modifier = Modifier.animateItem(fadeInSpec = null, fadeOutSpec = null),
        )
    }
""",
    """    item(key = "updates-lastUpdated") {
        UpdatesLastUpdatedHeader(
            lastUpdated = lastUpdated,
            // INKVERSE pacote 344: sem animacao
            // de posicao, igual ao AniZen
            // (Apache 2.0, credito). Com os
            // cartoes de anime na mesma lista,
            // a linha deslizava por baixo
            // deles a cada recarga.
            modifier = Modifier,
        )
    }
""",
)
editar(
    UI_ITEM,
    """            is UpdatesUiModel.Header -> {
                ListGroupHeader(
                    modifier = Modifier.animateItem(),
""",
    """            is UpdatesUiModel.Header -> {
                ListGroupHeader(
                    modifier = Modifier,
""",
)
editar(
    UI_ITEM,
    """                UpdatesUiItem(
                    modifier = Modifier.animateItem(),
""",
    """                UpdatesUiItem(
                    modifier = Modifier,
""",
)

# 2) Cartao de anime com tipo proprio na
#    lista, pra lista nao reaproveitar
#    desenho de linha de manga nele.
editar(
    TELA_MANGA,
    """                                items(
                                    animeItems,
                                    key = { "anime-" + it.episodioId },
                                ) { item ->
""",
    """                                items(
                                    animeItems,
                                    key = { "anime-" + it.episodioId },
                                    contentType = { "anime" },
                                ) { item ->
""",
)

# 3) Lista de anime do lado manga
#    guardada fora da tela: trocar de
#    chip e voltar mostra a lista na
#    hora, sem voltar vazia e os
#    cartoes entrarem depois por cima
#    das linhas de manga.
editar(
    ABA_MANGA,
    """import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.compose.collectAsStateWithLifecycle
""",
    """import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
""",
)
editar(
    ABA_MANGA,
    """    val escopo = rememberCoroutineScope()
    var animeItems by remember {
        mutableStateOf<List<AtualizacaoAnimeSalva>>(emptyList())
    }
""",
    """    val escopo = rememberCoroutineScope()
    // INKVERSE pacote 344: lista de anime
    // guardada fora da tela. Trocar de
    // chip destruia a lista, que voltava
    // vazia e os cartoes altos entravam
    // depois por cima das linhas de
    // manga, piscando. Guardada, ela
    // aparece na hora e a recarga so
    // troca o conteudo no lugar.
    val animeVm: AtualizacoesAnimeListaViewModel = viewModel()
    var animeItems by animeVm.itens
""",
)
editar(
    ABA_MANGA,
    """    DisposableEffect(Unit) {
        viewModel.resetNewUpdatesCount()

        onDispose {
            viewModel.resetNewUpdatesCount()
        }
    }
}
""",
    """    DisposableEffect(Unit) {
        viewModel.resetNewUpdatesCount()

        onDispose {
            viewModel.resetNewUpdatesCount()
        }
    }
}

// INKVERSE pacote 344: guarda a lista de
// anime da tela de manga fora da
// composicao, pra trocar de chip nao
// voltar com a lista vazia e encher por
// cima das linhas de manga.
private class AtualizacoesAnimeListaViewModel : ViewModel() {
    val itens = mutableStateOf<List<AtualizacaoAnimeSalva>>(emptyList())
}
""",
)

# 4) Cada lado com chave propria: um sai
#    antes de o outro entrar, sem os
#    dois desenharem juntos na troca.
editar(
    HISTORICO,
    """import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
""",
    """import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
""",
)
editar(
    HISTORICO,
    """        Box(modifier = Modifier.weight(1f)) {
            when {
                calendario -> CalendarioLancamentosContent()
                midia == 0 -> UpdatesTab()
                else -> AtualizacoesAnimesContent(
                    onCalendario = { calendario = true },
                )
            }
        }
""",
    """        Box(modifier = Modifier.weight(1f)) {
            // INKVERSE pacote 344: chave por
            // lado, um sai antes de o outro
            // entrar. Sem isso os dois lados
            // desenhavam juntos na troca de
            // chip durante a atualizacao.
            key(midia, calendario) {
                when {
                    calendario -> CalendarioLancamentosContent()
                    midia == 0 -> UpdatesTab()
                    else -> AtualizacoesAnimesContent(
                        onCalendario = { calendario = true },
                    )
                }
            }
        }
""",
)

# 5) Lista junta do lado anime guardada
#    fora da tela, igual ao lado manga.
editar(
    ATUALIZACOES_ANIME,
    """import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
""",
    """import androidx.lifecycle.Lifecycle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.viewmodel.compose.viewModel
""",
)
editar(
    ATUALIZACOES_ANIME,
    """@Composable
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
""",
    """// INKVERSE pacote 344: guarda a lista
// junta fora da tela, pra trocar de chip
// e voltar mostrar a lista na hora, sem
// voltar vazia e encher piscando por
// cima do outro lado.
private class AtualizacoesAnimesListaViewModel : ViewModel() {
    val atualizacoes = mutableStateOf<List<AtualizacaoAnimeSalva>>(
        emptyList(),
    )
    val atualizacoesMangas = mutableStateOf<List<UpdatesWithRelations>>(
        emptyList(),
    )
    val carregou = mutableStateOf(false)
}

@Composable
fun AtualizacoesAnimesContent(
    onVoltar: (() -> Unit)? = null,
    onCalendario: (() -> Unit)? = null,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    val estado by AnimeAtualizador.estado.collectAsState()
    val listaVm: AtualizacoesAnimesListaViewModel = viewModel()
    var atualizações by listaVm.atualizacoes
    // INKVERSE pacote 330: manga e anime na
    // mesma lista de Atualizacoes, igual dos
    // dois lados, sem mandar pra outro lugar.
    var atualizacoesMangas by listaVm.atualizacoesMangas
""",
)
editar(
    ATUALIZACOES_ANIME,
    """    val updatesViewModel = metroViewModel<UpdatesViewModel>()
    var carregou by remember { mutableStateOf(false) }
""",
    """    val updatesViewModel = metroViewModel<UpdatesViewModel>()
    var carregou by listaVm.carregou
""",
)

# 6) Recarga gravando tudo de uma vez
#    so: antes cada pedaco gravado
#    redesenhava a lista com dado
#    parcial durante a rodada.
editar(
    ATUALIZACOES_ANIME,
    """        val lista = runCatching { AnimeBanco.atualizações(context) }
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
""",
    """        // INKVERSE pacote 344: carrega tudo
        // em variavel local e grava de uma
        // vez so no fim. Gravando em
        // pedacos, a lista redesenhava com
        // dado parcial a cada achado novo
        // da rodada, piscando.
        val lista = runCatching { AnimeBanco.atualizações(context) }
            .getOrDefault(emptyList())
        val totalRealNovo = runCatching {
            AnimeBanco.totalAtualizacoes(context)
        }.getOrDefault(lista.size.toLong())
        val bloqueadas = categoriasBloqueadas(context)
        val categoriasNovas = runCatching {
            AnimeBanco.categorias(context)
        }.getOrDefault(emptyList())
            .filter { it.id !in bloqueadas }
        val atribuicoesNovas = runCatching {
            AnimeBanco.atribuicoesBiblioteca(context)
        }.getOrDefault(emptyMap())
        val baixadosNovos = withContext(Dispatchers.IO) {
""",
)
editar(
    ATUALIZACOES_ANIME,
    """        atualizacoesMangas = mangasNovos
        baixadosMangasIds = mangasNovos.filter { item ->
""",
    """        val baixadosMangasNovos = mangasNovos.filter { item ->
""",
)
editar(
    ATUALIZACOES_ANIME,
    """        }.map { it.chapterId }.toSet()
        carregou = true
    }
""",
    """        }.map { it.chapterId }.toSet()
        atualizações = lista
        totalReal = totalRealNovo
        categorias = categoriasNovas
        atribuicoes = atribuicoesNovas
        baixadosIds = baixadosNovos
        atualizacoesMangas = mangasNovos
        baixadosMangasIds = baixadosMangasNovos
        carregou = true
    }
""",
)

# 7) Rodinha de puxar nao gira por cima
#    da lista a rodada inteira: quem
#    mostra o progresso e a faixa.
editar(
    ATUALIZACOES_ANIME,
    """            PullRefresh(
                refreshing = estado.rodando,
                enabled = !estado.rodando,
""",
    """            PullRefresh(
                // INKVERSE pacote 344: sem
                // rodinha girando por cima da
                // lista a rodada inteira; a
                // faixa de progresso ja mostra
                // o andamento com Cancelar.
                refreshing = false,
                enabled = !estado.rodando,
""",
)

# 8) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-ATUALIZACOES-SEM-SOBREPOR-344.md"
doc.parent.mkdir(parents=True, exist_ok=True)
if not doc.exists():
    doc.write_text(
        "# Atualizacoes sem sobrepor os lados (344)\n"
        "\n"
        "Video dele de 2027-01-02 na aba\n"
        "Atualizacoes, trocando entre os\n"
        "chips Mangas e Animes durante a\n"
        "atualizacao da biblioteca: cartoes\n"
        "de anime deslocados por cima das\n"
        "linhas de manga, textos misturados,\n"
        "tela piscando e progresso\n"
        "aparecendo e sumindo. AniZen\n"
        "conferido no repositorio (Apache\n"
        "2.0, adaptar com credito): lista\n"
        "unica, sem animacao de posicao nos\n"
        "itens e sem dois lados desenhando\n"
        "juntos.\n"
        "\n"
        "Causas: itens de manga com animacao\n"
        "de posicao na mesma lista em que os\n"
        "cartoes altos de anime entram\n"
        "depois, carregados a parte ao\n"
        "trocar de chip, com a animacao\n"
        "recomecando a cada recarga da\n"
        "rodada; trocar de chip destruia a\n"
        "lista do outro lado, que voltava\n"
        "vazia e enchia de novo; recarga do\n"
        "lado anime gravando em pedacos e\n"
        "redesenhando com dado parcial; e a\n"
        "rodinha de puxar girando por cima\n"
        "da lista a rodada inteira.\n"
        "\n"
        "Agora: sem animacao de posicao nos\n"
        "itens, igual ao AniZen; listas\n"
        "guardadas fora da tela nos dois\n"
        "lados, trocar de chip mostra a\n"
        "lista na hora; cada lado com chave\n"
        "propria, um sai antes de o outro\n"
        "entrar; recarga gravando tudo de\n"
        "uma vez so; progresso so na faixa,\n"
        "sem rodinha por cima. Lista junta\n"
        "(330/333) e contador sumindo ao\n"
        "abrir (322) nao mudam.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 344" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 344\n"
        "- Atualizacoes sem sobrepor os lados,\n"
        "  video dele de 2027-01-02 trocando\n"
        "  de chip durante a atualizacao:\n"
        "  cartoes de anime por cima das\n"
        "  linhas de manga, tela piscando e\n"
        "  progresso aparecendo e sumindo.\n"
        "  AniZen conferido (Apache 2.0,\n"
        "  credito): lista unica, sem\n"
        "  animacao de posicao nos itens.\n"
        "  Causas: animateItem nas linhas de\n"
        "  manga com cartao alto de anime\n"
        "  entrando depois na mesma lista e\n"
        "  animacao recomecando a cada\n"
        "  recarga; lista do outro lado\n"
        "  voltando vazia ao trocar de chip;\n"
        "  recarga gravando em pedacos;\n"
        "  rodinha de puxar girando por cima\n"
        "  a rodada inteira. Entrou: sem\n"
        "  animacao de posicao, listas\n"
        "  guardadas fora da tela nos dois\n"
        "  lados, chave por lado, recarga de\n"
        "  uma vez so e progresso so na\n"
        "  faixa. Lista junta e contador\n"
        "  sumindo ao abrir nao mudam.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A aba Atualizações não sobrepõe mais mangá e anime"
if guarda not in texto:
    item = (
        "- " + guarda + " ao trocar entre Mangás e Animes: "
        "a lista aparece na hora, sem piscar nem misturar "
        "os dois lados, mesmo com a biblioteca atualizando.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The Updates tab no longer overlaps manga and anime" not in texto:
    item = (
        "- The Updates tab no longer overlaps manga and anime "
        "when switching between Manga and Anime: the list "
        "shows right away, without flickering or mixing both "
        "sides, even while the library is updating.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 344 aplicado.")
