package app.inkverse.feature.home.discovery

import java.util.Locale

/**
 * Builds transparent recommendation signals from catalogue items the user actually opened.
 * The caller must resolve progress/history records to source-qualified catalogue IDs first;
 * this factory deliberately does not guess that unrelated database IDs identify the same work.
 */
public object HomeRecommendationProfileFactory {
    public fun fromInteractions(
        catalogue: Iterable<HomeCatalogItem>,
        interactedItemIds: Iterable<String>,
        explicitlyPreferredGenres: Map<String, Float> = emptyMap(),
        excludedItemIds: Set<String> = emptySet(),
        maxPreferredFormats: Int = DEFAULT_MAX_PREFERRED_FORMATS,
    ): HomeRecommendationProfile {
        require(maxPreferredFormats >= 0) { "maxPreferredFormats must be non-negative" }

        val itemsById = catalogue.associateBy { normalizeId(it.id) }
        val interactions = interactedItemIds
            .asSequence()
            .map(::normalizeId)
            .filter(String::isNotEmpty)
            .distinct()
            .mapNotNull(itemsById::get)
            .toList()

        val genreWeights = mutableMapOf<String, Float>()
        explicitlyPreferredGenres.forEach { (genre, weight) ->
            val normalizedGenre = normalizeId(genre)
            if (normalizedGenre.isNotEmpty() && weight.isFinite() && weight > 0f) {
                genreWeights[normalizedGenre] = weight
            }
        }
        interactions.flatMap(HomeCatalogItem::genreIds)
            .map(::normalizeId)
            .filter(String::isNotEmpty)
            .distinct()
            .forEach { genre -> if (genre !in genreWeights) genreWeights[genre] = INTERACTION_GENRE_WEIGHT }

        val preferredFormats = interactions
            .filter { it.format != HomeCatalogFormat.ALL }
            .groupingBy(HomeCatalogItem::format)
            .eachCount()
            .entries
            .sortedWith(compareByDescending<Map.Entry<HomeCatalogFormat, Int>> { it.value }.thenBy { it.key.name })
            .take(maxPreferredFormats)
            .mapTo(linkedSetOf()) { it.key }

        return HomeRecommendationProfile(
            genreWeights = genreWeights,
            preferredFormats = preferredFormats,
            excludedItemIds = excludedItemIds.map(::normalizeId).filter(String::isNotEmpty).toSet(),
        )
    }

    private fun normalizeId(value: String): String = value.trim().lowercase(Locale.ROOT)

    public const val DEFAULT_MAX_PREFERRED_FORMATS: Int = 3
    public const val INTERACTION_GENRE_WEIGHT: Float = 1f
}
