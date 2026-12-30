package app.inkverse.feature.read.domain

import app.inkverse.feature.read.ReadContentType

/** Explicit content-type sections used by the INKVERSE library. */
public enum class ReadLibrarySection(public val contentType: ReadContentType?) {
    ALL(null),
    MANGA(ReadContentType.MANGA),
    MANHWA(ReadContentType.MANHWA),
    MANHUA(ReadContentType.MANHUA),
    COMICS(ReadContentType.COMIC),
}

/** Stable section metadata for rendering tabs without coupling the domain to Compose. */
public data class ReadLibrarySectionSummary(
    val section: ReadLibrarySection,
    val itemCount: Int,
)

public object ReadLibrarySections {
    public fun filter(
        entries: List<ReadLibraryEntry>,
        section: ReadLibrarySection,
    ): List<ReadLibraryEntry> = section.contentType?.let { type ->
        entries.filter { it.contentType == type }
    } ?: entries.toList()

    public fun summarize(entries: List<ReadLibraryEntry>): List<ReadLibrarySectionSummary> =
        ReadLibrarySection.values().map { section ->
            ReadLibrarySectionSummary(section, filter(entries, section).size)
        }
}
