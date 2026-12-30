package app.inkverse.feature.read.domain

import app.inkverse.feature.read.ReadContentType
import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Test

class ReadContentTypeOverrideTest {
    @Test
    fun `writes and reads explicit type while preserving notes`() {
        val stored = ReadContentTypeOverride.write("Nota pessoal", ReadContentType.MANHWA)
        assertEquals(ReadContentType.MANHWA, ReadContentTypeOverride.read(stored))
        assertEquals("Nota pessoal", stored.substringBefore("\n[[INKVERSE_CONTENT_TYPE:"))
    }

    @Test
    fun `replaces previous type instead of duplicating markers`() {
        val first = ReadContentTypeOverride.write("Minha nota", ReadContentType.MANHWA)
        val second = ReadContentTypeOverride.write(first, ReadContentType.COMIC)
        assertEquals(ReadContentType.COMIC, ReadContentTypeOverride.read(second))
        assertEquals(1, Regex("\\[\\[INKVERSE_CONTENT_TYPE:").findAll(second).count())
    }

    @Test
    fun `null removes override and leaves ordinary notes`() {
        val stored = ReadContentTypeOverride.write("Minha nota", ReadContentType.MANHUA)
        assertEquals("Minha nota", ReadContentTypeOverride.write(stored, null))
    }
}
