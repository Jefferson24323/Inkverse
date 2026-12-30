package app.inkverse.feature.read.domain

import app.inkverse.feature.read.ReadContentType
import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertFalse
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.Test

class ReadLibraryTest {
    private val entries = listOf(
        ReadLibraryEntry(1, "Alpha", ReadContentType.MANGA, 10, 5, 5, 100, 11, 3),
        ReadLibraryEntry(2, "Beta", ReadContentType.MANHWA, 8, 8, 0, 200, 22, 12),
        ReadLibraryEntry(3, "Gamma", ReadContentType.COMIC, 6, 0, 6, null, null, 0),
    )

    @Test fun `filters in progress unread and completed`() {
        assertEquals(listOf(1L), ReadLibraryPolicy.filter(entries, ReadLibraryFilter.IN_PROGRESS).map { it.contentId })
        assertEquals(listOf(1L, 3L), ReadLibraryPolicy.filter(entries, ReadLibraryFilter.UNREAD).map { it.contentId })
        assertEquals(listOf(2L), ReadLibraryPolicy.filter(entries, ReadLibraryFilter.COMPLETED).map { it.contentId })
    }

    @Test fun `saved page marks an entry in progress before first chapter is completed`() {
        val active = ReadLibraryEntry(9, "Delta", ReadContentType.MANGA, 12, 0, 12, 300, null, 4)
        val noTotals = ReadLibraryEntry(10, "Epsilon", ReadContentType.COMIC, 0, 0, 0, null, null, 2)

        assertEquals(ReadLibraryStatus.IN_PROGRESS, active.status)
        assertEquals(0, active.progressPercent)
        assertTrue(active.hasSavedPage)
        assertEquals(ReadLibraryStatus.IN_PROGRESS, noTotals.status)
        assertEquals(
            ReadLibraryStatus.UNKNOWN,
            ReadLibraryEntry(11, "Zeta", ReadContentType.MANHWA, 0, 0, 0, null, null, 0).status,
        )
        assertEquals(
            listOf(1L, 9L),
            ReadLibraryPolicy.filter(entries + active, ReadLibraryFilter.IN_PROGRESS).map { it.contentId },
        )
    }

    @Test fun `sorts by recent title unread and progress`() {
        assertEquals(
            listOf(2L, 1L, 3L),
            ReadLibraryPolicy.sort(entries, ReadLibrarySort.RECENTLY_READ).map { it.contentId },
        )
        assertEquals(listOf(1L, 2L, 3L), ReadLibraryPolicy.sort(entries, ReadLibrarySort.TITLE).map { it.contentId })
        assertEquals(
            listOf(3L, 1L, 2L),
            ReadLibraryPolicy.sort(entries, ReadLibrarySort.MOST_UNREAD).map { it.contentId },
        )
        assertEquals(
            listOf(2L, 1L, 3L),
            ReadLibraryPolicy.sort(entries, ReadLibrarySort.MOST_PROGRESS).map { it.contentId },
        )
    }

    @Test fun `sections filter by explicit content type and summarize counts`() {
        val summaries = ReadLibrarySections.summarize(entries)
        assertEquals(listOf(3, 1, 1, 0, 1), summaries.map { it.itemCount })
        assertEquals(listOf(2L), ReadLibrarySections.filter(entries, ReadLibrarySection.MANHWA).map { it.contentId })
        assertEquals(listOf(3L), ReadLibrarySections.filter(entries, ReadLibrarySection.COMICS).map { it.contentId })
        assertEquals(entries, ReadLibrarySections.filter(entries, ReadLibrarySection.ALL))
    }

    @Test fun `overview summarizes works and chapter progress without inventing unknown totals`() {
        val overview = ReadLibraryOverviewPolicy.summarize(entries)
        assertEquals(3, overview.workCount)
        assertEquals(1, overview.inProgressCount)
        assertEquals(1, overview.completedCount)
        assertEquals(13, overview.readChapterCount)
        assertEquals(24, overview.totalChapterCount)
        assertEquals(54, overview.progressPercent)

        val unknown = ReadLibraryOverviewPolicy.summarize(
            listOf(ReadLibraryEntry(20, "Sem capítulos", ReadContentType.MANGA, 0, 0, 0, null, null, 0)),
        )
        assertEquals(null, unknown.progressPercent)
    }

    @Test fun `clamps counters and identifies continuation`() {
        val entry = ReadLibraryEntry(4, "Delta", ReadContentType.MANHUA, 5, 9, -1, null, 40, 2)
        assertEquals(1f, entry.chapterProgress)
        assertEquals(5, entry.safeReadChapters)
        assertEquals(0, entry.safeUnreadChapters)
        assertTrue(entry.canContinue)
        assertFalse(entries.last().canContinue)
    }
}
