package eu.kanade.tachiyomi.util.system

import android.app.ActivityManager
import android.content.Context
import android.os.Build
import androidx.work.CoroutineWorker
import androidx.work.WorkInfo
import androidx.work.WorkManager
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.first
import logcat.LogPriority
import tachiyomi.core.common.util.system.logcat
import kotlin.time.Duration.Companion.seconds

val Context.workManager: WorkManager
    get() = WorkManager.getInstance(this)

suspend fun WorkManager.isRunning(tag: String): Boolean {
    val list = getWorkInfosByTagFlow(tag).first()
    return list.any { it.state == WorkInfo.State.RUNNING }
}

/**
 * Makes this worker run in the context of a foreground service.
 *
 * Note that this function is a no-op if the process is subject to foreground
 * service restrictions.
 *
 * Moving to foreground service context requires the worker to run a bit longer,
 * allowing Service.startForeground() to be called and avoiding system crash.
 */
suspend fun CoroutineWorker.setForegroundSafely() {
    // INKVERSE pacote 260: rodada periodica com o app
    // fechado (atualizacao automatica, backup) roda em
    // processo de segundo plano, e o Android 12+ recusa
    // subir servico em primeiro plano dai
    // (ForegroundServiceStartNotAllowedException, log
    // dele de 2027-01-01 no Xiaomi). Nesse caso nem
    // tenta: a tarefa continua igual, so sem a
    // notificacao de progresso. Processo visivel ou
    // perceptivel (app aberto, download comecado na
    // tela) continua tentando como antes.
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
        processoEmSegundoPlano()
    ) {
        logcat(LogPriority.WARN) {
            "Foreground nao permitido em segundo plano; " +
                "seguindo sem notificacao de progresso"
        }
        return
    }
    try {
        setForeground(getForegroundInfo())
        delay(0.5.seconds)
    } catch (e: CancellationException) {
        throw e
    } catch (e: IllegalStateException) {
        // Inclui ForegroundServiceStartNotAllowedException
        // do Android 12+, que e subclasse desta: recusa
        // nao falha a tarefa, so fica sem foreground.
        logcat(LogPriority.WARN) {
            "Foreground recusado pelo Android; " +
                "seguindo sem notificacao de progresso"
        }
    }
}

// Importancia de servico/cache = processo so existe
// pelo trabalho em segundo plano, sem tela nem
// servico perceptivel segurando o app.
private fun processoEmSegundoPlano(): Boolean {
    val estado = ActivityManager.RunningAppProcessInfo()
    ActivityManager.getMyMemoryState(estado)
    return estado.importance >=
        ActivityManager.RunningAppProcessInfo.IMPORTANCE_SERVICE
}
