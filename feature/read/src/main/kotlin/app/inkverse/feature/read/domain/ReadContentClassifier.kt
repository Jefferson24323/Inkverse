package app.inkverse.feature.read.domain

import app.inkverse.feature.read.ReadContentType
import java.text.Normalizer
import java.util.Locale

/**
 * Conservative content-type classifier. Explicit user selection always wins;
 * automatic classification only uses unambiguous metadata markers.
 */
public object ReadContentClassifier {

    // Compiladas uma vez: classificar a biblioteca inteira (~11 mil itens)
    // nao pode recompilar regex nem renormalizar marcadores a cada item.
    private val DIACRITICS: Regex = Regex("\\p{Mn}+")
    private val NON_ALNUM: Regex = Regex("[^a-z0-9]+")

    public fun classify(
        title: String,
        genres: List<String> = emptyList(),
        manualOverride: ReadContentType? = null,
    ): ReadContentType {
        manualOverride?.let { return it }

        val metadata = normalize((listOf(title) + genres).joinToString(" "))
        return when {
            metadata.hasAny("manhwa", "webtoon", "web comic coreano", "korean webcomic") ->
                ReadContentType.MANHWA
            metadata.hasAny("manhua", "webcomic chines", "chinese webcomic") ->
                ReadContentType.MANHUA
            metadata.hasAny("graphic novel", "comic book", "western comics", "banda desenhada") ->
                ReadContentType.COMIC
            else -> ReadContentType.MANGA
        }
    }

    private fun normalize(value: String): String = Normalizer
        .normalize(value.lowercase(Locale.ROOT), Normalizer.Form.NFD)
        .replace(DIACRITICS, "")
        .replace(NON_ALNUM, " ")
        .trim()

    // Marcadores ja estao na forma normalizada (minusculas, sem acento).
    private fun String.hasAny(vararg markers: String): Boolean =
        markers.any { marker -> " $this ".contains(" $marker ") }
}
