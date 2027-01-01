package eu.kanade.tachiyomi.extension.util

import android.content.ClipData
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInfo
import android.content.pm.PackageManager
import android.os.Build
import android.provider.Settings
import androidx.core.content.ContextCompat
import androidx.core.content.pm.PackageInfoCompat
import androidx.core.net.toUri
import dev.zacsweers.metro.Inject
import eu.kanade.domain.base.BasePreferences
import eu.kanade.tachiyomi.extension.installer.Installer
import eu.kanade.tachiyomi.extension.model.Extension
import eu.kanade.tachiyomi.extension.model.InstallStep
import eu.kanade.tachiyomi.network.NetworkHelper
import eu.kanade.tachiyomi.network.await
import eu.kanade.tachiyomi.util.storage.getUriCompat
import eu.kanade.tachiyomi.util.system.isPackageInstalled
import eu.kanade.tachiyomi.util.system.startActivityOrToast
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.onCompletion
import kotlinx.coroutines.launch
import kotlinx.coroutines.runInterruptible
import kotlinx.coroutines.withContext
import logcat.LogPriority
import mihon.core.metro.AppCoroutineScope
import okhttp3.OkHttpClient
import okhttp3.Request
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.core.common.util.system.logcat
import tachiyomi.i18n.MR
import java.io.File
import java.util.concurrent.ConcurrentHashMap

/**
 * The installer which installs, updates and uninstalls the extensions.
 *
 * @param context The application context.
 */
@Inject
class ExtensionInstaller(
    @AppCoroutineScope private val scope: CoroutineScope,
    private val context: Context,
    basePreferences: BasePreferences,
    networkHelper: NetworkHelper,
) {

    private val activeJobs = ConcurrentHashMap<String, Job>()
    private val activeSteps = ConcurrentHashMap<Long, MutableStateFlow<InstallStep>>()
    private val extensionInstaller = basePreferences.extensionInstaller

    private val httpClient: OkHttpClient by lazy { networkHelper.client }

    /**
     * Adds the given extension to the downloads queue and returns an observable containing its
     * step in the installation process.
     *
     * @param extension The listing to install, whose apk must be signed with its store's key.
     * @param isUpdateForPrivatelyInstalled If this is an update for a privately installed extension
     */
    fun downloadAndInstall(
        extension: Extension.Available,
        isUpdateForPrivatelyInstalled: Boolean = false,
    ): Flow<InstallStep> {
        val downloadId = extension.pkgName.hashCode().toLong()
        cancelInstall(extension.pkgName)

        val step = MutableStateFlow<InstallStep>(InstallStep.Pending)
        activeSteps[downloadId] = step

        val job = scope.launch {
            // INKVERSE pacote 255: o APK nasce na subpasta
            // propria do cache. Na raiz do cache ele ficou
            // fora do FileProvider estreito do pacote 245 e
            // o instalador nem abria, sem aviso nenhum.
            val pastaExtensoes = File(context.cacheDir, "manga-extensions")
            pastaExtensoes.mkdirs()
            val tmpFile = File(pastaExtensoes, "extension_${extension.pkgName}.apk")
            try {
                // INKVERSE pacote 244 (Etapa 11): APK de extensao
                // de manga so por https, igual ao anime e as lojas
                // do pacote 243. Endereco http pode ser trocado no
                // caminho (MITM) antes da conferencia de assinatura.
                // Extensao ja instalada nao e tocada: so o download
                // novo (instalar ou atualizar) e recusado.
                require(extension.apkUrl.trim().startsWith("https://", ignoreCase = true)) {
                    "Endereço do APK sem https recusado por segurança. " +
                        "Use uma loja de extensões https."
                }
                step.value = InstallStep.Downloading
                val request = Request.Builder().url(extension.apkUrl.trim()).build()
                httpClient.newCall(request).await().use { response ->
                    // Redirecionamento que sai do https tambem
                    // recusa, antes de gravar qualquer byte do APK.
                    require(response.request.url.isHttps) {
                        "O download do APK saiu do https e foi cancelado por segurança."
                    }
                    if (!response.isSuccessful) {
                        throw Exception(
                            context.stringResource(MR.strings.ink_extensao_baixar_erro),
                        )
                    }
                    // Interruptible so cancelInstall stops the body read too
                    runInterruptible {
                        response.body.byteStream().use { input ->
                            tmpFile.outputStream().use { output ->
                                input.copyTo(output)
                            }
                        }
                    }
                }

                // The store's index names the apk, but nothing ties what's served there to the store's key
                val packageInfo = ExtensionLoader.getArchivePackageInfo(context, tmpFile)
                    ?.takeIf { extension.store.signingKey in ExtensionLoader.getSignatures(it).orEmpty() }
                if (packageInfo == null) {
                    tmpFile.delete()
                    throw Exception(
                        context.stringResource(
                            MR.strings.ink_extensao_assinatura_diferente,
                            extension.store.name,
                        ),
                    )
                }

                if (
                    !isUpdateForPrivatelyInstalled &&
                    extensionInstaller.get() != BasePreferences.ExtensionInstaller.PRIVATE
                ) {
                    conferirConflitoInstalado(extension, packageInfo)?.let { motivo ->
                        tmpFile.delete()
                        throw Exception(motivo)
                    }
                }

                ensureActive()
                step.value = InstallStep.Installing
                installApk(downloadId, tmpFile, packageInfo, isUpdateForPrivatelyInstalled)
            } catch (e: Exception) {
                if (e is CancellationException) throw e
                logcat(LogPriority.INFO, e)
                step.value = InstallStep.Error
                // INKVERSE pacote 255: falha nao e mais calada;
                // o motivo aparece na tela (https recusado,
                // assinatura diferente, download ou instalador).
                val motivo = e.message?.takeIf { it.isNotBlank() }
                    ?: context.stringResource(MR.strings.ink_extensao_erro_desconhecido)
                withContext(Dispatchers.Main) {
                    context.toast(
                        context.stringResource(MR.strings.ink_extensao_instalar_erro, motivo),
                    )
                }
            }
        }

        activeJobs[extension.pkgName] = job

        return step.asStateFlow()
            .onCompletion {
                activeJobs.remove(extension.pkgName)
                activeSteps.remove(downloadId)
                job.cancel()
            }
    }

    // INKVERSE pacote 257: o Android recusa atualizar por
    // cima quando a ja instalada tem assinatura de outra
    // loja ou e mais nova que a da loja, e a recusa vinha
    // sem motivo (o aviso mandava conferir a permissao de
    // instalar apps desconhecidos, que ja estava ligada).
    // Conferir antes e dizer o motivo real.
    private fun conferirConflitoInstalado(
        extension: Extension.Available,
        packageInfo: PackageInfo,
    ): String? {
        if (packageInfo.packageName != extension.pkgName) {
            return context.stringResource(MR.strings.ink_extensao_pacote_diferente)
        }
        @Suppress("DEPRECATION")
        val flags = PackageManager.GET_SIGNATURES or
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                PackageManager.GET_SIGNING_CERTIFICATES
            } else {
                0
            }
        val instalado = runCatching {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                context.packageManager.getPackageInfo(
                    packageInfo.packageName,
                    PackageManager.PackageInfoFlags.of(flags.toLong()),
                )
            } else {
                @Suppress("DEPRECATION")
                context.packageManager.getPackageInfo(packageInfo.packageName, flags)
            }
        }.getOrNull() ?: return null
        val assinaturasNovas = ExtensionLoader.getSignatures(packageInfo).orEmpty()
        val assinaturasAtuais = ExtensionLoader.getSignatures(instalado).orEmpty()
        if (assinaturasAtuais.isNotEmpty() && !assinaturasNovas.containsAll(assinaturasAtuais)) {
            return context.stringResource(
                MR.strings.ink_extensao_outra_loja,
                extension.store.name,
            )
        }
        if (
            PackageInfoCompat.getLongVersionCode(packageInfo) <
            PackageInfoCompat.getLongVersionCode(instalado)
        ) {
            return context.stringResource(MR.strings.ink_extensao_versao_antiga)
        }
        return null
    }

    /**
     * Starts an intent to install the extension at the given uri.
     *
     * @param tempFile The file of the extension to install. Delete after use.
     * @param packageInfo The package info already read from [tempFile].
     * @param isUpdateForPrivatelyInstalled If this install is an update for a privately installed extension
     */
    private fun installApk(
        downloadId: Long,
        tempFile: File,
        packageInfo: PackageInfo,
        isUpdateForPrivatelyInstalled: Boolean = false,
    ) {
        if (isUpdateForPrivatelyInstalled) {
            installApkPrivately(downloadId, tempFile, packageInfo)
            return
        }

        val installer = extensionInstaller.get()
        // INKVERSE pacote 255: sem a permissao de instalar
        // apps desconhecidos o instalador nem abre e nada
        // avisava. Agora avisa e abre a tela da permissao.
        if ((
                installer == BasePreferences.ExtensionInstaller.LEGACY ||
                    installer == BasePreferences.ExtensionInstaller.PACKAGEINSTALLER
                ) &&
            Build.VERSION.SDK_INT >= Build.VERSION_CODES.O &&
            !context.packageManager.canRequestPackageInstalls()
        ) {
            scope.launch(Dispatchers.Main) {
                context.toast(MR.strings.ink_extensao_permitir_instalar)
                val permissao = Intent(
                    Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                    "package:${context.packageName}".toUri(),
                ).setFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                context.startActivityOrToast(permissao)
            }
            updateInstallStep(downloadId, InstallStep.Error)
            return
        }

        when (installer) {
            BasePreferences.ExtensionInstaller.LEGACY -> {
                val uri = tempFile.getUriCompat(context)
                val intent = Intent(context, ExtensionInstallActivity::class.java)
                    .setDataAndType(uri, APK_MIME)
                    .putExtra(EXTRA_DOWNLOAD_ID, downloadId)
                    .setFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_GRANT_READ_URI_PERMISSION)
                intent.clipData = ClipData.newUri(context.contentResolver, "extension", uri)

                context.startActivity(intent)
            }

            BasePreferences.ExtensionInstaller.PRIVATE -> {
                installApkPrivately(downloadId, tempFile, packageInfo)
            }

            else -> {
                val intent = ExtensionInstallService.getIntent(
                    context,
                    downloadId,
                    tempFile.getUriCompat(context),
                    installer,
                )
                try {
                    ContextCompat.startForegroundService(context, intent)
                } catch (e: IllegalStateException) {
                    // INKVERSE pacote 260: Android 12+ recusa
                    // servico em primeiro plano com o app em
                    // segundo plano. Motivo claro na tela em
                    // vez da mensagem crua da excecao.
                    logcat(LogPriority.WARN, e) {
                        "Foreground recusado ao instalar extensao"
                    }
                    throw Exception(
                        context.stringResource(
                            MR.strings.ink_extensao_segundo_plano,
                        ),
                    )
                }
            }
        }
    }

    private fun installApkPrivately(downloadId: Long, tempFile: File, packageInfo: PackageInfo) {
        try {
            ExtensionLoader.installPrivateExtensionFile(context, tempFile, packageInfo)
            updateInstallStep(downloadId, InstallStep.Installed)
        } catch (e: Exception) {
            logcat(LogPriority.INFO, e) { "Failed to install extension privately" }
            updateInstallStep(downloadId, InstallStep.Error)
        }

        tempFile.delete()
    }

    /**
     * Cancels extension install and remove from download manager and installer.
     */
    fun cancelInstall(pkgName: String) {
        activeJobs.remove(pkgName)?.cancel()
        Installer.cancelInstallQueue(pkgName.hashCode().toLong())
    }

    /**
     * Starts an intent to uninstall the extension by the given package name.
     *
     * @param pkgName The package name of the extension to uninstall
     */
    fun uninstallApk(pkgName: String) {
        if (context.isPackageInstalled(pkgName)) {
            @Suppress("DEPRECATION")
            val intent = Intent(Intent.ACTION_UNINSTALL_PACKAGE, "package:$pkgName".toUri())
                .setFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivityOrToast(intent)
        } else {
            ExtensionLoader.uninstallPrivateExtension(context, pkgName)
            ExtensionInstallReceiver.notifyRemoved(context, pkgName)
        }
    }

    /**
     * Sets the step of the installation of an extension.
     *
     * @param downloadId The id of the download.
     * @param step New install step.
     */
    fun updateInstallStep(downloadId: Long, step: InstallStep) {
        activeSteps[downloadId]?.let { it.value = step }
    }

    companion object {
        const val APK_MIME = "application/vnd.android.package-archive"
        const val EXTRA_DOWNLOAD_ID = "ExtensionInstaller.extra.DOWNLOAD_ID"
    }
}
