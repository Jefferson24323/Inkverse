package eu.kanade.tachiyomi.ui.inicio.continuefeed

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import app.inkverse.domain.progress.UnifiedProgressEntry
import app.inkverse.domain.progress.UnifiedProgressRepository
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.ContributesIntoMap
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.binding
import dev.zacsweers.metrox.viewmodel.ViewModelKey
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/** UI state for the single Continue Reading / Watching row on Home. */
data class UnifiedProgressUiState(
    val entries: List<UnifiedProgressEntry> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
)

@Inject
@ViewModelKey
@ContributesIntoMap(AppScope::class, binding = binding<ViewModel>())
class UnifiedProgressViewModel(
    private val repository: UnifiedProgressRepository,
) : ViewModel() {

    private val _state = MutableStateFlow(UnifiedProgressUiState())
    val state: StateFlow<UnifiedProgressUiState> = _state.asStateFlow()
    private var refreshJob: Job? = null

    init {
        refresh()
    }

    fun refresh() {
        refreshJob?.cancel()
        refreshJob = viewModelScope.launch {
            _state.update { it.copy(isLoading = true, errorMessage = null) }
            try {
                val entries = repository.getContinueFeed(limit = FEED_LIMIT)
                _state.update { it.copy(entries = entries, isLoading = false) }
            } catch (error: CancellationException) {
                throw error
            } catch (error: Exception) {
                _state.update {
                    it.copy(
                        isLoading = false,
                        errorMessage = error.message?.takeIf(String::isNotBlank)
                            ?: "Não foi possível carregar seu progresso agora.",
                    )
                }
            }
        }
    }

    private companion object {
        const val FEED_LIMIT = 30
    }
}
