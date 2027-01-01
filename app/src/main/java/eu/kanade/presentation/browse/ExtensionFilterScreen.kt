package eu.kanade.presentation.browse

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import eu.kanade.presentation.components.AppBar
import eu.kanade.tachiyomi.ui.browse.extension.ExtensionFilterState
import eu.kanade.tachiyomi.util.system.LocaleHelper
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.screens.EmptyScreen

@Composable
fun ExtensionFilterScreen(
    navigateUp: () -> Unit,
    state: ExtensionFilterState.Success,
    onClickToggle: (String) -> Unit,
) {
    Scaffold(
        topBar = { scrollBehavior ->
            AppBar(
                title = stringResource(MR.strings.label_extensions),
                navigateUp = navigateUp,
                scrollBehavior = scrollBehavior,
            )
        },
    ) { contentPadding ->
        if (state.isEmpty) {
            EmptyScreen(
                stringRes = MR.strings.empty_screen,
                modifier = Modifier.padding(contentPadding),
            )
            return@Scaffold
        }
        ExtensionFilterContent(
            contentPadding = contentPadding,
            state = state,
            onClickLang = onClickToggle,
        )
    }
}

@Composable
private fun ExtensionFilterContent(
    contentPadding: PaddingValues,
    state: ExtensionFilterState.Success,
    onClickLang: (String) -> Unit,
) {
    val context = LocalContext.current
    // INKVERSE pacote 296: cada idioma expande
    // mostrando as fontes dele, instaladas
    // marcadas, igual a folha do anime.
    var expandidos by remember {
        mutableStateOf<Set<String>>(emptySet())
    }
    LazyColumn(
        contentPadding = contentPadding,
    ) {
        items(state.languages, key = { it.idioma }) { item ->
            Column(modifier = Modifier.animateItem()) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 4.dp),
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = if (item.idioma.isBlank()) {
                                stringResource(
                                    MR.strings.ink_idioma_da_fonte,
                                )
                            } else {
                                LocaleHelper.getSourceDisplayName(
                                    item.idioma,
                                    context,
                                )
                            },
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        Text(
                            text = stringResource(
                                MR.strings.ink_extensoes_qtd,
                                item.total.toString(),
                            ),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                    TextButton(
                        onClick = {
                            expandidos = if (
                                item.idioma in expandidos
                            ) {
                                expandidos - item.idioma
                            } else {
                                expandidos + item.idioma
                            }
                        },
                    ) {
                        Text(stringResource(MR.strings.ink_fontes))
                    }
                    Switch(
                        checked = item.idioma in state.enabledLanguages,
                        onCheckedChange = { onClickLang(item.idioma) },
                    )
                }
                if (item.idioma in expandidos) {
                    item.fontes.forEach { fonte ->
                        Text(
                            text = fonte.nome + if (fonte.instalada) {
                                " (" + stringResource(
                                    MR.strings.ext_installed,
                                ) + ")"
                            } else {
                                ""
                            },
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                            modifier = Modifier.padding(
                                start = 32.dp,
                                top = 2.dp,
                                bottom = 2.dp,
                            ),
                        )
                    }
                }
            }
        }
    }
}
