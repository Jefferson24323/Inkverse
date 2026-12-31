package eu.kanade.tachiyomi.data.backup.create

import dev.icerock.moko.resources.StringResource
import tachiyomi.i18n.MR

data class BackupOptions(
    val libraryEntries: Boolean = true,
    val categories: Boolean = true,
    val chapters: Boolean = true,
    val tracking: Boolean = true,
    val history: Boolean = true,
    val readEntries: Boolean = true,
    val appSettings: Boolean = true,
    val extensionStores: Boolean = true,
    val sourceSettings: Boolean = true,
    val privateSettings: Boolean = false,
    val anime: Boolean = true,
    // INKVERSE pacote 197: opcoes granulares do anime,
    // iguais as do manga (historico, monitoramento,
    // fila de downloads e configuracoes separados).
    val animeHistory: Boolean = true,
    val animeTracking: Boolean = true,
    val animeDownloadQueue: Boolean = true,
    val animeSettings: Boolean = true,
) {

    fun asBooleanArray() = booleanArrayOf(
        libraryEntries,
        categories,
        chapters,
        tracking,
        history,
        readEntries,
        appSettings,
        extensionStores,
        sourceSettings,
        privateSettings,
        anime,
        animeHistory,
        animeTracking,
        animeDownloadQueue,
        animeSettings,
    )

    fun canCreate() =
        libraryEntries || categories || appSettings || extensionStores || sourceSettings || anime

    companion object {
        val libraryOptions = listOf(
            Entry(
                label = MR.strings.manga,
                getter = BackupOptions::libraryEntries,
                setter = { options, enabled -> options.copy(libraryEntries = enabled) },
            ),
            Entry(
                label = MR.strings.chapters,
                getter = BackupOptions::chapters,
                setter = { options, enabled -> options.copy(chapters = enabled) },
                enabled = { it.libraryEntries },
            ),
            Entry(
                label = MR.strings.track,
                getter = BackupOptions::tracking,
                setter = { options, enabled -> options.copy(tracking = enabled) },
                enabled = { it.libraryEntries },
            ),
            Entry(
                label = MR.strings.history,
                getter = BackupOptions::history,
                setter = { options, enabled -> options.copy(history = enabled) },
                enabled = { it.libraryEntries },
            ),
            Entry(
                label = MR.strings.categories,
                getter = BackupOptions::categories,
                setter = { options, enabled -> options.copy(categories = enabled) },
            ),
            Entry(
                label = MR.strings.backup_anime,
                getter = BackupOptions::anime,
                setter = { options, enabled -> options.copy(anime = enabled) },
            ),
            Entry(
                label = MR.strings.ink_backup_anime_historico,
                getter = BackupOptions::animeHistory,
                setter = { options, enabled ->
                    options.copy(animeHistory = enabled)
                },
                enabled = { it.anime },
            ),
            Entry(
                label = MR.strings.ink_backup_anime_trackers,
                getter = BackupOptions::animeTracking,
                setter = { options, enabled ->
                    options.copy(animeTracking = enabled)
                },
                enabled = { it.anime },
            ),
            Entry(
                label = MR.strings.ink_backup_anime_fila_downloads,
                getter = BackupOptions::animeDownloadQueue,
                setter = { options, enabled ->
                    options.copy(animeDownloadQueue = enabled)
                },
                enabled = { it.anime },
            ),
            Entry(
                label = MR.strings.ink_backup_anime_configuracoes,
                getter = BackupOptions::animeSettings,
                setter = { options, enabled ->
                    options.copy(animeSettings = enabled)
                },
                enabled = { it.anime },
            ),
            Entry(
                label = MR.strings.non_library_settings,
                getter = BackupOptions::readEntries,
                setter = { options, enabled -> options.copy(readEntries = enabled) },
                enabled = { it.libraryEntries },
            ),
        )

        val settingsOptions = listOf(
            Entry(
                label = MR.strings.app_settings,
                getter = BackupOptions::appSettings,
                setter = { options, enabled -> options.copy(appSettings = enabled) },
            ),
            Entry(
                label = MR.strings.extensionStores,
                getter = BackupOptions::extensionStores,
                setter = { options, enabled -> options.copy(extensionStores = enabled) },
            ),
            Entry(
                label = MR.strings.source_settings,
                getter = BackupOptions::sourceSettings,
                setter = { options, enabled -> options.copy(sourceSettings = enabled) },
            ),
            Entry(
                label = MR.strings.private_settings,
                getter = BackupOptions::privateSettings,
                setter = { options, enabled -> options.copy(privateSettings = enabled) },
                enabled = { it.appSettings || it.sourceSettings || it.animeSettings },
            ),
        )

        fun fromBooleanArray(array: BooleanArray) = BackupOptions(
            libraryEntries = array[0],
            categories = array[1],
            chapters = array[2],
            tracking = array[3],
            history = array[4],
            readEntries = array[5],
            appSettings = array[6],
            extensionStores = array[7],
            sourceSettings = array[8],
            privateSettings = array.getOrElse(9) { false },
            anime = array.getOrElse(10) { true },
            animeHistory = array.getOrElse(11) { true },
            animeTracking = array.getOrElse(12) { true },
            animeDownloadQueue = array.getOrElse(13) { true },
            animeSettings = array.getOrElse(14) { true },
        )
    }

    data class Entry(
        val label: StringResource,
        val getter: (BackupOptions) -> Boolean,
        val setter: (BackupOptions, Boolean) -> BackupOptions,
        val enabled: (BackupOptions) -> Boolean = { true },
    )
}
