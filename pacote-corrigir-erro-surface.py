from pathlib import Path

arquivo = Path("app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt")
texto = arquivo.read_text(encoding="utf-8")

novo = "import androidx.compose.material3.Surface\n"
ancora = "import androidx.compose.material3.Switch\n"

if novo in texto:
    print("Import ja existe, nada a fazer")
else:
    if ancora not in texto:
        raise SystemExit("Nao achei o ponto para inserir o import")
    arquivo.write_text(texto.replace(ancora, novo + ancora, 1), encoding="utf-8")
    print("Import do Surface adicionado")
