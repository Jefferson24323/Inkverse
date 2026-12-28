package eu.kanade.presentation.more.stats

import androidx.compose.runtime.Immutable
import eu.kanade.presentation.more.stats.data.StatsData

sealed interface StatsScreenState {
    @Immutable
    data object Loading : StatsScreenState

    @Immutable
    data class Success(
        val overview: StatsData.Overview,
        val titles: StatsData.Titles,
        val chapters: StatsData.Chapters,
        val trackers: StatsData.Trackers,
        val profile: StatsData.Profile,
        // INKVERSE auditoria 36: anime chega depois, em
        // paralelo; null com animeCarregando falso quer dizer
        // que a contagem falhou (a tela avisa, sem travar).
        val anime: StatsData.Anime? = null,
        val animeCarregando: Boolean = true,
    ) : StatsScreenState
}
