# Pacote 364 - crash ao selecionar na
# Biblioteca de Animes (arquivo do erro
# dele de 2027-01-02 10:37, PDF com o
# log do aparelho, versao 0.7.8).
#
# O erro: IllegalFormatConversionException
# "d != java.lang.String" em
# BibliotecaAnimesContent, ao montar o
# texto de quantos estao selecionados.
#
# Causa conferida no codigo: o texto
# ink_selecionados_contagem estava
# duplicado nos tres idiomas, uma vez
# pedindo texto (%1$s) e outra pedindo
# numero (%1$d). A definicao que vale no
# app montado e a de numero, mas a
# Biblioteca e os Detalhes passavam a
# contagem como texto (.toString()), e a
# busca global passava como numero. Ao
# selecionar na Biblioteca, o app fechava.
#
# Correcao: uma definicao so por texto,
# pedindo numero, e as tres telas
# passando numero. Os outros quatro
# textos duplicados nos tres idiomas
# (identicos) tambem ficam um so, pra
# nao voltar a divergir.
import pathlib
import re
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 363" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 363 ainda nao aplicado; abortando sem escrever.")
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


BIBLIOTECA = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt"
DETALHES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt"

# 1) Contagem como numero nas duas telas
#    que passavam texto. A busca global ja
#    passava numero e nao muda.
editar(
    BIBLIOTECA,
    "                        MR.strings.ink_selecionados_contagem,\n"
    "                        selecionados.size.toString(),\n",
    "                        MR.strings.ink_selecionados_contagem,\n"
    "                        selecionados.size,\n",
)
editar(
    DETALHES,
    "                        MR.strings.ink_selecionados_contagem,\n"
    "                        episodiosSelecionados.size.toString(),\n",
    "                        MR.strings.ink_selecionados_contagem,\n"
    "                        episodiosSelecionados.size,\n",
)

# 2) Uma definicao so por texto nos tres
#    idiomas. No selecionados fica a que
#    pede numero; nos outros duplicados
#    identicos fica a primeira.
DUPLICADOS = {
    "ink_selecionados_contagem",
    "ink_limpar_selecao",
    "ink_selecionar_todos",
    "ink_ver_atualizacoes",
    "ink_fontes_disponiveis",
}
for idioma in ("base", "pt-rBR", "pt"):
    caminho = (
        raiz
        / "i18n/src/commonMain/moko-resources"
        / idioma
        / "strings.xml"
    )
    linhas = caminho.read_text(encoding="utf-8").splitlines(keepends=True)
    vistos = set()
    saida = []
    for linha in linhas:
        achado = re.search(r'<string name="([^"]+)">', linha)
        nome = achado.group(1) if achado else None
        if nome in DUPLICADOS:
            if nome == "ink_selecionados_contagem" and "%1$s" in linha:
                continue
            if nome in vistos:
                continue
            vistos.add(nome)
        saida.append(linha)
    caminho.write_text("".join(saida), encoding="utf-8")

# Documento da fatia.
doc = raiz / "docs/architecture/INKVERSE-CRASH-SELECIONADOS-364.md"
doc.parent.mkdir(parents=True, exist_ok=True)
doc.write_text(
    "# Crash ao selecionar na Biblioteca de Animes (pacote 364)\n"
    "\n"
    "Arquivo do erro dele de 2027-01-02 10:37: PDF com\n"
    "o log do aparelho na versao 0.7.8. O app fechava\n"
    "com IllegalFormatConversionException\n"
    "\"d != java.lang.String\" em BibliotecaAnimesContent,\n"
    "ao montar o texto de quantos estao selecionados.\n"
    "\n"
    "## Causa\n"
    "\n"
    "O texto ink_selecionados_contagem estava duplicado\n"
    "nos tres idiomas: uma definicao pedindo texto\n"
    "(%1$s) e outra pedindo numero (%1$d). A que vale\n"
    "no app montado e a de numero, mas a Biblioteca e\n"
    "os Detalhes passavam a contagem como texto, e a\n"
    "busca global passava como numero. Selecionar na\n"
    "Biblioteca fechava o app; nos Detalhes, idem.\n"
    "\n"
    "## Correcao\n"
    "\n"
    "- Uma definicao so, pedindo numero, nos tres\n"
    "  idiomas, e as tres telas passando numero.\n"
    "- Os outros quatro textos duplicados identicos\n"
    "  nos tres idiomas tambem ficam um so.\n"
    "- Varredura dos outros textos que pedem numero:\n"
    "  nenhum outro recebe texto no lugar.\n",
    encoding="utf-8",
)

# NOVIDADES pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Selecionar animes na Biblioteca não fecha mais o app"
if guarda not in texto:
    item = (
        "- " + guarda + ": o texto de quantos estão "
        "selecionados estava duplicado pedindo texto e "
        "número ao mesmo tempo, e selecionar fechava o "
        "app. Agora é uma definição só, igual nos "
        "Detalhes e na busca global.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Selecting anime in the Library no longer closes" not in texto:
    item = (
        "- Selecting anime in the Library no longer closes "
        "the app: the selected-count text was duplicated "
        "asking for text and number at the same time, and "
        "selecting crashed. Now there is a single "
        "definition, the same in Details and global "
        "search.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n", "## English\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
texto = texto.replace("## Português\n\n\n", "## Português\n\n")
texto = texto.replace("## English\n\n\n", "## English\n\n")
texto = texto.replace("\n\n\n## English", "\n\n## English")
texto = texto.replace("\n\n\n- ", "\n\n- ")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 364" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 364\n"
        "- Crash ao selecionar na Biblioteca de Animes\n"
        "  (arquivo do erro dele de 2027-01-02 10:37,\n"
        "  PDF do log na 0.7.8):\n"
        "  IllegalFormatConversionException em\n"
        "  BibliotecaAnimesContent. O texto\n"
        "  ink_selecionados_contagem estava duplicado\n"
        "  nos tres idiomas, %1$s e %1$d, e Biblioteca\n"
        "  e Detalhes passavam a contagem como texto.\n"
        "  Agora uma definicao so pedindo numero e as\n"
        "  tres telas passando numero; os outros\n"
        "  quatro duplicados identicos tambem ficam\n"
        "  um so.\n",
        encoding="utf-8",
    )

print("Pacote 364 aplicado.")
