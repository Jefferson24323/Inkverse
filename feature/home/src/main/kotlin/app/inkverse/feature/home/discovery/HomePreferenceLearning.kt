package app.inkverse.feature.home.discovery

import java.util.Locale

/** User activity resolved to a source-qualified catalogue item by the integration layer. */
public data class HomePreferenceInteraction(
    val itemId: String,
    val format: HomeCatalogFormat,
    val genreIds: Set<String>,
    val type: HomePreferenceInteractionType,
    val occurredAtEpochMs: Long,
) {
    init {
        require(itemId.isNotBlank()) { "itemId must not be blank" }
        require(format != HomeCatalogFormat.ALL) { "ALL is not an interaction format" }
        require(occurredAtEpochMs >= 0L) { "Interaction timestamp cannot be negative" }
    }
}

/** Interaction strengths are intentionally explicit and explainable. */
public enum class HomePreferenceInteractionType(val weight: Float) {
    OPEN(1f),
    READ_OR_WATCH_PROGRESS(1.5f),
    COMPLETE(2f),
    DISMISS(-2f),
}

/**
 * Builds a recommendation profile from resolved interactions. Recency is represented by
 * deterministic 30-day buckets; the caller supplies `nowEpochMs` so tests and refreshes
 * do not depend on wall-clock access inside the domain policy.
 */
public object HomePreferenceLearning {
    public fun learn(
        interactions: Iterable<HomePreferenceInteraction>,
        nowEpochMs: Long,
        explicitGenreWeights: Map<String, Float> = emptyMap(),
        excludedItemIds: Set<String> = emptySet(),
    ): HomeRecommendationProfile {
        require(nowEpochMs >= 0L) { "Current timestamp cannot be negative" }

        val genreScores = mutableMapOf<String, Float>()
        val formatScores = mutableMapOf<HomeCatalogFormat, Float>()
        interactions.forEach { interaction ->
            val age = (nowEpochMs - interaction.occurredAtEpochMs).coerceAtLeast(0L)
            val buckets = age / RECENCY_BUCKET_MS
            val recencyMultiplier = 1f / (1f + buckets.toFloat())
            val signal = interaction.type.weight * recencyMultiplier
            val genres = interaction.genreIds.map(::normalize).filter(String::isNotEmpty).toSet()
            genres.forEach { genre -> genreScores[genre] = (genreScores[genre] ?: 0f) + signal }
            if (signal > 0f) {
                formatScores[interaction.format] = (formatScores[interaction.format] ?: 0f) + signal
            }
        }

        explicitGenreWeights.forEach { (genre, weight) ->
            val normalized = normalize(genre)
            if (normalized.isNotEmpty() && weight.isFinite() && weight >= 0f) {
                genreScores[normalized] = weight
            }
        }

        return HomeRecommendationProfile(
            genreWeights = genreScores.filterValues { it > 0f },
            preferredFormats = formatScores.entries
                .sortedWith(
                    compareByDescending<Map.Entry<HomeCatalogFormat, Float>> { it.value }
                        .thenBy { it.key.name },
                )
                .take(MAX_PREFERRED_FORMATS)
                .mapTo(linkedSetOf()) { it.key },
            excludedItemIds = excludedItemIds.map(::normalize).filter(String::isNotEmpty).toSet(),
        )
    }

    private fun normalize(value: String): String = value.trim().lowercase(Locale.ROOT)

    public const val RECENCY_BUCKET_MS: Long = 30L * 24L * 60L * 60L * 1000L
    public const val MAX_PREFERRED_FORMATS: Int = 3
}
