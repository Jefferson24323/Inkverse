package app.inkverse.feature.read

/** Readable formats supported by the reading experience. */
public enum class ReadContentType {
    MANGA,
    MANHWA,
    MANHUA,
    COMIC,
}

/** Feature-level navigation requests; storage and source access stay outside the UI. */
public sealed interface ReadRoute {
    public data object Library : ReadRoute
    public data object Browse : ReadRoute
    public data class Details(val contentId: Long) : ReadRoute
    public data class Reader(val contentId: Long, val chapterId: Long) : ReadRoute
}
