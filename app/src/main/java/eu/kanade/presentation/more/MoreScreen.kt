package eu.kanade.presentation.more

import android.content.Intent
import android.widget.Toast
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.material3.HorizontalDivider
import androidx.compose.runtime.Composable
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.unit.dp
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.domain.ui.model.EstiloContainer
import eu.kanade.presentation.more.settings.widget.SwitchPreferenceWidget
import eu.kanade.presentation.more.settings.widget.TextPreferenceWidget
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.LocalEstiloContainerAba
import eu.kanade.tachiyomi.ui.more.DownloadQueueState
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.Help
import mihon.icons.materialsymbols.automirroredrounded.Label
import mihon.icons.materialsymbols.rounded.CloudOff
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.Eyeglasses2
import mihon.icons.materialsymbols.rounded.Info
import mihon.icons.materialsymbols.rounded.QueryStats
import mihon.icons.materialsymbols.rounded.Settings
import mihon.icons.materialsymbols.rounded.Storage
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import mihon.icons.simpleicons.Discord
import mihon.icons.simpleicons.SimpleIcons
import tachiyomi.core.common.Constants
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.ScrollbarLazyColumn
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.pluralStringResource
import tachiyomi.presentation.core.i18n.stringResource

@Composable
fun MoreScreen(
    downloadQueueStateProvider: () -> DownloadQueueState,
    downloadedOnly: Boolean,
    onDownloadedOnlyChange: (Boolean) -> Unit,
    incognitoMode: Boolean,
    onIncognitoModeChange: (Boolean) -> Unit,
    onClickDownloadQueue: () -> Unit,
    onClickAnimeDownloads: () -> Unit,
    onClickMinhasListas: () -> Unit,
    onClickCategories: () -> Unit,
    onClickStats: () -> Unit,
    onClickDataAndStorage: () -> Unit,
    onClickSettings: () -> Unit,
    onClickSupport: () -> Unit,
    onClickAbout: () -> Unit,
) {
    val uriHandler = LocalUriHandler.current
    // INKVERSE pacote 185 (v53): itens da Mais em cartoes
    // neon no layout principal, igual ao conceito.
    // INKVERSE pacote 351: estilo de container
    // da aba Mais, igual ao AniZen: Container
    // poe cartao em qualquer layout e Simples
    // volta pra lista plana sem cartao.
    val estiloContainer = LocalEstiloContainerAba.current
    val principal = estiloContainer ==
        EstiloContainer.CONTAINER ||
        (
            LocalAppLayout.current == AppLayout.INKVERSE &&
                estiloContainer != EstiloContainer.SIMPLES
            )

    Scaffold { contentPadding ->
        ScrollbarLazyColumn(contentPadding = contentPadding) {
            item {
                LogoHeader(
                    iconPadding = PaddingValues(vertical = 32.dp),
                )
            }
            item {
                SwitchPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.label_downloaded_only),
                    subtitle = stringResource(MR.strings.downloaded_only_summary),
                    icon = MaterialSymbols.Rounded.CloudOff,
                    checked = downloadedOnly,
                    onCheckedChanged = onDownloadedOnlyChange,
                )
            }
            item {
                SwitchPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.pref_incognito_mode),
                    subtitle = stringResource(MR.strings.pref_incognito_mode_summary),
                    icon = MaterialSymbols.Rounded.Eyeglasses2,
                    checked = incognitoMode,
                    onCheckedChanged = onIncognitoModeChange,
                )
            }

            item { if (!principal) HorizontalDivider() }

            item {
                val downloadQueueState = downloadQueueStateProvider()
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.label_download_queue),
                    subtitle = when (downloadQueueState) {
                        DownloadQueueState.Stopped -> null
                        is DownloadQueueState.Paused -> {
                            val pending = downloadQueueState.pending
                            if (pending == 0) {
                                stringResource(MR.strings.paused)
                            } else {
                                "${stringResource(MR.strings.paused)} • ${
                                    pluralStringResource(
                                        MR.plurals.download_queue_summary,
                                        count = pending,
                                        pending,
                                    )
                                }"
                            }
                        }
                        is DownloadQueueState.Downloading -> {
                            val pending = downloadQueueState.pending
                            pluralStringResource(MR.plurals.download_queue_summary, count = pending, pending)
                        }
                    },
                    icon = MaterialSymbols.Rounded.Download,
                    onPreferenceClick = onClickDownloadQueue,
                )
            }
            item {
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = "Downloads de anime",
                    subtitle = "Episódios baixados pra assistir offline",
                    icon = MaterialSymbols.Rounded.Download,
                    onPreferenceClick = onClickAnimeDownloads,
                )
            }
            item {
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.ink_minhas_listas),
                    subtitle = stringResource(MR.strings.ink_listas_local),
                    icon = MaterialSymbols.AutoMirroredRounded.Label,
                    onPreferenceClick = onClickMinhasListas,
                )
            }
            item {
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.categories),
                    icon = MaterialSymbols.AutoMirroredRounded.Label,
                    onPreferenceClick = onClickCategories,
                )
            }
            item {
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.label_stats),
                    icon = MaterialSymbols.Rounded.QueryStats,
                    onPreferenceClick = onClickStats,
                )
            }
            item {
                val context = LocalContext.current
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = "Player de vídeo",
                    subtitle = "Assistir vídeo de link ou arquivo",
                    icon = MaterialSymbols.RoundedFilled.PlayArrow,
                    onPreferenceClick = {
                        context.startActivity(
                            Intent(
                                context,
                                eu.kanade.tachiyomi.ui.player.PlayerActivity::class.java,
                            ),
                        )
                    },
                )
            }
            item {
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.label_data_storage),
                    icon = MaterialSymbols.Rounded.Storage,
                    onPreferenceClick = onClickDataAndStorage,
                )
            }

            item { if (!principal) HorizontalDivider() }

            item {
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.label_settings),
                    icon = MaterialSymbols.Rounded.Settings,
                    onPreferenceClick = onClickSettings,
                )
            }
            item {
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.check_for_updates),
                    icon = MaterialSymbols.Rounded.Download,
                    onPreferenceClick = onClickSupport,
                )
            }
            item {
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.pref_category_about),
                    icon = MaterialSymbols.Rounded.Info,
                    onPreferenceClick = onClickAbout,
                )
            }
            item {
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.label_help),
                    icon = MaterialSymbols.AutoMirroredRounded.Help,
                    onPreferenceClick = { uriHandler.openUri(Constants.URL_HELP) },
                )
            }
            item {
                val context = LocalContext.current
                val comunidadeEmBreve =
                    stringResource(MR.strings.ink_comunidade_em_breve)
                TextPreferenceWidget(
                    cartaoNeon = principal,
                    title = stringResource(MR.strings.ink_comunidade),
                    subtitle = if (Constants.URL_COMUNIDADE_DISCORD.isBlank()) {
                        comunidadeEmBreve
                    } else {
                        stringResource(MR.strings.ink_comunidade_resumo)
                    },
                    icon = SimpleIcons.Discord,
                    onPreferenceClick = {
                        if (Constants.URL_COMUNIDADE_DISCORD.isBlank()) {
                            Toast.makeText(
                                context,
                                comunidadeEmBreve,
                                Toast.LENGTH_SHORT,
                            ).show()
                        } else {
                            uriHandler.openUri(
                                Constants.URL_COMUNIDADE_DISCORD,
                            )
                        }
                    },
                )
            }
        }
    }
}
