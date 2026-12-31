package eu.kanade.tachiyomi.data.backup.restore

import dev.icerock.moko.resources.StringResource
import tachiyomi.i18n.MR

data class RestoreOptions(
    val libraryEntries: Boolean = true,
    val categories: Boolean = true,
    val appSettings: Boolean = true,
    val extensionStores: Boolean = true,
    val sourceSettings: Boolean = true,
    val anime: Boolean = true,
    // INKVERSE pacote 197: opcoes granulares do anime.
    val animeHistory: Boolean = true,
    val animeTracking: Boolean = true,
    val animeDownloadQueue: Boolean = true,
    val animeSettings: Boolean = true,
) {

    fun asBooleanArray() = booleanArrayOf(
        libraryEntries,
        categories,
        appSettings,
        extensionStores,
        sourceSettings,
        anime,
        animeHistory,
        animeTracking,
        animeDownloadQueue,
        animeSettings,
    )

    fun canRestore() =
        libraryEntries || categories || appSettings || extensionStores || sourceSettings || anime

    companion object {
        val options = listOf(
            Entry(
                label = MR.strings.label_library,
                getter = RestoreOptions::libraryEntries,
                setter = { options, enabled -> options.copy(libraryEntries = enabled) },
            ),
            Entry(
                label = MR.strings.categories,
                getter = RestoreOptions::categories,
                setter = { options, enabled -> options.copy(categories = enabled) },
            ),
            Entry(
                label = MR.strings.app_settings,
                getter = RestoreOptions::appSettings,
                setter = { options, enabled -> options.copy(appSettings = enabled) },
            ),
            Entry(
                label = MR.strings.extensionStores,
                getter = RestoreOptions::extensionStores,
                setter = { options, enabled -> options.copy(extensionStores = enabled) },
            ),
            Entry(
                label = MR.strings.source_settings,
                getter = RestoreOptions::sourceSettings,
                setter = { options, enabled -> options.copy(sourceSettings = enabled) },
            ),
            Entry(
                label = MR.strings.backup_anime,
                getter = RestoreOptions::anime,
                setter = { options, enabled -> options.copy(anime = enabled) },
            ),
            Entry(
                label = MR.strings.ink_backup_anime_historico,
                getter = RestoreOptions::animeHistory,
                setter = { options, enabled ->
                    options.copy(animeHistory = enabled)
                },
            ),
            Entry(
                label = MR.strings.ink_backup_anime_trackers,
                getter = RestoreOptions::animeTracking,
                setter = { options, enabled ->
                    options.copy(animeTracking = enabled)
                },
            ),
            Entry(
                label = MR.strings.ink_backup_anime_fila_downloads,
                getter = RestoreOptions::animeDownloadQueue,
                setter = { options, enabled ->
                    options.copy(animeDownloadQueue = enabled)
                },
            ),
            Entry(
                label = MR.strings.ink_backup_anime_configuracoes,
                getter = RestoreOptions::animeSettings,
                setter = { options, enabled ->
                    options.copy(animeSettings = enabled)
                },
            ),
        )

        fun fromBooleanArray(array: BooleanArray) = RestoreOptions(
            libraryEntries = array[0],
            categories = array[1],
            appSettings = array[2],
            extensionStores = array[3],
            sourceSettings = array.getOrElse(4) { true },
            anime = array.getOrElse(5) { true },
            animeHistory = array.getOrElse(6) { true },
            animeTracking = array.getOrElse(7) { true },
            animeDownloadQueue = array.getOrElse(8) { true },
            animeSettings = array.getOrElse(9) { true },
        )
    }

    data class Entry(
        val label: StringResource,
        val getter: (RestoreOptions) -> Boolean,
        val setter: (RestoreOptions, Boolean) -> RestoreOptions,
    )
}
