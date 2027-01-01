# Pacote 303 - correcao do Montar de 2027-01-01
# 16:43 (log enviado por ele as 16:49). O Montar
# compilou os outros modulos e parou em
# :app:compileReleaseKotlin com 2 erros:
# - AnimeExtensionLoader.kt:604 (pacote 301):
#   Regex("(?i)\.(mp4|...)") - barra-ponto nao e
#   escape valido em texto Kotlin; o certo e
#   barra dobrada. Unsupported escape sequence.
# - AnimeFontesTab.kt:529 (pacote 275): leitura
#   de LocalAppLayout.current direto no escopo da
#   LazyColumn, que nao e contexto @Composable.
#   A leitura sobe pra antes da lista, no corpo
#   da tela, e a lista usa o valor pronto.
# Varredura da leva 276-302 pelo mesmo tipo:
# nenhum outro escape ilegal em texto Kotlin do
# modulo app (scan de todos os .kt) e nenhuma
# outra leitura de Local*.current direto em
# escopo de lista preguicosa - as demais ficam
# dentro de item{} ou no corpo @Composable, e o
# compilador so apontou essas duas no modulo.
# O que a varredura nao prova: tarefas depois da
# compilacao (lint, R8, empacotamento) nao
# rodaram nesse Montar; so o proximo Montar
# mostra. Sem mudanca visivel nova: o texto do
# NOVIDADES do 301/302 ja esta la e nao foi
# limpo, porque a versao nao saiu.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 302" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 302 ainda nao aplicado; abortando sem escrever.")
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


LOADER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeExtensionLoader.kt"
)
FONTES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeFontesTab.kt"
)

# 1) Escape ilegal do pacote 301: barra dobrada
#    no texto do Regex que tira a extensao do
#    nome do episodio.
editar(
    LOADER,
    """            ?.replace(
                Regex("(?i)\\.(mp4|mkv|avi|webm|mov)$"),
                "",
            )
""",
    """            ?.replace(
                Regex("(?i)\\\\.(mp4|mkv|avi|webm|mov)$"),
                "",
            )
""",
)

# 2) Leitura do layout fora do escopo da lista:
#    o valor e lido no corpo da tela (contexto
#    @Composable) e a LazyColumn so usa o pronto.
editar(
    FONTES,
    """            else -> {
                LazyColumn(
""",
    """            else -> {
                // INKVERSE pacote 303: leitura do layout
                // fora do escopo da LazyColumn, que nao
                // e contexto @Composable.
                val layoutPrincipalFontes =
                    LocalAppLayout.current == AppLayout.INKVERSE
                LazyColumn(
""",
)
editar(
    FONTES,
    """                    if (LocalAppLayout.current == AppLayout.INKVERSE) {
                        item(key = "fontes-disponiveis-anime") {
""",
    """                    if (layoutPrincipalFontes) {
                        item(key = "fontes-disponiveis-anime") {
""",
)

doc = raiz / "docs/architecture/INKVERSE-CORRECAO-MONTAR-303.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 303 - correcao do Montar\n\n"
        "Montar de 2027-01-01 16:43 parou em\n"
        ":app:compileReleaseKotlin com 2 erros:\n\n"
        "- AnimeExtensionLoader.kt:604 (pacote 301):\n"
        "  escape ilegal barra-ponto no texto do\n"
        "  Regex que tira a extensao do episodio.\n"
        "  Corrigido pra barra dobrada.\n"
        "- AnimeFontesTab.kt:529 (pacote 275):\n"
        "  LocalAppLayout.current lido direto no\n"
        "  escopo da LazyColumn, fora de contexto\n"
        "  @Composable. Leitura movida pro corpo da\n"
        "  tela; a lista usa o valor pronto.\n\n"
        "Varredura da leva 276-302 pelo mesmo tipo:\n"
        "nenhum outro escape ilegal em texto Kotlin\n"
        "do modulo app e nenhuma outra leitura de\n"
        "Local*.current direto em escopo de lista\n"
        "preguicosa. Tarefas depois da compilacao\n"
        "(lint, R8, empacotamento) nao rodaram nesse\n"
        "Montar; so o proximo mostra. Sem texto novo\n"
        "de tela e sem NOVIDADES novo: o texto do\n"
        "301/302 continua la, a versao nao saiu.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 303" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 303\n"
        "- Correcao do Montar de 2027-01-01 16:43,\n"
        "  que parou compilando com 2 erros: escape\n"
        "  ilegal barra-ponto no Regex do pacote 301\n"
        "  (AnimeExtensionLoader) e leitura de\n"
        "  LocalAppLayout.current dentro do escopo\n"
        "  da LazyColumn (AnimeFontesTab, pacote\n"
        "  275). Barra dobrada no Regex e leitura\n"
        "  do layout movida pro corpo da tela.\n"
        "  Varredura da leva 276-302 pelo mesmo\n"
        "  tipo nao achou outro caso no modulo app.\n",
        encoding="utf-8",
    )

print("Pacote 303 aplicado.")
