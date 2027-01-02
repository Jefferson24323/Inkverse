// INKVERSE pacote 366 (plano 2027): medicoes
// antes/depois antes de otimizar. Registro
// local e leve, so duracoes em milissegundos,
// sem titulo, sem link e sem rede. A primeira
// medicao de cada chave vira o "antes"
// congelado; as ultimas amostras dao a mediana
// de agora. Apagar comeca um antes novo. Nada
// aqui liga trabalho nenhum sozinho: quem mede
// e o uso normal dele, e quem mostra e o
// Diagnostico que ja existia.
package eu.kanade.tachiyomi.data.library

import android.content.Context
import android.os.SystemClock

data class MedicaoDesempenho(
    val chave: String,
    val antesMs: Long,
    val agoraMs: Long,
    val ultimaMs: Long,
    val amostras: Int,
)

object MedicoesDesempenho {

    const val PLAY = "play"
    const val TELA_INICIO = "tela_inicio"
    const val TELA_BIBLIOTECA = "tela_biblioteca"
    const val TELA_ATUALIZACOES = "tela_atualizacoes"
    const val TELA_HISTORICO = "tela_historico"
    const val TELA_NAVEGAR = "tela_navegar"
    const val TELA_MAIS = "tela_mais"
    const val ATUALIZACAO_MANGA = "atualizacao_manga"
    const val ATUALIZACAO_ANIME = "atualizacao_anime"

    private const val PREFS = "inkverse_medicoes"
    private const val MAX_AMOSTRAS = 20
    private const val MAX_DURACAO_MS = 2 * 60 * 60 * 1000L

    private val CHAVES = listOf(
        PLAY,
        TELA_INICIO,
        TELA_BIBLIOTECA,
        TELA_ATUALIZACOES,
        TELA_HISTORICO,
        TELA_NAVEGAR,
        TELA_MAIS,
        ATUALIZACAO_MANGA,
        ATUALIZACAO_ANIME,
    )

    private val inicios = mutableMapOf<String, Long>()

    @Synchronized
    fun marcarInicio(chave: String) {
        inicios[chave] = SystemClock.elapsedRealtime()
    }

    @Synchronized
    fun concluir(context: Context, chave: String) {
        val inicio = inicios.remove(chave) ?: return
        registrar(
            context,
            chave,
            SystemClock.elapsedRealtime() - inicio,
        )
    }

    fun registrar(
        context: Context,
        chave: String,
        duracaoMs: Long,
    ) {
        if (duracaoMs <= 0 || duracaoMs > MAX_DURACAO_MS) {
            return
        }
        runCatching {
            val prefs = context.applicationContext
                .getSharedPreferences(
                    PREFS,
                    Context.MODE_PRIVATE,
                )
            val amostras = (
                prefs.getString(
                    chave + "_amostras",
                    "",
                ) ?: ""
                )
                .split(",")
                .mapNotNull { it.toLongOrNull() }
                .plus(duracaoMs)
                .takeLast(MAX_AMOSTRAS)
            val editor = prefs.edit()
                .putString(
                    chave + "_amostras",
                    amostras.joinToString(","),
                )
                .putLong(chave + "_ultima", duracaoMs)
                .putLong(
                    chave + "_quando",
                    System.currentTimeMillis(),
                )
            if (!prefs.contains(chave + "_antes")) {
                editor.putLong(chave + "_antes", duracaoMs)
            }
            editor.apply()
        }
    }

    fun ler(context: Context): List<MedicaoDesempenho> {
        return runCatching {
            val prefs = context.applicationContext
                .getSharedPreferences(
                    PREFS,
                    Context.MODE_PRIVATE,
                )
            CHAVES.mapNotNull { chave ->
                val amostras = (
                    prefs.getString(
                        chave + "_amostras",
                        "",
                    ) ?: ""
                    )
                    .split(",")
                    .mapNotNull { it.toLongOrNull() }
                if (amostras.isEmpty()) {
                    null
                } else {
                    MedicaoDesempenho(
                        chave = chave,
                        antesMs = prefs.getLong(
                            chave + "_antes",
                            amostras.first(),
                        ),
                        agoraMs = mediana(amostras),
                        ultimaMs = prefs.getLong(
                            chave + "_ultima",
                            amostras.last(),
                        ),
                        amostras = amostras.size,
                    )
                }
            }
        }.getOrDefault(emptyList())
    }

    fun apagar(context: Context) {
        runCatching {
            context.applicationContext
                .getSharedPreferences(
                    PREFS,
                    Context.MODE_PRIVATE,
                )
                .edit()
                .clear()
                .apply()
        }
    }

    private fun mediana(amostras: List<Long>): Long {
        val ordenadas = amostras.sorted()
        val meio = ordenadas.size / 2
        return if (ordenadas.size % 2 == 1) {
            ordenadas[meio]
        } else {
            (ordenadas[meio - 1] + ordenadas[meio]) / 2
        }
    }
}
