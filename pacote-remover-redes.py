# INKVERSE - Remove os icones de redes sociais da tela Sobre
# Eram os links do Mihon (site, Discord, X, Facebook, Reddit e
# GitHub). Idempotente.

import pathlib
import re
import sys

raiz = pathlib.Path(__file__).resolve().parent
caminho = (
    raiz
    / "app/src/main/java/eu/kanade/presentation/more/settings/screen/about/AboutScreen.kt"
)
if not caminho.exists():
    print("ERRO: AboutScreen.kt nao encontrado")
    sys.exit(1)
texto = caminho.read_text(encoding="utf-8")

if "LinkIcon(" in texto:
    texto = re.sub(
        r"\n            item \{\n                Row\(.*?\n                \}\n            \}\n",
        "\n",
        texto,
        count=1,
        flags=re.DOTALL,
    )
    print("  aplicado: fileira de redes sociais removida")
else:
    print("  ja aplicado: sem redes sociais na tela Sobre")

imports_mortos = [
    "import androidx.compose.foundation.layout.Arrangement\n",
    "import androidx.compose.foundation.layout.Row\n",
    "import androidx.compose.foundation.layout.fillMaxWidth\n",
    "import mihon.icons.materialsymbols.rounded.Public\n",
    "import mihon.icons.simpleicons.Discord\n",
    "import mihon.icons.simpleicons.Facebook\n",
    "import mihon.icons.simpleicons.Github\n",
    "import mihon.icons.simpleicons.Reddit\n",
    "import mihon.icons.simpleicons.SimpleIcons\n",
    "import mihon.icons.simpleicons.X\n",
    "import tachiyomi.core.common.Constants\n",
    "import tachiyomi.presentation.core.components.LinkIcon\n",
]
for imp in imports_mortos:
    texto = texto.replace(imp, "")

caminho.write_text(texto, encoding="utf-8")
print("Pronto: redes sociais removidas da tela Sobre.")
