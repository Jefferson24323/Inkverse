# Pacote 319 - fonte de anime carrega o resto.
# Ele mandou um print da fonte MissAV com um
# titulo so na grade e o resto da tela vazio:
# "Nao ta carregando as outras".
#
# Causa: nao e o teto de paginas do ocultar
# (tirado no pacote 318, que so procura quando
# nenhum titulo esta visivel). Com poucos
# titulos visiveis - o resto oculto na
# biblioteca ou pagina pequena da fonte - a
# grade nao enche a tela e quem pede a proxima
# pagina e o gatilho de rolagem. Ele usava
# distinctUntilChanged: "perto do fim" virava
# verdadeiro uma vez, pedia uma pagina, e como
# continuava verdadeiro (a tela seguia sem
# encher), nenhuma pagina seguinte era pedida.
# A fonte parava com um titulo na tela, sem
# erro e sem aviso.
#
# Correcao: o gatilho da grade e da lista
# reinicia a cada pagina carregada e a cada
# mudanca de visiveis, sem distinctUntilChanged,
# e nao pede de novo com erro de paginacao
# aberto (o tentar de novo continua na tela).
# Pagina repetida/vazia continua parando (269)
# e erro continua com motivo e tentar de novo.
# Com poucos visiveis e proxima pagina, aparece
# tambem o botao Carregar mais; quando a fonte
# acaba, o rodape diz que e o fim da lista, com
# Atualizar. O lado manga ja pagina pelo Paging,
# que repete o append sozinho e mostra erro com
# tentar de novo; nao muda.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 318" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 318 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto and ancora not in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


FONTE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeSourceScreen.kt"
)

# 1) Sem distinctUntilChanged, o import sai.
editar(
    FONTE,
    "import kotlinx.coroutines.flow.distinctUntilChanged\n",
    "",
)

# 2) Gatilho da grade: reinicia a cada pagina e
#    a cada mudanca de visiveis, pra continuar
#    pedindo enquanto a tela nao enche.
editar(
    FONTE,
    """    // Paginação ao chegar perto do fim da grade.
    LaunchedEffect(grade, temProxima) {
        snapshotFlow {
            val info = grade.layoutInfo
            val ultimo = info.visibleItemsInfo.lastOrNull()?.index ?: 0
            ultimo >= info.totalItemsCount - 6 && info.totalItemsCount > 0
        }.distinctUntilChanged().collect { pertoDoFim ->
            if (pertoDoFim && temProxima && !carregando) carregarPagina(proxima = true)
        }
    }
""",
    """    // Paginacao ao chegar perto do fim da grade.
    // INKVERSE pacote 319: sem distinctUntilChanged
    // e reiniciando a cada pagina/visiveis. Com
    // poucos titulos visiveis a tela nao enche,
    // "perto do fim" fica verdadeiro direto e o
    // distinct bloqueava as paginas seguintes: a
    // fonte parava com um titulo so (print dele).
    // Com erro de paginacao aberto nao pede de
    // novo sozinho; o tentar de novo fica na tela.
    LaunchedEffect(
        grade,
        temProxima,
        pagina,
        carregandoMais,
        erroPaginacao,
        animesVisiveis.size,
    ) {
        snapshotFlow {
            val info = grade.layoutInfo
            val ultimo = info.visibleItemsInfo.lastOrNull()?.index ?: 0
            ultimo >= info.totalItemsCount - 6 && info.totalItemsCount > 0
        }.collect { pertoDoFim ->
            if (pertoDoFim && temProxima && !carregando &&
                !carregandoMais && erroPaginacao == null
            ) {
                carregarPagina(proxima = true)
            }
        }
    }
""",
)

# 3) Mesmo gatilho no modo lista.
editar(
    FONTE,
    """    LaunchedEffect(lista, temProxima) {
        snapshotFlow {
            val info = lista.layoutInfo
            val ultimo = info.visibleItemsInfo.lastOrNull()?.index ?: 0
            ultimo >= info.totalItemsCount - 4 && info.totalItemsCount > 0
        }.distinctUntilChanged().collect { pertoDoFim ->
            if (pertoDoFim && temProxima && !carregando) carregarPagina(proxima = true)
        }
    }
""",
    """    // INKVERSE pacote 319: mesmo gatilho da grade
    // no modo lista, sem distinctUntilChanged.
    LaunchedEffect(
        lista,
        temProxima,
        pagina,
        carregandoMais,
        erroPaginacao,
        animesVisiveis.size,
    ) {
        snapshotFlow {
            val info = lista.layoutInfo
            val ultimo = info.visibleItemsInfo.lastOrNull()?.index ?: 0
            ultimo >= info.totalItemsCount - 4 && info.totalItemsCount > 0
        }.collect { pertoDoFim ->
            if (pertoDoFim && temProxima && !carregando &&
                !carregandoMais && erroPaginacao == null
            ) {
                carregarPagina(proxima = true)
            }
        }
    }
""",
)

# 4) Rodape da lista: Carregar mais com poucos
#    visiveis, ou fim da lista com Atualizar.
editar(
    FONTE,
    """                        if (carregandoMais) {
                            item(key = "carregando-mais") {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
                        erroPaginacao?.let { mensagem ->
""",
    """                        if (carregandoMais) {
                            item(key = "carregando-mais") {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
                        // INKVERSE pacote 319: poucos
                        // visiveis com proxima pagina ganham
                        // Carregar mais na mao; fonte que
                        // acabou diz que e o fim da lista.
                        if (!carregandoMais &&
                            erroPaginacao == null &&
                            (!temProxima ||
                                animesVisiveis.size < 12)
                        ) {
                            item(key = "fim-ou-mais") {
                                Column(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    horizontalAlignment =
                                    Alignment.CenterHorizontally,
                                ) {
                                    if (temProxima) {
                                        Button(
                                            onClick = {
                                                carregarPagina(
                                                    proxima = true,
                                                )
                                            },
                                        ) {
                                            Text(
                                                stringResource(
                                                    MR.strings
                                                        .ink_carregar_mais,
                                                ),
                                            )
                                        }
                                    } else {
                                        Text(
                                            text = stringResource(
                                                MR.strings
                                                    .ink_fim_da_fonte,
                                            ),
                                            style = MaterialTheme
                                                .typography.bodySmall,
                                            color = MaterialTheme
                                                .colorScheme
                                                .onSurfaceVariant,
                                        )
                                        Spacer(Modifier.height(8.dp))
                                        TextButton(
                                            onClick = {
                                                carregarPagina(
                                                    proxima = false,
                                                )
                                            },
                                        ) {
                                            Text(
                                                stringResource(
                                                    MR.strings
                                                        .ink_atualizar,
                                                ),
                                            )
                                        }
                                    }
                                }
                            }
                        }
                        erroPaginacao?.let { mensagem ->
""",
)

# 5) Mesmo rodape na grade.
editar(
    FONTE,
    """                        if (carregandoMais) {
                            item(span = { GridItemSpan(maxLineSpan) }) {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
                        erroPaginacao?.let { mensagem ->
""",
    """                        if (carregandoMais) {
                            item(span = { GridItemSpan(maxLineSpan) }) {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
                        // INKVERSE pacote 319: mesmo rodape
                        // da lista, na grade.
                        if (!carregandoMais &&
                            erroPaginacao == null &&
                            (!temProxima ||
                                animesVisiveis.size < 12)
                        ) {
                            item(
                                key = "fim-ou-mais",
                                span = { GridItemSpan(maxLineSpan) },
                            ) {
                                Column(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    horizontalAlignment =
                                    Alignment.CenterHorizontally,
                                ) {
                                    if (temProxima) {
                                        Button(
                                            onClick = {
                                                carregarPagina(
                                                    proxima = true,
                                                )
                                            },
                                        ) {
                                            Text(
                                                stringResource(
                                                    MR.strings
                                                        .ink_carregar_mais,
                                                ),
                                            )
                                        }
                                    } else {
                                        Text(
                                            text = stringResource(
                                                MR.strings
                                                    .ink_fim_da_fonte,
                                            ),
                                            style = MaterialTheme
                                                .typography.bodySmall,
                                            color = MaterialTheme
                                                .colorScheme
                                                .onSurfaceVariant,
                                        )
                                        Spacer(Modifier.height(8.dp))
                                        TextButton(
                                            onClick = {
                                                carregarPagina(
                                                    proxima = false,
                                                )
                                            },
                                        ) {
                                            Text(
                                                stringResource(
                                                    MR.strings
                                                        .ink_atualizar,
                                                ),
                                            )
                                        }
                                    }
                                }
                            }
                        }
                        erroPaginacao?.let { mensagem ->
""",
)

# 6) Texto do fim da lista, tres idiomas.
for caminho, linha in [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '    <string name="ink_fim_da_fonte">'
        "End of this source's list.</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '    <string name="ink_fim_da_fonte">'
        "Fim da lista desta fonte.</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        '    <string name="ink_fim_da_fonte">'
        "Fim da lista desta fonte.</string>\n",
    ),
]:
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if "ink_fim_da_fonte" not in texto:
        ancora = "ink_carregar_mais"
        pos = texto.find(ancora)
        if pos < 0:
            print(f"Ancora de strings nao achada em {caminho}")
            sys.exit(1)
        fim = texto.find("\n", pos) + 1
        p.write_text(texto[:fim] + linha + texto[fim:], encoding="utf-8")

# 7) Documento da correcao.
doc = raiz / "docs/architecture/INKVERSE-FONTE-CARREGA-RESTO-319.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Fonte de anime carrega o resto (319)\n"
        "\n"
        "Ele mandou um print da fonte MissAV com um\n"
        "titulo so na grade e o resto da tela vazio:\n"
        "\"Nao ta carregando as outras\".\n"
        "\n"
        "Causa: nao e o teto de paginas do ocultar,\n"
        "tirado no pacote 318, que so procura quando\n"
        "nenhum titulo esta visivel. Com poucos\n"
        "visiveis a grade nao enche a tela e o\n"
        "gatilho de rolagem usava\n"
        "distinctUntilChanged: perto do fim virava\n"
        "verdadeiro uma vez, pedia uma pagina e,\n"
        "continuando verdadeiro, bloqueava as\n"
        "seguintes. A fonte parava sem erro nem\n"
        "aviso.\n"
        "\n"
        "Correcao: gatilho da grade e da lista sem\n"
        "distinctUntilChanged, reiniciando a cada\n"
        "pagina e a cada mudanca de visiveis, sem\n"
        "pedir de novo com erro de paginacao aberto.\n"
        "Pagina repetida ou vazia continua parando\n"
        "(269) e erro continua com motivo e tentar\n"
        "de novo. Poucos visiveis com proxima pagina\n"
        "ganham Carregar mais; fonte que acabou diz\n"
        "que e o fim da lista, com Atualizar. O lado\n"
        "manga ja pagina pelo Paging, que repete o\n"
        "append sozinho, e nao muda.\n",
        encoding="utf-8",
    )

# 8) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A fonte de anime não para mais num título só"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": com poucos títulos "
        "visíveis, ela continua carregando as "
        "próximas páginas até encher a tela ou a "
        "fonte acabar, e no fim diz que a lista "
        "acabou.\n",
        1,
    )
if "The anime source no longer stops at one title" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The anime source no longer stops at one "
        "title: with few visible titles it keeps "
        "loading the next pages until the screen "
        "fills or the source ends, and says when "
        "the list is over.\n",
        1,
    )
texto = texto.replace("lista acabou.\n\n\n", "lista acabou.\n\n")
texto = texto.replace("list is over.\n\n\n", "list is over.\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 319" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 319\n"
        "- Fonte de anime carrega o resto: print dele\n"
        "  da MissAV com um titulo so na grade. Nao era\n"
        "  o teto do ocultar (318 so procura com zero\n"
        "  visivel): com poucos visiveis a grade nao\n"
        "  enche e o gatilho de rolagem com\n"
        "  distinctUntilChanged pedia uma pagina e\n"
        "  bloqueava as seguintes, sem erro nem aviso.\n"
        "  Gatilho da grade e da lista sem distinct,\n"
        "  reiniciando a cada pagina/visiveis, sem\n"
        "  repetir com erro de paginacao aberto;\n"
        "  pagina repetida/vazia para (269). Poucos\n"
        "  visiveis ganham Carregar mais e o fim da\n"
        "  fonte diz que a lista acabou, com Atualizar,\n"
        "  texto novo nos tres idiomas. Manga ja\n"
        "  pagina pelo Paging e nao muda.\n",
        encoding="utf-8",
    )

print("Pacote 319 aplicado.")
