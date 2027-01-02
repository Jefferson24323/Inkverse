package eu.kanade.tachiyomi.ui.player

import android.content.Context
import `is`.xyz.mpv.MPV
import java.io.File

// INKVERSE (auditoria 66): Anime4K pra melhorar a
// imagem do player, no padrao AniZen/Aniyomi. Os
// shaders sao os oficiais do Anime4K v4.0 (bloc97,
// licenca MIT, texto junto nos assets do app) e
// entram pela cadeia glsl-shaders do MPV. Os
// arquivos sao fixos do app: na primeira vez sao
// copiados dos assets pros dados internos, porque
// o MPV so le shader de caminho de verdade. O
// editor mpv.conf continua bloqueando glsl-shader
// do usuario; aqui nao entra arquivo qualquer.
// Modos leves primeiro: rapido usa os shaders S,
// equilibrado os M (o Mode A rapido oficial) e
// qualidade os L. Desligado limpa a cadeia na hora
// e a imagem volta ao normal sem reiniciar o
// episodio. Qualquer falha vira false e o video
// continua tocando como antes.
internal object Anime4k {

    val MODOS = setOf(
        "desligado",
        "rapido",
        "equilibrado",
        "qualidade",
    )

    // INKVERSE pacote 347: adaptativo igual ao
    // interruptor do AniZen, valendo de verdade:
    // o modo escolhido e o teto e video alto
    // desce pra modo mais leve. Altura zero
    // (ainda carregando) mantem o escolhido.
    fun modoAdaptativo(modo: String, alturaVideo: Int): String {
        return when {
            modo == "desligado" || alturaVideo <= 0 -> modo
            alturaVideo >= 1080 -> "rapido"
            alturaVideo >= 720 && modo == "qualidade" ->
                "equilibrado"
            else -> modo
        }
    }

    private val CADEIAS: Map<String, List<String>> = mapOf(
        "rapido" to listOf(
            "Anime4K_Clamp_Highlights.glsl",
            "Anime4K_Restore_CNN_S.glsl",
            "Anime4K_Upscale_CNN_x2_S.glsl",
            "Anime4K_AutoDownscalePre_x2.glsl",
            "Anime4K_AutoDownscalePre_x4.glsl",
            "Anime4K_Upscale_CNN_x2_S.glsl",
        ),
        "equilibrado" to listOf(
            "Anime4K_Clamp_Highlights.glsl",
            "Anime4K_Restore_CNN_M.glsl",
            "Anime4K_Upscale_CNN_x2_M.glsl",
            "Anime4K_AutoDownscalePre_x2.glsl",
            "Anime4K_AutoDownscalePre_x4.glsl",
            "Anime4K_Upscale_CNN_x2_S.glsl",
        ),
        "qualidade" to listOf(
            "Anime4K_Clamp_Highlights.glsl",
            "Anime4K_Restore_CNN_L.glsl",
            "Anime4K_Upscale_CNN_x2_L.glsl",
            "Anime4K_AutoDownscalePre_x2.glsl",
            "Anime4K_AutoDownscalePre_x4.glsl",
            "Anime4K_Upscale_CNN_x2_M.glsl",
        ),
    )

    // Aplica o modo no motor que ja esta tocando (ou
    // abrindo). Desligado manda a cadeia vazia, que e
    // como o MPV volta pra imagem original.
    fun aplicar(
        motor: MPV,
        context: Context,
        modo: String,
    ): Boolean {
        val cadeia = cadeia(context, modo)
        if (modo != "desligado" && cadeia == null) {
            return false
        }
        return runCatching {
            motor.setPropertyString(
                "glsl-shaders",
                cadeia.orEmpty(),
            )
        }.isSuccess
    }

    // Monta a cadeia de caminhos do modo, copiando os
    // shaders dos assets na primeira vez. Pasta com
    // versao no nome: shader novo em pacote futuro
    // nao mistura com o antigo. Falha vira null.
    private fun cadeia(
        context: Context,
        modo: String,
    ): String? {
        val nomes = CADEIAS[modo] ?: return null
        return runCatching {
            val pasta = File(context.filesDir, "anime4k-v4")
            if (!pasta.exists()) {
                pasta.mkdirs()
            }
            nomes.map { nome ->
                val destino = File(pasta, nome)
                if (!destino.exists() ||
                    destino.length() == 0L
                ) {
                    context.assets.open("anime4k/" + nome)
                        .use { entrada ->
                            destino.outputStream().use { saida ->
                                entrada.copyTo(saida)
                            }
                        }
                }
                destino.path
            }.joinToString(":")
        }.getOrNull()
    }
}
