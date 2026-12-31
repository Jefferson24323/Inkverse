package eu.kanade.presentation.more.settings.screen.about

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
    val partes = versao.replace("[^\\d.]".toRegex(), "")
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
                                        .replace(" \u2022 ", "\n- ")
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
