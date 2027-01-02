# Pacote 336 - correcao do Montar vermelho
# de 2027-01-02 00:17 (log dele).
#
# Erro de codigo, nao rede nem push
# recusado: o Montar parou em
# :app:compileReleaseKotlin com 2 erros,
# os dois em AnimeAtualizacoes.kt, linhas
# 2367 e 2538: "Unresolved reference
# 'fillMaxHeight'". Os itens novos da aba
# Atualizacoes igual ao AniZen (pacote 333,
# sobre a lista junta do 330) usam
# Modifier.fillMaxHeight() na capa do item
# lider, mas o import dele nao entrou no
# arquivo. Sem o import o compilador nao
# conhece o nome e a versao nao saiu.
#
# Correcao: entra o import que faltava, na
# ordem alfabetica da casa, antes de
# fillMaxSize. Nada muda na tela, nenhuma
# funcao sai. Varredura da leva 330-335:
# os outros modulos compilaram, o unico
# erro do modulo do app foi esse, e nos
# arquivos .kt da leva nenhum outro nome
# usado ficou sem import (weight/align sao
# do escopo da linha/coluna e nao pedem
# import). Lint e R8 ainda nao rodaram
# atras deste erro.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 335" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 335 ainda nao aplicado; abortando sem escrever.")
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


ATUALIZACOES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAtualizacoes.kt"

# 1) Entra o import do fillMaxHeight, que
#    os itens do pacote 333 usam na capa
#    do item lider.
editar(
    ATUALIZACOES,
    "import androidx.compose.foundation.layout.fillMaxSize\n"
    "import androidx.compose.foundation.layout.fillMaxWidth\n",
    "import androidx.compose.foundation.layout.fillMaxHeight\n"
    "import androidx.compose.foundation.layout.fillMaxSize\n"
    "import androidx.compose.foundation.layout.fillMaxWidth\n",
)

# 2) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-CORRECAO-MONTAR-336.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Correcao do Montar (336)\n"
        "\n"
        "Log do Montar vermelho de 2027-01-02\n"
        "00:17: erro de codigo, nao rede nem\n"
        "push recusado.\n"
        ":app:compileReleaseKotlin parou com 2\n"
        "erros em AnimeAtualizacoes.kt, linhas\n"
        "2367 e 2538: referencia nao resolvida\n"
        "a fillMaxHeight. Os itens da aba\n"
        "Atualizacoes igual ao AniZen (pacote\n"
        "333) usam Modifier.fillMaxHeight() na\n"
        "capa do item lider e o import nao\n"
        "tinha entrado no arquivo.\n"
        "\n"
        "Correcao: entra o import que faltava.\n"
        "Nada muda na tela. Varredura da leva\n"
        "330-335: os outros modulos compilaram\n"
        "e nenhum outro nome usado nos arquivos\n"
        "da leva ficou sem import. Lint e R8\n"
        "ainda nao rodaram atras deste erro,\n"
        "entao o proximo Montar e quem confirma\n"
        "o resto.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 336" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 336\n"
        "- Correcao do Montar vermelho de\n"
        "  2027-01-02: erro de codigo em\n"
        "  AnimeAtualizacoes.kt, linhas 2367 e\n"
        "  2538, fillMaxHeight usado nos itens\n"
        "  do pacote 333 sem o import no\n"
        "  arquivo. Entra o import que faltava.\n"
        "  Nada muda na tela e nenhuma funcao\n"
        "  sai. Varredura da leva 330-335 sem\n"
        "  outro nome sem import; lint e R8\n"
        "  ainda nao rodaram atras do erro.\n",
        encoding="utf-8",
    )

print("Pacote 336 aplicado.")
