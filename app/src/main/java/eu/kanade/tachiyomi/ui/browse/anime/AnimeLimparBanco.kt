package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Checkbox
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import app.cash.sqldelight.async.coroutines.awaitAsList
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.components.AppBarActions
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.FlipToBack
import mihon.icons.materialsymbols.rounded.SelectAll
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.LazyColumnWithAction
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.pluralStringResource
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.screens.EmptyScreen
import tachiyomi.presentation.core.screens.LoadingScreen
import tachiyomi.presentation.core.util.selectedBackground

// INKVERSE pacote 208 (paridade manga x anime, leva
// final): limpar banco de anime igual ao do manga,
// com contagem previa por fonte e confirmacao antes
// de apagar. So sai anime fora da biblioteca sem
// historico, progresso, categoria, pasta, assistir
// depois, anotacao, capa personalizada, download ou
// vinculo de monitoramento. Nada e apagado sozinho.

private data class FonteLimparBancoAnime(
    val fonteId: Long,
    val nome: String?,
    val ids: List<Long>,
)

@Composable
fun AnimeLimparBanco(
    midia: Int,
    onMudarMidia: (Int) -> Unit,
    onVoltar: () -> Unit,
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var carregando by remember { mutableStateOf(true) }
    var fontes by remember {
        mutableStateOf<List<FonteLimparBancoAnime>>(emptyList())
    }
    var selecao by remember { mutableStateOf<Set<Long>>(emptySet()) }
    var confirmar by remember { mutableStateOf(false) }
    var apagando by remember { mutableStateOf(false) }
    val nomeNaoInstalada = stringResource(
        MR.strings.ink_fonte_nao_instalada,
    )

    suspend fun carregar(): List<FonteLimparBancoAnime> {
        return withContext(Dispatchers.IO) {
            AnimeFontes.carregar(context)
            val nomes = AnimeFontes.fontes
                .associate { it.id to it.nome }
            // Download (fila ou baixado) preserva o anime.
            AnimeDownloads.inicializar(context)
            val idsComDownload = AnimeDownloads.itens.value
                .map { it.animeId }
                .toSet()
            // Vinculo de monitoramento tambem preserva.
            val paresComVinculo = context
                .getSharedPreferences(
                    "inkverse_monitoramento",
                    Context.MODE_PRIVATE,
                )
                .all.keys
                .mapNotNull { chave ->
                    if (!chave.startsWith("vinculo:") ||
                        chave.endsWith(":titulo")
                    ) {
                        return@mapNotNull null
                    }
                    val resto = chave.removePrefix("vinculo:")
                    val fonteEUrl = resto.substringAfter(":", "")
                    val fonteId = fonteEUrl
                        .substringBefore("|")
                        .toLongOrNull()
                        ?: return@mapNotNull null
                    fonteId to fonteEUrl.substringAfter("|", "")
                }
                .toSet()
            val candidatos = context.applicationContext
                .appGraph.database.animeQueries
                .getAnimeLimparBancoCandidatos()
                .awaitAsList()
                .filter { candidato ->
                    candidato.id !in idsComDownload &&
                        (candidato.source_id to candidato.url) !in
                        paresComVinculo
                }
            candidatos
                .groupBy { it.source_id }
                .map { (fonteId, lista) ->
                    FonteLimparBancoAnime(
                        fonteId = fonteId,
                        nome = nomes[fonteId],
                        ids = lista.map { it.id },
                    )
                }
                .sortedBy { it.nome ?: nomeNaoInstalada }
        }
    }

    LaunchedEffect(Unit) {
        fontes = carregar()
        carregando = false
    }

    if (confirmar) {
        val total = fontes
            .filter { it.fonteId in selecao }
            .sumOf { it.ids.size }
        AlertDialog(
            title = {
                Text(text = stringResource(MR.strings.are_you_sure))
            },
            text = {
                Column {
                    Text(
                        text = stringResource(
                            MR.strings.ink_limpar_banco_anime_texto,
                            total,
                        ),
                    )
                    Text(
                        text = stringResource(
                            MR.strings.ink_limpar_banco_anime_preserva,
                        ),
                        style = MaterialTheme.typography.bodySmall,
                        modifier = Modifier.padding(top = 8.dp),
                    )
                }
            },
            onDismissRequest = { if (!apagando) confirmar = false },
            confirmButton = {
                TextButton(
                    enabled = !apagando && total > 0,
                    onClick = {
                        scope.launch {
                            apagando = true
                            val ids = fontes
                                .filter { it.fonteId in selecao }
                                .flatMap { it.ids }
                            withContext(Dispatchers.IO) {
                                val queries = context
                                    .applicationContext
                                    .appGraph.database.animeQueries
                                ids.chunked(400).forEach { pedaco ->
                                    queries
                                        .deleteAnimeLimparBancoPorIds(
                                            pedaco,
                                        )
                                }
                            }
                            fontes = carregar()
                            selecao = emptySet()
                            confirmar = false
                            apagando = false
                            context.toast(
                                MR.strings.clear_database_completed,
                            )
                        }
                    },
                ) {
                    Text(text = stringResource(MR.strings.action_ok))
                }
            },
            dismissButton = {
                TextButton(
                    enabled = !apagando,
                    onClick = { confirmar = false },
                ) {
                    Text(
                        text = stringResource(MR.strings.action_cancel),
                    )
                }
            },
        )
    }

    Scaffold(
        topBar = { scrollBehavior ->
            AppBar(
                title = stringResource(MR.strings.pref_clear_database),
                navigateUp = onVoltar,
                actions = {
                    if (fontes.isNotEmpty()) {
                        AppBarActions(
                            actions = listOf(
                                AppBar.Action(
                                    title = stringResource(
                                        MR.strings.action_select_all,
                                    ),
                                    icon = MaterialSymbols.Rounded
                                        .SelectAll,
                                    onClick = {
                                        selecao = fontes
                                            .map { it.fonteId }
                                            .toSet()
                                    },
                                ),
                                AppBar.Action(
                                    title = stringResource(
                                        MR.strings
                                            .action_select_inverse,
                                    ),
                                    icon = MaterialSymbols.Rounded
                                        .FlipToBack,
                                    onClick = {
                                        selecao = fontes
                                            .map { it.fonteId }
                                            .filterNot { it in selecao }
                                            .toSet()
                                    },
                                ),
                            ),
                        )
                    }
                },
                scrollBehavior = scrollBehavior,
            )
        },
    ) { contentPadding ->
        Column(modifier = Modifier.padding(contentPadding)) {
            DivisaoMangasAnimes(
                midia = midia,
                onMudar = onMudarMidia,
            )
            when {
                carregando -> LoadingScreen(
                    modifier = Modifier.weight(1f),
                )
                fontes.isEmpty() -> EmptyScreen(
                    message = stringResource(
                        MR.strings.database_clean,
                    ),
                    modifier = Modifier.weight(1f),
                )
                else -> LazyColumnWithAction(
                    contentPadding = PaddingValues(0.dp),
                    actionLabel = stringResource(
                        MR.strings.action_delete,
                    ),
                    actionEnabled = selecao.isNotEmpty() && !apagando,
                    onClickAction = { confirmar = true },
                    modifier = Modifier.weight(1f),
                ) {
                    items(
                        fontes,
                        key = { it.fonteId },
                    ) { fonte ->
                        val selecionada = fonte.fonteId in selecao
                        Row(
                            modifier = Modifier
                                .selectedBackground(selecionada)
                                .clickable {
                                    selecao = if (selecionada) {
                                        selecao - fonte.fonteId
                                    } else {
                                        selecao + fonte.fonteId
                                    }
                                }
                                .padding(horizontal = 16.dp)
                                .height(56.dp),
                            verticalAlignment = Alignment
                                .CenterVertically,
                        ) {
                            Column(
                                modifier = Modifier
                                    .weight(1f),
                            ) {
                                Text(
                                    text = fonte.nome
                                        ?: nomeNaoInstalada,
                                    style = MaterialTheme.typography
                                        .bodyMedium,
                                )
                                Text(
                                    text = pluralStringResource(
                                        MR.plurals
                                            .ink_limpar_banco_anime_contagem,
                                        fonte.ids.size,
                                        fonte.ids.size,
                                    ),
                                )
                            }
                            Checkbox(
                                checked = selecionada,
                                onCheckedChange = {
                                    selecao = if (selecionada) {
                                        selecao - fonte.fonteId
                                    } else {
                                        selecao + fonte.fonteId
                                    }
                                },
                            )
                        }
                    }
                }
            }
        }
    }
}
