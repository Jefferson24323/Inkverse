package app.inkverse.feature.home.discovery

import java.util.Locale

/** Explicit preference signals collected from the user's own activity or settings. */
public data class HomeRecommendationProfile(
    val genreWeights: Map<String, Float> = emptyMap(),
    val preferredFormats: Set<HomeCatalogFormat> = emptySet(),
    val excludedItemIds: Set<String> = emptySet(),
) {
    init {
        require(genreWeights.values.all { it.isFinite() && it >= 0f }) {
            "Genre weights must be finite and non-negative"
        }
        require(HomeCatalogFormat.ALL !in preferredFormats) {
            "ALL is a filter, not a preferred content format"
        }
    }
}

/** A real catalogue item ranked using transparent preference signals. */
public data class HomeRecommendation(
    val item: HomeCatalogItem,
    val score: Float,
    val matchedGenres: Set<String>,
    val formatMatched: Boolean,
)

/**
 * Ranks only items supplied by connected catalogue providers. It never invents titles,
 * infers genres, or recommends an item the profile explicitly excluded.
 */
public object HomeRecommendationPolicy {
    public fun rank(
        catalogue: Iterable<HomeCatalogItem>,
        profile: HomeRecommendationProfile,
        limit: Int = DEFAULT_LIMIT,
    ): List<HomeRecommendation> {
        require(limit >= 0) { "limit must be non-negative" }
        if (limit == 0) return emptyList()

        val weights = profile.genreWeights.entries.associate { (genre, weight) ->
            genre.trim().lowercase(Locale.ROOT) to weight
        }.filterKeys(String::isNotEmpty)
        val excluded = profile.excludedItemIds.mapTo(mutableSetOf()) { it.trim().lowercase(Locale.ROOT) }

        return catalogue.withIndex()
            .asSequence()
            .filter { it.value.id.trim().lowercase(Locale.ROOT) !in excluded }
            .mapNotNull { indexed ->
                val item = indexed.value
                val matchedGenres = item.genreIds
                    .map(String::trim)
                    .filter(String::isNotEmpty)
                    .map { it.lowercase(Locale.ROOT) }
                    .filter { (weights[it] ?: 0f) > 0f }
                    .toSet()
                val genreScore = matchedGenres.sumOf { (weights[it] ?: 0f).toDouble() }.toFloat()
                val formatMatched = item.format in profile.preferredFormats
                val score = genreScore + if (formatMatched) FORMAT_MATCH_BONUS else 0f
                if (score <= 0f) {
                    null
                } else {
                    indexed.index to HomeRecommendation(
                        item = item,
                        score = score,
                        matchedGenres = matchedGenres,
                        formatMatched = formatMatched,
                    )
                }
            }
            .sortedWith(compareByDescending<Pair<Int, HomeRecommendation>> { it.second.score }.thenBy { it.first })
            .take(limit)
            .map { it.second }
            .toList()
    }

    public const val DEFAULT_LIMIT: Int = 12
    public const val FORMAT_MATCH_BONUS: Float = 1f
}
