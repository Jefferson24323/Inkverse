package app.inkverse.feature.read.domain

import app.inkverse.feature.read.ReadContentType

/**
 * Stores the user's explicit INKVERSE format selection in the existing manga notes field.
 * Only the reserved marker is managed here; all other user notes are preserved verbatim.
 */
public object ReadContentTypeOverride {
    private const val PREFIX = "[[INKVERSE_CONTENT_TYPE:"
    private const val SUFFIX = "]]"
    private val markerRegex = Regex("\\[\\[INKVERSE_CONTENT_TYPE:(MANGA|MANHWA|MANHUA|COMIC)\\]\\]")

    public fun read(notes: String): ReadContentType? = markerRegex.find(notes)
        ?.groupValues
        ?.getOrNull(1)
        ?.let { value -> ReadContentType.values().firstOrNull { it.name == value } }

    // INKVERSE pacote 210: o marcador e interno e nunca
    // aparece nas anotacoes; toda exibicao/edicao usa
    // este texto visivel, sem perder a classificacao.
    public fun visibleNotes(notes: String): String =
        markerRegex.replace(notes, "").trimEnd('\n', '\r')

    public fun write(notes: String, type: ReadContentType?): String {
        val cleanNotes = visibleNotes(notes)
        if (type == null) return cleanNotes
        val marker = "$PREFIX${type.name}$SUFFIX"
        return if (cleanNotes.isBlank()) marker else "$cleanNotes\n$marker"
    }
}
