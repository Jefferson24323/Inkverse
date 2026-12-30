package app.inkverse.domain.progress

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertThrows
import org.junit.jupiter.api.Test

class UnifiedProgressTest {
    private fun entry(
        type: ProgressMediaType,
        mediaId: String,
        itemId: String,
        position: Long,
        updatedAt: Long,
    ) = UnifiedProgressEntry(
        mediaType = type,
        mediaId = mediaId,
        itemId = itemId,
        title = "Title",
        itemTitle = "Part",
        thumbnailUrl = null,
        position = position,
        total = 100,
        updatedAtEpochMs = updatedAt,
    )

    @Test
    fun mergeCombinesMangaAndAnimeNewestFirst() {
        val manga = entry(ProgressMediaType.MANGA, "1", "10", 20, 100)
        val anime = entry(ProgressMediaType.ANIME, "1", "10", 40, 200)
        assertEquals(listOf(anime, manga), UnifiedProgressFeed.merge(listOf(manga), listOf(anime)))
    }

    @Test
    fun mergeKeepsNewestDuplicateAndDropsZeroProgress() {
        val old = entry(ProgressMediaType.MANGA, "1", "10", 10, 100)
        val newest = entry(ProgressMediaType.MANGA, "1", "10", 50, 300)
        val empty = entry(ProgressMediaType.ANIME, "2", "20", 0, 500)
        assertEquals(listOf(newest), UnifiedProgressFeed.merge(listOf(old), listOf(newest, empty)))
    }

    @Test
    fun progressFractionIsBoundedAndUnknownTotalIsZero() {
        assertEquals(1f, entry(ProgressMediaType.MANGA, "1", "1", 150, 1).progressFraction)
        assertEquals(0f, entry(ProgressMediaType.ANIME, "1", "1", 50, 1).copy(total = 0).progressFraction)
    }

    @Test
    fun invalidLimitIsRejected() {
        assertThrows(IllegalArgumentException::class.java) {
            UnifiedProgressFeed.merge(emptyList(), emptyList(), -1)
        }
    }
}
