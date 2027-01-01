# Pacote 318 - ocultar titulos da biblioteca
# sem mentir no aviso. Ele mandou dois prints
# da fonte WatchAnime: o aviso "Todos os
# titulos daqui ja estao na sua biblioteca"
# com Mostrar/Carregar mais, e depois do
# Mostrar a grade misturando titulo com selo
# de biblioteca e titulo sem selo nenhum.
#
# Causa: o pacote 265 pos um teto de 10
# paginas seguidas buscando titulo fora da
# biblioteca. Batendo no teto, a tela parava
# e mostrava o aviso como se a fonte inteira
# ja estivesse na biblioteca, sem ter
# conferido o resto. A consulta em si esta
# certa nos dois lados: anime por fonte+url
# com favorite=1, manga pelo favorito da
# mesma fonte; titulo de outra fonte com o
# mesmo nome nao conta.
#
# Correcao: sem teto de paginas. Com ocultar
# ligado, carrega as proximas paginas ate
# achar titulo fora da biblioteca ou a fonte
# acabar (pagina repetida ou vazia continua
# parando, pacote 269). O aviso de todos
# ocultos so aparece quando a fonte acabou,
# dizendo quantos ficaram ocultos; enquanto
# ainda procura, a tela diz que esta
# procurando. Vale na fonte de anime, no
# Feed, na busca global, na busca unica e
# na fonte de manga.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 317" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 317 ainda nao aplicado; abortando sem escrever.")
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


SELO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeSeloBiblioteca.kt"
)
FONTE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeSourceScreen.kt"
)
FEED = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeFeed.kt"
)
GLOBAL = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeBuscaGlobal.kt"
)
UNIFICADA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/BuscaUnificada.kt"
)
PAGING = (
    "data/src/main/java/tachiyomi/data/source/"
    "SourcePagingSource.kt"
)

# 1) Anime: sem teto de paginas na busca por
#    titulo fora da biblioteca.
editar(
    SELO,
    """// INKVERSE pacote 265: teto de paginas seguidas que
// o app busca sozinho atras de titulo fora da
// biblioteca, pra nao girar pra sempre numa fonte
// que so tem titulo ja salvo.
const val MAX_PAGINAS_OCULTAS_AUTOMATICAS = 10
""",
    """// INKVERSE pacote 318: sem teto de paginas. O
// teto de 10 do pacote 265 fazia a tela parar no
// meio da fonte e avisar que todos ja estavam na
// biblioteca sem ter conferido o resto. Agora
// procura ate achar titulo de fora ou a fonte
// acabar; pagina repetida ou vazia para (269).
""",
)
editar(
    SELO,
    """// INKVERSE pacote 265: com ocultar ligado, pagina
// toda ja salva nao para a busca: carrega as
// proximas paginas ate achar titulo fora da
// biblioteca, bater no teto ou a fonte acabar.
// Devolve os de fora primeiro, pra fileira mostrar
// o que ele ainda nao colocou na biblioteca. Com
// ocultar desligado, e a primeira pagina so.
""",
    """// INKVERSE pacote 265: com ocultar ligado, pagina
// toda ja salva nao para a busca: carrega as
// proximas paginas ate achar titulo fora da
// biblioteca ou a fonte acabar (pacote 318, sem
// teto). Devolve os de fora primeiro, pra fileira
// mostrar o que ele ainda nao colocou na
// biblioteca; se nao achou nenhum, devolve todos
// os ocultos, pra contagem do aviso ser a de
// verdade. Com ocultar desligado, e a primeira
// pagina so.
""",
)
editar(
    SELO,
    """        if (visiveis.isNotEmpty() || !resultado.hasNextPage ||
            pagina >= MAX_PAGINAS_OCULTAS_AUTOMATICAS ||
            unicos.size == unicosAntes
        ) {
            val ocultos = unicos.filter { it.url in naBiblioteca }
            return (visiveis + ocultos).take(limite)
        }
""",
    """        if (visiveis.isNotEmpty() || !resultado.hasNextPage ||
            unicos.size == unicosAntes
        ) {
            val ocultos = unicos.filter { it.url in naBiblioteca }
            return if (visiveis.isEmpty()) {
                ocultos
            } else {
                (visiveis + ocultos).take(limite)
            }
        }
""",
)

# 2) Fonte de anime: carrega ate achar ou a
#    fonte acabar; aviso com contagem so no fim.
editar(
    FONTE,
    """    val mostrarOcultosBiblioteca = mutableStateOf(false)
    val paginasAutomaticasOcultas = mutableStateOf(0)
}
""",
    """    val mostrarOcultosBiblioteca = mutableStateOf(false)
    // INKVERSE pacote 318: sem contador de teto de
    // paginas automaticas; procura ate o fim.
}
""",
)
editar(
    FONTE,
    """    // INKVERSE pacote 265: paginas seguidas que a
    // tela ja buscou sozinha atras de titulo fora
    // da biblioteca nesta listagem; zera em
    // listagem nova e no Carregar mais na mao.
    var paginasAutomaticasOcultas by estado.paginasAutomaticasOcultas
""",
    """    // INKVERSE pacote 318: a busca automatica por
    // titulo fora da biblioteca nao tem mais teto
    // de paginas; vai ate achar ou a fonte acabar.
""",
)
editar(
    FONTE,
    """            selecionados = emptySet()
            mostrarOcultosBiblioteca = false
            paginasAutomaticasOcultas = 0
            carregando = true
""",
    """            selecionados = emptySet()
            mostrarOcultosBiblioteca = false
            carregando = true
""",
)
editar(
    FONTE,
    """    // INKVERSE pacote 265: pagina inteira ja na
    // biblioteca nao para no aviso; carrega a
    // proxima sozinho ate achar titulo de fora,
    // bater no teto, a fonte acabar ou dar erro de
    // paginacao. O aviso com Mostrar/Carregar mais
    // so aparece depois disso.
    LaunchedEffect(
        animesVisiveis.isEmpty(),
        animes.isEmpty(),
        temProxima,
        carregando,
        carregandoMais,
        pagina,
        erroPaginacao,
        ocultarNaBiblioteca,
        mostrarOcultosBiblioteca,
        paginasAutomaticasOcultas,
    ) {
        if (ocultarNaBiblioteca && !mostrarOcultosBiblioteca &&
            animes.isNotEmpty() && animesVisiveis.isEmpty() &&
            temProxima && !carregando && !carregandoMais &&
            erroPaginacao == null &&
            paginasAutomaticasOcultas <
            MAX_PAGINAS_OCULTAS_AUTOMATICAS
        ) {
            paginasAutomaticasOcultas++
            carregarPagina(proxima = true)
        }
    }
""",
    """    // INKVERSE pacote 265: pagina inteira ja na
    // biblioteca nao para no aviso; carrega a
    // proxima sozinho ate achar titulo de fora, a
    // fonte acabar ou dar erro de paginacao.
    // Pacote 318: sem teto de paginas, pra o aviso
    // de todos ocultos so sair quando for verdade.
    LaunchedEffect(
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
)
editar(
    FONTE,
    """                    Text(
                        text = stringResource(
                            if (carregandoMais) {
                                MR.strings
                                    .ink_procurando_fora_biblioteca
                            } else {
                                MR.strings
                                    .ink_todos_ocultos_na_biblioteca
                            },
                        ),
""",
    """                    Text(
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
""",
)
editar(
    FONTE,
    """                            onClick = {
                                // Na mao procura outro
                                // tanto: zera o teto das
                                // paginas automaticas.
                                paginasAutomaticasOcultas = 0
                                carregarPagina(proxima = true)
                            },
""",
    """                            onClick = {
                                carregarPagina(proxima = true)
                            },
""",
)

# 3) Feed, busca global e busca unica: aviso
#    com a contagem de ocultos.
editar(
    FEED,
    """                    text = resultado.aviso
                        ?: stringResource(
                            if (resultado.animes.isNotEmpty()) {
                                MR.strings.ink_todos_ocultos_na_biblioteca
                            } else {
                                MR.strings.ink_nenhum_anime_nesta_busca_agora
                            },
                        ),
""",
    """                    text = resultado.aviso
                        ?: if (resultado.animes.isNotEmpty()) {
                            stringResource(
                                MR.strings.ink_todos_ocultos_contagem,
                                resultado.animes.size,
                            )
                        } else {
                            stringResource(
                                MR.strings
                                    .ink_nenhum_anime_nesta_busca_agora,
                            )
                        },
""",
)
editar(
    GLOBAL,
    """                Text(
                    text = stringResource(
                        when {
                            resultado.ocultosAudio > 0 ->
                                MR.strings.ink_nada_audio_nesta_fonte
                            resultado.animes.isNotEmpty() ->
                                MR.strings.ink_todos_ocultos_na_biblioteca
                            else ->
                                MR.strings.ink_nenhum_resultado_nesta_fonte
                        },
                    ),
""",
    """                Text(
                    text = when {
                        resultado.ocultosAudio > 0 -> stringResource(
                            MR.strings.ink_nada_audio_nesta_fonte,
                        )
                        resultado.animes.isNotEmpty() ->
                            stringResource(
                                MR.strings.ink_todos_ocultos_contagem,
                                resultado.animes.size,
                            )
                        else -> stringResource(
                            MR.strings.ink_nenhum_resultado_nesta_fonte,
                        )
                    },
""",
)
editar(
    UNIFICADA,
    """                Text(
                    text = stringResource(
                        when {
                            resultado.ocultosAudio > 0 ->
                                MR.strings.ink_nada_audio_nesta_fonte
                            resultado.itens.isNotEmpty() ->
                                MR.strings.ink_todos_ocultos_na_biblioteca
                            else ->
                                MR.strings.ink_nenhum_resultado_nesta_fonte
                        },
                    ),
""",
    """                Text(
                    text = when {
                        resultado.ocultosAudio > 0 -> stringResource(
                            MR.strings.ink_nada_audio_nesta_fonte,
                        )
                        resultado.itens.isNotEmpty() ->
                            stringResource(
                                MR.strings.ink_todos_ocultos_contagem,
                                resultado.itens.size,
                            )
                        else -> stringResource(
                            MR.strings.ink_nenhum_resultado_nesta_fonte,
                        )
                    },
""",
)

# 4) Busca unica, lado manga: sem teto e, se
#    tudo esta oculto, devolve todos pra
#    contagem ser a de verdade.
editar(
    UNIFICADA,
    "import eu.kanade.tachiyomi.ui.browse.anime.MAX_PAGINAS_OCULTAS_AUTOMATICAS\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloNaBibliotecaAnime\n",
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloNaBibliotecaAnime\n",
)
editar(
    UNIFICADA,
    """        // pagina toda ja salva carrega a proxima
        // sozinha, com o mesmo teto do anime.
""",
    """        // pagina toda ja salva carrega a proxima
        // sozinha ate achar titulo de fora ou a
        // fonte acabar, igual ao anime (318).
""",
)
editar(
    UNIFICADA,
    """        while (temProxima &&
            paginaAlvo <= MAX_PAGINAS_OCULTAS_AUTOMATICAS
        ) {
""",
    """        while (temProxima) {
""",
)
editar(
    UNIFICADA,
    """        base.copy(
            itens = ordenadas
                .take(RESULTADOS_POR_FONTE_UNIFICADA)
""",
    """        base.copy(
            itens = ordenadas
                .let { lista ->
                    if (ocultar &&
                        lista.none { it.favoriteAt == null }
                    ) {
                        lista
                    } else {
                        lista.take(RESULTADOS_POR_FONTE_UNIFICADA)
                    }
                }
""",
)

# 5) Fonte de manga: sem teto de paginas.
editar(
    PAGING,
    """            // INKVERSE pacote 265: com ocultar ligado,
            // pagina inteira ja favorita nao vira tela
            // vazia: busca as proximas paginas dentro
            // deste carregamento ate achar titulo fora
            // da biblioteca, com teto de paginas
            // seguidas e respeitando o fim da fonte.
""",
    """            // INKVERSE pacote 265: com ocultar ligado,
            // pagina inteira ja favorita nao vira tela
            // vazia: busca as proximas paginas dentro
            // deste carregamento ate achar titulo fora
            // da biblioteca ou a fonte acabar. Pacote
            // 318: sem teto de paginas, igual ao anime.
""",
)
editar(
    PAGING,
    """            while (temProxima &&
                paginaAtual - page < MAX_PAGINAS_OCULTAS
            ) {
""",
    """            while (temProxima) {
""",
)
editar(
    PAGING,
    """                if (visiveis.isNotEmpty() || !temProxima ||
                    paginaAtual - page + 1 >= MAX_PAGINAS_OCULTAS
                ) {
                    break
                }
""",
    """                if (visiveis.isNotEmpty() || !temProxima) {
                    break
                }
""",
)
editar(
    PAGING,
    """// INKVERSE pacote 265: teto de paginas seguidas
// atras de titulo fora da biblioteca por
// carregamento, igual ao lado anime.
private const val MAX_PAGINAS_OCULTAS = 10L
""",
    """// INKVERSE pacote 318: sem teto de paginas
// atras de titulo fora da biblioteca, igual ao
// lado anime; pagina repetida continua parando.
""",
)

# 6) Texto do aviso com contagem, tres idiomas.
for caminho, linha in [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '    <string name="ink_todos_ocultos_contagem">'
        "All %1$d titles here are already in your "
        "library and are hidden by your settings."
        "</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '    <string name="ink_todos_ocultos_contagem">'
        "Os %1$d títulos daqui já estão na sua "
        "biblioteca e estão ocultos pela sua "
        "configuração.</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        '    <string name="ink_todos_ocultos_contagem">'
        "Os %1$d títulos daqui já estão na sua "
        "biblioteca e estão ocultos pela sua "
        "configuração.</string>\n",
    ),
]:
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if "ink_todos_ocultos_contagem" not in texto:
        ancora = "ink_todos_ocultos_na_biblioteca"
        pos = texto.find(ancora)
        if pos < 0:
            print(f"Ancora de strings nao achada em {caminho}")
            sys.exit(1)
        fim = texto.find("\n", pos) + 1
        p.write_text(texto[:fim] + linha + texto[fim:], encoding="utf-8")

# 7) Documento da correcao.
doc = raiz / "docs/architecture/INKVERSE-OCULTAR-BIBLIOTECA-318.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Ocultar da biblioteca sem mentir (318)\n"
        "\n"
        "Ele mandou dois prints da fonte WatchAnime:\n"
        "o aviso de que todos os titulos ja estavam\n"
        "na biblioteca e, depois do Mostrar, a grade\n"
        "misturando titulo com selo e titulo sem selo.\n"
        "\n"
        "Causa: o teto de 10 paginas seguidas do\n"
        "pacote 265. Batendo no teto, a tela parava\n"
        "no meio da fonte e avisava como se a fonte\n"
        "inteira ja estivesse na biblioteca. A\n"
        "consulta esta certa nos dois lados: anime\n"
        "por fonte+url com favorite=1 e manga pelo\n"
        "favorito da mesma fonte; mesmo nome em\n"
        "outra fonte nao conta.\n"
        "\n"
        "Correcao: sem teto de paginas na fonte de\n"
        "anime, no Feed, na busca global, na busca\n"
        "unica e na fonte de manga. Procura ate\n"
        "achar titulo fora da biblioteca ou a fonte\n"
        "acabar; pagina repetida ou vazia continua\n"
        "parando (269) e cada pagina tem prazo. O\n"
        "aviso de todos ocultos so sai no fim, com\n"
        "a contagem; enquanto procura, a tela diz\n"
        "que esta procurando.\n",
        encoding="utf-8",
    )

# 8) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O aviso de títulos já na biblioteca ficou honesto"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": com o ocultar ligado, "
        "o app procura nas próximas páginas até "
        "achar título fora da sua biblioteca ou a "
        "fonte acabar, e só avisa que está tudo "
        "oculto quando for verdade, dizendo "
        "quantos são.\n",
        1,
    )
if "The already-in-library notice got honest" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The already-in-library notice got "
        "honest: with hiding on, the app searches "
        "the next pages until it finds a title "
        "outside your library or the source ends, "
        "and only says everything is hidden when "
        "it is true, with the count.\n",
        1,
    )
texto = texto.replace("quantos são.\n\n\n", "quantos são.\n\n")
texto = texto.replace("with the count.\n\n\n", "with the count.\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 318" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 318\n"
        "- Ocultar titulos da biblioteca sem mentir:\n"
        "  o teto de 10 paginas do pacote 265 fazia\n"
        "  a fonte parar no meio e avisar que todos\n"
        "  ja estavam na biblioteca sem conferir o\n"
        "  resto (print dele: depois do Mostrar,\n"
        "  titulo sem selo na grade). Sem teto na\n"
        "  fonte de anime, Feed, busca global, busca\n"
        "  unica e fonte de manga: procura ate achar\n"
        "  titulo de fora ou a fonte acabar, pagina\n"
        "  repetida/vazia para (269). Aviso de todos\n"
        "  ocultos so no fim, com contagem, texto\n"
        "  novo nos tres idiomas; enquanto procura,\n"
        "  diz que esta procurando. Consulta segue\n"
        "  fonte+url favorito, igual nos dois lados.\n",
        encoding="utf-8",
    )

print("Pacote 318 aplicado.")
