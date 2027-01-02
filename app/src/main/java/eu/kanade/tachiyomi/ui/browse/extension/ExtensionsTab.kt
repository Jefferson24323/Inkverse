package eu.kanade.tachiyomi.ui.browse.extension

import androidx.activity.compose.BackHandler
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import eu.kanade.presentation.browse.ExtensionScreen
import eu.kanade.presentation.browse.PrivateExtensionUninstallDialog
import eu.kanade.presentation.browse.UnsupportedExtensionDialog
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.components.TabContent
import eu.kanade.tachiyomi.extension.model.Extension
import eu.kanade.tachiyomi.extension.util.ExtensionLoader
import eu.kanade.tachiyomi.util.system.isPackageInstalled
import mihon.core.navigation.ExtensionDetailsRoute
import mihon.core.navigation.ExtensionFilterRoute
import mihon.core.navigation.ExtensionStoresRoute
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.WebViewRoute
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

@Composable
fun extensionsTab(
    extensionsViewModel: ExtensionsViewModel,
): TabContent {
    val navigator = LocalNavigator.current
    val context = LocalContext.current

    val updatesCount by extensionsViewModel.updatesCount.collectAsStateWithLifecycle()
    var privateExtensionToUninstall by remember { mutableStateOf<Extension.Installed?>(null) }
    var extensaoIncompativel by remember {
        mutableStateOf<Extension.Available?>(null)
    }
    val installExtension = { extension: Extension.Available ->
        if (extension.libVersion in ExtensionLoader.SUPPORTED_LIB_VERSIONS) {
            extensionsViewModel.installExtension(extension)
        } else {
            extensaoIncompativel = extension
        }
    }

    return TabContent(
        titleRes = MR.strings.label_extensions,
        badgeNumber = updatesCount.takeIf { it > 0 },
        searchEnabled = true,
        actions = listOf(
            AppBar.OverflowAction(
                title = stringResource(MR.strings.action_filter),
                onClick = { navigator.push(ExtensionFilterRoute) },
            ),
            AppBar.OverflowAction(
                title = stringResource(MR.strings.extensionStores),
                onClick = { navigator.push(ExtensionStoresRoute) },
            ),
        ),
        content = { contentPadding, _ ->
            val state by extensionsViewModel.state.collectAsStateWithLifecycle()

            BackHandler(enabled = state.searchQuery != null) {
                extensionsViewModel.search(null)
            }

            ExtensionScreen(
                state = state,
                contentPadding = contentPadding,
                searchQuery = state.searchQuery,
                onLongClickItem = { extension ->
                    when (extension) {
                        is Extension.Available -> installExtension(extension)
                        is Extension.Installed -> {
                            if (context.isPackageInstalled(extension.pkgName)) {
                                extensionsViewModel.uninstallExtension(extension)
                            } else {
                                privateExtensionToUninstall = extension
                            }
                        }
                    }
                },
                onClickItemCancel = extensionsViewModel::cancelInstallUpdateExtension,
                onClickUpdateAll = extensionsViewModel::updateAllExtensions,
                onOpenWebView = { extension ->
                    extension.sources.getOrNull(0)?.let {
                        navigator.push(
                            WebViewRoute(
                                url = it.baseUrl,
                                initialTitle = it.name,
                                sourceId = it.id,
                            ),
                        )
                    }
                },
                onInstallExtension = installExtension,
                onOpenExtension = { navigator.push(ExtensionDetailsRoute(it.pkgName)) },
                onTrustExtension = { extensionsViewModel.trustExtension(it) },
                onUninstallExtension = { extensionsViewModel.uninstallExtension(it) },
                onUpdateExtension = extensionsViewModel::updateExtension,
                onRefresh = extensionsViewModel::findAvailableExtensions,
                onShowHiddenByLanguage = extensionsViewModel::showHiddenByLanguage,
                onShowHiddenByContentWarning = extensionsViewModel::showHiddenByContentWarning,
            )

            privateExtensionToUninstall?.let { extension ->
                PrivateExtensionUninstallDialog(
                    extension = extension,
                    onConfirm = {
                        extensionsViewModel.uninstallExtension(extension)
                    },
                    onDismissRequest = {
                        privateExtensionToUninstall = null
                    },
                )
            }

            extensaoIncompativel?.let { extension ->
                UnsupportedExtensionDialog(
                    extension = extension,
                    onDismissRequest = { extensaoIncompativel = null },
                )
            }

            // INKVERSE pacote 349: erro ao instalar
            // inteiro, com tentar de novo da mesma
            // loja, em vez do aviso cortado.
            state.erroInstalacao?.let { falha ->
                AlertDialog(
                    title = {
                        Text(
                            text = stringResource(
                                MR.strings.ink_extensao_instalar_erro_titulo,
                            ),
                        )
                    },
                    text = {
                        Text(
                            text = stringResource(
                                MR.strings.ink_extensao_instalar_erro_corpo,
                                falha.extension.name,
                                falha.extension.store.name,
                                falha.extension.versionName,
                                falha.message,
                            ),
                        )
                    },
                    confirmButton = {
                        TextButton(
                            onClick = extensionsViewModel::retryInstallError,
                        ) {
                            Text(
                                text = stringResource(MR.strings.action_retry),
                            )
                        }
                    },
                    dismissButton = {
                        TextButton(
                            onClick = extensionsViewModel::dismissInstallError,
                        ) {
                            Text(
                                text = stringResource(MR.strings.action_close),
                            )
                        }
                    },
                    onDismissRequest = extensionsViewModel::dismissInstallError,
                )
            }
        },
    )
}
