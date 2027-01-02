# Pacote 362 - correcao do Montar vermelho
# de 2027-01-02 09:51 (log dele).
#
# Erro de codigo, nao rede nem push
# recusado: o Montar parou em
# :app:compileReleaseKotlin com 23 erros
# em 4 arquivos, todos da leva recente:
#
# 1) AnimeBanco.kt, linhas 2426-2427 (352):
#    o primeiro dia assistido vem de
#    coalesce(min(...), 0) no SQL, mas o
#    SQLDelight gera Long? pra agregado, e
#    o codigo comparava e subtraia sem
#    tratar o nulo.
# 2) AnimeDetailsScreen.kt, linha 4288
#    (353): a capa do cabecalho pode ser
#    nula e o modelo CapaFonteAnime pede
#    texto; faltou o orEmpty que as outras
#    telas ja usam.
# 3) ExtensionsViewModel.kt, linhas
#    161-172 (349): o combine passou a ter
#    6 fluxos com o erro de instalacao, e
#    o combine com tipos so vai ate 5; com
#    6 ele cai na versao de array e perde
#    o tipo de cada um.
# 4) UpdatesTab.kt, linha 72 (344):
#    remember usado sem o import, igual
#    ao fillMaxHeight do pacote 336.
#
# Correcao: nulo tratado nos dois lugares,
# instalador e erro juntos num par dentro
# do combine (5 fluxos com tipo) e o
# import que faltava. Nada muda na tela,
# nenhuma funcao sai. Varredura da leva:
# nenhum outro CapaFonteAnime com capa
# anulavel, nenhum outro combine da leva
# acima de 5 fluxos e nenhum outro
# remember sem import. Lint e R8 ainda
# nao rodaram atras destes erros.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 361" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 361 ainda nao aplicado; abortando sem escrever.")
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


BANCO = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt"
DETALHES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt"
EXTENSOES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/ExtensionsViewModel.kt"
ATUALIZACOES = "app/src/main/java/eu/kanade/tachiyomi/ui/updates/UpdatesTab.kt"

# 1) Habitos (352): o agregado do SQL
#    volta anulavel; nulo vira zero, que
#    e o que o coalesce ja queria dizer.
editar(
    BANCO,
    "            val dias = if (janela.third > 0L) {\n"
    "                ((agora - janela.third) / diaMs)\n",
    "            val primeiro = janela.third ?: 0L\n"
    "            val dias = if (primeiro > 0L) {\n"
    "                ((agora - primeiro) / diaMs)\n",
)

# 2) Capa do cabecalho (353): capa
#    anulavel vira texto vazio, igual
#    as outras telas da mesma leva.
editar(
    DETALHES,
    "                // INKVERSE pacote 353: capa com a\n"
    "                // fonte junto, nao a URL crua.\n"
    "                data = CapaFonteAnime(\n"
    "                    fonteId = fonteId,\n"
    "                    url = capa,\n",
    "                // INKVERSE pacote 353: capa com a\n"
    "                // fonte junto, nao a URL crua.\n"
    "                data = CapaFonteAnime(\n"
    "                    fonteId = fonteId,\n"
    "                    url = capa.orEmpty(),\n",
)

# 3) Erro de instalacao (349): combine
#    com tipos so vai ate 5 fluxos.
#    Instalador e erro entram juntos num
#    par, e o combine de fora fica com 5.
editar(
    EXTENSOES,
    "        preferences.extensionUpdatesCount.changes(),\n"
    "        basePreferences.extensionInstaller.changes(),\n"
    "        extensionManager.installFailure,\n"
    "    ) { items, searchQuery, isRefreshing, updates, installer, erroInstalacao ->\n",
    "        preferences.extensionUpdatesCount.changes(),\n"
    "        combine(\n"
    "            basePreferences.extensionInstaller.changes(),\n"
    "            extensionManager.installFailure,\n"
    "            ::Pair,\n"
    "        ),\n"
    "    ) { items, searchQuery, isRefreshing, updates, instaladorEErro ->\n",
)
editar(
    EXTENSOES,
    "            updates = updates,\n"
    "            installer = installer,\n",
    "            updates = updates,\n"
    "            installer = instaladorEErro.first,\n",
)
editar(
    EXTENSOES,
    "            erroInstalacao = erroInstalacao,\n",
    "            erroInstalacao = instaladorEErro.second,\n",
)

# 4) Atualizacoes (344): entra o import
#    do remember, na ordem da casa.
editar(
    ATUALIZACOES,
    "import androidx.compose.runtime.mutableStateOf\n"
    "import androidx.compose.runtime.rememberCoroutineScope\n",
    "import androidx.compose.runtime.mutableStateOf\n"
    "import androidx.compose.runtime.remember\n"
    "import androidx.compose.runtime.rememberCoroutineScope\n",
)

# 5) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-CORRECAO-MONTAR-362.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Correcao do Montar (362)\n"
        "\n"
        "Log do Montar vermelho de 2027-01-02\n"
        "09:51: erro de codigo, nao rede nem\n"
        "push recusado. O pacote 361 ja tinha\n"
        "aplicado e a raiz estava limpa; o log\n"
        "e do Montar anterior a ele, com a leva\n"
        "342-360 ainda sem compilar.\n"
        ":app:compileReleaseKotlin parou com 23\n"
        "erros em 4 arquivos:\n"
        "\n"
        "- AnimeBanco.kt 2426-2427 (pacote 352):\n"
        "  o primeiro dia assistido vem de um\n"
        "  agregado do SQL que o SQLDelight gera\n"
        "  como Long anulavel, e o codigo usava\n"
        "  sem tratar o nulo.\n"
        "- AnimeDetailsScreen.kt 4288 (353): a\n"
        "  capa do cabecalho pode ser nula e o\n"
        "  modelo de capa pede texto.\n"
        "- ExtensionsViewModel.kt 161-172 (349):\n"
        "  combine com 6 fluxos perde o tipo de\n"
        "  cada um; o combine com tipos vai ate\n"
        "  5 fluxos.\n"
        "- UpdatesTab.kt 72 (344): remember usado\n"
        "  sem o import.\n"
        "\n"
        "Correcao: nulo tratado nos dois\n"
        "lugares, instalador e erro de\n"
        "instalacao juntos num par dentro do\n"
        "combine e o import que faltava. Nada\n"
        "muda na tela e nenhuma funcao sai.\n"
        "Varredura da leva: nenhum outro modelo\n"
        "de capa com capa anulavel, nenhum outro\n"
        "combine da leva acima de 5 fluxos e\n"
        "nenhum outro remember sem import. Lint\n"
        "e R8 ainda nao rodaram atras destes\n"
        "erros, entao o proximo Montar e quem\n"
        "confirma o resto.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 362" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 362\n"
        "- Correcao do Montar vermelho de\n"
        "  2027-01-02: 23 erros de codigo em 4\n"
        "  arquivos da leva recente. Habitos\n"
        "  (352) usando agregado do SQL\n"
        "  anulavel sem tratar o nulo; capa do\n"
        "  cabecalho dos detalhes (353) anulavel\n"
        "  no modelo que pede texto; combine com\n"
        "  6 fluxos nas extensoes (349) perdendo\n"
        "  o tipo de cada um; remember sem import\n"
        "  nas Atualizacoes (344). Correcao nos\n"
        "  quatro lugares, nada muda na tela e\n"
        "  nenhuma funcao sai. Varredura da leva\n"
        "  sem outro caso igual; lint e R8 ainda\n"
        "  nao rodaram atras dos erros.\n",
        encoding="utf-8",
    )

print("Pacote 362 aplicado.")
