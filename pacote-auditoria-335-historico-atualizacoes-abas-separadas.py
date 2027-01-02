# Pacote 335 - Historico e Atualizacoes em
# abas separadas na barra.
# Print dele em 2027-01-01 23:28 (Historico
# com selo 92 na aba): "Deixe o historico e
# atualizacao em abas diferente" e "Fica muito
# junto". Depois quatro prints de como ele
# quer: Biblioteca, Atualizacoes, Historico,
# Navegar, Mais, cada uma com sua tela limpa,
# titulo proprio, igual aos prints.
#
# Como estava: no layout principal a barra nao
# tinha Atualizacoes; ela morava dentro do
# Historico, em chips Historico | Atualizacoes
# | Calendario dos dois lados, e o contador de
# novos morava no Historico. Nos layouts de
# streaming uma das duas sumia da barra
# (Crunchyroll e Netflix sem Historico, Prime
# e Disney sem Atualizacoes).
#
# Entrou: Atualizacoes vira aba propria na
# barra, logo depois da Biblioteca e antes do
# Historico, na ordem dos prints, em todos os
# layouts (o Kototoro ja tinha as duas). O
# INKVERSE mantem o Inicio na frente, entao a
# barra principal fica com seis abas; o rotulo
# Atualizacoes pode cortar igual ao print. O
# Historico volta a ser so historico (Mangas |
# Animes | Tudo) e a aba Atualizacoes tem a
# divisao Mangas | Animes com a lista junta do
# pacote 330 igual ao AniZen (333), calendario
# de anime pelo icone da propria tela. O
# contador de novos mora na aba Atualizacoes
# e some ao abrir, como ja era. No menu
# personalizavel as duas viram essenciais,
# pra nenhuma sumir da barra. Notificacao de
# episodio novo cai na aba Atualizacoes, lado
# Animes, nao mais dentro do Historico.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 334" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 334 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def trocar(texto, velho, novo, nome):
    if novo and novo in texto:
        return texto
    if not novo and velho not in texto:
        return texto
    if texto.count(velho) != 1:
        print("Ancora nao unica ou ausente: " + nome)
        sys.exit(1)
    return texto.replace(velho, novo, 1)


def regiao(texto, inicio, fim, novo, nome):
    if novo and novo in texto:
        return texto
    a = texto.find(inicio)
    b = texto.find(fim, a + 1) if a >= 0 else -1
    if a < 0 or b < 0 or b <= a:
        print("Regiao nao achada: " + nome)
        sys.exit(1)
    return texto[:a] + novo + texto[b:]


def limpar_imports(texto, simbolos):
    for simbolo in simbolos:
        if texto.count(simbolo) == 1:
            linhas = texto.splitlines(keepends=True)
            texto = "".join(
                linha
                for linha in linhas
                if not (
                    linha.startswith("import ")
                    and linha.rstrip().endswith("." + simbolo)
                )
            )
    return texto


def ler(caminho):
    return (raiz / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    (raiz / caminho).write_text(texto, encoding="utf-8")


# 1) Barra: Atualizacoes entra depois da
#    Biblioteca e antes do Historico, em todos
#    os layouts, na ordem dos prints.
HOME = "app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt"
texto = ler(HOME)
texto = trocar(
    texto,
    "import eu.kanade.tachiyomi.ui.browse.anime.BibliotecaComAnimes\n",
    "import eu.kanade.tachiyomi.ui.browse.anime.AtualizacoesComAnimes\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.BibliotecaComAnimes\n",
    "import AtualizacoesComAnimes",
)
texto = trocar(
    texto,
    "                        entry<TopLevelRoute.Updates> {\n"
    "                            UpdatesTab()\n"
    "                        }\n",
    "                        entry<TopLevelRoute.Updates> {\n"
    "                            AtualizacoesComAnimes()\n"
    "                        }\n",
    "entrada Atualizacoes",
)
texto = trocar(
    texto,
    "private val TABS: List<TopLevelRoute> = listOf(\n"
    "    TopLevelRoute.Inicio,\n"
    "    TopLevelRoute.Library,\n"
    "    TopLevelRoute.History,\n",
    "private val TABS: List<TopLevelRoute> = listOf(\n"
    "    TopLevelRoute.Inicio,\n"
    "    TopLevelRoute.Library,\n"
    "    TopLevelRoute.Updates,\n"
    "    TopLevelRoute.History,\n",
    "TABS principal",
)
texto = trocar(
    texto,
    "        AppLayout.CRUNCHYROLL -> listOf(\n"
    "            TopLevelRoute.Inicio,\n"
    "            TopLevelRoute.Library,\n"
    "            TopLevelRoute.Browse,\n"
    "            TopLevelRoute.Updates,\n"
    "            TopLevelRoute.More,\n"
    "        )\n",
    "        AppLayout.CRUNCHYROLL -> listOf(\n"
    "            TopLevelRoute.Inicio,\n"
    "            TopLevelRoute.Library,\n"
    "            TopLevelRoute.Updates,\n"
    "            TopLevelRoute.History,\n"
    "            TopLevelRoute.Browse,\n"
    "            TopLevelRoute.More,\n"
    "        )\n",
    "abas Crunchyroll",
)
texto = trocar(
    texto,
    "        AppLayout.NETFLIX -> listOf(\n"
    "            TopLevelRoute.Inicio,\n"
    "            TopLevelRoute.Updates,\n"
    "            TopLevelRoute.Library,\n"
    "            TopLevelRoute.Browse,\n"
    "            TopLevelRoute.More,\n"
    "        )\n",
    "        AppLayout.NETFLIX -> listOf(\n"
    "            TopLevelRoute.Inicio,\n"
    "            TopLevelRoute.Library,\n"
    "            TopLevelRoute.Updates,\n"
    "            TopLevelRoute.History,\n"
    "            TopLevelRoute.Browse,\n"
    "            TopLevelRoute.More,\n"
    "        )\n",
    "abas Netflix",
)
texto = trocar(
    texto,
    "        AppLayout.PRIME_VIDEO, AppLayout.DISNEY -> listOf(\n"
    "            TopLevelRoute.Inicio,\n"
    "            TopLevelRoute.Browse,\n"
    "            TopLevelRoute.Library,\n"
    "            TopLevelRoute.History,\n"
    "            TopLevelRoute.More,\n"
    "        )\n",
    "        AppLayout.PRIME_VIDEO, AppLayout.DISNEY -> listOf(\n"
    "            TopLevelRoute.Inicio,\n"
    "            TopLevelRoute.Library,\n"
    "            TopLevelRoute.Updates,\n"
    "            TopLevelRoute.History,\n"
    "            TopLevelRoute.Browse,\n"
    "            TopLevelRoute.More,\n"
    "        )\n",
    "abas Prime e Disney",
)
# Rotulo da aba igual em todo layout, como nos
# prints: Atualizacoes, nao Simulcasts, Fluxo
# ou Novidades escondendo a aba.
texto = trocar(
    texto,
    "            TopLevelRoute.Updates -> when (layout) {\n"
    "                AppLayout.CRUNCHYROLL -> MR.strings.ink_simulcasts\n"
    "                AppLayout.KOTOTORO -> MR.strings.ink_fluxo\n"
    "                else -> MR.strings.ink_novidades\n"
    "            }\n",
    "            TopLevelRoute.Updates -> MR.strings.ink_atualizacoes\n",
    "rotulo Atualizacoes",
)
# Contador de novos mora na aba Atualizacoes,
# que agora esta em toda barra; nao vai mais
# pro Historico.
texto = trocar(
    texto,
    "    // vistos. Mora na aba Atualizacoes; layout\n"
    "    // sem essa aba mostra no Historico, onde as\n"
    "    // Atualizacoes ficam, sem duplicar.\n"
    "    val abaNovidades = if (TopLevelRoute.Updates in abas) {\n"
    "        TopLevelRoute.Updates\n"
    "    } else {\n"
    "        TopLevelRoute.History\n"
    "    }\n",
    "    // vistos. Mora na aba Atualizacoes, que o\n"
    "    // pacote 335 pos em toda barra, separada do\n"
    "    // Historico, sem duplicar.\n"
    "    val abaNovidades = TopLevelRoute.Updates\n",
    "contador na aba Atualizacoes",
)
texto = limpar_imports(texto, ["UpdatesTab"])
gravar(HOME, texto)

# 2) Menu personalizavel: Atualizacoes e
#    Historico essenciais, nada oculto por
#    padrao e teto de seis, pra nenhuma das
#    duas sumir da barra.
MENU = "app/src/main/java/eu/kanade/domain/ui/MenuConfig.kt"
texto = ler(MENU)
texto = trocar(
    texto,
    "// personalizar o menu inferior do layout principal.\n"
    "// Ordem e ocultos guardados so neste aparelho\n"
    "// (conta por ultimo). Vazio = padrao dos prints:\n"
    "// Inicio, Biblioteca, Historico, Navegar e Mais,\n"
    "// com Atualizacoes fora da barra como sempre foi.\n",
    "// personalizar o menu inferior do layout principal.\n"
    "// Ordem e ocultos guardados so neste aparelho.\n"
    "// Vazio = padrao dos prints dele (pacote 335):\n"
    "// Inicio, Biblioteca, Atualizacoes, Historico,\n"
    "// Navegar e Mais, cada uma com sua tela.\n",
    "comentario MenuConfig",
)
texto = trocar(
    texto,
    "    val destinosPadrao = listOf(\n"
    "        \"inicio\",\n"
    "        \"biblioteca\",\n"
    "        \"historico\",\n"
    "        \"navegar\",\n"
    "        \"atualizacoes\",\n"
    "        \"mais\",\n"
    "    )\n",
    "    val destinosPadrao = listOf(\n"
    "        \"inicio\",\n"
    "        \"biblioteca\",\n"
    "        \"atualizacoes\",\n"
    "        \"historico\",\n"
    "        \"navegar\",\n"
    "        \"mais\",\n"
    "    )\n",
    "ordem padrao menu",
)
texto = trocar(
    texto,
    "    // Nunca saem da barra: Inicio e a entrada do app,\n"
    "    // Biblioteca e area essencial e Mais guarda as\n"
    "    // configuracoes. Ocultar os outros nao quebra\n"
    "    // rota: Historico tem atalho no Inicio, Navegar\n"
    "    // e alcancado pela busca global e Atualizacoes\n"
    "    // pela secao de novidades e notificacoes.\n"
    "    val essenciais = setOf(\"inicio\", \"biblioteca\", \"mais\")\n"
    "\n"
    "    val ocultosPadrao = setOf(\"atualizacoes\")\n"
    "\n"
    "    // Limites do componente atual da barra: no maximo\n"
    "    // 5 itens legiveis, no minimo os 3 essenciais.\n"
    "    const val MAXIMO_VISIVEL = 5\n"
    "    const val MINIMO_VISIVEL = 3\n",
    "    // Nunca saem da barra: Inicio e a entrada do app,\n"
    "    // Biblioteca e area essencial, Atualizacoes e\n"
    "    // Historico sao abas separadas a pedido dele\n"
    "    // (pacote 335, junto fica apertado) e Mais guarda\n"
    "    // as configuracoes. So Navegar pode sair, e ele\n"
    "    // continua alcancavel pela busca global.\n"
    "    val essenciais = setOf(\n"
    "        \"inicio\",\n"
    "        \"biblioteca\",\n"
    "        \"atualizacoes\",\n"
    "        \"historico\",\n"
    "        \"mais\",\n"
    "    )\n"
    "\n"
    "    val ocultosPadrao = emptySet<String>()\n"
    "\n"
    "    // Limites da barra: no maximo as 6 abas, no\n"
    "    // minimo as 5 essenciais.\n"
    "    const val MAXIMO_VISIVEL = 6\n"
    "    const val MINIMO_VISIVEL = 5\n",
    "essenciais menu",
)
gravar(MENU, texto)

# 3) Historico so historico e aba Atualizacoes
#    propria, com a divisao Mangas | Animes e
#    a lista junta do pacote 330 nos dois lados.
HIST = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeHistorico.kt"
)
texto = ler(HIST)
texto = trocar(
    texto,
    "                // INKVERSE pacote 330: Atualizacoes\n"
    "                // mostra manga e anime na mesma tela,\n"
    "                // sem mandar pra outro lugar.\n"
    "                0 -> HistoricoEAtualizacoesMangas()\n"
    "                1 -> HistoricoEAtualizacoesAnimes()\n",
    "                // INKVERSE pacote 335: Historico e so\n"
    "                // historico; Atualizacoes e aba propria\n"
    "                // na barra, separada, a pedido dele.\n"
    "                0 -> HistoryTab()\n"
    "                1 -> HistoricoAnimesContent()\n",
    "historico so historico",
)
ATUALIZACOES = '''// INKVERSE pacote 335: aba Atualizacoes propria
// na barra, separada do Historico, igual aos
// prints dele. Divisao Mangas | Animes como nas
// outras telas; cada lado mostra a lista junta
// de manga e anime do pacote 330, igual ao
// AniZen (333), e ver a tela zera o contador.
@Composable
fun AtualizacoesComAnimes() {
    var midia by lembrarMidiaDivisao("atualizacoes")
    var calendario by remember { mutableStateOf(false) }
    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
    ) {
        DivisaoMangasAnimes(
            midia = midia,
            onMudar = {
                midia = it
                calendario = false
            },
        )
        Box(modifier = Modifier.weight(1f)) {
            when {
                calendario -> CalendarioLancamentosContent()
                midia == 0 -> UpdatesTab()
                else -> AtualizacoesAnimesContent(
                    onCalendario = { calendario = true },
                )
            }
        }
    }
}

'''
texto = regiao(
    texto,
    "// INKVERSE pacote 184:",
    "// INKVERSE pacote 310:",
    ATUALIZACOES,
    "fora chips do historico manga",
)
texto = limpar_imports(
    texto,
    [
        "appGraph",
        "UpcomingRoute",
        "CalendarMonth",
        "Notifications",
        "horizontalScroll",
        "rememberScrollState",
        "collectAsState",
    ],
)
gravar(HIST, texto)

# 4) Lado anime: fora a funcao que juntava
#    Historico, Atualizacoes e Calendario em
#    chips dentro da mesma tela.
ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeAtualizacoes.kt"
)
texto = ler(ANIME)
if "fun HistoricoEAtualizacoesAnimes" in texto:
    texto = regiao(
        texto,
        "@Composable\nfun HistoricoEAtualizacoesAnimes() {",
        "// INKVERSE pacote 183: chip do historico de animes no",
        "",
        "fora chips do historico anime",
    )
texto = limpar_imports(
    texto,
    [
        "FilterChip",
        "horizontalScroll",
        "rememberScrollState",
        "LocalAppLayout",
        "AppLayout",
        "Schedule",
    ],
)
gravar(ANIME, texto)

# 5) Notificacao de episodio novo cai na aba
#    Atualizacoes, lado Animes; atalho de
#    historico cai no Historico, lado Animes.
MAIN = "app/src/main/java/eu/kanade/tachiyomi/ui/main/MainActivity.kt"
texto = ler(MAIN)
texto = trocar(
    texto,
    "            // INKVERSE pacote 196: notificacao de episodios\n"
    "            // novos cai no Historico, lado Animes, aba\n"
    "            // Atualizacoes.\n"
    "            Constants.SHORTCUT_ANIME_UPDATES -> {\n"
    "                getSharedPreferences(\"inkverse_anime\", Context.MODE_PRIVATE)\n"
    "                    .edit()\n"
    "                    .putInt(\"midia_divisao_historico\", 1)\n"
    "                    .putInt(\"historico_aba_anime\", 1)\n"
    "                    .apply()\n"
    "                navigator.popToRoot()\n"
    "                TabEvent.History\n"
    "            }\n",
    "            // INKVERSE pacotes 196 e 335: notificacao de\n"
    "            // episodios novos cai na aba Atualizacoes,\n"
    "            // lado Animes, separada do Historico.\n"
    "            Constants.SHORTCUT_ANIME_UPDATES -> {\n"
    "                getSharedPreferences(\"inkverse_anime\", Context.MODE_PRIVATE)\n"
    "                    .edit()\n"
    "                    .putInt(\"midia_divisao_atualizacoes\", 1)\n"
    "                    .apply()\n"
    "                navigator.popToRoot()\n"
    "                TabEvent.Updates\n"
    "            }\n",
    "notificacao cai em Atualizacoes",
)
texto = trocar(
    texto,
    "                    .putInt(\"midia_divisao_historico\", 1)\n"
    "                    .putInt(\"historico_aba_anime\", 0)\n"
    "                    .apply()\n",
    "                    .putInt(\"midia_divisao_historico\", 1)\n"
    "                    .apply()\n",
    "atalho historico anime",
)
gravar(MAIN, texto)

# 6) Documento do pacote.
doc = raiz / "docs/architecture/INKVERSE-ABAS-SEPARADAS-335.md"
if not doc.exists():
    doc.write_text(
        "# INKVERSE pacote 335 - Historico e Atualizacoes\n"
        "em abas separadas\n\n"
        "Print dele em 2027-01-01 23:28, Historico com\n"
        "selo 92 na aba: \"Deixe o historico e atualizacao\n"
        "em abas diferente\" e \"Fica muito junto\". Depois\n"
        "quatro prints de como ele quer: Biblioteca,\n"
        "Atualizacoes, Historico, Navegar, Mais, cada uma\n"
        "com sua tela limpa e titulo proprio.\n\n"
        "Como estava: no layout principal a barra nao\n"
        "tinha Atualizacoes; ela morava dentro do\n"
        "Historico, em chips Historico | Atualizacoes |\n"
        "Calendario dos dois lados, e o contador de novos\n"
        "morava no Historico. Nos layouts de streaming\n"
        "uma das duas sumia da barra.\n\n"
        "Entrou: Atualizacoes vira aba propria na barra,\n"
        "depois da Biblioteca e antes do Historico, na\n"
        "ordem dos prints, em todos os layouts (o\n"
        "Kototoro ja tinha as duas). O INKVERSE mantem o\n"
        "Inicio na frente, entao a barra principal fica\n"
        "com seis abas e o rotulo Atualizacoes pode\n"
        "cortar igual ao print. O Historico volta a ser\n"
        "so historico (Mangas | Animes | Tudo) e a aba\n"
        "Atualizacoes tem a divisao Mangas | Animes com\n"
        "a lista junta do pacote 330 igual ao AniZen\n"
        "(333); o calendario de anime abre pelo icone da\n"
        "propria tela e o de manga pelo icone que ja\n"
        "existia. O contador de novos mora na aba\n"
        "Atualizacoes e some ao abrir, como ja era. No\n"
        "menu personalizavel as duas viram essenciais,\n"
        "pra nenhuma sumir da barra; so Navegar pode\n"
        "sair. Notificacao de episodio novo cai na aba\n"
        "Atualizacoes, lado Animes.\n",
        encoding="utf-8",
    )

# 7) Novidades pra quem instala, pt+en, com
#    guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Histórico e Atualizações agora são abas separadas"
if guarda not in texto:
    item = (
        "- " + guarda + " na barra de baixo: Atualizações "
        "fica depois da Biblioteca e antes do Histórico, "
        "cada uma com sua tela, e o número de coisas novas "
        "fica na aba Atualizações e some quando você abre "
        "a aba.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "History and Updates are now separate tabs" not in texto:
    item = (
        "- History and Updates are now separate tabs in the "
        "bottom bar: Updates sits after Library and before "
        "History, each with its own screen, and the new-items "
        "count lives on the Updates tab and clears when you "
        "open it.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 335" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 335\n"
        "- Historico e Atualizacoes em abas separadas na\n"
        "  barra, pedido dele em 2027-01-01 23:28 com\n"
        "  print do Historico com selo 92 e quatro prints\n"
        "  de como ele quer (Biblioteca, Atualizacoes,\n"
        "  Historico, Navegar, Mais). Atualizacoes sai de\n"
        "  dentro do Historico e vira aba propria depois\n"
        "  da Biblioteca em todos os layouts, mantendo o\n"
        "  Inicio na frente no layout principal; Historico\n"
        "  volta a ser so historico e a aba Atualizacoes\n"
        "  mostra a lista junta do pacote 330 igual ao\n"
        "  AniZen (333) nos dois lados. Contador de novos\n"
        "  mora na aba Atualizacoes e some ao abrir; no\n"
        "  menu personalizavel as duas viram essenciais.\n",
        encoding="utf-8",
    )

print("Pacote 335 aplicado.")
