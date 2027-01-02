package app.inkverse.domain.progress

/** Common, UI-independent representation of an item that can be resumed. */
public enum class ProgressMediaType { MANGA, ANIME }

/**
 * IDs are opaque strings because manga/chapter and anime/episode IDs are owned
 * by different data sources and must not collide when their numeric values match.
 */
public data class UnifiedProgressEntry(
    val mediaType: ProgressMediaType,
    val mediaId: String,
    val itemId: String,
    val title: String,
    val itemTitle: String,
    val thumbnailUrl: String?,
    // INKVERSE pacote 353: fonte do item,
    // pra capa baixar com o acesso dela
    // em vez da URL crua.
    val sourceId: Long? = null,
    val position: Long,
    val total: Long,
    val updatedAtEpochMs: Long,
) {
    init {
        require(mediaId.isNotBlank()) { "Media ID cannot be blank" }
        require(itemId.isNotBlank()) { "Item ID cannot be blank" }
        require(title.isNotBlank()) { "Title cannot be blank" }
        require(itemTitle.isNotBlank()) { "Item title cannot be blank" }
        require(position >= 0L) { "Progress position cannot be negative" }
        require(total >= 0L) { "Progress total cannot be negative" }
        require(updatedAtEpochMs >= 0L) { "Timestamp cannot be negative" }
    }

    /** A bounded 0..1 ratio; unknown totals produce zero. */
    public val progressFraction: Float
        get() = if (total <= 0L) 0f else (position.toDouble() / total).coerceIn(0.0, 1.0).toFloat()

    /** Stable key includes media type so unrelated IDs cannot collide. */
    public val stableKey: String
        get() = "${mediaType.name}:$mediaId:$itemId"
}

/** Deterministic merge policy for the unified Continue Reading/Watching feed. */
public object UnifiedProgressFeed {
    public fun merge(
        mangaEntries: Iterable<UnifiedProgressEntry>,
        animeEntries: Iterable<UnifiedProgressEntry>,
        limit: Int = DEFAULT_LIMIT,
    ): List<UnifiedProgressEntry> {
        require(limit >= 0) { "Limit cannot be negative" }
        val newestByKey = LinkedHashMap<String, UnifiedProgressEntry>()
        (mangaEntries.asSequence() + animeEntries.asSequence())
            .filter { it.position > 0L }
            .forEach { candidate ->
                val current = newestByKey[candidate.stableKey]
                if (current == null || candidate.updatedAtEpochMs > current.updatedAtEpochMs) {
                    newestByKey[candidate.stableKey] = candidate
                }
            }
        return newestByKey.values
            .sortedWith(
                compareByDescending<UnifiedProgressEntry> { it.updatedAtEpochMs }
                    .thenBy { it.stableKey },
            )
            .take(limit)
    }

    public const val DEFAULT_LIMIT: Int = 20
}
