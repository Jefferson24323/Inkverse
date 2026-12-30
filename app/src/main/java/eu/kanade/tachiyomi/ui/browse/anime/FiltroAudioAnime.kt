package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import java.text.Normalizer

// INKVERSE pacote 103 (item 32 do PDF): filtro
// dublado/legendado pelo nome que a fonte da.
// A fonte nao entrega um campo de audio, entao o
// que da pra saber e o marcador no titulo (e nos
// generos, quando a fonte manda): "Dublado",
// "Legendado", "Dub", "Sub" e variacoes, como
// palavra inteira - "Subaru" nao conta como
// legendado. Anime marcado dos dois jeitos entra
// nos dois filtros; fonte que nao marca nao entra
// em nenhum. A escolha e a mesma na Biblioteca e
// na busca global, guardada no aparelho.
object FiltroAudioAnime {

    const val TODOS = 0
    const val DUBLADO = 1
    const val LEGENDADO = 2

    private const val PREFS = "inkverse_anime"
    private const val CHAVE = "bib_audio"

    private val marcadoresDublado = setOf(
        "dublado",
        "dublada",
        "dublados",
        "dubladas",
        "dub",
        "dubbed",
        "doblado",
        "doblada",
    )

    private val marcadoresLegendado = setOf(
        "legendado",
        "legendada",
        "legendados",
        "legendadas",
        "leg",
        "sub",
        "subbed",
        "subtitled",
        "subtitulado",
        "subtitulada",
    )

    fun ler(context: Context): Int {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getInt(CHAVE, TODOS)
            .coerceIn(TODOS, LEGENDADO)
    }

    fun salvar(context: Context, escolha: Int) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit()
            .putInt(CHAVE, escolha.coerceIn(TODOS, LEGENDADO))
            .apply()
    }

    fun corresponde(
        escolha: Int,
        titulo: String,
        generos: String? = null,
    ): Boolean {
        if (escolha == TODOS) return true
        val marcadores = if (escolha == DUBLADO) {
            marcadoresDublado
        } else {
            marcadoresLegendado
        }
        val palavras = palavras(titulo) + palavras(generos.orEmpty())
        return palavras.any { it in marcadores }
    }

    // Palavras inteiras, sem acento nem caixa:
    // "(Dublado)" e "dublado/legendado" viram as
    // palavras certas, e "Subaru" continua uma
    // palavra so, fora dos marcadores.
    private fun palavras(texto: String): Set<String> {
        val semAcento = Normalizer.normalize(texto, Normalizer.Form.NFD)
            .replace(Regex("\\p{Mn}+"), "")
        return semAcento.lowercase()
            .split(Regex("[^a-z0-9]+"))
            .filter { it.isNotEmpty() }
            .toSet()
    }
}
