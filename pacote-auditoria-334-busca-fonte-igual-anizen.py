# Pacote 334 - Busca na fonte de anime igual
# ao AniZen.
# Prints dele em 2027-01-01 23:24, fonte aberta
# com chips Popular | Recentes | Filtrar, grade
# de cartoes de carregamento e busca com campo
# "Pesquisar..." no topo: "Mude a forma de como
# procurar anime pra esse desse jeito" e "Use o
# site do AniZen como exemplo".
#
# Estudado no repositorio do AniZen antes de
# mexer (LICENSE conferido: Apache 2.0, adaptado
# com credito): la a busca e o SearchToolbar,
# o mesmo componente da fonte de manga daqui -
# tocar na lupa troca o titulo pelo campo
# "Pesquisar..." na barra do topo, com voltar,
# limpar, busca por voz e as acoes da fonte ao
# lado, chips embaixo e resultado na mesma tela.
# O anime daqui tinha desenho proprio: titulo
# ficando, campo arredondado embaixo da barra
# com botao Buscar ao lado e rodinha no meio
# enquanto carregava.
#
# Entrou: SearchToolbar igual ao manga/AniZen
# no topo da fonte de anime (acoes de selecao,
# globo da WebView, grade/lista e menu de tres
# pontos preservadas), fora o campo embaixo e
# o botao Buscar, e grade de cartoes de
# carregamento enquanto a primeira pagina nao
# chega, igual ao print. A logica nao muda:
# pesquisa que nao some ao voltar dos detalhes
# (310), variantes sem resultados (297) e
# ocultar da biblioteca sem mentir (318)
# continuam, porque o estado e a busca sao os
# mesmos, so a barra muda.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 333" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 333 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def trocar(texto, velho, novo, nome):
    if (novo and novo in texto) or (not novo and velho not in texto):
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


arquivo = (
    raiz
    / "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt"
)
texto = arquivo.read_text(encoding="utf-8")

# 1) Imports: entra o SearchToolbar, saem os do
#    campo antigo (foco, teclado, seta, lupa,
#    fechar), que ninguem mais usa no arquivo.
texto = trocar(
    texto,
    "import eu.kanade.tachiyomi.animesource.model.AnimeFilter\n",
    "import eu.kanade.presentation.components.SearchToolbar\n"
    "import eu.kanade.tachiyomi.animesource.model.AnimeFilter\n",
    "import SearchToolbar",
)
for morto in [
    "import androidx.compose.foundation.text.KeyboardActions\n",
    "import androidx.compose.foundation.text.KeyboardOptions\n",
    "import androidx.compose.ui.focus.FocusRequester\n",
    "import androidx.compose.ui.focus.focusRequester\n",
    "import androidx.compose.ui.text.input.ImeAction\n",
    "import mihon.icons.materialsymbols.automirroredrounded.ArrowBack\n",
    "import mihon.icons.materialsymbols.rounded.Close\n",
    "import mihon.icons.materialsymbols.rounded.Search\n",
]:
    texto = trocar(texto, morto, "", "import morto " + morto.strip())

# 2) Fora o foco manual do campo antigo: o
#    SearchToolbar foca e abre o teclado sozinho,
#    igual ao manga.
texto = trocar(
    texto,
    "    val focoBusca = remember { FocusRequester() }\n",
    "",
    "focoBusca",
)
texto = trocar(
    texto,
    "    LaunchedEffect(mostrarBusca) {\n"
    "        if (mostrarBusca) focoBusca.requestFocus()\n"
    "    }\n\n",
    "",
    "efeito foco busca",
)

# 3) Barra do topo igual ao AniZen/manga: o
#    SearchToolbar troca o titulo pelo campo
#    "Pesquisar..." e mantem as acoes da fonte.
CABECALHO = '''        // INKVERSE pacote 334: busca na fonte igual
        // ao AniZen e a fonte de manga, com o
        // SearchToolbar trocando o titulo pelo campo
        // "Pesquisar..." na barra do topo (Apache
        // 2.0, adaptado com credito). O estado e a
        // busca sao os mesmos de antes.
        SearchToolbar(
            searchQuery = if (mostrarBusca) busca else null,
            onChangeSearchQuery = { novo ->
                if (novo == null) {
                    mostrarBusca = false
                } else {
                    mostrarBusca = true
                    busca = novo
                }
            },
            titleContent = {
                Text(
                    text = if (modoSelecao) {
                        selecionados.size.toString()
                    } else {
                        carregada?.nome
                            ?: stringResource(MR.strings.ink_fonte_de_anime)
                    },
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            },
            navigateUp = {
                if (modoSelecao) {
                    selecionados = emptySet()
                } else {
                    navigator.pop()
                }
            },
            onSearch = { termo ->
                busca = termo
                executarBusca()
            },
            onClickCloseSearch = { mostrarBusca = false },
            actions = {
                if (modoSelecao) {
                    IconButton(
                        onClick = {
                            // Seleciona o que ja carregou na tela.
                            selecionados = animes.map { it.url }.toSet()
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.SelectAll,
                            contentDescription = stringResource(
                                MR.strings.ink_selecionar_tudo,
                            ),
                        )
                    }
                    IconButton(
                        onClick = {
                            val todas = animes.map { it.url }.toSet()
                            selecionados = todas - selecionados
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.FlipToBack,
                            contentDescription = stringResource(
                                MR.strings.ink_inverter_selecao,
                            ),
                        )
                    }
                }
                // INKVERSE pacote 177: globo da WebView na
                // fonte aberta, igual a fonte de manga aberta.
                if (!modoSelecao) {
                    IconButton(
                        onClick = {
                            abrirWebViewFonteAnime(
                                context = context,
                                navigator = navigator,
                                nome = carregada?.nome
                                    ?: "Fonte de anime",
                                fonteHttp = carregada?.fonte
                                    as? AnimeHttpSource,
                                siteUrl = null,
                                sourceId = fonteId,
                                mensagemSemEndereco =
                                mensagemSemEndereco,
                            )
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Public,
                            contentDescription = stringResource(
                                MR.strings.action_open_in_web_view,
                            ),
                        )
                    }
                }
                IconButton(onClick = { modoLista = !modoLista }) {
                    Icon(
                        imageVector = if (modoLista) {
                            MaterialSymbols.RoundedFilled.ViewModule
                        } else {
                            MaterialSymbols.AutoMirroredRoundedFilled.ViewList
                        },
                        contentDescription = if (modoLista) {
                            stringResource(MR.strings.ink_ver_em_grade)
                        } else {
                            stringResource(MR.strings.ink_ver_em_lista)
                        },
                    )
                }
                // Tres pontos igual ao print: Atualizar e, quando a
                // fonte tem configuracoes proprias, Configuracoes.
                var menuFonteAberto by remember { mutableStateOf(false) }
                Box {
                    IconButton(onClick = { menuFonteAberto = true }) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.MoreVert,
                            contentDescription = stringResource(
                                MR.strings.ink_mais_opcoes,
                            ),
                        )
                    }
                    DropdownMenu(
                        expanded = menuFonteAberto,
                        onDismissRequest = { menuFonteAberto = false },
                    ) {
                        DropdownMenuItem(
                            text = {
                                Text(stringResource(MR.strings.ink_salvar_no_feed))
                            },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.BookmarkAdd,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuFonteAberto = false
                                mostrarSalvarFeed = true
                            },
                        )
                        DropdownMenuItem(
                            text = {
                                Text(stringResource(MR.strings.ink_atualizar))
                            },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Refresh,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuFonteAberto = false
                                carregarPagina(proxima = false)
                            },
                        )
                        // INKVERSE (auditoria 54): configuracoes
                        // sempre no menu, com tela do INKVERSE
                        // quando a fonte nao tem a propria.
                        DropdownMenuItem(
                            text = {
                                Text(
                                    stringResource(
                                        MR.strings.ink_configuracoes_da_fonte,
                                    ),
                                )
                            },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Settings,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuFonteAberto = false
                                navigator.push(
                                    AnimeSourcePreferencesRoute(
                                        sourceId = fonteId,
                                        pacote = carregada?.pacote,
                                        nome = carregada?.nome,
                                    ),
                                )
                            },
                        )
                    }
                }
            },
        )
'''
texto = regiao(
    texto,
    "        Row(\n"
    "            verticalAlignment = Alignment.CenterVertically,\n"
    "            modifier = Modifier\n"
    "                .fillMaxWidth()\n"
    "                .padding(horizontal = 4.dp, vertical = 4.dp),\n"
    "        ) {",
    "\n        if (carregada == null && !carregando) {",
    CABECALHO,
    "cabecalho da fonte",
)

# 4) Fora o campo arredondado embaixo da barra,
#    com o botao Buscar: a busca mora no topo.
if "ink_buscar_nesta_fonte_reticencias" in texto:
    texto = regiao(
        texto,
        "        if (mostrarBusca) {\n            Row(",
        "\n        Row(\n"
        "            modifier = Modifier\n"
        "                .fillMaxWidth()\n"
        "                .horizontalScroll(rememberScrollState())",
        "",
        "campo de busca antigo",
    )

# 5) Carregando igual ao print: grade de cartoes
#    cinza no lugar da rodinha no meio da tela.
ESQUELETO = '''                // INKVERSE pacote 334: grade de cartoes
                // de carregamento igual ao print, no
                // lugar da rodinha no meio da tela.
                LazyVerticalGrid(
                    columns = GridCells.Fixed(3),
                    contentPadding = PaddingValues(16.dp),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                    userScrollEnabled = false,
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth(),
                ) {
                    items(9) {
                        Column {
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .aspectRatio(0.7f)
                                    .clip(RoundedCornerShape(12.dp))
                                    .background(
                                        MaterialTheme.colorScheme.surfaceVariant,
                                    ),
                            )
                            Spacer(Modifier.height(8.dp))
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth(0.85f)
                                    .height(12.dp)
                                    .clip(RoundedCornerShape(6.dp))
                                    .background(
                                        MaterialTheme.colorScheme.surfaceVariant,
                                    ),
                            )
                            Spacer(Modifier.height(6.dp))
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth(0.55f)
                                    .height(12.dp)
                                    .clip(RoundedCornerShape(6.dp))
                                    .background(
                                        MaterialTheme.colorScheme.surfaceVariant,
                                    ),
                            )
                        }
                    }
                }
'''
texto = regiao(
    texto,
    "                // INKVERSE (auditoria 58): weight(1f) em vez",
    "\n            }\n            erro != null && animes.isEmpty() -> {",
    ESQUELETO,
    "carregando da fonte",
)

arquivo.write_text(texto, encoding="utf-8")

# 6) Doc da fatia.
doc = raiz / "docs/architecture/INKVERSE-BUSCA-FONTE-334.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Busca na fonte de anime igual ao AniZen (pacote 334)\n\n"
        "Pedido do Jefferson em 2027-01-01 23:24, com prints da\n"
        "fonte aberta e da busca: \"Mude a forma de como procurar\n"
        "anime pra esse desse jeito\" e \"Use o site do AniZen como\n"
        "exemplo\".\n\n"
        "Estudado no repositorio do AniZen antes de mexer (LICENSE\n"
        "conferido: Apache 2.0, adaptado com credito). La a busca\n"
        "na fonte e o SearchToolbar, o mesmo componente da fonte\n"
        "de manga daqui: tocar na lupa troca o titulo pelo campo\n"
        "\"Pesquisar...\" na barra do topo, com voltar, limpar,\n"
        "busca por voz e as acoes da fonte ao lado; os chips\n"
        "Popular | Recentes | Filtrar continuam embaixo e o\n"
        "resultado aparece na mesma tela, sem sair pra outra.\n\n"
        "O anime daqui tinha desenho proprio: titulo ficando,\n"
        "campo arredondado embaixo da barra com botao Buscar ao\n"
        "lado e rodinha no meio da tela enquanto carregava.\n"
        "Agora usa o SearchToolbar igual ao manga/AniZen, com\n"
        "selecao, globo da WebView, grade/lista e menu de tres\n"
        "pontos preservados, e grade de cartoes de carregamento\n"
        "enquanto a primeira pagina nao chega, igual ao print.\n\n"
        "A logica nao muda: o estado e a busca sao os mesmos,\n"
        "entao pesquisa que nao some ao voltar dos detalhes\n"
        "(310), variantes sem resultados (297) e ocultar da\n"
        "biblioteca sem mentir (318) continuam valendo. Fechar\n"
        "a busca so esconde o campo, sem apagar o texto nem os\n"
        "resultados.\n",
        encoding="utf-8",
    )

# 7) Novidades pra quem instala, pt+en, com
#    guarda em linha unica. Se a release limpou
#    as secoes, elas voltam aqui.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Procurar anime na fonte ficou igual ao AniZen"
if guarda not in texto:
    item = (
        "- " + guarda + ": tocar na lupa abre o campo "
        "Pesquisar no topo da mesma tela, com os chips Popular, "
        "Recentes e Filtrar embaixo, e enquanto carrega aparecem "
        "os cartões cinza na grade.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Searching anime in a source now matches AniZen" not in texto:
    item = (
        "- Searching anime in a source now matches AniZen: tapping "
        "the magnifier opens the Search field at the top of the "
        "same screen, with the Popular, Latest and Filter chips "
        "below, and grey placeholder cards fill the grid while "
        "loading.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 334" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 334\n"
        "- Busca na fonte de anime igual ao AniZen,\n"
        "  pedido dele em 2027-01-01 23:24 com prints\n"
        "  da fonte aberta e da busca (LICENSE do\n"
        "  AniZen conferido: Apache 2.0, adaptado com\n"
        "  credito). O anime tinha campo proprio\n"
        "  embaixo da barra com botao Buscar; agora usa\n"
        "  o SearchToolbar igual ao manga/AniZen, com\n"
        "  o campo Pesquisar trocando o titulo no topo,\n"
        "  chips embaixo, resultado na mesma tela e\n"
        "  grade de cartoes de carregamento igual ao\n"
        "  print. Estado e busca nao mudam (310, 297,\n"
        "  318 continuam).\n",
        encoding="utf-8",
    )

print("Pacote 334 aplicado.")
