package app.inkverse.feature.home.discovery

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertFalse
import org.junit.jupiter.api.Test

class HomePreferenceLearningTest {
    @Test
    fun `recent interactions carry more weight than older interactions`() {
        val now = 90L * HomePreferenceLearning.RECENCY_BUCKET_MS
        val profile = HomePreferenceLearning.learn(
            interactions = listOf(
                HomePreferenceInteraction(
                    "s:old",
                    HomeCatalogFormat.MANGA,
                    setOf("Action"),
                    HomePreferenceInteractionType.OPEN,
                    now - 2L * HomePreferenceLearning.RECENCY_BUCKET_MS,
                ),
                HomePreferenceInteraction(
                    "s:new",
                    HomeCatalogFormat.MANGA,
                    setOf("Action"),
                    HomePreferenceInteractionType.OPEN,
                    now,
                ),
            ),
            nowEpochMs = now,
        )

        assertEquals(1.3333334f, profile.genreWeights.getValue("action"), 0.0001f)
    }

    @Test
    fun `explicit preferences override learned values and exclusions are normalized`() {
        val profile = HomePreferenceLearning.learn(
            interactions = listOf(
                HomePreferenceInteraction(
                    "src:1",
                    HomeCatalogFormat.ANIME,
                    setOf("Fantasy"),
                    HomePreferenceInteractionType.COMPLETE,
                    100L,
                ),
            ),
            nowEpochMs = 100L,
            explicitGenreWeights = mapOf(" FANTASY " to 5f, "" to 9f, "invalid" to Float.NaN),
            excludedItemIds = setOf(" SRC:2 "),
        )

        assertEquals(5f, profile.genreWeights["fantasy"])
        assertEquals(setOf("src:2"), profile.excludedItemIds)
    }

    @Test
    fun `dismissed-only signals do not create positive preferences`() {
        val profile = HomePreferenceLearning.learn(
            interactions = listOf(
                HomePreferenceInteraction(
                    "src:1",
                    HomeCatalogFormat.MANHWA,
                    setOf("Romance"),
                    HomePreferenceInteractionType.DISMISS,
                    100L,
                ),
            ),
            nowEpochMs = 100L,
        )

        assertFalse("romance" in profile.genreWeights)
        assertEquals(emptySet<HomeCatalogFormat>(), profile.preferredFormats)
    }
}
