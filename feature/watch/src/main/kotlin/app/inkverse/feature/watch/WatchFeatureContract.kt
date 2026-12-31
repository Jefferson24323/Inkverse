package app.inkverse.feature.watch

/** Video catalogue types exposed by the Watch feature. */
public enum class WatchContentType {
    ANIME,
    MOVIE,
    SERIES,
    DRAMA,
}

/** Feature-level navigation requests. Playback implementation remains encapsulated. */
public sealed interface WatchRoute {
    public data object Discover : WatchRoute
    public data object Library : WatchRoute
    public data class Details(val contentId: String) : WatchRoute
    public data class Player(val mediaId: String, val episodeId: String? = null) : WatchRoute
}
