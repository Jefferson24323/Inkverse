package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.TrafficStats
import android.os.Process
import java.util.Calendar

// INKVERSE pacote 162 (item 41 do PDF de sugestoes):
// contador de dados moveis gastos pelo INKVERSE.
// A medicao usa os contadores de trafego do proprio
// Android para o app (TrafficStats, sem permissao
// nova): streaming, downloads de anime e leitura
// entram na mesma conta, porque e o trafego do app
// inteiro. Cada amostra compara o contador atual com
// o da amostra anterior e credita a diferenca na rede
// ativa naquele momento: rede medida (dados moveis
// ou Wi-Fi cobrado, como roteador de outro celular)
// conta como movel; Wi-Fi e cabo sem custo contam
// como Wi-Fi. Amostras acontecem ao abrir e fechar o
// app, durante o download, ao salvar a posicao no
// player e ao abrir a tela de Downloads, entao a
// troca de rede no meio de uma sessao longa pode
// creditar um trecho na rede errada: e uma estimativa
// honesta, nao a fatura da operadora. Extensoes sao
// outros apps e nao entram. O contador nasce zerado
// na primeira amostra e nada e ligado sozinho.

// Resumo pronto pra tela: bytes por periodo, movel e
// Wi-Fi separados. suportado falso quando o aparelho
// nao expoe os contadores de trafego do app.
data class ResumoDadosMoveis(
    val movelHojeBytes: Long,
    val movelMesBytes: Long,
    val movelTotalBytes: Long,
    val wifiHojeBytes: Long,
    val wifiMesBytes: Long,
    val wifiTotalBytes: Long,
    val suportado: Boolean,
)

object ContadorDadosMoveis {

    private const val PREFS = "inkverse_contador_dados"
    private const val CHAVE_BASE = "base_bytes"
    private const val CHAVE_DIA = "dia"
    private const val CHAVE_MES = "mes"
    private const val INTERVALO_MIN_MS = 10_000L

    private var ultimaAmostraMs = 0L

    private enum class Rede {
        MOVEL,
        WIFI,
        NENHUMA,
    }

    // Amostra o trafego desde a ultima amostra e credita
    // na rede ativa. Barato e seguro chamar de qualquer
    // lugar: limitado a uma vez a cada 10 segundos,
    // salvo forcar, e falha em silencio sem travar nada.
    @Synchronized
    fun amostrar(context: Context, forcar: Boolean = false) {
        runCatching {
            amostrarInterno(context.applicationContext, forcar)
        }
    }

    // Amostra forcada e devolve os totais por periodo,
    // ja com a virada de dia e de mes aplicada.
    @Synchronized
    fun resumo(context: Context): ResumoDadosMoveis {
        val app = context.applicationContext
        amostrar(app, forcar = true)
        val prefs = app.getSharedPreferences(
            PREFS,
            Context.MODE_PRIVATE,
        )
        val hoje = diaAtual()
        val mes = mesAtual()
        val diaVale = prefs.getInt(CHAVE_DIA, 0) == hoje
        val mesVale = prefs.getInt(CHAVE_MES, 0) == mes
        return ResumoDadosMoveis(
            movelHojeBytes = if (diaVale) {
                prefs.getLong("movel_hoje", 0L)
            } else {
                0L
            },
            movelMesBytes = if (mesVale) {
                prefs.getLong("movel_mes", 0L)
            } else {
                0L
            },
            movelTotalBytes = prefs.getLong("movel_total", 0L),
            wifiHojeBytes = if (diaVale) {
                prefs.getLong("wifi_hoje", 0L)
            } else {
                0L
            },
            wifiMesBytes = if (mesVale) {
                prefs.getLong("wifi_mes", 0L)
            } else {
                0L
            },
            wifiTotalBytes = prefs.getLong("wifi_total", 0L),
            suportado = bytesDoApp() != null,
        )
    }

    // Zera todos os periodos e recomeca a contagem do
    // trafego atual, sem apagar nenhum download.
    @Synchronized
    fun zerar(context: Context) {
        runCatching {
            val app = context.applicationContext
            ultimaAmostraMs = System.currentTimeMillis()
            app.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
                .edit()
                .putLong(CHAVE_BASE, bytesDoApp() ?: -1L)
                .putInt(CHAVE_DIA, diaAtual())
                .putInt(CHAVE_MES, mesAtual())
                .putLong("movel_hoje", 0L)
                .putLong("movel_mes", 0L)
                .putLong("movel_total", 0L)
                .putLong("wifi_hoje", 0L)
                .putLong("wifi_mes", 0L)
                .putLong("wifi_total", 0L)
                .apply()
        }
    }

    // INKVERSE pacote 164 (item 46 do PDF): a rede
    // ativa agora e medida (dados moveis ou Wi-Fi
    // cobrado)? Mesma leitura do contador, pra
    // qualidade automatica economizar dados.
    fun redeMedidaAgora(context: Context): Boolean {
        return runCatching {
            redeAtual(context.applicationContext) ==
                Rede.MOVEL
        }.getOrDefault(false)
    }

    private fun amostrarInterno(context: Context, forcar: Boolean) {
        val agora = System.currentTimeMillis()
        if (!forcar && agora - ultimaAmostraMs < INTERVALO_MIN_MS) {
            return
        }
        ultimaAmostraMs = agora
        val atual = bytesDoApp() ?: return
        val prefs = context.getSharedPreferences(
            PREFS,
            Context.MODE_PRIVATE,
        )
        val editor = prefs.edit()
        val hoje = diaAtual()
        val mes = mesAtual()
        if (prefs.getInt(CHAVE_DIA, 0) != hoje) {
            editor.putInt(CHAVE_DIA, hoje)
            editor.putLong("movel_hoje", 0L)
            editor.putLong("wifi_hoje", 0L)
        }
        if (prefs.getInt(CHAVE_MES, 0) != mes) {
            editor.putInt(CHAVE_MES, mes)
            editor.putLong("movel_mes", 0L)
            editor.putLong("wifi_mes", 0L)
        }
        val base = prefs.getLong(CHAVE_BASE, -1L)
        if (base < 0L) {
            // Primeira amostra: nasce zerado, sem creditar
            // o trafego que o app ja tinha desde o boot.
            editor.putLong(CHAVE_BASE, atual)
            editor.apply()
            return
        }
        var diferenca = atual - base
        if (diferenca < 0L) {
            // Os contadores do Android zeram ao reiniciar
            // o aparelho: o trafego desde o boot entra
            // creditado na rede ativa agora.
            diferenca = atual
        }
        if (diferenca > 0L) {
            val prefixo = when (redeAtual(context)) {
                Rede.MOVEL -> "movel"
                Rede.WIFI -> "wifi"
                Rede.NENHUMA -> null
            }
            if (prefixo != null) {
                for (periodo in listOf("hoje", "mes", "total")) {
                    val chave = prefixo + "_" + periodo
                    val antes = if (
                        periodo == "hoje" &&
                        prefs.getInt(CHAVE_DIA, 0) != hoje
                    ) {
                        0L
                    } else if (
                        periodo == "mes" &&
                        prefs.getInt(CHAVE_MES, 0) != mes
                    ) {
                        0L
                    } else {
                        prefs.getLong(chave, 0L)
                    }
                    editor.putLong(chave, antes + diferenca)
                }
            }
        }
        editor.putLong(CHAVE_BASE, atual)
        editor.apply()
    }

    // Bytes recebidos + enviados pelo app desde o boot
    // do aparelho, ou null quando o Android nao expoe.
    private fun bytesDoApp(): Long? {
        val uid = Process.myUid()
        val recebidos = TrafficStats.getUidRxBytes(uid)
        val enviados = TrafficStats.getUidTxBytes(uid)
        if (recebidos == TrafficStats.UNSUPPORTED.toLong() ||
            enviados == TrafficStats.UNSUPPORTED.toLong()
        ) {
            return null
        }
        return recebidos + enviados
    }

    // Rede ativa agora: celular ou rede medida conta
    // como movel; Wi-Fi e cabo sem custo contam como
    // Wi-Fi; sem internet, o trafego e local e nao
    // entra em nenhuma das duas contas.
    private fun redeAtual(context: Context): Rede {
        val gerente = context.getSystemService(
            ConnectivityManager::class.java,
        ) ?: return Rede.NENHUMA
        val rede = gerente.activeNetwork ?: return Rede.NENHUMA
        val capacidades = gerente.getNetworkCapabilities(rede)
            ?: return Rede.NENHUMA
        if (!capacidades.hasCapability(
                NetworkCapabilities.NET_CAPABILITY_INTERNET,
            )
        ) {
            return Rede.NENHUMA
        }
        if (capacidades.hasTransport(
                NetworkCapabilities.TRANSPORT_CELLULAR,
            ) ||
            gerente.isActiveNetworkMetered
        ) {
            return Rede.MOVEL
        }
        return Rede.WIFI
    }

    private fun diaAtual(): Int {
        val calendario = Calendar.getInstance()
        return calendario.get(Calendar.YEAR) * 10000 +
            (calendario.get(Calendar.MONTH) + 1) * 100 +
            calendario.get(Calendar.DAY_OF_MONTH)
    }

    private fun mesAtual(): Int {
        val calendario = Calendar.getInstance()
        return calendario.get(Calendar.YEAR) * 100 +
            calendario.get(Calendar.MONTH) + 1
    }
}
