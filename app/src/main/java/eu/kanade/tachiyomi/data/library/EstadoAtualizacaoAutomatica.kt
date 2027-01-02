// INKVERSE pacote 358 (plano 2027, item 1):
// estado da atualizacao automatica pra tela
// de Configuracoes -> Biblioteca mostrar, nos
// dois lados. O agendamento em si continua
// onde estava (LibraryUpdateWorker nos
// mangas, AnimeAtualizacaoAutomatica nos
// animes); aqui so o desfecho de cada rodada
// automatica fica gravado e o estado do
// WorkManager vira uma leitura so.
package eu.kanade.tachiyomi.data.library

import android.content.Context
import androidx.work.WorkInfo
import androidx.work.WorkManager
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

data class EstadoAutomatica(
    val rodando: Boolean = false,
    val agendada: Boolean = false,
    val tentativa: Int = 0,
    val proximaMillis: Long = 0L,
    val ultimoResultado: String = "",
    val ultimaMillis: Long = 0L,
)

object EstadoAtualizacaoAutomatica {

    const val LADO_MANGA = "manga"
    const val LADO_ANIME = "anime"

    const val CONCLUIDA = "concluida"
    const val FALHOU = "falhou"
    const val TENTAR_DE_NOVO = "tentar_de_novo"

    private const val PREFS =
        "inkverse_atualizacao_automatica"

    // Mesmas tags dos trabalhos automaticos:
    // WORK_NAME_AUTO do LibraryUpdateWorker e
    // NOME_TRABALHO do AnimeAtualizacaoAutomatica.
    private fun tag(lado: String): String {
        return if (lado == LADO_ANIME) {
            "inkverse_anime_atualizacao_automatica"
        } else {
            "LibraryUpdate-auto"
        }
    }

    // Desfecho de cada rodada automatica, com o
    // horario. Rodada manual nao chama aqui.
    fun registrar(
        context: Context,
        lado: String,
        resultado: String,
    ) {
        runCatching {
            context.applicationContext
                .getSharedPreferences(
                    PREFS,
                    Context.MODE_PRIVATE,
                )
                .edit()
                .putString(lado + "_resultado", resultado)
                .putLong(
                    lado + "_quando",
                    System.currentTimeMillis(),
                )
                .apply()
        }
    }

    // Estado vivo: rodando, agendada, proxima
    // hora e numero da tentativa vem do
    // WorkManager; o desfecho da ultima rodada
    // vem do gravado acima.
    fun fluxo(
        context: Context,
        lado: String,
    ): Flow<EstadoAutomatica> {
        val app = context.applicationContext
        return WorkManager.getInstance(app)
            .getWorkInfosByTagFlow(tag(lado))
            .map { infos -> montar(app, lado, infos) }
    }

    private fun montar(
        context: Context,
        lado: String,
        infos: List<WorkInfo>,
    ): EstadoAutomatica {
        val rodando = infos.any {
            it.state == WorkInfo.State.RUNNING
        }
        val naFila = infos.filter {
            it.state == WorkInfo.State.ENQUEUED ||
                it.state == WorkInfo.State.BLOCKED
        }
        val proxima = naFila
            .map { it.nextScheduleTimeMillis }
            .filter { it > 0L && it != Long.MAX_VALUE }
            .minOrNull() ?: 0L
        val guardado = context.getSharedPreferences(
            PREFS,
            Context.MODE_PRIVATE,
        )
        return EstadoAutomatica(
            rodando = rodando,
            agendada = naFila.isNotEmpty(),
            tentativa = naFila
                .maxOfOrNull { it.runAttemptCount } ?: 0,
            proximaMillis = proxima,
            ultimoResultado = guardado
                .getString(lado + "_resultado", "") ?: "",
            ultimaMillis = guardado
                .getLong(lado + "_quando", 0L),
        )
    }
}
