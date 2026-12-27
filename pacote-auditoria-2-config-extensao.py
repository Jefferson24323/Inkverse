#!/usr/bin/env python3
"""INKVERSE: configuracoes da extensao de anime (engrenagem).

Auditoria 2. A API de anime ja tinha ConfigurableAnimeSource
(setupPreferenceScreen + getSourcePreferences, arquivo source_<id>
em animesource/utils/Preferences.kt) e o app ja tinha a tela de
preferencias das fontes de manga, mas fonte de anime nao tinha
engrenagem nem tela: configuracao da extensao (servidor, qualidade,
login etc.) era inacessivel.

Este pacote:
1. Generaliza SourcePreferencesScreen: a montagem da tela
   (ExtensionPreferenceScreen) passa a receber titulo, arquivo de
   preferencias e o setup, servindo manga e anime sem mudar o
   comportamento do manga. Nova AnimeSourcePreferencesScreen busca
   a fonte carregada em AnimeFontes, grava onde a extensao le
   (getSourcePreferences(), que por padrao e o source_<id> da API
   de anime) e, se a extensao der erro ao montar a tela, mostra
   aviso em portugues em vez de fechar o app (vale pro manga tambem).
2. Rota AnimeSourcePreferencesRoute + entrada no AppNavGraph.
3. Engrenagem (MaterialSymbols.Rounded.Settings, a mesma dos
   detalhes de extensao de manga) no cartao da fonte em
   Animes -> Fontes, so quando a fonte carregada e
   ConfigurableAnimeSource, ao lado de Recentes e do pin.
4. Correcoes no AnimeBrowseTab, com ancoras que nao dependem dos
   pacotes repositorios/servidor-local (este sobe depois deles):
   - URLDecoder.decode com % invalido no link colado nao crasha
     mais (runCatching, usa o texto como veio);
   - baixar indice e baixar APK conferem o codigo HTTP (erro diz
     o codigo, ex. 404) e exigem https: cadastro de repositorio
     sem https e recusado com aviso, e download que sair do https
     (redirect) e cancelado; falha ao baixar mostra o motivo;
   - o campo de repositorio so limpa quando o cadastro da certo;
     se a validacao falhar, o endereco fica pra corrigir. O novo
     parametro aoCadastrar tem padrao, entao chamadas existentes
     (botoes de repositorios conhecidos) seguem compilando.

Idempotente e de estado parcialmente aplicado: rodar de novo nao
duplica nada. Sem scraping, nenhuma fonte nova.
"""

from pathlib import Path
import sys

BASE = "app/src/main/java/eu/kanade/tachiyomi"
PREFS = Path(BASE + "/ui/browse/extension/details/SourcePreferencesScreen.kt")
ANIME_TAB = Path(BASE + "/ui/browse/anime/AnimeBrowseTab.kt")
ROTAS = Path("core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt")
GRAFO = Path("app/src/main/java/mihon/core/navigation/AppNavGraph.kt")


def aplicar(texto, antigo, novo, marcador, rotulo):
    if marcador in texto:
        print(f"  ja aplicado: {rotulo}")
        return texto
    if texto.count(antigo) != 1:
        print(f"ERRO: trecho nao encontrado ou repetido: {rotulo}")
        sys.exit(1)
    print(f"  aplicando: {rotulo}")
    return texto.replace(antigo, novo, 1)


def corrigir_tela_preferencias() -> None:
    texto = PREFS.read_text(encoding="utf-8")

    # Imports novos, na ordem alfabetica dos demais.
    texto = aplicar(
        texto,
        "import androidx.compose.foundation.layout.Column\n"
        "import androidx.compose.foundation.layout.fillMaxWidth\n",
        "import androidx.compose.foundation.layout.Column\n"
        "import androidx.compose.foundation.layout.fillMaxWidth\n"
        "import androidx.compose.foundation.layout.padding\n",
        "import androidx.compose.foundation.layout.padding",
        "tela: import padding",
    )
    texto = aplicar(
        texto,
        "import androidx.compose.ui.platform.LocalView\n"
        "import androidx.compose.ui.viewinterop.AndroidView\n",
        "import androidx.compose.ui.platform.LocalView\n"
        "import androidx.compose.ui.unit.dp\n"
        "import androidx.compose.ui.viewinterop.AndroidView\n",
        "import androidx.compose.ui.unit.dp",
        "tela: import dp",
    )
    texto = aplicar(
        texto,
        "import eu.kanade.tachiyomi.data.preference.SharedPreferencesDataStore\n",
        "import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource\n"
        "import eu.kanade.tachiyomi.data.preference.SharedPreferencesDataStore\n",
        "import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource",
        "tela: import ConfigurableAnimeSource",
    )
    texto = aplicar(
        texto,
        "import eu.kanade.tachiyomi.source.ConfigurableSource\n"
        "import eu.kanade.tachiyomi.source.Source\n",
        "import eu.kanade.tachiyomi.source.ConfigurableSource\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes",
        "tela: sai o import Source, que nao e mais usado",
    )
    texto = aplicar(
        texto,
        "import eu.kanade.tachiyomi.source.sourcePreferences\n",
        "import eu.kanade.tachiyomi.source.sourcePreferences\n"
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes\n",
        "import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes",
        "tela: import AnimeFontes",
    )
    texto = aplicar(
        texto,
        "import kotlinx.coroutines.Dispatchers\n",
        "import kotlinx.coroutines.CancellationException\n"
        "import kotlinx.coroutines.Dispatchers\n",
        "import kotlinx.coroutines.CancellationException",
        "tela: import CancellationException",
    )

    # A tela de manga vira um caso da tela comum; entra a de anime.
    texto = aplicar(
        texto,
        """@Composable
fun SourcePreferencesScreen(sourceId: Long) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current

    // The preferences are made anew after a configuration change, so an open dialog is restored by key
    var savedDialogKey by rememberSaveable { mutableStateOf<String?>(null) }

    val screen by produceState<ExtensionPreferenceScreen?>(initialValue = null) {
        val source = context.appGraph.sourceManager.getOrStub(sourceId)
        // Reading a value loads the file, which shouldn't happen on the main thread
        val sourcePreferences = (source as? ConfigurableSource)?.let {
            withContext(Dispatchers.IO) { it.sourcePreferences().apply { all } }
        }
        value = ExtensionPreferenceScreen(context, source, sourcePreferences, savedDialogKey)
    }

    val preferenceScreen = screen
    if (preferenceScreen == null) {
        LoadingScreen()
        return
    }
""",
        """@Composable
fun SourcePreferencesScreen(sourceId: Long) {
    val context = LocalContext.current
    ExtensionPreferencesContent { savedDialogKey ->
        val source = context.appGraph.sourceManager.getOrStub(sourceId)
        // Reading a value loads the file, which shouldn't happen on the main thread
        val sourcePreferences = (source as? ConfigurableSource)?.let {
            withContext(Dispatchers.IO) { it.sourcePreferences().apply { all } }
        }
        ExtensionPreferenceScreen(
            context = context,
            title = source.displayName,
            sourcePreferences = sourcePreferences,
            dialogKey = savedDialogKey,
            setup = { screen -> (source as? ConfigurableSource)?.setupPreferenceScreen(screen) },
        )
    }
}

/**
 * INKVERSE: configurações de uma fonte de anime, na mesma tela das
 * fontes de mangá. As preferências vão pro arquivo que a própria
 * extensão lê ([ConfigurableAnimeSource.getSourcePreferences], que
 * por padrão é o `source_<id>` da API de anime).
 */
@Composable
fun AnimeSourcePreferencesScreen(sourceId: Long) {
    val context = LocalContext.current
    ExtensionPreferencesContent { savedDialogKey ->
        if (AnimeFontes.fonte(sourceId) == null) {
            AnimeFontes.carregar(context)
        }
        val carregada = AnimeFontes.fonte(sourceId)
            ?: throw IllegalStateException("Fonte de anime não carregada.")
        val fonte = carregada.fonte as? ConfigurableAnimeSource
            ?: throw IllegalStateException("Esta fonte não tem configurações próprias.")
        // Reading a value loads the file, which shouldn't happen on the main thread
        val sourcePreferences = withContext(Dispatchers.IO) {
            fonte.getSourcePreferences().apply { all }
        }
        ExtensionPreferenceScreen(
            context = context,
            title = carregada.nome,
            sourcePreferences = sourcePreferences,
            dialogKey = savedDialogKey,
            setup = { screen -> fonte.setupPreferenceScreen(screen) },
        )
    }
}

/**
 * Monta a tela de preferências de uma extensão (mangá ou anime).
 * Se a extensão der erro ao montar as próprias configurações, a
 * pessoa vê um aviso em português em vez de o app fechar.
 */
@Composable
private fun ExtensionPreferencesContent(
    load: suspend (savedDialogKey: String?) -> ExtensionPreferenceScreen,
) {
    val navigator = LocalNavigator.current

    // The preferences are made anew after a configuration change, so an open dialog is restored by key
    var savedDialogKey by rememberSaveable { mutableStateOf<String?>(null) }

    val result by produceState<Result<ExtensionPreferenceScreen>?>(initialValue = null) {
        value = try {
            Result.success(load(savedDialogKey))
        } catch (e: CancellationException) {
            throw e
        } catch (e: Throwable) {
            Result.failure(e)
        }
    }

    val loaded = result
    if (loaded == null) {
        LoadingScreen()
        return
    }

    val preferenceScreen = loaded.getOrNull()
    if (preferenceScreen == null) {
        Scaffold(
            topBar = {
                AppBar(
                    title = "Configurações da fonte",
                    navigateUp = navigator::pop,
                    scrollBehavior = it,
                )
            },
        ) { contentPadding ->
            Text(
                text = "Não consegui abrir as configurações desta fonte. " +
                    "A extensão deu erro ao montar a tela. Tente atualizar " +
                    "a extensão e abrir de novo.",
                modifier = Modifier
                    .padding(contentPadding)
                    .padding(16.dp),
            )
        }
        return
    }
""",
        "fun AnimeSourcePreferencesScreen",
        "tela: manga e anime na mesma montagem, erro vira aviso",
    )

    # A montagem recebe titulo, arquivo e setup de quem chamou.
    texto = aplicar(
        texto,
        """/**
 * The screen an extension fills in [ConfigurableSource.setupPreferenceScreen]. The [androidx.preference] objects stay
 * the model, so extensions keep the exact behaviour of the library, and are only drawn with Compose.
 */
@Stable
@SuppressLint("RestrictedApi")
private class ExtensionPreferenceScreen(
    context: Context,
    source: Source,
    sourcePreferences: SharedPreferences?,
    dialogKey: String?,
) {
    val title = source.displayName

    // Bumped on every change the library would rebind a preference's view for""",
        """/**
 * The screen an extension fills in `setupPreferenceScreen` (manga or anime). The [androidx.preference] objects stay
 * the model, so extensions keep the exact behaviour of the library, and are only drawn with Compose.
 */
@Stable
@SuppressLint("RestrictedApi")
private class ExtensionPreferenceScreen(
    context: Context,
    val title: String,
    sourcePreferences: SharedPreferences?,
    dialogKey: String?,
    setup: (PreferenceScreen) -> Unit,
) {
    // Bumped on every change the library would rebind a preference's view for""",
        "setup: (PreferenceScreen) -> Unit",
        "tela: montagem generalizada",
    )
    texto = aplicar(
        texto,
        "        (source as? ConfigurableSource)?.setupPreferenceScreen(screen)\n",
        "        setup(screen)\n",
        "        setup(screen)\n",
        "tela: setup de quem chamou",
    )

    PREFS.write_text(texto, encoding="utf-8")
    print("SourcePreferencesScreen.kt: tela de anime pronta.")


def corrigir_rota() -> None:
    texto = ROTAS.read_text(encoding="utf-8")
    texto = aplicar(
        texto,
        """@Serializable
data class AnimeDetailsRoute(
    val sourceId: Long,
    val animeUrl: String,
) : NavKey
""",
        """@Serializable
data class AnimeDetailsRoute(
    val sourceId: Long,
    val animeUrl: String,
) : NavKey

// INKVERSE: configurações de uma fonte de anime (engrenagem em Fontes).
@Serializable
data class AnimeSourcePreferencesRoute(val sourceId: Long) : NavKey
""",
        "AnimeSourcePreferencesRoute",
        "rota das configuracoes de anime",
    )
    ROTAS.write_text(texto, encoding="utf-8")
    print("AppRoutes.kt: rota pronta.")


def corrigir_grafo() -> None:
    texto = GRAFO.read_text(encoding="utf-8")
    texto = aplicar(
        texto,
        "import eu.kanade.tachiyomi.ui.browse.extension.details.ExtensionDetailsScreen\n",
        "import eu.kanade.tachiyomi.ui.browse.extension.details.AnimeSourcePreferencesScreen\n"
        "import eu.kanade.tachiyomi.ui.browse.extension.details.ExtensionDetailsScreen\n",
        "import eu.kanade.tachiyomi.ui.browse.extension.details.AnimeSourcePreferencesScreen",
        "grafo: import da tela de anime",
    )
    texto = aplicar(
        texto,
        """    entry<AnimeDetailsRoute> { route ->
        AnimeDetailsScreen(route.sourceId, route.animeUrl)
    }
""",
        """    entry<AnimeDetailsRoute> { route ->
        AnimeDetailsScreen(route.sourceId, route.animeUrl)
    }
    entry<AnimeSourcePreferencesRoute> { route ->
        AnimeSourcePreferencesScreen(route.sourceId)
    }
""",
        "entry<AnimeSourcePreferencesRoute>",
        "grafo: entrada das configuracoes de anime",
    )
    GRAFO.write_text(texto, encoding="utf-8")
    print("AppNavGraph.kt: entrada pronta.")


def corrigir_aba_anime() -> None:
    texto = ANIME_TAB.read_text(encoding="utf-8")

    # Imports: fonte configuravel, rota e engrenagem.
    texto = aplicar(
        texto,
        "import eu.kanade.presentation.components.TabContent\n",
        "import eu.kanade.presentation.components.TabContent\n"
        "import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource\n",
        "import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource",
        "aba: import ConfigurableAnimeSource",
    )
    texto = aplicar(
        texto,
        "import mihon.core.navigation.AnimeSourceRoute\n",
        "import mihon.core.navigation.AnimeSourcePreferencesRoute\n"
        "import mihon.core.navigation.AnimeSourceRoute\n",
        "import mihon.core.navigation.AnimeSourcePreferencesRoute",
        "aba: import da rota",
    )
    texto = aplicar(
        texto,
        "import mihon.icons.materialsymbols.rounded.Search\n",
        "import mihon.icons.materialsymbols.rounded.Search\n"
        "import mihon.icons.materialsymbols.rounded.Settings\n",
        "import mihon.icons.materialsymbols.rounded.Settings",
        "aba: import da engrenagem",
    )

    # % invalido no link colado nao fecha o app.
    texto = aplicar(
        texto,
        """    if (!url.startsWith("http") && url.contains(marcador)) {
        url = URLDecoder.decode(url.substringAfter(marcador).substringBefore("&"), "UTF-8").trim()
    }""",
        """    if (!url.startsWith("http") && url.contains(marcador)) {
        val codificada = url.substringAfter(marcador).substringBefore("&")
        // % inválido no link colado não pode fechar o app: usa como veio,
        // e a validação de https logo abaixo recusa se não for endereço.
        url = runCatching { URLDecoder.decode(codificada, "UTF-8") }
            .getOrDefault(codificada)
            .trim()
    }""",
        "runCatching { URLDecoder.decode(codificada",
        "aba: decode sem crash",
    )

    # Ler indice: exige https e confere o codigo HTTP.
    texto = aplicar(
        texto,
        """private fun baixarTexto(url: String): String {
    val conexao = URL(url).openConnection() as HttpURLConnection
    conexao.connectTimeout = 15000
    conexao.readTimeout = 30000
    conexao.instanceFollowRedirects = true
    conexao.setRequestProperty("User-Agent", "INKVERSE")
    return conexao.inputStream.bufferedReader().use { it.readText() }
}""",
        """private fun baixarTexto(url: String): String {
    require(url.startsWith("https://")) {
        "Endereço sem https recusado por segurança: " + url
    }
    val conexao = URL(url).openConnection() as HttpURLConnection
    conexao.connectTimeout = 15000
    conexao.readTimeout = 30000
    conexao.instanceFollowRedirects = true
    conexao.setRequestProperty("User-Agent", "INKVERSE")
    val codigo = conexao.responseCode
    if (codigo !in 200..299) {
        // O código vai na mensagem pra tela dizer o motivo (ex.: 404).
        throw java.io.IOException("HTTP " + codigo + " ao ler " + url)
    }
    if (conexao.url.protocol != "https") {
        throw java.io.IOException("A leitura saiu do https e foi cancelada por segurança.")
    }
    return conexao.inputStream.bufferedReader().use { it.readText() }
}""",
        'require(url.startsWith("https://")) {\n        "Endereço sem https recusado',
        "aba: indice exige https e confere HTTP",
    )

    # Baixar APK: exige https, confere o codigo e nao aceita sair do https.
    texto = aplicar(
        texto,
        """private fun baixarEInstalar(context: Context, extensao: ExtensaoAnime) {
    val pasta = File(context.cacheDir, "anime-extensions").apply { mkdirs() }
    val arquivo = File(pasta, File(extensao.apk).name)
    val conexao = URL(extensao.apkUrl).openConnection() as HttpURLConnection
    conexao.connectTimeout = 15000
    conexao.readTimeout = 60000
    conexao.instanceFollowRedirects = true
    conexao.setRequestProperty("User-Agent", "INKVERSE")
    conexao.inputStream.use { entrada ->""",
        """private fun baixarEInstalar(context: Context, extensao: ExtensaoAnime) {
    require(extensao.apkUrl.startsWith("https://")) {
        "Este repositório não usa https, então não vou baixar a extensão dele."
    }
    val pasta = File(context.cacheDir, "anime-extensions").apply { mkdirs() }
    val arquivo = File(pasta, File(extensao.apk).name)
    val conexao = URL(extensao.apkUrl).openConnection() as HttpURLConnection
    conexao.connectTimeout = 15000
    conexao.readTimeout = 60000
    conexao.instanceFollowRedirects = true
    conexao.setRequestProperty("User-Agent", "INKVERSE")
    val codigo = conexao.responseCode
    if (codigo !in 200..299) {
        throw java.io.IOException(
            "O repositório respondeu HTTP " + codigo + " ao baixar " +
                extensao.nome + ". Tente de novo mais tarde.",
        )
    }
    if (conexao.url.protocol != "https") {
        throw java.io.IOException("O download saiu do https e foi cancelado por segurança.")
    }
    conexao.inputStream.use { entrada ->""",
        "require(extensao.apkUrl.startsWith",
        "aba: download exige https e confere HTTP",
    )

    # Falha ao baixar mostra o motivo, nao so "tente de novo".
    texto = aplicar(
        texto,
        """            } catch (e: Exception) {
                erro = "Falha ao baixar " + extensao.nome + ". Tente de novo."
            }""",
        """            } catch (e: Exception) {
                erro = e.message?.takeIf { it.isNotBlank() }
                    ?: "Falha ao baixar " + extensao.nome + ". Tente de novo."
            }""",
        "erro = e.message?.takeIf { it.isNotBlank() }",
        "aba: motivo da falha ao baixar",
    )

    # Cadastro: so https, e avisa quem chamou quando da certo.
    texto = aplicar(
        texto,
        "    fun adicionarRepositorio(context: Context, escopo: CoroutineScope, entrada: String) {\n",
        """    fun adicionarRepositorio(
        context: Context,
        escopo: CoroutineScope,
        entrada: String,
        aoCadastrar: () -> Unit = {},
    ) {
""",
        "aoCadastrar: () -> Unit = {}",
        "aba: callback de cadastro certo",
    )
    texto = aplicar(
        texto,
        """        if (!indiceUrl.startsWith("http")) {
            mensagemRepositorio = "Endereço inválido. Cole o endereço do índice do " +
                "repositório, terminando em index.min.json."
            return
        }""",
        """        if (!indiceUrl.startsWith("https://")) {
            mensagemRepositorio = "Endereço inválido. Use o endereço https do " +
                "índice do repositório, terminando em index.min.json. " +
                "Repositório sem https não é aceito por segurança."
            return
        }""",
        'if (!indiceUrl.startsWith("https://"))',
        "aba: cadastro exige https",
    )
    texto = aplicar(
        texto,
        """                    mensagemRepositorio = "Repositório " + repositorio.nome +
                        " cadastrado, com " + quantidade.toString() + " extensões."
                    atualizar(context, escopo)""",
        """                    mensagemRepositorio = "Repositório " + repositorio.nome +
                        " cadastrado, com " + quantidade.toString() + " extensões."
                    aoCadastrar()
                    atualizar(context, escopo)""",
        "                    aoCadastrar()\n",
        "aba: avisa quando cadastra",
    )
    texto = aplicar(
        texto,
        """                    onClick = {
                        estado.adicionarRepositorio(context, escopo, entrada)
                        entrada = ""
                    },""",
        """                    onClick = {
                        // Só limpa o campo se cadastrar de verdade: se a
                        // validação falhar, o endereço fica pra corrigir.
                        estado.adicionarRepositorio(context, escopo, entrada) {
                            entrada = ""
                        }
                    },""",
        "Só limpa o campo se cadastrar de verdade",
        "aba: campo so limpa no sucesso",
    )

    # Engrenagem: so fonte carregada e configuravel.
    texto = aplicar(
        texto,
        """    // Fase 2b: id da fonte carregada (null = extensao com erro).
    val fonteId: Long? = null,
    val erro: String? = null,
) {""",
        """    // Fase 2b: id da fonte carregada (null = extensao com erro).
    val fonteId: Long? = null,
    val erro: String? = null,
    // Engrenagem só aparece se a fonte tiver configurações próprias.
    val configuravel: Boolean = false,
) {""",
        "val configuravel: Boolean = false",
        "aba: fonte sabe se e configuravel",
    )
    texto = aplicar(
        texto,
        """                iconeUrl = doCatalogo?.iconeUrl,
                fonteId = carregada.id,
            )""",
        """                iconeUrl = doCatalogo?.iconeUrl,
                fonteId = carregada.id,
                configuravel = carregada.fonte is ConfigurableAnimeSource,
            )""",
        "configuravel = carregada.fonte is ConfigurableAnimeSource",
        "aba: marca a fonte configuravel",
    )
    texto = aplicar(
        texto,
        """@Composable
private fun ItemFonteAnime(
    fonte: FonteAnime,
    fixada: Boolean,
    onFixar: () -> Unit,
    onClick: () -> Unit = {},
    onRecentes: () -> Unit = {},
) {
    Surface(""",
        """@Composable
private fun ItemFonteAnime(
    fonte: FonteAnime,
    fixada: Boolean,
    onFixar: () -> Unit,
    onClick: () -> Unit = {},
    onRecentes: () -> Unit = {},
) {
    val navigator = LocalNavigator.current
    Surface(""",
        "private fun ItemFonteAnime(\n    fonte: FonteAnime,\n    fixada: Boolean,\n"
        "    onFixar: () -> Unit,\n    onClick: () -> Unit = {},\n"
        "    onRecentes: () -> Unit = {},\n) {\n    val navigator = LocalNavigator.current",
        "aba: cartao conhece a navegacao",
    )
    texto = aplicar(
        texto,
        """            if (fonte.erro == null) {
                TextButton(onClick = onRecentes) {
                    Text("Recentes")
                }
            }
            IconButton(onClick = onFixar) {""",
        """            if (fonte.erro == null) {
                TextButton(onClick = onRecentes) {
                    Text("Recentes")
                }
            }
            if (fonte.configuravel) {
                IconButton(
                    onClick = {
                        fonte.fonteId?.let { id ->
                            navigator.push(AnimeSourcePreferencesRoute(id))
                        }
                    },
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Settings,
                        contentDescription = "Configurações da fonte",
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            IconButton(onClick = onFixar) {""",
        "MaterialSymbols.Rounded.Settings",
        "aba: engrenagem no cartao da fonte",
    )

    ANIME_TAB.write_text(texto, encoding="utf-8")
    print("AnimeBrowseTab.kt: engrenagem e correcoes prontas.")


def main() -> int:
    for alvo in (PREFS, ANIME_TAB, ROTAS, GRAFO):
        if not alvo.exists():
            print(f"ERRO: {alvo} nao encontrado (rode na raiz do repo).")
            return 1
    corrigir_tela_preferencias()
    corrigir_rota()
    corrigir_grafo()
    corrigir_aba_anime()
    print("Configuracoes da extensao de anime prontas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
