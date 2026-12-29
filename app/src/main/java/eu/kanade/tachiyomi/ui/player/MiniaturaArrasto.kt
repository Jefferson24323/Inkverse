package eu.kanade.tachiyomi.ui.player

import android.graphics.Bitmap
import android.media.MediaMetadataRetriever
import java.io.File
import java.util.concurrent.atomic.AtomicLong

// INKVERSE (auditoria 65): quadro de previa ao arrastar a
// barra de tempo, no padrao Netflix/AniZen. Roda fora da
// thread principal, um pedido por vez: arrastar rapido
// descarta o pedido velho em vez de enfileirar trabalho, e
// o motor MPV do episodio nao e tocado. Qualquer falha
// vira null e a previa mostra so o tempo, como antes.
internal class MiniaturaArrasto {

    private var extrator: MediaMetadataRetriever? = null
    private var caminhoAtual: String? = null
    private var falhou = false
    private val cache = LinkedHashMap<Long, Bitmap>()
    private val pedidoAtual = AtomicLong(0)

    // Cada arrasto novo invalida o pedido anterior: so o
    // mais recente extrai quadro, o resto volta na hora.
    fun novoPedido(): Long {
        return pedidoAtual.incrementAndGet()
    }

    @Synchronized
    fun quadro(
        caminho: String,
        cabecalhos: Map<String, String>,
        tempoMs: Long,
        pedido: Long,
    ): Bitmap? {
        if (pedido != pedidoAtual.get()) return null
        if (falhou && caminhoAtual == caminho) return null
        val segundo = tempoMs.coerceAtLeast(0L) / 1000
        cache[segundo]?.let { return it }
        return runCatching {
            val atual = extratorDoCaminho(caminho, cabecalhos)
                ?: return null
            if (pedido != pedidoAtual.get()) return null
            // Quadro chave mais perto: responde rapido sem
            // decodificar o trecho inteiro ate o tempo.
            val bruto = atual.getFrameAtTime(
                segundo * 1_000_000L,
                MediaMetadataRetriever.OPTION_CLOSEST_SYNC,
            ) ?: return null
            val quadro = reduzir(bruto)
            cache[segundo] = quadro
            while (cache.size > 24) {
                val maisVelho = cache.keys.firstOrNull() ?: break
                cache.remove(maisVelho)
            }
            quadro
        }.getOrElse {
            falhou = true
            null
        }
    }

    private fun extratorDoCaminho(
        caminho: String,
        cabecalhos: Map<String, String>,
    ): MediaMetadataRetriever? {
        extrator?.let { if (caminhoAtual == caminho) return it }
        liberarExtrator()
        val novo = MediaMetadataRetriever()
        val abriu = runCatching {
            if (caminho.startsWith("http://", ignoreCase = true) ||
                caminho.startsWith("https://", ignoreCase = true)
            ) {
                novo.setDataSource(caminho, cabecalhos)
            } else {
                novo.setDataSource(caminho)
            }
        }.isSuccess
        if (!abriu) {
            runCatching { liberar(novo) }
            falhou = true
            caminhoAtual = caminho
            return null
        }
        extrator = novo
        caminhoAtual = caminho
        falhou = false
        cache.clear()
        return novo
    }

    // Miniatura nao precisa do quadro inteiro: 320px de
    // largura basta pra previa e poupa memoria.
    private fun reduzir(bruto: Bitmap): Bitmap {
        if (bruto.width <= 320 || bruto.height <= 0) return bruto
        val altura = (bruto.height * 320 / bruto.width)
            .coerceAtLeast(1)
        return runCatching {
            Bitmap.createScaledBitmap(bruto, 320, altura, true)
        }.getOrDefault(bruto)
    }

    @Synchronized
    fun liberar() {
        pedidoAtual.incrementAndGet()
        liberarExtrator()
        cache.clear()
        caminhoAtual = null
        falhou = false
    }

    private fun liberarExtrator() {
        extrator?.let { runCatching { liberar(it) } }
        extrator = null
    }

    private fun liberar(extrator: MediaMetadataRetriever) {
        extrator.release()
    }

    companion object {

        // Torrent (stream local do TorrServer), servidor
        // local da fonte e DASH nao dao quadro de previa:
        // nesses a barra mostra so o tempo, como antes.
        fun podePrever(caminho: String): Boolean {
            val texto = caminho.trim()
            if (texto.isBlank() || texto.startsWith("fd://")) {
                return false
            }
            val minusculo = texto.lowercase()
            if ("localhost" in minusculo ||
                "127.0.0.1" in minusculo ||
                ".mpd" in minusculo.substringBefore("?")
            ) {
                return false
            }
            if (minusculo.startsWith("http://") ||
                minusculo.startsWith("https://")
            ) {
                return true
            }
            return runCatching { File(texto).isFile }
                .getOrDefault(false)
        }
    }
}
