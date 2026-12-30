package app.inkverse.feature.read.domain

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertFalse
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.Test

class ReadProgressTest {
    @Test
    fun `normalizes page index to chapter bounds`() {
        assertEquals(0, ReadProgressPolicy.normalizePageIndex(-4, 12))
        assertEquals(11, ReadProgressPolicy.normalizePageIndex(99, 12))
        assertEquals(0, ReadProgressPolicy.normalizePageIndex(3, 0))
    }

    @Test
    fun `converts normalized page index to stored one based page number`() {
        assertEquals(1, ReadProgressPolicy.toStoredPageNumber(0, 12))
        assertEquals(12, ReadProgressPolicy.toStoredPageNumber(99, 12))
        assertEquals(0, ReadProgressPolicy.toStoredPageNumber(4, 0))
    }

    @Test
    fun `calculates progress using reached pages`() {
        assertEquals(0.1f, ReadProgressPolicy.progress(0, 10))
        assertEquals(1f, ReadProgressPolicy.progress(9, 10))
        assertEquals(0f, ReadProgressPolicy.progress(0, 0))
    }

    @Test
    fun `completion threshold is ninety percent and empty chapter is not complete`() {
        assertFalse(ReadProgressPolicy.isChapterComplete(7, 10))
        assertTrue(ReadProgressPolicy.isChapterComplete(8, 10))
        assertFalse(ReadProgressPolicy.isChapterComplete(0, 0))
    }

    @Test
    fun `snapshot clamps page and elapsed time`() {
        val snapshot = ReadProgressSnapshot(
            contentId = 7,
            chapterId = 42,
            currentPageIndex = 50,
            totalPages = 20,
            elapsedReadMillis = -100,
        )

        assertEquals(19, snapshot.safePageIndex)
        assertEquals(1f, snapshot.progress)
        assertEquals(0L, snapshot.safeElapsedReadMillis)
    }
}
