package app.inkverse.feature.read.domain

import app.inkverse.feature.read.ReadContentType
import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertFalse
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.Test

class ReadHistoryTest {
    @Test
    fun `stored page index becomes one based`() {
        assertEquals(1, ReadHistoryPolicy.toVisiblePageNumber(-4))
        assertEquals(1, ReadHistoryPolicy.toVisiblePageNumber(0))
        assertEquals(8, ReadHistoryPolicy.toVisiblePageNumber(7))
    }

    @Test
    fun `latest history attaches only to matching content`() {
        val library = ReadLibraryEntry(10, "Obra", ReadContentType.MANGA, 12, 3, 9, 100L, null, 0)
        val history = ReadHistoryEntry(10, 99, "Capítulo 4", 6, 200L, false)
        val updated = ReadHistoryPolicy.attachLatestPosition(library, history)
        assertEquals(99L, updated.lastChapterId)
        assertEquals(6, updated.lastPageNumber)
        assertEquals(200L, updated.lastReadAtMillis)
        assertTrue(updated.canContinue)
        assertFalse(ReadHistoryPolicy.attachLatestPosition(library, history.copy(contentId = 11)).canContinue)
    }
}
