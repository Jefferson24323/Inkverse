# INKVERSE - corrige o icone do Player de video na tela Mais. Idempotente.
import pathlib
import sys

caminho = pathlib.Path(__file__).resolve().parent / "app/src/main/java/eu/kanade/presentation/more/MoreScreen.kt"
texto = caminho.read_text(encoding="utf-8")

errado = "import mihon.icons.materialsymbols.rounded.PlayArrow\n"
certo = "import mihon.icons.materialsymbols.roundedfilled.PlayArrow\n"
ancora = "import tachiyomi.core.common.Constants\n"

texto = texto.replace(errado, "")
texto = texto.replace("MaterialSymbols.Rounded.PlayArrow", "MaterialSymbols.RoundedFilled.PlayArrow")
if certo not in texto:
    if ancora not in texto:
        sys.exit("ERRO: nao encontrei onde colocar o import")
    texto = texto.replace(ancora, certo + ancora, 1)

caminho.write_text(texto, encoding="utf-8")
print("Icone do player corrigido.")
