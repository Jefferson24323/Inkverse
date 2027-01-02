package eu.kanade.tachiyomi.ui.more

import android.content.ClipData
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.provider.Settings
import androidx.compose.runtime.Immutable
import androidx.core.net.toUri
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.Assisted
import dev.zacsweers.metro.AssistedFactory
import dev.zacsweers.metro.AssistedInject
import dev.zacsweers.metro.ContributesIntoMap
import dev.zacsweers.metrox.viewmodel.ManualViewModelAssistedFactory
import dev.zacsweers.metrox.viewmodel.ManualViewModelAssistedFactoryKey
import eu.kanade.domain.base.BasePreferences
import eu.kanade.tachiyomi.extension.util.ExtensionInstaller
import eu.kanade.tachiyomi.network.GET
import eu.kanade.tachiyomi.network.NetworkHelper
import eu.kanade.tachiyomi.network.ProgressListener
import eu.kanade.tachiyomi.network.awaitSuccess
import eu.kanade.tachiyomi.network.newCachelessCallWithProgress
import eu.kanade.tachiyomi.util.storage.getUriCompat
import eu.kanade.tachiyomi.util.storage.saveTo
import eu.kanade.tachiyomi.util.system.startActivityOrToast
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import logcat.LogPriority
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.core.common.util.system.logcat
import tachiyomi.i18n.MR
import java.io.File
import java.security.MessageDigest

@AssistedInject
class NewUpdateScreenModel(
    @Assisted changelogInfo: String,
    @Assisted private val downloadLink: String,
    @Assisted private val sha256: String,
    private val context: Context,
    private val network: NetworkHelper,
    private val preferences: BasePreferences,
) : ViewModel() {

    val state: StateFlow<NewUpdateScreenModel.State>
        field = MutableStateFlow<NewUpdateScreenModel.State>(State(changelogInfo = changelogInfo))

    @AssistedFactory
    @ManualViewModelAssistedFactoryKey
    @ContributesIntoMap(AppScope::class)
    interface Factory : ManualViewModelAssistedFactory {
        fun create(
            changelogInfo: String,
            downloadLink: String,
            sha256: String,
        ): NewUpdateScreenModel
    }

    private val apkFile: File
        get() {
            // INKVERSE pacote 245 (Etapa 11): subpasta propria,
            // unico caminho do cache externo no FileProvider.
            val pasta = File(context.externalCacheDir, "compartilhado")
            pasta.mkdirs()
            return File(pasta, "update.apk")
        }

    private var downloadJob: Job? = null

    // INKVERSE (Etapa 10): nada baixa ao abrir a tela; o download
    // so comeca no toque de aceitar, depois de ver os detalhes.

    fun startDownload() {
        if (downloadJob?.isActive == true) return

        downloadJob = viewModelScope.launch {
            state.update { it.copy(downloadProgress = 0, stage = Stage.Downloading) }
            try {
                withContext(Dispatchers.IO) {
                    downloadApk()
                    verificarApkBaixado()
                }
                state.update { it.copy(downloadProgress = 100, stage = Stage.Downloaded) }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                logcat(LogPriority.ERROR, e)
                apkFile.delete()
                state.update { it.copy(stage = Stage.Failed) }
            }
        }
    }

    private suspend fun downloadApk() {
        val progressListener = object : ProgressListener {
            // Progress of the download
            var savedProgress = 0

            // Keep track of the last update sent to avoid updating the state too often.
            var lastTick = 0L

            override fun update(bytesRead: Long, contentLength: Long, done: Boolean) {
                val progress = (100 * (bytesRead.toFloat() / contentLength)).toInt()
                val currentTime = System.currentTimeMillis()
                if (progress > savedProgress && currentTime - 200 > lastTick) {
                    savedProgress = progress
                    lastTick = currentTime
                    state.update { it.copy(downloadProgress = progress) }
                }
            }
        }

        val response = network.client.newCachelessCallWithProgress(GET(downloadLink), progressListener).awaitSuccess()
        response.body.source().saveTo(apkFile)
    }

    // INKVERSE (Etapa 10): integridade antes de oferecer instalar.
    // SHA-256 do GitHub quando disponivel, mesmo pacote e mesma
    // assinatura do app instalado; qualquer divergencia descarta.
    private fun verificarApkBaixado() {
        if (sha256.isNotBlank()) {
            val digest = MessageDigest.getInstance("SHA-256")
            apkFile.inputStream().use { entrada ->
                val buffer = ByteArray(64 * 1024)
                while (true) {
                    val lidos = entrada.read(buffer)
                    if (lidos <= 0) break
                    digest.update(buffer, 0, lidos)
                }
            }
            val calculado = digest.digest().joinToString("") { "%02x".format(it) }
            require(calculado == sha256.lowercase()) { "SHA-256 divergente" }
        }
        val pm = context.packageManager
        val novo = pm.getPackageArchiveInfo(
            apkFile.absolutePath,
            PackageManager.GET_SIGNING_CERTIFICATES,
        ) ?: error("APK ilegivel")
        require(novo.packageName == context.packageName) { "Pacote divergente" }
        // Assinatura via signingInfo existe do Android 9 em diante;
        // antes disso valem pacote, SHA-256 e a tela do instalador.
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.P) return
        fun assinaturas(info: android.content.pm.PackageInfo): Set<String> {
            return info.signingInfo?.apkContentsSigners.orEmpty().map { certificado ->
                MessageDigest.getInstance("SHA-256")
                    .digest(certificado.toByteArray())
                    .joinToString("") { "%02x".format(it) }
            }.toSet()
        }
        val atual = pm.getPackageInfo(
            context.packageName,
            PackageManager.GET_SIGNING_CERTIFICATES,
        )
        val assinaturasNovas = assinaturas(novo)
        require(assinaturasNovas.isNotEmpty() && assinaturasNovas == assinaturas(atual)) {
            "Assinatura divergente"
        }
    }

    fun skipUpdate(versionName: String) {
        downloadJob?.cancel()
        preferences.skippedAppUpdate.set(versionName)
    }

    fun installUpdate() {
        // INKVERSE pacote 331: sem a permissao de instalar
        // apps desconhecidos o instalador nem abre. Avisar
        // em portugues e abrir a tela da permissao na hora,
        // igual a extensao (pacote 255). A instalacao em si
        // continua sempre com a confirmacao do Android.
        if (
            Build.VERSION.SDK_INT >= Build.VERSION_CODES.O &&
            !context.packageManager.canRequestPackageInstalls()
        ) {
            context.toast(
                context.stringResource(MR.strings.ink_atualizacao_permitir_instalar),
            )
            val permissao = Intent(
                Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                "package:${context.packageName}".toUri(),
            ).setFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivityOrToast(permissao)
            return
        }
        val uri = apkFile.getUriCompat(context)
        val intent = Intent(Intent.ACTION_VIEW).apply {
            setDataAndType(uri, ExtensionInstaller.APK_MIME)
            clipData = ClipData.newUri(context.contentResolver, "update", uri)
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_GRANT_READ_URI_PERMISSION
        }
        context.startActivityOrToast(intent)
    }

    @Immutable
    data class State(
        val changelogInfo: String,
        val downloadProgress: Int = 0,
        val stage: Stage = Stage.Available,
    )

    enum class Stage {
        Available,
        Downloading,
        Downloaded,
        Failed,
    }
}
