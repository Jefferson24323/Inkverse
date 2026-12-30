package app.inkverse.feature.home.discovery

import tachiyomi.core.common.preference.PreferenceStore
import java.nio.charset.StandardCharsets

/** Persistent, bounded storage for resolved recommendation interactions. */
public interface HomePreferenceInteractionStore {
    public fun getAll(): List<HomePreferenceInteraction>
    public fun append(interaction: HomePreferenceInteraction)
    public fun remove(itemId: String)
    public fun clear()
}

/**
 * PreferenceStore-backed implementation. IDs and genre names are hexadecimal encoded so
 * delimiters in source-qualified IDs cannot corrupt the compact on-device format.
 * The newest [maxEntries] are retained to keep preference storage bounded.
 */
public class PersistentHomePreferenceInteractionStore(
    preferenceStore: PreferenceStore,
    private val maxEntries: Int = DEFAULT_MAX_ENTRIES,
) : HomePreferenceInteractionStore {
    private val storage = preferenceStore.getString(STORAGE_KEY, "")

    init {
        require(maxEntries > 0) { "maxEntries must be positive" }
    }

    override fun getAll(): List<HomePreferenceInteraction> = storage.get()
        .lineSequence()
        .filter(String::isNotBlank)
        .mapNotNull(::decode)
        .toList()

    override fun append(interaction: HomePreferenceInteraction) {
        val updated = (
            getAll().filterNot {
                it.itemId == interaction.itemId && it.type == interaction.type &&
                    it.occurredAtEpochMs == interaction.occurredAtEpochMs
            } + interaction
            )
            .sortedBy(HomePreferenceInteraction::occurredAtEpochMs)
            .takeLast(maxEntries)
        storage.set(updated.joinToString("\n", transform = ::encode))
    }

    override fun remove(itemId: String) {
        storage.set(getAll().filterNot { it.itemId == itemId }.joinToString("\n", transform = ::encode))
    }

    override fun clear() {
        storage.set("")
    }

    private fun encode(value: HomePreferenceInteraction): String = listOf(
        value.itemId.encode(),
        value.format.name,
        value.genreIds.sorted().joinToString(",") { it.encode() },
        value.type.name,
        value.occurredAtEpochMs.toString(),
    ).joinToString("|")

    private fun decode(line: String): HomePreferenceInteraction? = runCatching {
        val fields = line.split('|')
        require(fields.size == 5)
        HomePreferenceInteraction(
            itemId = fields[0].decode(),
            format = HomeCatalogFormat.valueOf(fields[1]),
            genreIds = fields[2].takeIf(String::isNotEmpty)
                ?.split(',')
                ?.mapTo(linkedSetOf()) { it.decode() }
                ?: emptySet(),
            type = HomePreferenceInteractionType.valueOf(fields[3]),
            occurredAtEpochMs = fields[4].toLong(),
        )
    }.getOrNull()

    private fun String.encode(): String = toByteArray(StandardCharsets.UTF_8)
        .joinToString("") { byte -> "%02x".format(byte.toInt() and 0xff) }

    private fun String.decode(): String = String(
        chunked(2).map { it.toInt(16).toByte() }.toByteArray(),
        StandardCharsets.UTF_8,
    )

    public companion object {
        public const val STORAGE_KEY: String = "inkverse_home_preference_interactions_v1"
        public const val DEFAULT_MAX_ENTRIES: Int = 500
    }
}
