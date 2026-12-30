package app.inkverse.feature.home.discovery

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Test
import tachiyomi.core.common.preference.InMemoryPreferenceStore

class PersistentHomePreferenceInteractionStoreTest {
    private fun interaction(id: String, timestamp: Long) = HomePreferenceInteraction(
        itemId = id,
        format = HomeCatalogFormat.MANGA,
        genreIds = setOf("Action", "Sci-Fi|Space"),
        type = HomePreferenceInteractionType.READ_OR_WATCH_PROGRESS,
        occurredAtEpochMs = timestamp,
    )

    @Test
    fun persistsAndRestoresInteractions() {
        val store = PersistentHomePreferenceInteractionStore(InMemoryPreferenceStore())
        store.append(interaction("source|item:1", 10))

        val restored = store.getAll()

        assertEquals(listOf(interaction("source|item:1", 10)), restored)
    }

    @Test
    fun removesAllEventsForItemAndCanClearStore() {
        val preferences = InMemoryPreferenceStore()
        val store = PersistentHomePreferenceInteractionStore(preferences)
        store.append(interaction("one", 1))
        store.append(interaction("two", 2))
        store.remove("one")
        assertEquals(listOf(interaction("two", 2)), store.getAll())

        store.clear()
        assertEquals(emptyList<HomePreferenceInteraction>(), store.getAll())
    }

    @Test
    fun retainsOnlyNewestEntries() {
        val store = PersistentHomePreferenceInteractionStore(InMemoryPreferenceStore(), maxEntries = 2)
        store.append(interaction("one", 1))
        store.append(interaction("two", 2))
        store.append(interaction("three", 3))

        assertEquals(listOf(interaction("two", 2), interaction("three", 3)), store.getAll())
    }
}
