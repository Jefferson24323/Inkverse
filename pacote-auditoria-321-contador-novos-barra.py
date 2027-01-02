# Pacote 321 - contador de coisas novas na
# barra de baixo.
# Ele mandou dois prints em 2027-01-01 21:04:
# a barra inferior com a aba Atualizacoes e
# selo 99+ circulada, e as Atualizacoes de
# animes atualizando 3371 de 94960 com 14
# novo(s). Pedido: "Pode acrescentar esse
# contador de coisas novas".
#
# O que o selo ja contava: so capitulo novo
# de manga nao visto (newUpdatesCount, com o
# interruptor de mostrar a contagem), e so na
# aba Atualizacoes. Episodio novo de anime
# tinha selo proprio (pacote 196), mas so no
# chip Atualizacoes dentro do Historico, e so
# somava no fim da atualizacao. Layout sem
# aba Atualizacoes (INKVERSE padrao, Prime
# Video, Disney+) nao mostrava contador
# nenhum na barra.
#
# Correcao: o selo da barra passa a somar os
# dois lados, capitulos novos nao vistos +
# episodios novos nao vistos, respeitando o
# mesmo interruptor de mostrar a contagem.
# Ele mora na aba Atualizacoes quando ela
# esta na barra; quando nao esta, mora na
# aba Historico, que e onde as Atualizacoes
# ficam nesses layouts. Sem duplicar quando
# as duas abas estao na barra. Numero exato
# ate 999, depois 999+. Episodio novo soma
# no selo na hora em que e achado, igual ao
# capitulo de manga, entao o contador sobe
# durante a atualizacao, sem esperar o fim;
# categoria protegida e modo anonimo
# continuam fora. O chip Atualizacoes do
# lado de mangas ganha o mesmo selo que o
# lado de animes ja tinha, e o chip mostra
# exato ate 999 tambem.
#
# Contagem barata: sao dois numeros guardados
# no aparelho, nenhum varre a biblioteca.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 320" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 320 ainda nao aplicado; abortando sem escrever.")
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


HOME = "app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt"
ANIME_ATUALIZACOES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeAtualizacoes.kt"
)
ANIME_HISTORICO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeHistorico.kt"
)

# 1) Barra de baixo: selo soma manga + anime.
editar(
    HOME,
    "import eu.kanade.tachiyomi.ui.browse.anime.MostrarAnimesBibliotecaEvent\n",
    "import eu.kanade.tachiyomi.ui.browse.anime.MostrarAnimesBibliotecaEvent\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloAtualizacoesAnime\n",
)
editar(
    HOME,
    "                NavigationSuiteItem(it, tabNavigator, navigationSuiteType)\n",
    "                NavigationSuiteItem(it, tabNavigator, navigationSuiteType, abas)\n",
)
editar(
    HOME,
    "@Composable\n"
    "private fun NavigationSuiteItem(\n"
    "    tab: TopLevelRoute,\n"
    "    tabNavigator: Navigator,\n"
    "    navigationSuiteType: NavigationSuiteType,\n"
    ") {",
    "@Composable\n"
    "private fun NavigationSuiteItem(\n"
    "    tab: TopLevelRoute,\n"
    "    tabNavigator: Navigator,\n"
    "    navigationSuiteType: NavigationSuiteType,\n"
    "    abas: List<TopLevelRoute>,\n"
    ") {",
)
editar(
    HOME,
    "        badge = tabBadge(tab),\n",
    "        badge = tabBadge(tab, abas),\n",
)
editar(
    HOME,
    "                val badge = tabBadge(tab)\n",
    "                val badge = tabBadge(tab, abas)\n",
)
editar(
    HOME,
    "@Composable\n"
    "private fun tabBadge(tab: TopLevelRoute): (@Composable () -> Unit)? {\n"
    "    val context = LocalContext.current\n"
    "    val count by produceState(initialValue = 0, tab) {\n"
    "        val graph = context.appGraph\n"
    "        when (tab) {\n"
    "            is TopLevelRoute.Updates -> {\n"
    "                combine(\n"
    "                    graph.libraryPreferences.newShowUpdatesCount.changes(),\n"
    "                    graph.libraryPreferences.newUpdatesCount.changes(),\n"
    "                ) { show, count ->\n"
    "                    if (show) count else 0\n"
    "                }\n"
    "                    .collectLatest { value = it }\n"
    "            }",
    "@Composable\n"
    "private fun tabBadge(\n"
    "    tab: TopLevelRoute,\n"
    "    abas: List<TopLevelRoute>,\n"
    "): (@Composable () -> Unit)? {\n"
    "    val context = LocalContext.current\n"
    "    // INKVERSE pacote 321: o contador de coisas\n"
    "    // novas da barra soma capitulo novo de manga\n"
    "    // e episodio novo de anime, os dois nao\n"
    "    // vistos. Mora na aba Atualizacoes; layout\n"
    "    // sem essa aba mostra no Historico, onde as\n"
    "    // Atualizacoes ficam, sem duplicar.\n"
    "    val abaNovidades = if (TopLevelRoute.Updates in abas) {\n"
    "        TopLevelRoute.Updates\n"
    "    } else {\n"
    "        TopLevelRoute.History\n"
    "    }\n"
    "    val count by produceState(initialValue = 0, tab, abas) {\n"
    "        val graph = context.appGraph\n"
    "        when (tab) {\n"
    "            abaNovidades -> {\n"
    "                SeloAtualizacoesAnime.carregar(context)\n"
    "                combine(\n"
    "                    graph.libraryPreferences.newShowUpdatesCount.changes(),\n"
    "                    graph.libraryPreferences.newUpdatesCount.changes(),\n"
    "                    SeloAtualizacoesAnime.contagem,\n"
    "                ) { show, mangas, animes ->\n"
    "                    if (show) mangas + animes else 0\n"
    "                }\n"
    "                    .collectLatest { value = it }\n"
    "            }",
)
editar(
    HOME,
    "            val desc = when (tab) {\n"
    "                is TopLevelRoute.Updates -> pluralStringResource(\n"
    "                    MR.plurals.notification_chapters_generic,\n"
    "                    count = count,\n"
    "                    count,\n"
    "                )",
    "            val desc = when (tab) {\n"
    "                abaNovidades -> pluralStringResource(\n"
    "                    MR.plurals.ink_novidades_contagem,\n"
    "                    count = count,\n"
    "                    count,\n"
    "                )",
)
editar(
    HOME,
    "            Text(\n"
    "                text = count.toString(),\n",
    "            Text(\n"
    "                text = if (count > 999) \"999+\" else count.toString(),\n",
)

# 2) Selo de anime soma na hora, com trava pra
#    achados em paralelo nao perderem conta.
editar(
    ANIME_ATUALIZACOES,
    "    private val fluxo = MutableStateFlow(0)\n"
    "    val contagem: StateFlow<Int> = fluxo\n",
    "    private val fluxo = MutableStateFlow(0)\n"
    "    val contagem: StateFlow<Int> = fluxo\n"
    "\n"
    "    // INKVERSE pacote 321: a atualizacao acha\n"
    "    // episodio novo em paralelo; a trava evita\n"
    "    // duas somas ao mesmo tempo perderem conta.\n"
    "    private val trava = Any()\n",
)
editar(
    ANIME_ATUALIZACOES,
    "    fun somar(context: Context, novos: Int) {\n"
    "        if (novos <= 0) return\n"
    "        carregar(context)\n"
    "        gravar(context, fluxo.value + novos)\n"
    "    }\n"
    "\n"
    "    fun limpar(context: Context) {\n"
    "        gravar(context, 0)\n"
    "    }",
    "    fun somar(context: Context, novos: Int) {\n"
    "        if (novos <= 0) return\n"
    "        synchronized(trava) {\n"
    "            carregar(context)\n"
    "            gravar(context, fluxo.value + novos)\n"
    "        }\n"
    "    }\n"
    "\n"
    "    fun limpar(context: Context) {\n"
    "        synchronized(trava) {\n"
    "            gravar(context, 0)\n"
    "        }\n"
    "    }",
)
editar(
    ANIME_ATUALIZACOES,
    "                                                if (!protegida) {\n"
    "                                                    novosVisiveis.addAndGet(\n"
    "                                                        achados.size,\n"
    "                                                    )\n",
    "                                                if (!protegida) {\n"
    "                                                    novosVisiveis.addAndGet(\n"
    "                                                        achados.size,\n"
    "                                                    )\n"
    "                                                    // INKVERSE pacote 321: soma\n"
    "                                                    // no selo na hora, igual ao\n"
    "                                                    // manga, pro contador da\n"
    "                                                    // barra subir durante a\n"
    "                                                    // atualizacao. Anonimo nao\n"
    "                                                    // soma; protegido ja ficou\n"
    "                                                    // fora acima.\n"
    "                                                    if (!modoAnonimoAtivo(context)) {\n"
    "                                                        SeloAtualizacoesAnime.somar(\n"
    "                                                            context,\n"
    "                                                            achados.size,\n"
    "                                                        )\n"
    "                                                    }\n",
)
editar(
    ANIME_ATUALIZACOES,
    "            // INKVERSE pacote 196: selo + notificacao com\n"
    "            // acoes, igual ao manga. Modo anonimo nao soma\n"
    "            // nem avisa; protegido ja ficou fora acima.\n"
    "            if (novosVisiveis.get() > 0 &&\n"
    "                !modoAnonimoAtivo(context)\n"
    "            ) {\n"
    "                SeloAtualizacoesAnime.somar(\n"
    "                    context,\n"
    "                    novosVisiveis.get(),\n"
    "                )\n"
    "                AnimeAtualizacaoAutomatica.avisarEpisodiosNovos(",
    "            // INKVERSE pacote 196: notificacao com\n"
    "            // acoes, igual ao manga. Modo anonimo nao\n"
    "            // avisa; protegido ja ficou fora acima. O\n"
    "            // selo ja somou na hora (pacote 321).\n"
    "            if (novosVisiveis.get() > 0 &&\n"
    "                !modoAnonimoAtivo(context)\n"
    "            ) {\n"
    "                AnimeAtualizacaoAutomatica.avisarEpisodiosNovos(",
)
# Chip mostra numero exato ate 999, igual a barra.
editar(
    ANIME_ATUALIZACOES,
    '                        text = if (selo > 99) "99+" else selo.toString(),\n',
    '                        text = if (selo > 999) "999+" else selo.toString(),\n',
)

# 3) Chip Atualizacoes do manga com o mesmo selo
#    que o anime ja tinha (paridade).
editar(
    ANIME_HISTORICO,
    "import kotlinx.coroutines.launch\n"
    "import mihon.core.navigation.AnimeDetailsRoute\n",
    "import kotlinx.coroutines.launch\n"
    "import mihon.app.di.appGraph\n"
    "import mihon.core.navigation.AnimeDetailsRoute\n",
)
editar(
    ANIME_HISTORICO,
    "import tachiyomi.presentation.core.i18n.stringResource\n",
    "import tachiyomi.presentation.core.i18n.stringResource\n"
    "import tachiyomi.presentation.core.util.collectAsState\n",
)
editar(
    ANIME_HISTORICO,
    "    val navigator = LocalNavigator.current\n"
    "    var aba by remember { mutableIntStateOf(0) }\n",
    "    val navigator = LocalNavigator.current\n"
    "    var aba by remember { mutableIntStateOf(0) }\n"
    "    // INKVERSE pacote 321: chip Atualizacoes do\n"
    "    // manga com o mesmo selo de novos que o lado\n"
    "    // de animes ja tinha, respeitando o\n"
    "    // interruptor de mostrar a contagem.\n"
    "    val context = LocalContext.current\n"
    "    val mostrarSelo by context.appGraph.libraryPreferences\n"
    "        .newShowUpdatesCount.collectAsState()\n"
    "    val seloMangas by context.appGraph.libraryPreferences\n"
    "        .newUpdatesCount.collectAsState()\n",
)
editar(
    ANIME_HISTORICO,
    "                icone = MaterialSymbols.Rounded.Notifications,\n"
    "                ativo = aba == 1,\n"
    "                onClick = { aba = 1 },\n",
    "                icone = MaterialSymbols.Rounded.Notifications,\n"
    "                ativo = aba == 1,\n"
    "                selo = if (mostrarSelo) seloMangas else 0,\n"
    "                onClick = { aba = 1 },\n",
)

# 4) Texto do contador nos tres idiomas.
for caminho, linhas in [
    (
        "i18n/src/commonMain/moko-resources/base/plurals.xml",
        '    <plurals name="ink_novidades_contagem">\n'
        '        <item quantity="one">%1$d new item</item>\n'
        '        <item quantity="other">%1$d new items</item>\n'
        "    </plurals>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/plurals.xml",
        '    <plurals name="ink_novidades_contagem">\n'
        '        <item quantity="one">%1$d item novo</item>\n'
        '        <item quantity="many">%1$d itens novos</item>\n'
        '        <item quantity="other">%1$d itens novos</item>\n'
        "    </plurals>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/plurals.xml",
        '    <plurals name="ink_novidades_contagem">\n'
        '        <item quantity="one">%1$d novo item</item>\n'
        '        <item quantity="many">%1$d novos itens</item>\n'
        '        <item quantity="other">%1$d novos itens</item>\n'
        "    </plurals>\n",
    ),
]:
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if "ink_novidades_contagem" not in texto:
        if texto.count("</resources>") != 1:
            print(f"Ancora de plurals nao unica em {caminho}")
            sys.exit(1)
        p.write_text(
            texto.replace("</resources>", linhas + "</resources>"),
            encoding="utf-8",
        )

# 5) Documento da correcao.
doc = raiz / "docs/architecture/INKVERSE-CONTADOR-NOVOS-321.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Contador de coisas novas na barra (321)\n"
        "\n"
        "Ele mandou a barra inferior com o selo 99+\n"
        "na aba Atualizacoes e as Atualizacoes de\n"
        "animes com 14 novo(s) durante a atualizacao,\n"
        "e pediu o contador de coisas novas ali.\n"
        "\n"
        "O selo da barra contava so capitulo novo de\n"
        "manga nao visto, e so na aba Atualizacoes.\n"
        "Episodio novo de anime tinha selo proprio\n"
        "so no chip dentro do Historico, somando no\n"
        "fim da atualizacao. Layout sem aba\n"
        "Atualizacoes nao mostrava contador na barra.\n"
        "\n"
        "Correcao: o selo soma os dois lados, nao\n"
        "vistos, respeitando o interruptor de mostrar\n"
        "a contagem. Mora em Atualizacoes quando a\n"
        "aba esta na barra e no Historico quando nao\n"
        "esta, sem duplicar. Numero exato ate 999,\n"
        "depois 999+. Episodio novo soma na hora em\n"
        "que e achado, igual ao manga, com trava pra\n"
        "achados em paralelo; categoria protegida e\n"
        "modo anonimo continuam fora. Chip\n"
        "Atualizacoes do manga ganha o mesmo selo do\n"
        "anime. Sao dois numeros guardados, nenhuma\n"
        "varredura da biblioteca.\n",
        encoding="utf-8",
    )

# 6) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O contador da barra de baixo agora soma"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + " os capítulos e os episódios "
        "novos que você ainda não viu, com o número "
        "exato, e sobe durante a atualização.\n",
        1,
    )
if "The bottom bar counter now adds" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The bottom bar counter now adds the new "
        "chapters and episodes you have not seen yet, "
        "with the exact number, and rises while the "
        "library updates.\n",
        1,
    )
texto = texto.replace("durante a atualização.\n\n\n", "durante a atualização.\n\n")
texto = texto.replace("library updates.\n\n\n", "library updates.\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 321" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 321\n"
        "- Contador de coisas novas na barra de baixo:\n"
        "  o selo contava so capitulo novo de manga\n"
        "  nao visto e so na aba Atualizacoes;\n"
        "  episodio novo tinha selo so no chip do\n"
        "  Historico, somando no fim da atualizacao,\n"
        "  e layout sem aba Atualizacoes nao mostrava\n"
        "  contador. Agora soma os dois lados nao\n"
        "  vistos, respeitando o interruptor de\n"
        "  mostrar a contagem, em Atualizacoes ou no\n"
        "  Historico conforme a barra, sem duplicar,\n"
        "  exato ate 999 e 999+ depois. Episodio novo\n"
        "  soma na hora com trava; protegido e anonimo\n"
        "  fora. Chip do manga ganha o mesmo selo.\n"
        "  Dois numeros guardados, sem varrer a\n"
        "  biblioteca. Texto novo nos tres idiomas.\n",
        encoding="utf-8",
    )

print("Pacote 321 aplicado.")
