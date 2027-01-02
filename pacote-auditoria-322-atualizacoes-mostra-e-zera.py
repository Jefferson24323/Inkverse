# Pacote 322 - Atualizacoes mostra e o numero
# some ao ver.
# Ele mandou print em 2027-01-01 21:36: tela
# Atualizacoes de animes vazia ("Nenhum
# episodio novo por aqui ainda"), filtro Nao
# iniciados selecionado e selo 68 na aba
# Historico da barra. Pedido: "E pra mostra a
# atualizacao e quando ver sumir os numeros
# de atualizacao".
#
# Causa: o selo da barra (pacote 321) soma os
# dois lados, capitulos novos de manga +
# episodios novos de anime nao vistos. A tela
# de animes estava vazia de verdade (o texto
# era o de lista vazia, nao o de filtro) e
# abrir ela ja zerava a parte de anime; os 68
# eram capitulos de manga que ele ainda nao
# tinha visto, e nada na tela dizia isso. Ver
# um lado nao zerava o outro, entao o numero
# ficava na barra com a tela vazia na frente
# dele. Filtro escondendo tudo tambem nao
# tinha saida na tela, so o texto.
#
# Correcao: lista e contador contam a mesma
# coisa e a tela diz onde o numero esta.
# Atualizacoes de animes vazia com capitulo
# novo de manga esperando avisa quantos sao e
# o botao leva direto pras Atualizacoes de
# manga; o lado de manga faz o mesmo com
# episodio novo de anime. Filtro que esconde
# tudo ganha Mostrar todos nos dois lados.
# Ver zera: abrir as Atualizacoes zera a
# parte daquele lado (anime ja zerava, manga
# ja zerava) e, se a atualizacao de animes
# termina com a tela aberta, zera de novo,
# porque ele esta vendo. Limpar tudo tambem
# zera o selo de anime. Nada apaga o
# historico das atualizacoes: so o numero de
# nao vistos some, a lista continua la.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 321" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 321 ainda nao aplicado; abortando sem escrever.")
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


ANIME_ATUALIZACOES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeAtualizacoes.kt"
)
ANIME_HISTORICO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeHistorico.kt"
)
UPDATES_TAB = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "updates/UpdatesTab.kt"
)
UPDATES_SCREEN = (
    "app/src/main/java/eu/kanade/presentation/"
    "updates/UpdatesScreen.kt"
)
UPDATES_SETTINGS_VM = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "updates/UpdatesSettingsViewModel.kt"
)

# 1) Anime: caminho pro outro lado, numero de
#    manga na tela e zerar ao ver.
editar(
    ANIME_ATUALIZACOES,
    "@Composable\n"
    "fun HistoricoEAtualizacoesAnimes() {\n",
    "@Composable\n"
    "fun HistoricoEAtualizacoesAnimes(\n"
    "    onVerMangas: (() -> Unit)? = null,\n"
    ") {\n",
)
editar(
    ANIME_ATUALIZACOES,
    "                1 -> AtualizacoesAnimesContent()\n",
    "                1 -> AtualizacoesAnimesContent(\n"
    "                    onVerMangas = onVerMangas,\n"
    "                )\n",
)
editar(
    ANIME_ATUALIZACOES,
    "@Composable\n"
    "fun AtualizacoesAnimesContent(onVoltar: (() -> Unit)? = null) {\n",
    "@Composable\n"
    "fun AtualizacoesAnimesContent(\n"
    "    onVoltar: (() -> Unit)? = null,\n"
    "    onVerMangas: (() -> Unit)? = null,\n"
    ") {\n",
)
editar(
    ANIME_ATUALIZACOES,
    "    val textoNaFila = stringResource(MR.strings.ink_na_fila_pra_baixar_toque)\n",
    "    val textoNaFila = stringResource(MR.strings.ink_na_fila_pra_baixar_toque)\n"
    "    // INKVERSE pacote 322: o selo da barra soma\n"
    "    // os dois lados; a tela vazia precisa dizer\n"
    "    // quantos capitulos de manga estao\n"
    "    // esperando, pra lista e contador contarem\n"
    "    // a mesma coisa.\n"
    "    val fluxoNovosMangas = remember {\n"
    "        context.appGraph.libraryPreferences\n"
    "            .newUpdatesCount.changes()\n"
    "    }\n"
    "    val novosMangas by fluxoNovosMangas.collectAsState(\n"
    "        initial = context.appGraph.libraryPreferences\n"
    "            .newUpdatesCount.get(),\n"
    "    )\n",
)
editar(
    ANIME_ATUALIZACOES,
    "    LaunchedEffect(Unit) {\n"
    "        // Abrir a tela zera o selo, igual ao manga.\n"
    "        SeloAtualizacoesAnime.limpar(context)\n"
    "    }\n",
    "    // INKVERSE pacote 322: ver zera o numero.\n"
    "    // Abrir a tela zera a parte de anime, igual\n"
    "    // ao manga, e se a atualizacao termina com\n"
    "    // a tela aberta zera de novo, porque ele\n"
    "    // esta vendo a lista. A lista nao apaga.\n"
    "    LaunchedEffect(estado.rodando) {\n"
    "        if (!estado.rodando) {\n"
    "            SeloAtualizacoesAnime.limpar(context)\n"
    "        }\n"
    "    }\n",
)
editar(
    ANIME_ATUALIZACOES,
    "                            runCatching {\n"
    "                                AnimeBanco.limparAtualizacoes(context)\n"
    "                            }\n",
    "                            runCatching {\n"
    "                                AnimeBanco.limparAtualizacoes(context)\n"
    "                            }\n"
    "                            // INKVERSE pacote 322:\n"
    "                            // limpar a lista tambem\n"
    "                            // zera o numero.\n"
    "                            SeloAtualizacoesAnime.limpar(context)\n",
)
editar(
    ANIME_ATUALIZACOES,
    "                    item {\n"
    "                        Text(\n"
    "                            text = stringResource(\n"
    "                                if (atualizações.isEmpty()) {\n"
    "                                    MR.strings\n"
    "                                        .ink_nenhum_episodio_novo_por_aqui\n"
    "                                } else {\n"
    "                                    MR.strings\n"
    "                                        .ink_nenhuma_atualizacao_filtro\n"
    "                                },\n"
    "                            ),\n"
    "                            style = MaterialTheme.typography.bodyMedium,\n"
    "                            color = MaterialTheme.colorScheme\n"
    "                                .onSurfaceVariant,\n"
    "                        )\n"
    "                    }\n",
    "                    item {\n"
    "                        Column {\n"
    "                            Text(\n"
    "                                text = stringResource(\n"
    "                                    if (atualizações.isEmpty()) {\n"
    "                                        MR.strings\n"
    "                                            .ink_nenhum_episodio_novo_por_aqui\n"
    "                                    } else {\n"
    "                                        MR.strings\n"
    "                                            .ink_nenhuma_atualizacao_filtro\n"
    "                                    },\n"
    "                                ),\n"
    "                                style = MaterialTheme.typography.bodyMedium,\n"
    "                                color = MaterialTheme.colorScheme\n"
    "                                    .onSurfaceVariant,\n"
    "                            )\n"
    "                            // INKVERSE pacote 322:\n"
    "                            // filtro escondendo tudo\n"
    "                            // tem saida na tela.\n"
    "                            if (atualizações.isNotEmpty()) {\n"
    "                                TextButton(\n"
    "                                    onClick = {\n"
    "                                        filtro = 0\n"
    "                                        categoriaFiltro = null\n"
    "                                        prefsAtualizacoes.edit()\n"
    "                                            .putInt(\n"
    "                                                \"atualizacoes_filtro\",\n"
    "                                                0,\n"
    "                                            )\n"
    "                                            .putLong(\n"
    "                                                \"atualizacoes_categoria\",\n"
    "                                                -1L,\n"
    "                                            )\n"
    "                                            .apply()\n"
    "                                    },\n"
    "                                ) {\n"
    "                                    Text(\n"
    "                                        stringResource(\n"
    "                                            MR.strings.ink_mostrar_todos,\n"
    "                                        ),\n"
    "                                    )\n"
    "                                }\n"
    "                            }\n"
    "                            // INKVERSE pacote 322: tela\n"
    "                            // vazia com numero na barra\n"
    "                            // diz onde o numero esta e\n"
    "                            // leva direto pra la.\n"
    "                            if (atualizações.isEmpty() &&\n"
    "                                novosMangas > 0\n"
    "                            ) {\n"
    "                                Text(\n"
    "                                    text = novosMangas.toString() +\n"
    "                                        \" \" +\n"
    "                                        stringResource(\n"
    "                                            MR.strings\n"
    "                                                .ink_capitulos_novos_manga_esperando,\n"
    "                                        ),\n"
    "                                    style = MaterialTheme.typography.bodyMedium,\n"
    "                                    color = MaterialTheme.colorScheme\n"
    "                                        .onSurfaceVariant,\n"
    "                                    modifier = Modifier.padding(top = 16.dp),\n"
    "                                )\n"
    "                                if (onVerMangas != null) {\n"
    "                                    TextButton(\n"
    "                                        onClick = onVerMangas,\n"
    "                                    ) {\n"
    "                                        Text(\n"
    "                                            stringResource(\n"
    "                                                MR.strings\n"
    "                                                    .ink_ver_atualizacoes_manga,\n"
    "                                            ),\n"
    "                                        )\n"
    "                                    }\n"
    "                                }\n"
    "                            }\n"
    "                        }\n"
    "                    }\n",
)

# 2) Historico: trocar de lado caindo direto
#    nas Atualizacoes do outro lado.
editar(
    ANIME_HISTORICO,
    "import android.content.Intent\n",
    "import android.content.Context\n"
    "import android.content.Intent\n",
)
editar(
    ANIME_HISTORICO,
    "@Composable\n"
    "fun HistoricoComAnimes() {\n"
    "    var midia by lembrarMidiaDivisao(\"historico\", maximo = 2)\n",
    "@Composable\n"
    "fun HistoricoComAnimes() {\n"
    "    val context = LocalContext.current\n"
    "    var midia by lembrarMidiaDivisao(\"historico\", maximo = 2)\n",
)
editar(
    ANIME_HISTORICO,
    "                0 -> HistoricoEAtualizacoesMangas()\n"
    "                1 -> HistoricoEAtualizacoesAnimes()\n",
    "                // INKVERSE pacote 322: o aviso da\n"
    "                // tela vazia leva direto pras\n"
    "                // Atualizacoes do outro lado, onde\n"
    "                // o numero da barra esta.\n"
    "                0 -> HistoricoEAtualizacoesMangas(\n"
    "                    onVerAnimes = {\n"
    "                        context.getSharedPreferences(\n"
    "                            \"inkverse_anime\",\n"
    "                            Context.MODE_PRIVATE,\n"
    "                        ).edit()\n"
    "                            .putInt(\"historico_aba_anime\", 1)\n"
    "                            .apply()\n"
    "                        midia = 1\n"
    "                    },\n"
    "                )\n"
    "                1 -> HistoricoEAtualizacoesAnimes(\n"
    "                    onVerMangas = {\n"
    "                        context.getSharedPreferences(\n"
    "                            \"inkverse_anime\",\n"
    "                            Context.MODE_PRIVATE,\n"
    "                        ).edit()\n"
    "                            .putInt(\"historico_aba_manga\", 1)\n"
    "                            .apply()\n"
    "                        midia = 0\n"
    "                    },\n"
    "                )\n",
)
editar(
    ANIME_HISTORICO,
    "@Composable\n"
    "fun HistoricoEAtualizacoesMangas() {\n",
    "@Composable\n"
    "fun HistoricoEAtualizacoesMangas(\n"
    "    onVerAnimes: (() -> Unit)? = null,\n"
    ") {\n",
)
editar(
    ANIME_HISTORICO,
    "    val navigator = LocalNavigator.current\n"
    "    var aba by remember { mutableIntStateOf(0) }\n",
    "    val navigator = LocalNavigator.current\n"
    "    val context = LocalContext.current\n"
    "    // INKVERSE pacote 322: aba guardada igual a\n"
    "    // do anime, pro aviso do outro lado cair\n"
    "    // direto nas Atualizacoes de manga.\n"
    "    var aba by remember {\n"
    "        mutableIntStateOf(\n"
    "            context.getSharedPreferences(\n"
    "                \"inkverse_anime\",\n"
    "                Context.MODE_PRIVATE,\n"
    "            ).getInt(\"historico_aba_manga\", 0)\n"
    "                .coerceIn(0, 1),\n"
    "        )\n"
    "    }\n"
    "    LaunchedEffect(aba) {\n"
    "        context.getSharedPreferences(\n"
    "            \"inkverse_anime\",\n"
    "            Context.MODE_PRIVATE,\n"
    "        ).edit()\n"
    "            .putInt(\"historico_aba_manga\", aba)\n"
    "            .apply()\n"
    "    }\n",
)
editar(
    ANIME_HISTORICO,
    "    val context = LocalContext.current\n"
    "    val mostrarSelo by context.appGraph.libraryPreferences\n",
    "    val mostrarSelo by context.appGraph.libraryPreferences\n",
)
editar(
    ANIME_HISTORICO,
    "                else -> UpdatesTab()\n",
    "                else -> UpdatesTab(onVerAnimes = onVerAnimes)\n",
)

# 3) Manga: mesmo aviso pro lado de anime e
#    Mostrar todos quando o filtro esconde.
editar(
    UPDATES_TAB,
    "import androidx.compose.runtime.LaunchedEffect\n"
    "import androidx.compose.runtime.getValue\n",
    "import androidx.compose.runtime.LaunchedEffect\n"
    "import androidx.compose.runtime.collectAsState\n"
    "import androidx.compose.runtime.getValue\n",
)
editar(
    UPDATES_TAB,
    "import eu.kanade.tachiyomi.ui.home.ShowBottomNavEvent\n",
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloAtualizacoesAnime\n"
    "import eu.kanade.tachiyomi.ui.home.ShowBottomNavEvent\n",
)
editar(
    UPDATES_TAB,
    "@Composable\n"
    "fun UpdatesTab() {\n",
    "@Composable\n"
    "fun UpdatesTab(onVerAnimes: (() -> Unit)? = null) {\n",
)
editar(
    UPDATES_TAB,
    "    val state by viewModel.state.collectAsStateWithLifecycle()\n",
    "    val state by viewModel.state.collectAsStateWithLifecycle()\n"
    "    // INKVERSE pacote 322: episodio novo de\n"
    "    // anime esperando, pra tela vazia de manga\n"
    "    // dizer onde o numero da barra esta.\n"
    "    val seloAnime by SeloAtualizacoesAnime.contagem\n"
    "        .collectAsState()\n"
    "    LaunchedEffect(Unit) {\n"
    "        SeloAtualizacoesAnime.carregar(context)\n"
    "    }\n",
)
editar(
    UPDATES_TAB,
    "        hasActiveFilters = state.hasActiveFilters,\n"
    "    )\n",
    "        hasActiveFilters = state.hasActiveFilters,\n"
    "        onClearFilters = settingsViewModel::clearFilters,\n"
    "        animeNovos = seloAnime,\n"
    "        onVerAnimes = onVerAnimes,\n"
    "    )\n",
)
editar(
    UPDATES_SETTINGS_VM,
    "    fun toggleFilter(preference: (UpdatesPreferences) -> Preference<TriState>) {\n"
    "        preference(updatesPreferences).getAndSet {\n"
    "            it.next()\n"
    "        }\n"
    "    }\n"
    "}\n",
    "    fun toggleFilter(preference: (UpdatesPreferences) -> Preference<TriState>) {\n"
    "        preference(updatesPreferences).getAndSet {\n"
    "            it.next()\n"
    "        }\n"
    "    }\n"
    "\n"
    "    // INKVERSE pacote 322: Mostrar todos da\n"
    "    // tela vazia limpa o filtro inteiro, igual\n"
    "    // ao lado de anime.\n"
    "    fun clearFilters() {\n"
    "        with(updatesPreferences) {\n"
    "            filterDownloaded.set(TriState.DISABLED)\n"
    "            filterUnread.set(TriState.DISABLED)\n"
    "            filterStarted.set(TriState.DISABLED)\n"
    "            filterBookmarked.set(TriState.DISABLED)\n"
    "            filterExcludedScanlators.set(false)\n"
    "            filterIncludedCategories.set(emptyList())\n"
    "            filterExcludedCategories.set(emptyList())\n"
    "        }\n"
    "    }\n"
    "}\n",
)
editar(
    UPDATES_SCREEN,
    "import androidx.compose.material3.TopAppBarScrollBehavior\n",
    "import androidx.compose.material3.Text\n"
    "import androidx.compose.material3.TextButton\n"
    "import androidx.compose.material3.TopAppBarScrollBehavior\n",
)
editar(
    UPDATES_SCREEN,
    "import androidx.compose.ui.Modifier\n",
    "import androidx.compose.ui.Alignment\n"
    "import androidx.compose.ui.Modifier\n"
    "import androidx.compose.ui.unit.dp\n",
)
editar(
    UPDATES_SCREEN,
    "    onFilterClicked: () -> Unit,\n"
    "    hasActiveFilters: Boolean,\n"
    ") {\n",
    "    onFilterClicked: () -> Unit,\n"
    "    hasActiveFilters: Boolean,\n"
    "    onClearFilters: () -> Unit = {},\n"
    "    animeNovos: Int = 0,\n"
    "    onVerAnimes: (() -> Unit)? = null,\n"
    ") {\n",
)
editar(
    UPDATES_SCREEN,
    "                            UpdatesLastUpdatedHeader(lastUpdated = lastUpdated)\n"
    "                            EmptyScreen(\n",
    "                            UpdatesLastUpdatedHeader(lastUpdated = lastUpdated)\n"
    "                            // INKVERSE pacote 322:\n"
    "                            // filtro escondendo tudo\n"
    "                            // tem saida na tela, e tela\n"
    "                            // vazia com numero na barra\n"
    "                            // diz onde o numero esta.\n"
    "                            if (hasActiveFilters) {\n"
    "                                TextButton(\n"
    "                                    onClick = onClearFilters,\n"
    "                                    modifier = Modifier.align(\n"
    "                                        Alignment.CenterHorizontally,\n"
    "                                    ),\n"
    "                                ) {\n"
    "                                    Text(\n"
    "                                        stringResource(\n"
    "                                            MR.strings.ink_mostrar_todos,\n"
    "                                        ),\n"
    "                                    )\n"
    "                                }\n"
    "                            }\n"
    "                            if (animeNovos > 0) {\n"
    "                                Text(\n"
    "                                    text = animeNovos.toString() +\n"
    "                                        \" \" +\n"
    "                                        stringResource(\n"
    "                                            MR.strings\n"
    "                                                .ink_episodios_novos_anime_esperando,\n"
    "                                        ),\n"
    "                                    style = MaterialTheme.typography.bodyMedium,\n"
    "                                    color = MaterialTheme.colorScheme\n"
    "                                        .onSurfaceVariant,\n"
    "                                    modifier = Modifier\n"
    "                                        .align(Alignment.CenterHorizontally)\n"
    "                                        .padding(horizontal = 24.dp),\n"
    "                                )\n"
    "                                if (onVerAnimes != null) {\n"
    "                                    TextButton(\n"
    "                                        onClick = onVerAnimes,\n"
    "                                        modifier = Modifier.align(\n"
    "                                            Alignment.CenterHorizontally,\n"
    "                                        ),\n"
    "                                    ) {\n"
    "                                        Text(\n"
    "                                            stringResource(\n"
    "                                                MR.strings\n"
    "                                                    .ink_ver_atualizacoes_anime,\n"
    "                                            ),\n"
    "                                        )\n"
    "                                    }\n"
    "                                }\n"
    "                            }\n"
    "                            EmptyScreen(\n",
)

# 4) Textos novos nos tres idiomas.
for caminho, linhas in [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '    <string name="ink_mostrar_todos">Show all</string>\n'
        '    <string name="ink_capitulos_novos_manga_esperando">new manga chapter(s) waiting on the other side.</string>\n'
        '    <string name="ink_episodios_novos_anime_esperando">new anime episode(s) waiting on the other side.</string>\n'
        '    <string name="ink_ver_atualizacoes_manga">See manga updates</string>\n'
        '    <string name="ink_ver_atualizacoes_anime">See anime updates</string>\n',
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '    <string name="ink_mostrar_todos">Mostrar todos</string>\n'
        '    <string name="ink_capitulos_novos_manga_esperando">capítulo(s) novo(s) de mangá esperando no outro lado.</string>\n'
        '    <string name="ink_episodios_novos_anime_esperando">episódio(s) novo(s) de anime esperando no outro lado.</string>\n'
        '    <string name="ink_ver_atualizacoes_manga">Ver atualizações de mangá</string>\n'
        '    <string name="ink_ver_atualizacoes_anime">Ver atualizações de anime</string>\n',
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        '    <string name="ink_mostrar_todos">Mostrar todos</string>\n'
        '    <string name="ink_capitulos_novos_manga_esperando">capítulo(s) novo(s) de mangá à espera no outro lado.</string>\n'
        '    <string name="ink_episodios_novos_anime_esperando">episódio(s) novo(s) de anime à espera no outro lado.</string>\n'
        '    <string name="ink_ver_atualizacoes_manga">Ver atualizações de mangá</string>\n'
        '    <string name="ink_ver_atualizacoes_anime">Ver atualizações de anime</string>\n',
    ),
]:
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if "ink_mostrar_todos" not in texto:
        if texto.count("</resources>") != 1:
            print(f"Ancora de strings nao unica em {caminho}")
            sys.exit(1)
        p.write_text(
            texto.replace("</resources>", linhas + "</resources>"),
            encoding="utf-8",
        )

# 5) Documento da correcao.
doc = raiz / "docs/architecture/INKVERSE-ATUALIZACOES-MOSTRA-ZERA-322.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Atualizacoes mostra e o numero some ao ver (322)\n"
        "\n"
        "Ele mandou a tela Atualizacoes de animes\n"
        "vazia, filtro Nao iniciados selecionado e\n"
        "selo 68 na aba Historico, e pediu pra\n"
        "mostrar a atualizacao e o numero sumir\n"
        "quando ver.\n"
        "\n"
        "Causa: o selo da barra soma os dois lados\n"
        "nao vistos (321). A tela de animes estava\n"
        "vazia de verdade e abrir ela ja zerava a\n"
        "parte de anime; os 68 eram capitulos de\n"
        "manga ainda nao vistos, e nada na tela\n"
        "dizia isso. Filtro escondendo tudo tambem\n"
        "nao tinha saida na tela.\n"
        "\n"
        "Correcao: tela vazia com numero na barra\n"
        "avisa quantos sao do outro lado e o botao\n"
        "leva direto pras Atualizacoes dele, nos\n"
        "dois lados. Filtro que esconde tudo ganha\n"
        "Mostrar todos nos dois lados. Ver zera a\n"
        "parte daquele lado ao abrir e, no anime,\n"
        "quando a atualizacao termina com a tela\n"
        "aberta; Limpar tudo tambem zera. A lista\n"
        "das atualizacoes nao apaga, so o numero\n"
        "de nao vistos some.\n",
        encoding="utf-8",
    )

# 6) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "As Atualizações agora dizem onde está o número"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + " da barra de baixo: tela vazia "
        "avisa quantos capítulos ou episódios novos "
        "esperam no outro lado e leva direto pra lá, "
        "filtro que esconde tudo ganha Mostrar todos "
        "e ver as atualizações faz o número sumir.\n",
        1,
    )
if "Updates now say where the bottom bar number is" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Updates now say where the bottom bar number is: "
        "an empty screen tells how many new chapters or "
        "episodes wait on the other side and takes you "
        "straight there, a filter hiding everything gets "
        "Show all, and seeing the updates makes the "
        "number go away.\n",
        1,
    )
texto = texto.replace("\n\n\n## English", "\n\n## English")
texto = texto.replace("número sumir.\n\n\n", "número sumir.\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 322" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 322\n"
        "- Atualizacoes mostra e o numero some ao\n"
        "  ver: tela de animes vazia com selo 68 na\n"
        "  barra, porque o selo soma os dois lados\n"
        "  (321), abrir a tela zerava so a parte de\n"
        "  anime e os 68 eram capitulos de manga\n"
        "  nao vistos, sem nada dizer isso. Agora\n"
        "  tela vazia avisa quantos esperam no outro\n"
        "  lado e o botao leva direto pras\n"
        "  Atualizacoes dele, nos dois lados; filtro\n"
        "  que esconde tudo ganha Mostrar todos nos\n"
        "  dois lados; ver zera a parte do lado ao\n"
        "  abrir e, no anime, ao terminar a\n"
        "  atualizacao com a tela aberta; Limpar\n"
        "  tudo zera o selo. Lista nao apaga, so o\n"
        "  numero de nao vistos. Textos novos nos\n"
        "  tres idiomas.\n",
        encoding="utf-8",
    )

print("Pacote 322 aplicado.")
