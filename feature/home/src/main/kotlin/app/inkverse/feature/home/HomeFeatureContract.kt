package app.inkverse.feature.home

/** Stable contract for the INKVERSE landing experience. */
public enum class HomeDestination {
    DISCOVER,
    READ,
    WATCH,
    LIBRARY,
    PROFILE,
}

/** A lightweight item displayed in a cross-catalogue home section. */
public data class HomeContentItem(
    val id: String,
    val title: String,
    val subtitle: String? = null,
    val artworkUrl: String? = null,
    val destination: HomeDestination,
)

/** Sections are supplied by feature repositories; Home does not own catalogue data. */
public data class HomeContentSection(
    val id: String,
    val title: String,
    val items: List<HomeContentItem>,
)
