# Pacote 97 - atalhos ao segurar o icone do app
# (item 25 do PDF de sugestoes que o Jefferson
# mandou em 2026-12-29). Atalhos novos, na
# frente: Continuar assistindo (Inicio, onde fica
# a fileira), Biblioteca de animes (aba
# Biblioteca ja na divisao Animes), Downloads de
# anime (tela de downloads de anime) e Buscar
# anime (busca global de anime em Navegar ->
# Animes -> Fontes). Os 4 atalhos que o Mihon ja
# declarava (Biblioteca, Atualizacoes, Historico
# e Navegar) continuam no shortcuts.xml, sem
# apagar nenhum: o launcher mostra ate 4 ou 5
# atalhos, entao os novos vem primeiro e os
# antigos aparecem onde couberem. Cada atalho
# abre uma tela real, pelo mesmo caminho dos
# atalhos antigos (acao no MainActivity ->
# TabEvent na HomeScreen). Texto novo como
# recurso de idioma (ingles na base, portugues
# em pt-rBR e pt).
# Idempotente: rodar de novo nao duplica.

import os
import sys

RAIZ = os.getcwd()

def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()

def gravar(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(conteudo)

def editar(caminho, edicoes):
    t = ler(caminho)
    for ancora, novo in edicoes:
        if novo in t:
            print("ja aplicado:", caminho)
            continue
        if t.count(ancora) != 1:
            sys.exit("ancora nao unica em " + caminho + ": " + ancora[:70])
        t = t.replace(ancora, novo, 1)
        print("editado:", caminho)
    gravar(caminho, t)

def criar(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    if os.path.exists(destino) and ler(caminho) == conteudo:
        print("ja aplicado:", caminho)
        return
    gravar(caminho, conteudo)
    print("criado:", caminho)

def acrescentar_strings(caminho, bloco):
    t = ler(caminho)
    if "ink_atalho_continuar_curto" in t:
        print("ja aplicado:", caminho)
        return
    if not t.rstrip().endswith("</resources>"):
        sys.exit("strings sem fechamento em " + caminho)
    t = t.rstrip()[:-len("</resources>")] + bloco + "</resources>\n"
    gravar(caminho, t)
    print("editado:", caminho)


# Acoes novas dos atalhos, ao lado das que ja existiam.
editar(
    'core/common/src/main/kotlin/tachiyomi/core/common/Constants.kt',
    [(
        '    const val SHORTCUT_DOWNLOADS = "eu.kanade.tachiyomi.SHOW_DOWNLOADS"\n',
        '    const val SHORTCUT_DOWNLOADS = "eu.kanade.tachiyomi.SHOW_DOWNLOADS"\n'
        '    // INKVERSE pacote 97: atalhos ao segurar o icone\n'
        '    // (item 25 do PDF de sugestoes).\n'
        '    const val SHORTCUT_INICIO = "eu.kanade.tachiyomi.SHOW_INICIO"\n'
        '    const val SHORTCUT_ANIME_LIBRARY = "eu.kanade.tachiyomi.SHOW_ANIME_LIBRARY"\n'
        '    const val SHORTCUT_ANIME_DOWNLOADS = "eu.kanade.tachiyomi.SHOW_ANIME_DOWNLOADS"\n'
        '    const val SHORTCUT_ANIME_SEARCH = "eu.kanade.tachiyomi.SHOW_ANIME_SEARCH"\n',
    )],
)

# Os 4 atalhos novos entram na frente dos 4 que ja
# existiam, sem apagar nenhum dos antigos.
editar(
    'app/src/main/shortcuts.xml',
    [(
        '<shortcuts xmlns:android="http://schemas.android.com/apk/res/android">\n',
        '<shortcuts xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <!-- INKVERSE pacote 97: atalhos de anime na frente;\n'
        '         os atalhos antigos continuam abaixo. O launcher\n'
        '         mostra ate 4 ou 5, entao a ordem importa. -->\n'
        '    <shortcut\n'
        '        android:enabled="true"\n'
        '        android:icon="@drawable/sc_ink_continuar_48dp"\n'
        '        android:shortcutDisabledMessage="@string/app_not_available"\n'
        '        android:shortcutId="ink_continuar_assistindo"\n'
        '        android:shortcutLongLabel="@string/ink_atalho_continuar"\n'
        '        android:shortcutShortLabel="@string/ink_atalho_continuar_curto">\n'
        '        <intent\n'
        '            android:action="eu.kanade.tachiyomi.SHOW_INICIO"\n'
        '            android:targetClass="eu.kanade.tachiyomi.ui.main.MainActivity"\n'
        '            android:targetPackage="${applicationId}" />\n'
        '    </shortcut>\n'
        '    <shortcut\n'
        '        android:enabled="true"\n'
        '        android:icon="@drawable/sc_ink_biblioteca_animes_48dp"\n'
        '        android:shortcutDisabledMessage="@string/app_not_available"\n'
        '        android:shortcutId="ink_biblioteca_animes"\n'
        '        android:shortcutLongLabel="@string/ink_atalho_biblioteca_animes"\n'
        '        android:shortcutShortLabel="@string/ink_atalho_biblioteca_animes_curto">\n'
        '        <intent\n'
        '            android:action="eu.kanade.tachiyomi.SHOW_ANIME_LIBRARY"\n'
        '            android:targetClass="eu.kanade.tachiyomi.ui.main.MainActivity"\n'
        '            android:targetPackage="${applicationId}" />\n'
        '    </shortcut>\n'
        '    <shortcut\n'
        '        android:enabled="true"\n'
        '        android:icon="@drawable/sc_ink_downloads_anime_48dp"\n'
        '        android:shortcutDisabledMessage="@string/app_not_available"\n'
        '        android:shortcutId="ink_downloads_anime"\n'
        '        android:shortcutLongLabel="@string/ink_atalho_downloads_anime"\n'
        '        android:shortcutShortLabel="@string/ink_atalho_downloads_anime_curto">\n'
        '        <intent\n'
        '            android:action="eu.kanade.tachiyomi.SHOW_ANIME_DOWNLOADS"\n'
        '            android:targetClass="eu.kanade.tachiyomi.ui.main.MainActivity"\n'
        '            android:targetPackage="${applicationId}" />\n'
        '    </shortcut>\n'
        '    <shortcut\n'
        '        android:enabled="true"\n'
        '        android:icon="@drawable/sc_ink_buscar_anime_48dp"\n'
        '        android:shortcutDisabledMessage="@string/app_not_available"\n'
        '        android:shortcutId="ink_buscar_anime"\n'
        '        android:shortcutLongLabel="@string/ink_atalho_buscar_anime"\n'
        '        android:shortcutShortLabel="@string/ink_atalho_buscar_anime_curto">\n'
        '        <intent\n'
        '            android:action="eu.kanade.tachiyomi.SHOW_ANIME_SEARCH"\n'
        '            android:targetClass="eu.kanade.tachiyomi.ui.main.MainActivity"\n'
        '            android:targetPackage="${applicationId}" />\n'
        '    </shortcut>\n',
    )],
)

# Icones dos atalhos, no mesmo molde dos sc_* que ja
# existiam (adaptive-icon, fundo claro, desenho roxo).
def icone_atalho(nome, caminho_desenho):
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    xmlns:tools="http://schemas.android.com/tools"\n'
        '    tools:keep="@drawable/' + nome + '">\n'
        '<background android:drawable="@color/icon_background"/>\n'
        '<foreground>\n'
        '    <vector\n'
        '        android:width="120dp"\n'
        '        android:height="120dp"\n'
        '        android:viewportWidth="56.0"\n'
        '        android:viewportHeight="56.0">\n'
        '        <group\n'
        '            android:translateX="16"\n'
        '            android:translateY="16">\n'
        '            <path\n'
        '                android:fillColor="@color/accent_blue"\n'
        '                android:pathData="' + caminho_desenho + '" />\n'
        '        </group>\n'
        '    </vector>\n'
        '</foreground>\n'
        '</adaptive-icon>\n'
    )

criar(
    'app/src/main/res/drawable/sc_ink_continuar_48dp.xml',
    icone_atalho('sc_ink_continuar_48dp', 'M8,5v14l11,-7z'),
)
criar(
    'app/src/main/res/drawable/sc_ink_biblioteca_animes_48dp.xml',
    icone_atalho(
        'sc_ink_biblioteca_animes_48dp',
        'M21,3H3c-1.1,0-2,0.9-2,2v12c0,1.1,0.9,2,2,2h5v2h8v-2h5'
        'c1.1,0,2-0.9,2-2V5c0-1.1-0.9-2-2-2zm0,14H3V5h18v12z',
    ),
)
criar(
    'app/src/main/res/drawable/sc_ink_downloads_anime_48dp.xml',
    icone_atalho(
        'sc_ink_downloads_anime_48dp',
        'M19,9h-4V3H9v6H5l7,7 7,-7zM5,18v2h14v-2H5z',
    ),
)
criar(
    'app/src/main/res/drawable/sc_ink_buscar_anime_48dp.xml',
    icone_atalho(
        'sc_ink_buscar_anime_48dp',
        'M15.5,14h-0.79l-0.28,-0.27C15.41,12.59 16,11.11 16,9.5'
        ' 16,5.91 13.09,3 9.5,3S3,5.91 3,9.5 5.91,16 9.5,16'
        'c1.61,0 3.09,-0.59 4.23,-1.57l0.27,0.28v0.79l5,4.99'
        'L20.49,19l-4.99,-5zM9.5,14C7.01,14 5,11.99 5,9.5'
        'S7.01,5 9.5,5 14,7.01 14,9.5 11.99,14 9.5,14z',
    ),
)

# Eventos pra divisao Mangas | Animes abrir ja em
# Animes quando o atalho pede, mesmo com o app aberto.
editar(
    'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDivisaoMidia.kt',
    [(
        '            color = if (selecionada) {\n'
        '                Color.White\n'
        '            } else {\n'
        '                MaterialTheme.colorScheme.onSurfaceVariant\n'
        '            },\n'
        '        )\n'
        '    }\n'
        '}\n',
        '            color = if (selecionada) {\n'
        '                Color.White\n'
        '            } else {\n'
        '                MaterialTheme.colorScheme.onSurfaceVariant\n'
        '            },\n'
        '        )\n'
        '    }\n'
        '}\n'
        '\n'
        '// INKVERSE pacote 97: atalhos ao segurar o icone\n'
        '// (item 25 do PDF de sugestoes). A HomeScreen manda\n'
        '// estes eventos e a tela certa abre ja em Animes,\n'
        '// mesmo com o app aberto em Mangas.\n'
        'data object MostrarAnimesBibliotecaEvent\n'
        '\n'
        'data object MostrarBuscaGlobalAnimeEvent\n',
    )],
)

editar(
    'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt',
    [
        (
            'import androidx.lifecycle.compose.LifecycleEventEffect\n',
            'import androidx.lifecycle.compose.LifecycleEventEffect\n'
            'import androidx.navigation3.runtime.result.ResultEffect\n',
        ),
        (
            'fun BibliotecaComAnimes() {\n'
            '    var midia by lembrarMidiaDivisao("biblioteca")\n',
            'fun BibliotecaComAnimes() {\n'
            '    var midia by lembrarMidiaDivisao("biblioteca")\n'
            '\n'
            '    // INKVERSE pacote 97: atalho Biblioteca de\n'
            '    // animes abre ja na divisao Animes.\n'
            '    ResultEffect<MostrarAnimesBibliotecaEvent> {\n'
            '        midia = 1\n'
            '    }\n',
        ),
    ],
)

editar(
    'app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt',
    [
        (
            'import eu.kanade.tachiyomi.ui.browse.anime.DivisaoMangasAnimes\n',
            'import eu.kanade.tachiyomi.ui.browse.anime.DivisaoMangasAnimes\n'
            'import eu.kanade.tachiyomi.ui.browse.anime.MostrarBuscaGlobalAnimeEvent\n',
        ),
        (
            '    ResultEffect<BrowseShowExtensionsEvent> {\n'
            '        midia = 0\n'
            '        mangaState.scrollToPage(1)\n'
            '    }\n',
            '    ResultEffect<BrowseShowExtensionsEvent> {\n'
            '        midia = 0\n'
            '        mangaState.scrollToPage(1)\n'
            '    }\n'
            '\n'
            '    // INKVERSE pacote 97: atalho Buscar anime abre\n'
            '    // a busca global de anime, em Animes -> Fontes.\n'
            '    ResultEffect<MostrarBuscaGlobalAnimeEvent> {\n'
            '        midia = 1\n'
            '        animeEstado.mostrarBuscaGlobal = true\n'
            '        animeState.scrollToPage(0)\n'
            '    }\n',
        ),
    ],
)

# HomeScreen: eventos novos e a tela certa de cada um.
editar(
    'app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt',
    [
        (
            'import eu.kanade.tachiyomi.ui.browse.anime.HistoricoComAnimes\n',
            'import eu.kanade.tachiyomi.ui.browse.anime.HistoricoComAnimes\n'
            'import eu.kanade.tachiyomi.ui.browse.anime.MostrarAnimesBibliotecaEvent\n'
            'import eu.kanade.tachiyomi.ui.browse.anime.MostrarBuscaGlobalAnimeEvent\n',
        ),
        (
            'import mihon.core.navigation.DownloadQueueRoute\n',
            'import mihon.core.navigation.AnimeDownloadsRoute\n'
            'import mihon.core.navigation.DownloadQueueRoute\n',
        ),
        (
            '            is TabEvent.Library -> {\n'
            '                if (it.query != null) resultEventBus.sendResult(LibrarySearchEvent(it.query))\n'
            '                TopLevelRoute.Library\n'
            '            }\n',
            '            TabEvent.Inicio -> TopLevelRoute.Inicio\n'
            '            is TabEvent.Library -> {\n'
            '                if (it.query != null) resultEventBus.sendResult(LibrarySearchEvent(it.query))\n'
            '                if (it.anime) resultEventBus.sendResult(MostrarAnimesBibliotecaEvent)\n'
            '                TopLevelRoute.Library\n'
            '            }\n',
        ),
        (
            '            is TabEvent.More -> TopLevelRoute.More\n',
            '            is TabEvent.More -> TopLevelRoute.More\n'
            '            TabEvent.AnimeDownloads -> TopLevelRoute.Inicio\n'
            '            TabEvent.AnimeSearch -> {\n'
            '                resultEventBus.sendResult(MostrarBuscaGlobalAnimeEvent)\n'
            '                TopLevelRoute.Browse\n'
            '            }\n',
        ),
        (
            '        if (it is TabEvent.More && it.toDownloads) {\n'
            '            navigator.push(DownloadQueueRoute)\n'
            '        }\n',
            '        if (it is TabEvent.More && it.toDownloads) {\n'
            '            navigator.push(DownloadQueueRoute)\n'
            '        }\n'
            '        if (it is TabEvent.AnimeDownloads) {\n'
            '            navigator.push(AnimeDownloadsRoute)\n'
            '        }\n',
        ),
        (
            '    data class Library(val mangaIdToOpen: Long? = null, val query: String? = null) : TabEvent\n',
            '    data object Inicio : TabEvent\n'
            '    data class Library(\n'
            '        val mangaIdToOpen: Long? = null,\n'
            '        val query: String? = null,\n'
            '        val anime: Boolean = false,\n'
            '    ) : TabEvent\n',
        ),
        (
            '    data class More(val toDownloads: Boolean) : TabEvent\n',
            '    data class More(val toDownloads: Boolean) : TabEvent\n'
            '    data object AnimeDownloads : TabEvent\n'
            '    data object AnimeSearch : TabEvent\n',
        ),
    ],
)

# MainActivity: as acoes novas viram o evento da aba
# certa. Biblioteca e busca ja gravam a divisao em
# Animes, pra abertura a frio nascer no lado certo.
editar(
    'app/src/main/java/eu/kanade/tachiyomi/ui/main/MainActivity.kt',
    [(
        '            Constants.SHORTCUT_DOWNLOADS -> {\n'
        '                navigator.popToRoot()\n'
        '                TabEvent.More(toDownloads = true)\n'
        '            }\n',
        '            Constants.SHORTCUT_DOWNLOADS -> {\n'
        '                navigator.popToRoot()\n'
        '                TabEvent.More(toDownloads = true)\n'
        '            }\n'
        '            // INKVERSE pacote 97: atalhos ao segurar o\n'
        '            // icone (item 25 do PDF de sugestoes).\n'
        '            Constants.SHORTCUT_INICIO -> {\n'
        '                navigator.popToRoot()\n'
        '                TabEvent.Inicio\n'
        '            }\n'
        '            Constants.SHORTCUT_ANIME_LIBRARY -> {\n'
        '                getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)\n'
        '                    .edit()\n'
        '                    .putInt("midia_divisao_biblioteca", 1)\n'
        '                    .apply()\n'
        '                TabEvent.Library(anime = true)\n'
        '            }\n'
        '            Constants.SHORTCUT_ANIME_DOWNLOADS -> {\n'
        '                navigator.popToRoot()\n'
        '                TabEvent.AnimeDownloads\n'
        '            }\n'
        '            Constants.SHORTCUT_ANIME_SEARCH -> {\n'
        '                getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)\n'
        '                    .edit()\n'
        '                    .putInt("midia_divisao_navegar", 1)\n'
        '                    .apply()\n'
        '                TabEvent.AnimeSearch\n'
        '            }\n',
    )],
)

acrescentar_strings(
    'i18n/src/commonMain/moko-resources/base/strings.xml',
    '    <string name="ink_atalho_continuar_curto">Continue</string>\n'
    '    <string name="ink_atalho_continuar">Continue watching</string>\n'
    '    <string name="ink_atalho_biblioteca_animes_curto">Anime</string>\n'
    '    <string name="ink_atalho_biblioteca_animes">Anime library</string>\n'
    '    <string name="ink_atalho_downloads_anime_curto">Downloads</string>\n'
    '    <string name="ink_atalho_downloads_anime">Anime downloads</string>\n'
    '    <string name="ink_atalho_buscar_anime_curto">Search</string>\n'
    '    <string name="ink_atalho_buscar_anime">Search anime</string>\n',
)
acrescentar_strings(
    'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml',
    '    <string name="ink_atalho_continuar_curto">Continuar</string>\n'
    '    <string name="ink_atalho_continuar">Continuar assistindo</string>\n'
    '    <string name="ink_atalho_biblioteca_animes_curto">Animes</string>\n'
    '    <string name="ink_atalho_biblioteca_animes">Biblioteca de animes</string>\n'
    '    <string name="ink_atalho_downloads_anime_curto">Downloads</string>\n'
    '    <string name="ink_atalho_downloads_anime">Downloads de anime</string>\n'
    '    <string name="ink_atalho_buscar_anime_curto">Buscar</string>\n'
    '    <string name="ink_atalho_buscar_anime">Buscar anime</string>\n',
)
acrescentar_strings(
    'i18n/src/commonMain/moko-resources/pt/strings.xml',
    '    <string name="ink_atalho_continuar_curto">Continuar</string>\n'
    '    <string name="ink_atalho_continuar">Continuar a assistir</string>\n'
    '    <string name="ink_atalho_biblioteca_animes_curto">Animes</string>\n'
    '    <string name="ink_atalho_biblioteca_animes">Biblioteca de animes</string>\n'
    '    <string name="ink_atalho_downloads_anime_curto">Downloads</string>\n'
    '    <string name="ink_atalho_downloads_anime">Downloads de anime</string>\n'
    '    <string name="ink_atalho_buscar_anime_curto">Pesquisar</string>\n'
    '    <string name="ink_atalho_buscar_anime">Pesquisar anime</string>\n',
)

print("pacote 97 pronto")
