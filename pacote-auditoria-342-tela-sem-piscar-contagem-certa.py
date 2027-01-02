# Pacote 342 - tela da fonte sem piscar e
# contagem de adicionar em lote certa.
#
# Video dele de 2027-01-02 na fonte MissAV,
# filtrando, rolando a grade, selecionando
# em lote e adicionando: "Corrigir tudo, a
# tela piscando, informacao disse que ja
# tinha salvo xxx de video sem ter salvo
# essa quantidade". Selecionar 660 dizia
# "14 adicionado(s); 646 ja estava(m) na
# biblioteca" e selecionar 768 dizia "11
# adicionado(s); 757 ja estava(m)".
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen, LICENSE
# Apache 2.0, adaptar com credito): la o
# ocultar ja na biblioteca filtra dentro
# dos dados paginados, antes da tela, e o
# selecionar tudo pega so os itens
# exibidos (selectAll(items)).
#
# Causa da contagem: com ocultar ligado, a
# procura por titulo fora da biblioteca
# carrega paginas e mais paginas de titulo
# ja salvo, todos escondidos, acumulando em
# "animes". O selecionar tudo pegava
# "animes" inteiro, incluindo os centenas
# de ocultos que ele nem via na tela; o
# aviso somava esses ocultos como "ja
# estava(m)". Ele nao tinha salvo aquilo
# naquela selecao: a selecao e que pegou
# o que estava escondido.
#
# Causa do piscar: titulo de pagina nova
# entrava na grade antes da consulta da
# biblioteca voltar (a consulta antiga nao
# conhecia as urls novas, entao nada era
# ocultado), e quando a consulta voltava
# os ja salvos sumiam de uma vez; com os
# visiveis zerando, a grade inteira era
# trocada pela tela "Procurando titulos
# fora da sua biblioteca..." e voltava na
# pagina seguinte. Pagina a pagina, a tela
# piscava. A procura automatica tambem
# disparava antes de a consulta conferir a
# pagina, carregando pagina a mais.
#
# Entrou: a consulta devolve tambem quais
# urls ja foram conferidas, so consulta as
# pendentes (nao a lista inteira a cada
# pagina) e atualiza de uma vez so; com
# ocultar ligado, titulo ainda nao
# conferido nao aparece nem some depois, e
# a procura so carrega a proxima pagina
# depois de conferir a atual (pacote 318
# mantido: sem teto, aviso so no fim).
# Selecionar tudo e inverter pegam so os
# visiveis, igual ao AniZen. Vale na fonte
# aberta, no Feed e na busca global; o
# manga ja filtra nos dados paginados,
# igual ao AniZen, e nao muda.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 341" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 341 ainda nao aplicado; abortando sem escrever.")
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


SELO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeSeloBiblioteca.kt"
)
FONTE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeSourceScreen.kt"
)
FEED = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeFeed.kt"
)
GLOBAL = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBuscaGlobal.kt"
)

# 1) Consulta com urls conferidas, so as
#    pendentes, atualizando de uma vez.
editar(
    SELO,
    """// Quais destes animes ja estao na biblioteca nesta fonte.
// Consulta leve so das urls da tela (AnimeBanco), fora da
// thread principal. Voltar dos detalhes, onde da pra
// salvar ou remover, recarrega; versao forca recarregar
// depois de salvar a selecao na tela da fonte.
@Composable
fun urlsNaBibliotecaAnime(
    fonteId: Long,
    animes: List<SAnime>,
    versao: Int = 0,
): Set<String> {
    val context = LocalContext.current
    var resultado by remember(fonteId) {
        mutableStateOf<Set<String>>(emptySet())
    }
    var retomada by remember { mutableStateOf(0) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        retomada++
    }
    val urls = remember(animes) { animes.map { it.url } }
    LaunchedEffect(fonteId, urls, versao, retomada) {
        resultado = try {
            AnimeBanco.urlsNaBiblioteca(context, fonteId, urls)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            emptySet()
        }
    }
    return resultado
}
""",
    """// INKVERSE pacote 342: quais urls ja foram
// conferidas na biblioteca e quais estao
// salvas, num estado so, atualizado de uma
// vez. Antes titulo de pagina nova aparecia
// na grade antes de a consulta voltar e
// sumia quando ela voltava: a tela piscava
// pagina a pagina (video dele na MissAV).
// Com as conferidas, quem oculta so mostra
// titulo ja conferido e fora da biblioteca.
data class EstadoBibliotecaAnime(
    val naBiblioteca: Set<String>,
    val conferidas: Set<String>,
)

// Quais destes animes ja estao na biblioteca nesta fonte.
// Consulta leve so das urls da tela (AnimeBanco), fora da
// thread principal. Voltar dos detalhes, onde da pra
// salvar ou remover, recarrega; versao forca recarregar
// depois de salvar a selecao na tela da fonte. Pagina
// nova so consulta as urls pendentes, nao a lista
// inteira de novo.
@Composable
fun estadoBibliotecaAnime(
    fonteId: Long,
    animes: List<SAnime>,
    versao: Int = 0,
): EstadoBibliotecaAnime {
    val context = LocalContext.current
    var estado by remember(fonteId) {
        mutableStateOf(
            EstadoBibliotecaAnime(emptySet(), emptySet()),
        )
    }
    var retomada by remember { mutableStateOf(0) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        retomada++
    }
    var versaoVista by remember(fonteId) {
        mutableStateOf<Int?>(null)
    }
    var retomadaVista by remember(fonteId) {
        mutableStateOf<Int?>(null)
    }
    val urls = remember(animes) { animes.map { it.url } }
    LaunchedEffect(fonteId, urls, versao, retomada) {
        val forcar = versaoVista != versao ||
            retomadaVista != retomada
        val pendentes = if (forcar) {
            urls
        } else {
            urls.filter { it !in estado.conferidas }
        }
        if (pendentes.isEmpty()) {
            versaoVista = versao
            retomadaVista = retomada
            return@LaunchedEffect
        }
        val achadas = try {
            AnimeBanco.urlsNaBiblioteca(
                context,
                fonteId,
                pendentes,
            )
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
        versaoVista = versao
        retomadaVista = retomada
        estado = when {
            // Falha na consulta mostra tudo, como
            // antes, sem travar a procura.
            achadas == null -> EstadoBibliotecaAnime(
                emptySet(),
                urls.toSet(),
            )
            forcar -> EstadoBibliotecaAnime(
                achadas,
                urls.toSet(),
            )
            else -> EstadoBibliotecaAnime(
                estado.naBiblioteca + achadas,
                estado.conferidas + pendentes,
            )
        }
    }
    return estado
}

@Composable
fun urlsNaBibliotecaAnime(
    fonteId: Long,
    animes: List<SAnime>,
    versao: Int = 0,
): Set<String> {
    return estadoBibliotecaAnime(
        fonteId = fonteId,
        animes = animes,
        versao = versao,
    ).naBiblioteca
}
""",
)

# 2) Fonte aberta: visivel so depois de
#    conferido, procura espera a conferencia
#    e selecionar tudo pega so os visiveis.
editar(
    FONTE,
    """    val urlsBiblioteca = urlsNaBibliotecaAnime(
        fonteId = fonteId,
        animes = animes,
        versao = versaoSelo,
    )
""",
    """    // INKVERSE pacote 342: estado com as urls
    // conferidas, pra titulo nao conferido nao
    // piscar na grade antes de sumir.
    val estadoBiblioteca = estadoBibliotecaAnime(
        fonteId = fonteId,
        animes = animes,
        versao = versaoSelo,
    )
    val urlsBiblioteca = estadoBiblioteca.naBiblioteca
""",
)

editar(
    FONTE,
    """    val animesVisiveis = remember(
        animes,
        urlsBiblioteca,
        ocultarNaBiblioteca,
        mostrarOcultosBiblioteca,
    ) {
        if (ocultarNaBiblioteca && !mostrarOcultosBiblioteca) {
            animes.filter { it.url !in urlsBiblioteca }
        } else {
            animes
        }
    }
""",
    """    val animesVisiveis = remember(
        animes,
        estadoBiblioteca,
        ocultarNaBiblioteca,
        mostrarOcultosBiblioteca,
    ) {
        if (ocultarNaBiblioteca && !mostrarOcultosBiblioteca) {
            // INKVERSE pacote 342: so titulo ja
            // conferido e fora da biblioteca
            // aparece; o nao conferido espera a
            // consulta em vez de aparecer e sumir.
            animes.filter {
                it.url in estadoBiblioteca.conferidas &&
                    it.url !in urlsBiblioteca
            }
        } else {
            animes
        }
    }
""",
)

editar(
    FONTE,
    """    LaunchedEffect(
        animesVisiveis.isEmpty(),
        animes.isEmpty(),
        temProxima,
        carregando,
        carregandoMais,
        pagina,
        erroPaginacao,
        ocultarNaBiblioteca,
        mostrarOcultosBiblioteca,
    ) {
        if (ocultarNaBiblioteca && !mostrarOcultosBiblioteca &&
            animes.isNotEmpty() && animesVisiveis.isEmpty() &&
            temProxima && !carregando && !carregandoMais &&
            erroPaginacao == null
        ) {
            carregarPagina(proxima = true)
        }
    }
""",
    """    LaunchedEffect(
        animesVisiveis.isEmpty(),
        animes.isEmpty(),
        temProxima,
        carregando,
        carregandoMais,
        pagina,
        erroPaginacao,
        ocultarNaBiblioteca,
        mostrarOcultosBiblioteca,
        estadoBiblioteca.conferidas.size,
    ) {
        // INKVERSE pacote 342: a procura so pede
        // a proxima pagina depois de conferir a
        // atual na biblioteca; antes disparava
        // com a consulta ainda andando e
        // carregava pagina a mais a cada piscada.
        if (ocultarNaBiblioteca && !mostrarOcultosBiblioteca &&
            animes.isNotEmpty() && animesVisiveis.isEmpty() &&
            animes.all { it.url in estadoBiblioteca.conferidas } &&
            temProxima && !carregando && !carregandoMais &&
            erroPaginacao == null
        ) {
            carregarPagina(proxima = true)
        }
    }
""",
)

editar(
    FONTE,
    """                        onClick = {
                            // Seleciona o que ja carregou na tela.
                            selecionados = animes.map { it.url }.toSet()
                        },
""",
    """                        onClick = {
                            // INKVERSE pacote 342: seleciona
                            // so o que esta visivel na tela,
                            // igual ao AniZen. Antes pegava
                            // tambem os ocultos ja salvos
                            // acumulados pela procura, e o
                            // aviso dizia centenas ja na
                            // biblioteca sem ele ver.
                            selecionados = animesVisiveis
                                .map { it.url }.toSet()
                        },
""",
)

editar(
    FONTE,
    """                        onClick = {
                            val todas = animes.map { it.url }.toSet()
                            selecionados = todas - selecionados
                        },
""",
    """                        onClick = {
                            // INKVERSE pacote 342: inverter
                            // tambem so nos visiveis.
                            val todas = animesVisiveis
                                .map { it.url }.toSet()
                            selecionados = todas - selecionados
                        },
""",
)


# 2b) A grade nunca some por baixo da
#     procura (segundo video dele, "Nao erra
#     pra isso acontecer"): a tela cheia de
#     procura sai e o aviso vira item dentro
#     da propria grade/lista, que continua
#     montada com a rolagem no lugar.
editar(
    FONTE,
    """            animesVisiveis.isEmpty() -> {
                Column(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth()
                        .padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    if (carregandoMais) {
                        CircularProgressIndicator()
                        Spacer(Modifier.height(16.dp))
                    }
                    Text(
                        text = if (carregandoMais ||
                            (temProxima && erroPaginacao == null)
                        ) {
                            stringResource(
                                MR.strings
                                    .ink_procurando_fora_biblioteca,
                            )
                        } else {
                            stringResource(
                                MR.strings
                                    .ink_todos_ocultos_contagem,
                                animes.size,
                            )
                        },
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(16.dp))
                    Button(
                        onClick = { mostrarOcultosBiblioteca = true },
                    ) {
                        Text(stringResource(MR.strings.ink_mostrar))
                    }
                    if (temProxima) {
                        Spacer(Modifier.height(16.dp))
                        Button(
                            onClick = {
                                carregarPagina(proxima = true)
                            },
                            enabled = !carregandoMais,
                        ) {
                            Text(stringResource(MR.strings.ink_carregar_mais))
                        }
                    }
                }
            }
""",
    "            // INKVERSE pacote 342: procura dentro da grade.\n",
)

editar(
    FONTE,
    """                        animesVisiveis.forEach { anime ->
""",
    """                        if (animesVisiveis.isEmpty()) {
                            item(key = "procurando-fora") {
                                AvisoProcurandoForaBiblioteca(
                                    procurando = carregandoMais ||
                                        (
                                            temProxima &&
                                                erroPaginacao == null
                                            ),
                                    ocultos = animes.size,
                                    onMostrar = {
                                        mostrarOcultosBiblioteca =
                                            true
                                    },
                                )
                            }
                        }
                        animesVisiveis.forEach { anime ->
""",
)

editar(
    FONTE,
    """                        items(animesVisiveis, key = { it.url }) { anime ->
""",
    """                        if (animesVisiveis.isEmpty()) {
                            item(
                                key = "procurando-fora",
                                span = { GridItemSpan(maxLineSpan) },
                            ) {
                                AvisoProcurandoForaBiblioteca(
                                    procurando = carregandoMais ||
                                        (
                                            temProxima &&
                                                erroPaginacao == null
                                            ),
                                    ocultos = animes.size,
                                    onMostrar = {
                                        mostrarOcultosBiblioteca =
                                            true
                                    },
                                )
                            }
                        }
                        items(animesVisiveis, key = { it.url }) { anime ->
""",
)

# Aviso da procura como item da grade/lista,
# sem trocar a tela inteira.
editar(
    FONTE,
    """/** Capa arredondada com o titulo por cima, sobre degrade. */
@Composable
private fun ItemAnimeGrade(
""",
    """// INKVERSE pacote 342: aviso de procura por
// titulo fora da biblioteca dentro da grade,
// sem a grade sumir por baixo (segundo video
// dele). Mostrar continua a um toque.
@Composable
private fun AvisoProcurandoForaBiblioteca(
    procurando: Boolean,
    ocultos: Int,
    onMostrar: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        if (procurando) {
            CircularProgressIndicator()
            Spacer(Modifier.height(16.dp))
        }
        Text(
            text = if (procurando) {
                stringResource(
                    MR.strings.ink_procurando_fora_biblioteca,
                )
            } else {
                stringResource(
                    MR.strings.ink_todos_ocultos_contagem,
                    ocultos,
                )
            },
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(16.dp))
        Button(onClick = onMostrar) {
            Text(stringResource(MR.strings.ink_mostrar))
        }
    }
}

/** Capa arredondada com o titulo por cima, sobre degrade. */
@Composable
private fun ItemAnimeGrade(
""",
)

# 3) Feed e busca global: mesmo visivel so
#    depois de conferido, sem piscar.
editar(
    FEED,
    """    val urlsBiblioteca = urlsNaBibliotecaAnime(
        fonteId = salva.fonteId,
        animes = resultado?.animes ?: emptyList(),
    )
""",
    """    // INKVERSE pacote 342: conferidas junto,
    // pra nao piscar igual a fonte aberta.
    val estadoBiblioteca = estadoBibliotecaAnime(
        fonteId = salva.fonteId,
        animes = resultado?.animes ?: emptyList(),
    )
    val urlsBiblioteca = estadoBiblioteca.naBiblioteca
""",
)

editar(
    FEED,
    """    val animesVisiveis = if (ocultarNaBiblioteca) {
        (resultado?.animes ?: emptyList())
            .filter { it.url !in urlsBiblioteca }
    } else {
""",
    """    val animesVisiveis = if (ocultarNaBiblioteca) {
        (resultado?.animes ?: emptyList())
            .filter {
                it.url in estadoBiblioteca.conferidas &&
                    it.url !in urlsBiblioteca
            }
    } else {
""",
)

editar(
    GLOBAL,
    """    val urlsBiblioteca = urlsNaBibliotecaAnime(
        fonteId = fonte.id,
        animes = resultado.animes,
    )
""",
    """    // INKVERSE pacote 342: conferidas junto,
    // pra nao piscar igual a fonte aberta.
    val estadoBiblioteca = estadoBibliotecaAnime(
        fonteId = fonte.id,
        animes = resultado.animes,
    )
    val urlsBiblioteca = estadoBiblioteca.naBiblioteca
""",
)

editar(
    GLOBAL,
    """    val animesVisiveis = if (ocultarNaBiblioteca) {
        resultado.animes.filter { it.url !in urlsBiblioteca }
    } else {
""",
    """    val animesVisiveis = if (ocultarNaBiblioteca) {
        resultado.animes.filter {
            it.url in estadoBiblioteca.conferidas &&
                it.url !in urlsBiblioteca
        }
    } else {
""",
)

# 4) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-TELA-SEM-PISCAR-342.md"
doc.parent.mkdir(parents=True, exist_ok=True)
if not doc.exists():
    doc.write_text(
        "# Tela sem piscar e contagem certa (342)\n"
        "\n"
        "Video dele de 2027-01-02 na MissAV:\n"
        "filtrando, rolando, selecionando em\n"
        "lote. Selecionar 660 dizia 14\n"
        "adicionados e 646 ja na biblioteca;\n"
        "768 dizia 11 e 757. AniZen conferido\n"
        "no repositorio (Apache 2.0, adaptar\n"
        "com credito): ocultar filtra nos\n"
        "dados paginados, antes da tela, e\n"
        "selecionar tudo pega so o exibido.\n"
        "\n"
        "Contagem: com ocultar ligado, a\n"
        "procura acumula paginas de titulo ja\n"
        "salvo escondido em animes; selecionar\n"
        "tudo pegava animes inteiro, incluindo\n"
        "os ocultos que ele nem via, e o aviso\n"
        "somava os ocultos como ja salvos.\n"
        "Agora selecionar tudo e inverter\n"
        "pegam so os visiveis.\n"
        "\n"
        "Piscar: titulo de pagina nova entrava\n"
        "na grade antes de a consulta da\n"
        "biblioteca voltar e sumia quando ela\n"
        "voltava; visiveis zerando trocava a\n"
        "grade pela tela de procura e voltava\n"
        "na pagina seguinte. A procura tambem\n"
        "disparava antes de conferir a pagina.\n"
        "Agora a consulta devolve as urls\n"
        "conferidas, so consulta as pendentes\n"
        "e atualiza de uma vez; visivel so\n"
        "depois de conferido e fora da\n"
        "biblioteca, na fonte, no Feed e na\n"
        "busca global. Pacote 318 mantido: sem\n"
        "teto de paginas, aviso de todos\n"
        "ocultos so no fim, com a contagem.\n"
        "Manga ja filtra nos dados paginados,\n"
        "igual ao AniZen, e nao muda.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 342" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 342\n"
        "- Tela da fonte sem piscar e contagem\n"
        "  de adicionar em lote certa, video\n"
        "  dele de 2027-01-02 na MissAV:\n"
        "  selecionar 660 dizia 14 adicionados\n"
        "  e 646 ja na biblioteca. Causas: o\n"
        "  selecionar tudo pegava tambem os\n"
        "  ocultos ja salvos acumulados pela\n"
        "  procura, que ele nem via; e titulo\n"
        "  de pagina nova aparecia na grade\n"
        "  antes de a consulta da biblioteca\n"
        "  voltar e sumia depois, trocando a\n"
        "  grade pela tela de procura pagina a\n"
        "  pagina. Consulta devolve as urls\n"
        "  conferidas, so consulta as pendentes\n"
        "  e atualiza de uma vez; visivel so\n"
        "  depois de conferido; procura espera\n"
        "  conferir a pagina; selecionar tudo\n"
        "  e inverter so nos visiveis, igual\n"
        "  ao AniZen (Apache 2.0 com credito).\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A tela da fonte não pisca mais ao procurar títulos"
if guarda not in texto:
    item = (
        "- " + guarda + " fora da biblioteca, e selecionar "
        "tudo pega só o que está visível na tela: o aviso de "
        "adicionar em lote não conta mais os títulos "
        "escondidos que você nem viu.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The source screen no longer flickers while searching" not in texto:
    item = (
        "- The source screen no longer flickers while "
        "searching for titles outside your library, and "
        "select all only picks what is visible on screen: "
        "the batch-add notice no longer counts hidden "
        "titles you never saw.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 342 aplicado.")
