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
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.onCompletion
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.runInterruptible
import logcat.LogPriority
import mihon.core.metro.AppCoroutineScope
import okhttp3.OkHttpClient
import okhttp3.Request
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.core.common.util.system.logcat
import tachiyomi.i18n.MR
import java.io.File
import java.io.IOException
import java.util.concurrent.ConcurrentHashMap

// INKVERSE pacote 349: falha de instalacao com a
// extensao e o motivo inteiro, pra tela mostrar em
// dialogo com tentar de novo em vez do toast que
// cortava a frase. Guarda a listagem pra repetir a
// mesma tentativa, da mesma loja.
data class ExtensionInstallFailure(
    val downloadId: Long,
    val extension: Extension.Available,
    val isUpdateForPrivatelyInstalled: Boolean,
    val message: String,
)

private class FalhaInstalacaoExtensao(message: String) : Exception(message)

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

    // INKVERSE pacote 349: tentativa em andamento por
    // id do instalador, pra recusa que volta do
    // Android tambem virar dialogo com motivo e
    // tentar de novo, e a ultima falha pra tela.
    private val activeAttempts =
        ConcurrentHashMap<Long, ExtensionInstallFailure>()
    private val falhaInstalacao =
        MutableStateFlow<ExtensionInstallFailure?>(null)
    val installFailure: StateFlow<ExtensionInstallFailure?>
        get() = falhaInstalacao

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
        // INKVERSE pacote 349: a identidade e loja +
        // pacote. So o pacote fazia duas copias da
        // mesma extensao, de lojas diferentes,
        // dividirem estado, arquivo e id: tocar numa
        // marcava as duas Pendente e uma cancelava a
        // outra.
        val identidade = chaveInstalacao(extension)
        val downloadId = identidade.hashCode().toLong()
        cancelarChave(identidade)

        val step = MutableStateFlow<InstallStep>(InstallStep.Pending)
        activeSteps[downloadId] = step
        activeAttempts[downloadId] = ExtensionInstallFailure(
            downloadId = downloadId,
            extension = extension,
            isUpdateForPrivatelyInstalled = isUpdateForPrivatelyInstalled,
            message = "",
        )
        if (extension.libVersion !in ExtensionLoader.SUPPORTED_LIB_VERSIONS) {
            registrarFalha(
                downloadId,
                extension,
                isUpdateForPrivatelyInstalled,
                context.stringResource(
                    MR.strings.ink_extensao_lib_incompativel,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                    formatarLib(extension.libVersion),
                    "1.4 / 1.6",
                ),
            )
            step.value = InstallStep.Error
            return step.asStateFlow()
                .onCompletion {
                    activeSteps.remove(downloadId)
                }
        }

        val job = scope.launch {
            // INKVERSE pacote 255: o APK nasce na subpasta
            // propria do cache. Na raiz do cache ele ficou
            // fora do FileProvider estreito do pacote 245 e
            // o instalador nem abria, sem aviso nenhum.
            val pastaExtensoes = File(context.cacheDir, "manga-extensions")
            pastaExtensoes.mkdirs()
            // INKVERSE pacote 349: arquivo proprio de
            // cada loja, sem disputa entre copias.
            val tmpFile = File(
                pastaExtensoes,
                "extension_${extension.pkgName}_" +
                    "${identidade.hashCode().toUInt()}.apk",
            )
            try {
                // INKVERSE pacote 244 (Etapa 11): APK de extensao
                // de manga so por https, igual ao anime e as lojas
                // do pacote 243. Endereco http pode ser trocado no
                // caminho (MITM) antes da conferencia de assinatura.
                // Extensao ja instalada nao e tocada: so o download
                // novo (instalar ou atualizar) e recusado.
                if (!extension.apkUrl.trim().startsWith("https://", ignoreCase = true)) {
                    throw FalhaInstalacaoExtensao(
                        context.stringResource(
                            MR.strings.ink_extensao_https_recusado,
                            extension.name,
                            extension.store.name,
                        ),
                    )
                }
                step.value = InstallStep.Downloading
                val request = Request.Builder().url(extension.apkUrl.trim()).build()
                httpClient.newCall(request).await().use { response ->
                    // Redirecionamento que sai do https tambem
                    // recusa, antes de gravar qualquer byte do APK.
                    if (!response.request.url.isHttps) {
                        throw FalhaInstalacaoExtensao(
                            context.stringResource(
                                MR.strings.ink_extensao_https_saiu,
                                extension.name,
                                extension.store.name,
                            ),
                        )
                    }
                    if (!response.isSuccessful) {
                        throw FalhaInstalacaoExtensao(
                            context.stringResource(
                                MR.strings.ink_extensao_http_erro,
                                extension.name,
                                extension.store.name,
                                extension.versionName,
                                response.code.toString(),
                            ),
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

                // INKVERSE pacote 349: conferir o arquivo
                // baixado separando cada motivo, em vez de
                // arquivo ilegivel e assinatura errada
                // cairem na mesma frase. O indice da loja
                // nomeia o APK, mas nada garante que o
                // servido ali e ele.
                val packageInfo = conferirApkBaixado(extension, tmpFile)

                if (
                    !isUpdateForPrivatelyInstalled &&
                    extensionInstaller.get() != BasePreferences.ExtensionInstaller.PRIVATE
                ) {
                    conferirConflitoInstalado(extension, packageInfo)?.let { motivo ->
                        tmpFile.delete()
                        throw FalhaInstalacaoExtensao(motivo)
                    }
                }

                ensureActive()
                step.value = InstallStep.Installing
                installApk(
                    downloadId,
                    tmpFile,
                    packageInfo,
                    extension,
                    isUpdateForPrivatelyInstalled,
                )
            } catch (e: Exception) {
                if (e is CancellationException) throw e
                logcat(LogPriority.INFO, e)
                // INKVERSE pacote 349: o motivo inteiro
                // fica guardado pra tela mostrar em
                // dialogo com tentar de novo. O toast de
                // antes cortava a frase no meio.
                val motivo = when {
                    e is FalhaInstalacaoExtensao ->
                        e.message?.takeIf { it.isNotBlank() }
                    e is IOException -> context.stringResource(
                        MR.strings.ink_extensao_rede_erro,
                        extension.name,
                        extension.store.name,
                    )
                    else -> e.message?.takeIf { it.isNotBlank() }
                } ?: context.stringResource(
                    MR.strings.ink_extensao_erro_desconhecido,
                )
                registrarFalha(
                    downloadId,
                    extension,
                    isUpdateForPrivatelyInstalled,
                    motivo,
                )
                step.value = InstallStep.Error
            }
        }

        activeJobs[identidade] = job

        return step.asStateFlow()
            .onCompletion {
                activeJobs.remove(identidade)
                activeSteps.remove(downloadId)
                job.cancel()
            }
    }

    // INKVERSE pacote 349: cada motivo do arquivo
    // baixado com nome, loja e versao escolhidos, e
    // no pacote diferente tambem o esperado e o
    // achado, pra dar pra saber se a loja serviu
    // outro arquivo ou se a copia era de outra loja.
    private fun conferirApkBaixado(
        extension: Extension.Available,
        tmpFile: File,
    ): PackageInfo {
        fun falhar(motivo: String): Nothing {
            tmpFile.delete()
            throw FalhaInstalacaoExtensao(motivo)
        }
        if (!tmpFile.isFile || tmpFile.length() == 0L) {
            falhar(
                context.stringResource(
                    MR.strings.ink_extensao_arquivo_invalido,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                ),
            )
        }
        val packageInfo = ExtensionLoader.getArchivePackageInfo(context, tmpFile)
            ?: falhar(
                context.stringResource(
                    MR.strings.ink_extensao_arquivo_invalido,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                ),
            )
        if (packageInfo.packageName != extension.pkgName) {
            falhar(
                context.stringResource(
                    MR.strings.ink_extensao_pacote_diferente,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                    extension.pkgName,
                    packageInfo.packageName,
                ),
            )
        }
        if (!ExtensionLoader.isExtensionPackage(packageInfo)) {
            falhar(
                context.stringResource(
                    MR.strings.ink_extensao_nao_e_extensao,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                ),
            )
        }
        val libVersion = ExtensionLoader.libVersion(packageInfo)
        if (libVersion == null ||
            libVersion !in ExtensionLoader.SUPPORTED_LIB_VERSIONS
        ) {
            falhar(
                context.stringResource(
                    MR.strings.ink_extensao_lib_incompativel,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                    libVersion?.let { formatarLib(it) } ?: "?",
                    "1.4 / 1.6",
                ),
            )
        }
        if (extension.store.signingKey !in
            ExtensionLoader.getSignatures(packageInfo).orEmpty()
        ) {
            falhar(
                context.stringResource(
                    MR.strings.ink_extensao_assinatura_diferente,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                ),
            )
        }
        return packageInfo
    }

    private fun formatarLib(libVersion: Double): String {
        return if (libVersion % 1.0 == 0.0) {
            libVersion.toInt().toString()
        } else {
            libVersion.toString()
        }
    }

    private fun chaveInstalacao(extension: Extension.Available): String {
        return extension.store.indexUrl + "|" + extension.pkgName
    }

    private fun registrarFalha(
        downloadId: Long,
        extension: Extension.Available,
        isUpdateForPrivatelyInstalled: Boolean,
        message: String,
    ) {
        falhaInstalacao.value = ExtensionInstallFailure(
            downloadId = downloadId,
            extension = extension,
            isUpdateForPrivatelyInstalled = isUpdateForPrivatelyInstalled,
            message = message,
        )
    }

    fun clearInstallFailure() {
        falhaInstalacao.value = null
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
                extension.name,
                extension.store.name,
                extension.versionName,
            )
        }
        if (
            PackageInfoCompat.getLongVersionCode(packageInfo) <
            PackageInfoCompat.getLongVersionCode(instalado)
        ) {
            return context.stringResource(
                MR.strings.ink_extensao_versao_antiga,
                extension.name,
                extension.store.name,
                extension.versionName,
                instalado.versionName.orEmpty(),
            )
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
        extension: Extension.Available,
        isUpdateForPrivatelyInstalled: Boolean = false,
    ) {
        if (isUpdateForPrivatelyInstalled) {
            installApkPrivately(
                downloadId,
                tempFile,
                packageInfo,
                extension,
                isUpdateForPrivatelyInstalled,
            )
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
            registrarFalha(
                downloadId,
                extension,
                isUpdateForPrivatelyInstalled,
                context.stringResource(
                    MR.strings.ink_extensao_permitir_instalar,
                ),
            )
            scope.launch(Dispatchers.Main) {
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
                installApkPrivately(
                    downloadId,
                    tempFile,
                    packageInfo,
                    extension,
                    isUpdateForPrivatelyInstalled,
                )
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
                    throw FalhaInstalacaoExtensao(
                        context.stringResource(
                            MR.strings.ink_extensao_segundo_plano,
                        ),
                    )
                }
            }
        }
    }

    private fun installApkPrivately(
        downloadId: Long,
        tempFile: File,
        packageInfo: PackageInfo,
        extension: Extension.Available,
        isUpdateForPrivatelyInstalled: Boolean,
    ) {
        try {
            ExtensionLoader.installPrivateExtensionFile(context, tempFile, packageInfo)
            updateInstallStep(downloadId, InstallStep.Installed)
        } catch (e: Exception) {
            logcat(LogPriority.INFO, e) { "Failed to install extension privately" }
            // INKVERSE pacote 349: instalacao privada que
            // falha tambem diz o motivo e deixa tentar
            // de novo, em vez de so marcar erro.
            registrarFalha(
                downloadId,
                extension,
                isUpdateForPrivatelyInstalled,
                context.stringResource(
                    MR.strings.ink_extensao_privada_erro,
                    extension.name,
                    extension.store.name,
                    extension.versionName,
                ),
            )
            updateInstallStep(downloadId, InstallStep.Error)
        }

        tempFile.delete()
    }

    /**
     * Cancels extension install and remove from download manager and installer.
     */
    fun cancelInstall(extension: Extension.Available) {
        cancelarChave(chaveInstalacao(extension))
    }

    fun cancelInstall(pkgName: String) {
        activeJobs.keys
            .filter { it.endsWith("|" + pkgName) }
            .forEach { cancelarChave(it) }
    }

    private fun cancelarChave(identidade: String) {
        val downloadId = identidade.hashCode().toLong()
        activeAttempts.remove(downloadId)
        falhaInstalacao.update { falha ->
            falha?.takeUnless { it.downloadId == downloadId }
        }
        activeSteps[downloadId]?.value = InstallStep.Idle
        activeJobs.remove(identidade)?.cancel()
        Installer.cancelInstallQueue(downloadId)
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
        when (step) {
            InstallStep.Error -> {
                // INKVERSE pacote 349: recusa que volta do
                // instalador do Android vira o mesmo
                // dialogo com motivo e tentar de novo,
                // sem apagar o motivo especifico que ja
                // foi registrado antes.
                val tentativa = activeAttempts[downloadId]
                if (tentativa != null &&
                    falhaInstalacao.value?.downloadId != downloadId
                ) {
                    registrarFalha(
                        downloadId,
                        tentativa.extension,
                        tentativa.isUpdateForPrivatelyInstalled,
                        context.stringResource(
                            MR.strings.ink_extensao_instalador_recusou,
                        ),
                    )
                }
            }
            InstallStep.Installed, InstallStep.Idle -> {
                activeAttempts.remove(downloadId)
                falhaInstalacao.update { falha ->
                    falha?.takeUnless { it.downloadId == downloadId }
                }
            }
            else -> Unit
        }
    }

    companion object {
        const val APK_MIME = "application/vnd.android.package-archive"
        const val EXTRA_DOWNLOAD_ID = "ExtensionInstaller.extra.DOWNLOAD_ID"
    }
}
