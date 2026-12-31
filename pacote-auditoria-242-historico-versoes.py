# Pacote 242 - Etapa 10: historico de versoes dentro do app.
# Lista das releases do GitHub com notas, sem sair pro navegador.
# Sem token/chave no app (API publica), sem instalacao silenciosa.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 241" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 241 ainda nao aplicado; abortando sem escrever.")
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


def novo_arquivo(caminho, conteudo):
    p = raiz / caminho
    if p.exists():
        if p.read_text(encoding="utf-8") == conteudo:
            return
        print(f"Arquivo existente diferente: {caminho}")
        sys.exit(1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


# 1) Rota do historico (ancora com a anotacao acima).
editar(
    "core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt",
    """@Serializable
data object AboutRoute : NavKey
""",
    """@Serializable
data object AboutRoute : NavKey

// INKVERSE pacote 242 (Etapa 10): historico de versoes
// dentro do app, com notas, sem sair pro navegador.
@Serializable
data object HistoricoVersoesRoute : NavKey
""",
)

# 2) Grafo: import na ordem da casa e entrada da tela.
editar(
    "app/src/main/java/mihon/core/navigation/AppNavGraph.kt",
    "import eu.kanade.presentation.more.settings.screen.about.AboutScreen\n"
    "import eu.kanade.presentation.more.settings.screen.about.OpenSourceLicensesScreen\n",
    "import eu.kanade.presentation.more.settings.screen.about.AboutScreen\n"
    "import eu.kanade.presentation.more.settings.screen.about.HistoricoVersoesScreen\n"
    "import eu.kanade.presentation.more.settings.screen.about.OpenSourceLicensesScreen\n",
)
editar(
    "app/src/main/java/mihon/core/navigation/AppNavGraph.kt",
    """    entry<AboutRoute> {
        AboutScreen()
    }
""",
    """    entry<AboutRoute> {
        AboutScreen()
    }
    entry<HistoricoVersoesRoute> {
        HistoricoVersoesScreen()
    }
""",
)

# 3) Sobre: historico e "O que ha de novo" abrem dentro do app.
sobre = "app/src/main/java/eu/kanade/presentation/more/settings/screen/about/AboutScreen.kt"
editar(
    sobre,
    "import mihon.core.navigation.LocalBackButtonVisibility\n",
    "import mihon.core.navigation.HistoricoVersoesRoute\n"
    "import mihon.core.navigation.LocalBackButtonVisibility\n",
)
editar(
    sobre,
    """                    onPreferenceClick = {
                        uriHandler.openUri(
                            "https://github.com/Jefferson24323/Inkverse/releases",
                        )
                    },""",
    """                    onPreferenceClick = { navigator.push(HistoricoVersoesRoute) },""",
)
editar(
    sobre,
    "                        onPreferenceClick = { uriHandler.openUri(RELEASE_URL) },\n",
    "                        onPreferenceClick = { navigator.push(HistoricoVersoesRoute) },\n",
)
editar(
    sobre,
    "import eu.kanade.tachiyomi.data.updater.RELEASE_URL\n",
    "",
)

# 4) Tela do historico: lista publica das releases, notas em
# markdown expansivel, versao antiga mapeada pra sequencia
# 0.6.x e selo na versao instalada. So leitura, sem token.
novo_arquivo(
    "app/src/main/java/eu/kanade/presentation/more/settings/screen/about/HistoricoVersoesScreen.kt",
    '''package eu.kanade.presentation.more.settings.screen.about

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.manga.components.MarkdownRender
import eu.kanade.tachiyomi.BuildConfig
import eu.kanade.tachiyomi.network.GET
import eu.kanade.tachiyomi.network.awaitSuccess
import eu.kanade.tachiyomi.network.parseAs
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import mihon.app.di.appGraph
import mihon.core.navigation.LocalNavigator
import org.intellij.markdown.flavours.gfm.GFMFlavourDescriptor
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.components.material.padding
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE pacote 242 (Etapa 10): historico de versoes dentro
// do app. Le a lista publica de releases do GitHub (sem token
// nem chave), mostra versao, data, canal e notas sem sair pro
// navegador. Numeracao antiga (6.1.4) aparece mapeada pra
// sequencia atual (0.6.4), com a tag original ao lado.

@Serializable
private data class ReleaseHistorico(
    @SerialName("tag_name")
    val tag: String,
    @SerialName("body")
    val notas: String? = null,
    @SerialName("published_at")
    val publicadaEm: String = "",
    @SerialName("prerelease")
    val preRelease: Boolean = false,
    @SerialName("draft")
    val rascunho: Boolean = false,
)

private fun normalizarVersao(versao: String): List<Int> {
    val partes = versao.replace("[^\\\\d.]".toRegex(), "")
        .split(".").mapNotNull { it.toIntOrNull() }
    if (partes.isEmpty()) return emptyList()
    return if (partes[0] == 0) {
        partes
    } else if (partes.size >= 3) {
        listOf(0, partes[0], partes[2])
    } else {
        listOf(0) + partes
    }
}

private fun versaoExibida(tag: String): String {
    val normalizada = normalizarVersao(tag)
    return if (normalizada.isEmpty()) tag else "v" + normalizada.joinToString(".")
}

@Composable
fun HistoricoVersoesScreen() {
    val navigator = LocalNavigator.current
    val context = LocalContext.current
    var carregando by remember { mutableStateOf(true) }
    var erro by remember { mutableStateOf(false) }
    var releases by remember { mutableStateOf<List<ReleaseHistorico>>(emptyList()) }
    var recarregar by remember { mutableStateOf(0) }
    var expandida by remember { mutableStateOf<String?>(null) }
    val versaoInstalada = remember { normalizarVersao(BuildConfig.VERSION_NAME) }
    val flavour = remember { GFMFlavourDescriptor() }

    LaunchedEffect(recarregar) {
        carregando = true
        erro = false
        try {
            val lista = withContext(Dispatchers.IO) {
                val grafo = context.appGraph
                with(grafo.json) {
                    grafo.networkHelper.client
                        .newCall(
                            GET(
                                "https://api.github.com/repos/" +
                                    "Jefferson24323/Inkverse/releases?per_page=30",
                            ),
                        )
                        .awaitSuccess()
                        .parseAs<List<ReleaseHistorico>>()
                }
            }
            releases = lista.filter { !it.rascunho }
            expandida = releases.firstOrNull()?.tag
        } catch (e: CancellationException) {
            throw e
        } catch (_: Exception) {
            erro = true
        } finally {
            carregando = false
        }
    }

    Scaffold(
        topBar = { scrollBehavior ->
            AppBar(
                title = stringResource(MR.strings.ink_historico_versoes),
                navigateUp = navigator::pop,
                scrollBehavior = scrollBehavior,
            )
        },
    ) { contentPadding ->
        when {
            carregando -> {
                Column(
                    modifier = Modifier.fillMaxSize().padding(contentPadding),
                    verticalArrangement = Arrangement.Center,
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    CircularProgressIndicator(modifier = Modifier.size(36.dp))
                    Text(
                        text = stringResource(MR.strings.loading),
                        modifier = Modifier.padding(top = MaterialTheme.padding.medium),
                    )
                }
            }
            erro -> {
                Column(
                    modifier = Modifier.fillMaxSize().padding(contentPadding),
                    verticalArrangement = Arrangement.Center,
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text(text = stringResource(MR.strings.ink_historico_erro))
                    Button(
                        onClick = { recarregar++ },
                        modifier = Modifier.padding(top = MaterialTheme.padding.medium),
                    ) {
                        Text(text = stringResource(MR.strings.action_retry))
                    }
                }
            }
            releases.isEmpty() -> {
                Column(
                    modifier = Modifier.fillMaxSize().padding(contentPadding),
                    verticalArrangement = Arrangement.Center,
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text(text = stringResource(MR.strings.ink_historico_vazio))
                }
            }
            else -> {
                LazyColumn(
                    contentPadding = contentPadding,
                    verticalArrangement = Arrangement.spacedBy(MaterialTheme.padding.small),
                    modifier = Modifier.fillMaxSize()
                        .padding(horizontal = MaterialTheme.padding.medium),
                ) {
                    items(releases, key = { it.tag }) { release ->
                        val exibida = versaoExibida(release.tag)
                        val instalada = normalizarVersao(release.tag) == versaoInstalada
                        val aberta = expandida == release.tag
                        Card(
                            modifier = Modifier.fillMaxWidth().clickable {
                                expandida = if (aberta) null else release.tag
                            },
                        ) {
                            Column(
                                modifier = Modifier.fillMaxWidth()
                                    .padding(MaterialTheme.padding.medium),
                            ) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically,
                                ) {
                                    Text(
                                        text = exibida,
                                        style = MaterialTheme.typography.titleMedium,
                                        fontWeight = FontWeight.Bold,
                                    )
                                    if (instalada) {
                                        Text(
                                            text = stringResource(
                                                MR.strings.ink_historico_instalada,
                                            ),
                                            color = MaterialTheme.colorScheme.primary,
                                            style = MaterialTheme.typography.labelLarge,
                                        )
                                    }
                                }
                                if (exibida != release.tag && exibida != "v" + release.tag) {
                                    Text(
                                        text = stringResource(
                                            MR.strings.ink_historico_publicada_como,
                                            release.tag,
                                        ),
                                        style = MaterialTheme.typography.bodySmall,
                                    )
                                }
                                if (release.publicadaEm.length >= 10) {
                                    Text(
                                        text = stringResource(
                                            MR.strings.ink_atualizacao_data,
                                            release.publicadaEm.substring(0, 10),
                                        ),
                                        style = MaterialTheme.typography.bodySmall,
                                    )
                                }
                                if (release.preRelease) {
                                    Text(
                                        text = stringResource(MR.strings.ink_historico_beta),
                                        style = MaterialTheme.typography.bodySmall,
                                    )
                                }
                                if (aberta) {
                                    val notas = release.notas.orEmpty()
                                        .substringBeforeLast("<!-->")
                                        .replace(" \\u2022 ", "\\n- ")
                                        .trim()
                                    if (notas.isNotBlank()) {
                                        MarkdownRender(
                                            content = notas,
                                            flavour = flavour,
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
''',
)

# 5) Textos nos tres idiomas + subtitulo do Sobre atualizado.
textos = {
    "base": [
        ("ink_historico_erro", "Could not load the version history. Check your connection."),
        ("ink_historico_vazio", "No versions published yet."),
        ("ink_historico_instalada", "Installed"),
        ("ink_historico_publicada_como", "Published as %1$s"),
        ("ink_historico_beta", "Beta channel"),
    ],
    "pt": [
        ("ink_historico_erro", "Não foi possível carregar o histórico. Confira a conexão."),
        ("ink_historico_vazio", "Nenhuma versão publicada ainda."),
        ("ink_historico_instalada", "Instalada"),
        ("ink_historico_publicada_como", "Publicada como %1$s"),
        ("ink_historico_beta", "Canal beta"),
    ],
    "pt-rBR": [
        ("ink_historico_erro", "Não foi possível carregar o histórico. Confira a conexão."),
        ("ink_historico_vazio", "Nenhuma versão publicada ainda."),
        ("ink_historico_instalada", "Instalada"),
        ("ink_historico_publicada_como", "Publicada como %1$s"),
        ("ink_historico_beta", "Canal beta"),
    ],
}
subtitulos = {
    "base": (
        "All INKVERSE releases on GitHub",
        "Versions and release notes inside the app",
    ),
    "pt": (
        "Todas as versões do INKVERSE no GitHub",
        "Versões e notas dentro do app",
    ),
    "pt-rBR": (
        "Todas as versões do INKVERSE no GitHub",
        "Versões e notas dentro do app",
    ),
}
for idioma, itens in textos.items():
    caminho = f"i18n/src/commonMain/moko-resources/{idioma}/strings.xml"
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    antigo_sub, novo_sub = subtitulos[idioma]
    if antigo_sub in texto:
        texto = texto.replace(antigo_sub, novo_sub)
    faltam = [i for i in itens if f'name="{i[0]}"' not in texto]
    if faltam:
        bloco = "".join(
            f'    <string name="{nome}">{valor}</string>\n' for nome, valor in faltam
        )
        if texto.count("</resources>") != 1:
            print(f"strings.xml inesperado: {caminho}")
            sys.exit(1)
        texto = texto.replace("</resources>", bloco + "</resources>")
    p.write_text(texto, encoding="utf-8")

# 6) Documento, changelog e novidades.
novo_arquivo(
    "docs/architecture/ETAPA-10-HISTORICO-242.md",
    """# Etapa 10 — Histórico de versões no app (pacote 242)

Segunda fatia da Etapa 10. O item Histórico de versões em
Configurações → Sobre, que abria a página de releases no
navegador, agora abre uma tela dentro do app, no design atual:
lista das releases públicas do GitHub (até 30), com versão,
data, canal beta quando for pré-release e notas em markdown
expansível ao tocar. A mais recente já abre expandida.

Numeração antiga aparece mapeada para a sequência atual
(6.1.4 vira v0.6.4, com "Publicada como v6.1.4" ao lado) e a
versão instalada ganha o selo Instalada. O item "O que há de
novo" do Sobre também abre essa tela, sem sair do app.

Somente leitura da API pública do GitHub: nenhum token ou
chave no aplicativo, nenhuma instalação silenciosa, assinatura
e applicationId intactos. Sem conexão, a tela mostra o erro
com botão de tentar de novo.

Fila da Etapa 10: última verificação e intervalo configurável
na área de atualizações; checksum publicado ao lado do APK no
pipeline de release (edição manual do workflow pelo
proprietário); validação no aparelho do fluxo completo.
""",
)
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 241\n",
    """## INKVERSE pacote 242

Etapa 10, segunda fatia: historico de versoes dentro do app.
Sobre -> Historico de versoes (e "O que ha de novo") abre tela
propria com a lista das releases publicas do GitHub, notas em
markdown expansivel, data, canal beta, numeracao antiga mapeada
pra sequencia 0.6.x (6.1.4 aparece v0.6.4) e selo na versao
instalada, sem sair pro navegador. Somente leitura da API
publica, sem token/chave no app. Fila no documento da etapa.

## INKVERSE pacote 241
""",
)
editar(
    "NOVIDADES.md",
    "## Português\n",
    """## Português

- O Histórico de versões agora abre dentro do app: dá pra ver todas as versões e as notas de cada uma sem sair pro navegador, com a versão instalada marcada.
""",
)
editar(
    "NOVIDADES.md",
    "## English\n",
    """## English

- The Version history now opens inside the app: see every version and its notes without leaving to the browser, with the installed version marked.
""",
)

print("Pacote 242 aplicado: historico de versoes dentro do app.")
