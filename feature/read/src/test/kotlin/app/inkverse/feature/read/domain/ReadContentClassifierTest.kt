package app.inkverse.feature.read.domain

import app.inkverse.feature.read.ReadContentType
import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Test

class ReadContentClassifierTest {
    @Test
    fun `explicit manual type takes priority over metadata`() {
        assertEquals(
            ReadContentType.COMIC,
            ReadContentClassifier.classify("Solo Leveling", listOf("Manhwa"), ReadContentType.COMIC),
        )
    }

    @Test
    fun `recognizes explicit manhwa and manhua markers`() {
        assertEquals(ReadContentType.MANHWA, ReadContentClassifier.classify("Example", listOf("Webtoon")))
        assertEquals(ReadContentType.MANHUA, ReadContentClassifier.classify("Example Manhua"))
    }

    @Test
    fun `recognizes explicit graphic novel markers`() {
        assertEquals(ReadContentType.COMIC, ReadContentClassifier.classify("Example", listOf("Graphic Novel")))
    }

    @Test
    fun `ambiguous metadata falls back to manga`() {
        assertEquals(ReadContentType.MANGA, ReadContentClassifier.classify("One Piece", listOf("Action", "Adventure")))
    }
}
