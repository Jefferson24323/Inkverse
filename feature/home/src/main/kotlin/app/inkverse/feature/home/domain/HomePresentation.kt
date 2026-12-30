package app.inkverse.feature.home.domain

import app.inkverse.feature.home.HomeContentItem
import app.inkverse.feature.home.HomeContentSection

/** Presentation states derived only from the content actually supplied to Home. */
public enum class HomeContentState {
    CONTENT,
    EMPTY,
}

/** Normalized Home payload, ready for a UI to render without inventing catalogue data. */
public data class HomePresentation(
    val sections: List<HomeContentSection>,
    val state: HomeContentState,
    val visibleItemCount: Int,
) {
    init {
        require(visibleItemCount >= 0) { "visibleItemCount must be non-negative" }
        require(visibleItemCount == sections.sumOf { it.items.size }) {
            "visibleItemCount must match normalized section items"
        }
    }
}

/**
 * Stable presentation policy for the Home dashboard.
 * It removes malformed/duplicate sections and duplicate cards while preserving
 * repository order. It deliberately does not fabricate recommendations.
 */
public object HomePresentationPolicy {
    public const val DEFAULT_ITEMS_PER_SECTION: Int = 12

    public fun prepare(
        sections: Iterable<HomeContentSection>,
        itemsPerSection: Int = DEFAULT_ITEMS_PER_SECTION,
    ): HomePresentation {
        require(itemsPerSection >= 0) { "itemsPerSection must be non-negative" }

        val seenSectionIds = mutableSetOf<String>()
        val normalizedSections = sections.mapNotNull { section ->
            val sectionId = section.id.trim()
            val title = section.title.trim()
            if (sectionId.isEmpty() || title.isEmpty()) return@mapNotNull null
            if (!seenSectionIds.add(sectionId.lowercase())) return@mapNotNull null

            val seenItemIds = mutableSetOf<String>()
            val normalizedItems = section.items.asSequence()
                .filter { it.id.isNotBlank() && it.title.isNotBlank() }
                .filter { seenItemIds.add(it.id.trim().lowercase()) }
                .take(itemsPerSection)
                .map { item ->
                    item.copy(
                        id = item.id.trim(),
                        title = item.title.trim(),
                        subtitle = item.subtitle?.trim()?.takeIf(String::isNotEmpty),
                        artworkUrl = item.artworkUrl?.trim()?.takeIf(String::isNotEmpty),
                    )
                }
                .toList()

            if (normalizedItems.isEmpty()) {
                null
            } else {
                HomeContentSection(
                    id = sectionId,
                    title = title,
                    items = normalizedItems,
                )
            }
        }

        val count = normalizedSections.sumOf { it.items.size }
        return HomePresentation(
            sections = normalizedSections,
            state = if (count == 0) HomeContentState.EMPTY else HomeContentState.CONTENT,
            visibleItemCount = count,
        )
    }
}
