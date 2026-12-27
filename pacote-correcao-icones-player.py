# INKVERSE - adiciona os imports dos icones do player MPV. Idempotente.
import pathlib
import sys

caminho = (
    pathlib.Path(__file__).resolve().parent
    / "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
)
texto = caminho.read_text(encoding="utf-8")

ancora = "import mihon.icons.materialsymbols.MaterialSymbols\n"
imports = [
    "import mihon.icons.materialsymbols.automirroredrounded.ArrowBack\n",
    "import mihon.icons.materialsymbols.roundedfilled.Pause\n",
    "import mihon.icons.materialsymbols.roundedfilled.PlayArrow\n",
]
if ancora not in texto:
    sys.exit("ERRO: trecho nao encontrado")
faltando = "".join(i for i in imports if i not in texto)
texto = texto.replace(ancora, ancora + faltando, 1)
caminho.write_text(texto, encoding="utf-8")
print("Icones do player corrigidos.")
