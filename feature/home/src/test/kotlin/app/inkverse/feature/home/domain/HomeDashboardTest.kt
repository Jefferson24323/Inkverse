package app.inkverse.feature.home.domain

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertFalse
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.Test

class HomeDashboardTest {
    @Test
    fun `summary counts unique works and chapter updates`() {
        val summary = HomeDashboardPolicy.summarize(
            recentWorkIds = listOf(4L, 4L, 8L, -1L),
            newChapterIds = listOf(20L, 21L, 20L, -1L),
        )

        assertEquals(2, summary.recentlyReadWorkCount)
        assertEquals(2, summary.newChapterCount)
        assertTrue(summary.hasRecentReading)
        assertTrue(summary.hasNewChapters)
    }

    @Test
    fun `empty source data produces empty summary`() {
        val summary = HomeDashboardPolicy.summarize(emptyList(), emptyList())

        assertEquals(0, summary.recentlyReadWorkCount)
        assertEquals(0, summary.newChapterCount)
        assertFalse(summary.hasRecentReading)
        assertFalse(summary.hasNewChapters)
    }
}
