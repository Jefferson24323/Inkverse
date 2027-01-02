# Pacote 339 - Navegar igual ao AniZen, primeira
# fatia: Feed como aba propria.
#
# Pedido dele de 2027-01-02 00:50: "Usar todo
# informacoes que tem do AniZen e coloca no meu
# app" e "De preferencia use o mesmo de navegar".
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen, versao 1.2.1,
# LICENSE Apache 2.0, adaptar com credito).
#
# Varredura do Navegar dele: abas Fontes, Feed,
# Extensoes e Migrar; segurar a fonte abre fixar,
# desativar e adicionar ao Feed; busca global e
# filtro de fontes na barra. No INKVERSE o Feed
# de buscas salvas ja existia, mas escondido
# atras de um icone na barra de Fontes, e o
# toque longo da fonte nao tinha salvar no Feed.
#
# Entrou: aba Feed propria no Navegar de animes,
# na ordem do AniZen (Fontes, Feed, Extensoes,
# Migrar), reusando o Feed de buscas salvas que
# ja existia, sem cabecalho de voltar dentro da
# aba; icone do Feed sai da barra de Fontes;
# segurar a fonte ganha "Salvar no Feed"
# (Popular daquela fonte, sem duplicar, aviso
# em portugues). Divisao Mangas | Animes fica;
# o lado manga nao tem Feed de buscas salvas,
# entao a aba nova e do lado anime, como no
# AniZen. Busca de extensoes, folha Filtrar,
# selo de loja e ocultar da biblioteca nao
# mudam. O resto da varredura do AniZen fica
# registrado no doc do pacote e no ROTEIRO.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 338" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 338 ainda nao aplicado; abortando sem escrever.")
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


NAVEGAR = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt"
ANIME_ABAS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBrowseTab.kt"
)
FONTES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeFontesTab.kt"
)
FEED = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeFeed.kt"
)

# 1) Navegar: importa a aba Feed de anime.
editar(
    NAVEGAR,
    "import eu.kanade.tachiyomi.ui.browse.anime.animeExtensionsTab\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.animeMigrateTab\n",
    "import eu.kanade.tachiyomi.ui.browse.anime.animeExtensionsTab\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.animeFeedTab\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.animeMigrateTab\n",
)

# 2) Abas do anime na ordem do AniZen:
#    Fontes, Feed, Extensoes, Migrar.
editar(
    NAVEGAR,
    "    val animeTabs = listOf(\n"
    "        animeSourcesTab(animeEstado),\n"
    "        animeExtensionsTab(animeEstado),\n"
    "        animeMigrateTab(animeEstado),\n"
    "    )\n",
    "    // INKVERSE pacote 339: Navegar igual ao\n"
    "    // AniZen, com o Feed como aba propria\n"
    "    // entre Fontes e Extensoes. O lado manga\n"
    "    // nao tem Feed de buscas salvas e fica\n"
    "    // Fontes, Extensoes e Migrar.\n"
    "    val animeTabs = listOf(\n"
    "        animeSourcesTab(animeEstado),\n"
    "        animeFeedTab(animeEstado),\n"
    "        animeExtensionsTab(animeEstado),\n"
    "        animeMigrateTab(animeEstado),\n"
    "    )\n",
)

# 3) Pesquisa do topo acompanha a aba nova:
#    Fontes 0, Feed 1 sem pesquisa, Extensoes
#    2, Migrar 3.
editar(
    NAVEGAR,
    "        searchQuery = when {\n"
    "            midia == 0 -> extensionsSearchQuery\n"
    "            animeState.currentPage == 0 -> animeEstado.buscaFontes\n"
    "            animeState.currentPage == 2 -> animeEstado.buscaMigrar\n"
    "            else -> animeEstado.busca\n"
    "        },\n"
    "        onChangeSearchQuery = { consulta ->\n"
    "            when {\n"
    "                midia == 0 -> extensionsViewModel.search(consulta)\n"
    "                animeState.currentPage == 0 -> animeEstado.buscaFontes = consulta\n"
    "                animeState.currentPage == 2 -> animeEstado.buscaMigrar = consulta\n"
    "                else -> animeEstado.busca = consulta\n"
    "            }\n"
    "        },\n",
    "        searchQuery = when {\n"
    "            midia == 0 -> extensionsSearchQuery\n"
    "            animeState.currentPage == 0 -> animeEstado.buscaFontes\n"
    "            animeState.currentPage == 2 -> animeEstado.busca\n"
    "            animeState.currentPage == 3 -> animeEstado.buscaMigrar\n"
    "            else -> null\n"
    "        },\n"
    "        onChangeSearchQuery = { consulta ->\n"
    "            when {\n"
    "                midia == 0 -> extensionsViewModel.search(consulta)\n"
    "                animeState.currentPage == 0 -> animeEstado.buscaFontes = consulta\n"
    "                animeState.currentPage == 2 -> animeEstado.busca = consulta\n"
    "                animeState.currentPage == 3 -> animeEstado.buscaMigrar = consulta\n"
    "                else -> Unit\n"
    "            }\n"
    "        },\n",
)

# 4) Aba Feed de anime, reusando o Feed de
#    buscas salvas que ja existia.
editar(
    ANIME_ABAS,
    "@Composable\n"
    "fun animeExtensionsTab(estado: AnimeCatalogoState): TabContent {\n",
    "// INKVERSE pacote 339: Feed como aba propria\n"
    "// do Navegar de animes, igual ao AniZen\n"
    "// (Fontes, Feed, Extensoes, Migrar). Reusa o\n"
    "// Feed de buscas salvas que ja existia atras\n"
    "// do icone na barra de Fontes.\n"
    "@Composable\n"
    "fun animeFeedTab(estado: AnimeCatalogoState): TabContent {\n"
    "    return TabContent(\n"
    "        titleRes = MR.strings.ink_feed,\n"
    "        content = { contentPadding, _ ->\n"
    "            AnimeFeedContent(\n"
    "                estado = estado,\n"
    "                contentPadding = contentPadding,\n"
    "                comoAba = true,\n"
    "            )\n"
    "        },\n"
    "    )\n"
    "}\n"
    "\n"
    "@Composable\n"
    "fun animeExtensionsTab(estado: AnimeCatalogoState): TabContent {\n",
)

# 5) Icone do Feed sai da barra de Fontes,
#    porque agora ele e aba.
editar(
    ANIME_ABAS,
    "            // INKVERSE (auditoria 40): feed de buscas salvas\n"
    "            // no topo de Fontes, ao lado da busca global. No\n"
    "            // AniZen o Feed e aba propria; aqui fica neste\n"
    "            // icone pra nao mexer na barra unica Mangas|Animes\n"
    "            // nem nas abas Fontes/Extensoes.\n"
    "            AppBar.Action(\n"
    "                title = stringResource(MR.strings.ink_feed_de_buscas_salvas),\n"
    "                icon = MaterialSymbols.Rounded.Newspaper,\n"
    "                onClick = { estado.mostrarFeed = true },\n"
    "            ),\n",
    "",
)
editar(
    ANIME_ABAS,
    "import mihon.icons.materialsymbols.rounded.Newspaper\n",
    "",
)

# 6) Feed dentro da aba nao mostra seta de
#    voltar nem segura o voltar do sistema.
editar(
    FEED,
    "@Composable\n"
    "fun AnimeFeedContent(\n"
    "    estado: AnimeCatalogoState,\n"
    "    contentPadding: PaddingValues,\n"
    ") {\n",
    "@Composable\n"
    "fun AnimeFeedContent(\n"
    "    estado: AnimeCatalogoState,\n"
    "    contentPadding: PaddingValues,\n"
    "    // INKVERSE pacote 339: dentro da aba Feed\n"
    "    // do Navegar nao ha seta de voltar nem\n"
    "    // voltar do sistema preso na tela.\n"
    "    comoAba: Boolean = false,\n"
    ") {\n",
)
editar(
    FEED,
    "    BackHandler { voltar() }\n",
    "    if (!comoAba) {\n"
    "        BackHandler { voltar() }\n"
    "    }\n",
)
editar(
    FEED,
    "            IconButton(onClick = { voltar() }) {\n"
    "                Icon(\n"
    "                    imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,\n"
    "                    contentDescription = stringResource(MR.strings.ink_voltar),\n"
    "                )\n"
    "            }\n",
    "            if (!comoAba) {\n"
    "                IconButton(onClick = { voltar() }) {\n"
    "                    Icon(\n"
    "                        imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,\n"
    "                        contentDescription = stringResource(MR.strings.ink_voltar),\n"
    "                    )\n"
    "                }\n"
    "            }\n",
)

# 7) Fontes nao troca mais a tela inteira pelo
#    Feed; ele mora na aba propria.
editar(
    FONTES,
    "    if (estado.mostrarFeed) {\n"
    "        AnimeFeedContent(\n"
    "            estado = estado,\n"
    "            contentPadding = contentPadding,\n"
    "        )\n"
    "        return\n"
    "    }\n"
    "\n",
    "",
)

# 8) Segurar a fonte ganha Salvar no Feed,
#    igual ao adicionar ao Feed do AniZen.
editar(
    FONTES,
    "import eu.kanade.presentation.theme.LocalAppLayout\n"
    "import mihon.core.navigation.AnimeSourcePreferencesRoute\n",
    "import eu.kanade.presentation.theme.LocalAppLayout\n"
    "import eu.kanade.tachiyomi.util.system.toast\n"
    "import mihon.core.navigation.AnimeSourcePreferencesRoute\n",
)
editar(
    FONTES,
    "    fonteOpcoes?.let { fonte ->\n"
    "        val fixadaOpcao = fonte.chaveFixada in estado.fixadas ||\n"
    "            fonte.pacote in estado.fixadas\n",
    "    fonteOpcoes?.let { fonte ->\n"
    "        val textoSalvoFeed = stringResource(\n"
    "            MR.strings.ink_adicionado_ao_feed,\n"
    "        )\n"
    "        val textoJaFeed = stringResource(\n"
    "            MR.strings.ink_ja_esta_no_feed,\n"
    "        )\n"
    "        val textoFeedCheio = stringResource(\n"
    "            MR.strings.ink_feed_cheio,\n"
    "        )\n"
    "        val fixadaOpcao = fonte.chaveFixada in estado.fixadas ||\n"
    "            fonte.pacote in estado.fixadas\n",
)
editar(
    FONTES,
    "                        modifier = Modifier\n"
    "                            .clickable {\n"
    "                                estado.alternarFonteDesativada(\n"
    "                                    context,\n"
    "                                    fonte.chaveFixada,\n"
    "                                )\n"
    "                                fonteOpcoes = null\n"
    "                            }\n"
    "                            .fillMaxWidth()\n"
    "                            .padding(vertical = 16.dp),\n"
    "                    )\n"
    "                }\n"
    "            },\n",
    "                        modifier = Modifier\n"
    "                            .clickable {\n"
    "                                estado.alternarFonteDesativada(\n"
    "                                    context,\n"
    "                                    fonte.chaveFixada,\n"
    "                                )\n"
    "                                fonteOpcoes = null\n"
    "                            }\n"
    "                            .fillMaxWidth()\n"
    "                            .padding(vertical = 16.dp),\n"
    "                    )\n"
    "                    // INKVERSE pacote 339: salvar a\n"
    "                    // fonte no Feed segurando nela,\n"
    "                    // igual ao AniZen. Entra o\n"
    "                    // Popular da fonte, sem duplicar\n"
    "                    // se ja estiver salvo.\n"
    "                    if (fonte.fonteId != null) {\n"
    "                        Text(\n"
    "                            text = stringResource(\n"
    "                                MR.strings.ink_salvar_no_feed,\n"
    "                            ),\n"
    "                            modifier = Modifier\n"
    "                                .clickable {\n"
    "                                    val jaExiste = AnimeFeed\n"
    "                                        .carregar(context)\n"
    "                                        .any {\n"
    "                                            it.fonteId ==\n"
    "                                                fonte.fonteId &&\n"
    "                                                it.modo ==\n"
    "                                                \"popular\"\n"
    "                                        }\n"
    "                                    if (jaExiste) {\n"
    "                                        context.toast(textoJaFeed)\n"
    "                                    } else {\n"
    "                                        val salva = AnimeFeed\n"
    "                                            .adicionar(\n"
    "                                                context = context,\n"
    "                                                fonteId = fonte.fonteId,\n"
    "                                                fonteNome = fonte.nome,\n"
    "                                                pacote = fonte.pacote,\n"
    "                                                nome = \"\",\n"
    "                                                termo = \"\",\n"
    "                                                modo = \"popular\",\n"
    "                                                filtrosJson = \"\",\n"
    "                                            )\n"
    "                                        context.toast(\n"
    "                                            if (salva != null) {\n"
    "                                                textoSalvoFeed\n"
    "                                            } else {\n"
    "                                                textoFeedCheio\n"
    "                                            },\n"
    "                                        )\n"
    "                                    }\n"
    "                                    fonteOpcoes = null\n"
    "                                }\n"
    "                                .fillMaxWidth()\n"
    "                                .padding(vertical = 16.dp),\n"
    "                        )\n"
    "                    }\n"
    "                }\n"
    "            },\n",
)

# 9) Textos novos nos tres idiomas.
TEXTOS = {
    "base": (
        "    <string name=\"ink_adicionado_ao_feed\">"
        "Saved to the Feed. Open the Feed tab in Browse "
        "to see the updates.</string>\n"
        "    <string name=\"ink_ja_esta_no_feed\">"
        "This source is already saved in the Feed.</string>\n"
        "    <string name=\"ink_feed_cheio\">"
        "The Feed is full. Remove a saved search to add "
        "another one.</string>\n"
    ),
    "pt-rBR": (
        "    <string name=\"ink_adicionado_ao_feed\">"
        "Salvo no Feed. Abra a aba Feed no Navegar pra "
        "ver as novidades.</string>\n"
        "    <string name=\"ink_ja_esta_no_feed\">"
        "Esta fonte já está salva no Feed.</string>\n"
        "    <string name=\"ink_feed_cheio\">"
        "O Feed está cheio. Exclua uma busca salva pra "
        "adicionar outra.</string>\n"
    ),
    "pt": (
        "    <string name=\"ink_adicionado_ao_feed\">"
        "Guardado no Feed. Abra o separador Feed em "
        "Navegar para ver as novidades.</string>\n"
        "    <string name=\"ink_ja_esta_no_feed\">"
        "Esta fonte já está guardada no Feed.</string>\n"
        "    <string name=\"ink_feed_cheio\">"
        "O Feed está cheio. Exclua uma pesquisa guardada "
        "para adicionar outra.</string>\n"
    ),
}
for idioma, linhas in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if "ink_adicionado_ao_feed" in texto:
        continue
    ancora = None
    for linha in texto.splitlines(keepends=True):
        if 'name="ink_feed_de_buscas_salvas"' in linha:
            ancora = linha
            break
    if ancora is None:
        print(f"Ancora de texto nao achada em {caminho}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, ancora + linhas, 1), encoding="utf-8")

# 10) Doc da varredura inteira do AniZen, com
#     a fila do que falta registrada.
doc = raiz / "docs/architecture/INKVERSE-ANIZEN-TUDO-339.md"
doc.parent.mkdir(parents=True, exist_ok=True)
if not doc.exists():
    doc.write_text(
        "# AniZen inteiro no INKVERSE (339)\n"
        "\n"
        "Pedido dele de 2027-01-02 00:50: usar todas\n"
        "as informacoes do AniZen no app, de\n"
        "preferencia o mesmo Navegar. AniZen conferido\n"
        "no repositorio github.com/salmanbappi/AniZen,\n"
        "versao 1.2.1, LICENSE Apache 2.0, adaptar com\n"
        "credito. Nada de marca, fonte embutida ou\n"
        "scraping especifico; o que ja existe nao se\n"
        "refaz.\n"
        "\n"
        "Ja existia do AniZen: paridade de anime,\n"
        "Atualizacoes igual (333), busca na fonte\n"
        "igual (334), torrent embutido, player MPV\n"
        "com Anime4K e interpolacao (282), Feed de\n"
        "buscas salvas, backup compativel (300),\n"
        "pastas e capas personalizadas, diagnostico\n"
        "de fontes, estatisticas, trackers.\n"
        "\n"
        "Primeira fatia, o Navegar: Feed como aba\n"
        "propria entre Fontes e Extensoes, na ordem\n"
        "do AniZen, e salvar a fonte no Feed\n"
        "segurando nela, sem duplicar. O lado manga\n"
        "nao tem Feed de buscas salvas e fica como\n"
        "esta.\n"
        "\n"
        "Fila registrada do resto, em fatias:\n"
        "1. Navegar: gerenciar o Feed por categorias\n"
        "   arrastando, capa larga panorama no Feed e\n"
        "   favoritar em lote na busca global.\n"
        "2. Player: suite de filtros de imagem\n"
        "   (debanding e ajustes), Anime4K adaptativo\n"
        "   ao perder quadros, troca de decodificador\n"
        "   quando o filtro pesa, volume ate 200% com\n"
        "   correcao de tom, proporcao personalizada e\n"
        "   botoes do player configuraveis.\n"
        "3. Downloads: gerenciador externo, conferir\n"
        "   espaco antes de baixar, legenda baixada\n"
        "   junto do episodio e pre-carregar o\n"
        "   proximo episodio.\n"
        "4. Personalizacao: estilos de container por\n"
        "   aba e vidro fosco nas barras. Cor pela\n"
        "   capa fica fora: identidade roxo/ciano e\n"
        "   preto absoluto mandam.\n"
        "5. Estatisticas de habito com mapa de calor,\n"
        "   exportar relatorio de diagnostico e\n"
        "   distribuicao de notas.\n"
        "Fora: assistente de IA (Etapa 3, sem base de\n"
        "conta), sincronizacao (retirada por ele em\n"
        "2027-01-01) e presenca no Discord sem conta\n"
        "no app, ate ele decidir de novo.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 339" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 339\n"
        "- Navegar igual ao AniZen, primeira fatia\n"
        "  do pedido dele de 2027-01-02 de usar\n"
        "  tudo do AniZen, de preferencia o mesmo\n"
        "  Navegar. AniZen 1.2.1 conferido no\n"
        "  repositorio, Apache 2.0 com credito.\n"
        "  Feed vira aba propria do Navegar de\n"
        "  animes, entre Fontes e Extensoes, na\n"
        "  ordem dele, reusando o Feed de buscas\n"
        "  salvas que ja existia escondido atras\n"
        "  de icone; segurar a fonte ganha Salvar\n"
        "  no Feed, sem duplicar. Lado manga sem\n"
        "  Feed de buscas salvas fica como esta.\n"
        "  Fila do resto da varredura registrada\n"
        "  no doc INKVERSE-ANIZEN-TUDO-339 e no\n"
        "  ROTEIRO.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O Feed agora é uma aba própria no Navegar de animes"
if guarda not in texto:
    item = (
        "- " + guarda + ", entre Fontes e Extensões, com as "
        "novidades das suas buscas salvas. Segurando numa fonte, "
        "você também salva ela no Feed direto dali.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The Feed is now its own tab in anime Browse" not in texto:
    item = (
        "- The Feed is now its own tab in anime Browse, between "
        "Sources and Extensions, with updates from your saved "
        "searches. Long-pressing a source also saves it to the "
        "Feed right there.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 339 aplicado.")
