# Pacote 304 - busca unica so no lado escolhido
# Print dele de 2027-01-01 17:12: pesquisando
# "open-0604" com o chip Animes ligado, progresso
# 41/559 e lista cheia de fontes. "To pesquisando
# um anime mais te mostrando uma quantidade de
# fontes que eu nao tenho instalado".
# Causa conferida no codigo: fonte nao instalada
# nao entrava - o lado manga vem de
# sourceManager.getAll() (so extensao carregada/
# instalada, filtrada por idioma ligado e nao
# desativada) e o lado anime vem de
# AnimeFontes.fontes (so pacote instalado no
# aparelho, nao desativado, 18+ pela preferencia).
# O catalogo das lojas do pacote 296 ficou na aba
# Extensoes, nao vazou pra busca de titulo. As 559
# eram manga + anime somados: a busca unica
# consultava os dois lados sempre, e o chip
# Todos/Mangas/Animes so escondia os grupos do
# outro lado na tela - o progresso contava tudo e
# a rede era gasta nas fontes do lado que ele nao
# estava pesquisando.
# Correcao: a busca consulta so o lado do chip
# (Animes = so fontes de anime instaladas e
# ativas; Mangas = so as de manga; Todos = os
# dois). Trocar o chip com termo ja buscado refaz
# a busca no lado novo, igual ao chip Fixado. O
# total mostrado antes de buscar tambem passa a
# ser o do lado escolhido. A busca global de
# anime ja era so instaladas e nao muda.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 303" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 303 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


BUSCA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "BuscaUnificada.kt"
)

# 1) Totais por lado guardados no estado, pra
#    contagem antes de buscar ser a do chip.
editar(
    BUSCA,
    """    val totalFontes = mutableIntStateOf(0)
""",
    """    val totalFontes = mutableIntStateOf(0)
    val totalManga = mutableIntStateOf(0)
    val totalAnime = mutableIntStateOf(0)
""",
)
editar(
    BUSCA,
    """    var totalFontes by estadoBusca.totalFontes
""",
    """    var totalFontes by estadoBusca.totalFontes
    var totalManga by estadoBusca.totalManga
    var totalAnime by estadoBusca.totalAnime
""",
)

# 2) A busca consulta so o lado do chip. Fonte de
#    catalogo nao entra em nenhum dos dois: manga
#    vem das extensoes carregadas e anime dos
#    pacotes instalados, os dois ja filtrados por
#    desativada/idioma/18+.
editar(
    BUSCA,
    """    fun executarBusca(textoAlvo: String) {
""",
    """    fun executarBusca(
        textoAlvo: String,
        midiaAlvo: Int = midia,
    ) {
""",
)
editar(
    BUSCA,
    """                val mangas = fontesManga()
                val animes = fontesAnime()
""",
    """                // INKVERSE pacote 304: so o lado do
                // chip e consultado e contado. Antes
                // os dois lados buscavam sempre e o
                // chip so escondia grupo na tela, entao
                // pesquisar anime contava centenas de
                // fontes de manga no progresso.
                val mangas = if (midiaAlvo == MIDIA_ANIME) {
                    emptyList()
                } else {
                    fontesManga()
                }
                val animes = if (midiaAlvo == MIDIA_MANGA) {
                    emptyList()
                } else {
                    fontesAnime()
                }
""",
)

# 3) Total inicial pelo lado escolhido.
editar(
    BUSCA,
    """        totalFontes = fontesManga().size + fontesAnime().size
""",
    """        totalManga = fontesManga().size
        totalAnime = fontesAnime().size
        totalFontes = when (midia) {
            MIDIA_MANGA -> totalManga
            MIDIA_ANIME -> totalAnime
            else -> totalManga + totalAnime
        }
""",
)

# 4) Trocar o chip atualiza o total e, com termo
#    ja buscado, refaz a busca no lado novo.
editar(
    BUSCA,
    """                        onClick = { midia = valor },
""",
    """                        onClick = {
                            midia = valor
                            totalFontes = when (valor) {
                                MIDIA_MANGA -> totalManga
                                MIDIA_ANIME -> totalAnime
                                else -> totalManga + totalAnime
                            }
                            if (termoBuscado.isNotBlank()) {
                                executarBusca(
                                    termoBuscado,
                                    valor,
                                )
                            }
                        },
""",
)

doc = raiz / "docs/architecture/INKVERSE-BUSCA-LADO-ESCOLHIDO-304.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 304 - busca so no lado escolhido\n\n"
        "Print de 2027-01-01 17:12: busca unica por\n"
        "\"open-0604\" com chip Animes e progresso\n"
        "41/559.\n\n"
        "Conferido no codigo: fonte nao instalada\n"
        "nao entrava. Manga vem de\n"
        "sourceManager.getAll() (extensao carregada,\n"
        "idioma ligado, nao desativada) e anime de\n"
        "AnimeFontes.fontes (pacote instalado, nao\n"
        "desativado, 18+ pela preferencia). O\n"
        "catalogo inteiro do pacote 296 ficou na\n"
        "aba Extensoes. As 559 eram os dois lados\n"
        "somados: a busca consultava manga e anime\n"
        "sempre e o chip so escondia grupo na tela.\n\n"
        "Agora a busca consulta e conta so o lado do\n"
        "chip (Todos continua os dois), trocar o\n"
        "chip com termo buscado refaz a busca, e o\n"
        "total antes de buscar e o do lado\n"
        "escolhido. Busca global de anime ja era so\n"
        "instaladas e nao mudou.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Pesquisar anime agora procura só nas fontes de anime"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + " instaladas, e pesquisar mangá só nas de mangá: o "
        "progresso não conta mais centenas de fontes do outro lado. No "
        "chip Todos continua procurando nos dois.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Searching anime now only searches installed anime sources, and "
        "searching manga only manga sources: progress no longer counts "
        "hundreds of sources from the other side. The All chip still "
        "searches both.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 304" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 304\n"
        "- Busca unica so no lado do chip: print dele\n"
        "  de 2027-01-01 17:12 com progresso 41/559\n"
        "  pesquisando anime. Fonte nao instalada\n"
        "  nao entrava (manga das extensoes\n"
        "  carregadas, anime dos pacotes instalados;\n"
        "  catalogo do 296 ficou na aba Extensoes);\n"
        "  as 559 eram manga + anime somados, porque\n"
        "  a busca consultava os dois lados sempre e\n"
        "  o chip so escondia grupo. Agora consulta\n"
        "  e conta so o lado escolhido (Todos = os\n"
        "  dois), trocar o chip refaz a busca e o\n"
        "  total inicial e o do lado.\n",
        encoding="utf-8",
    )

print("Pacote 304 aplicado.")
