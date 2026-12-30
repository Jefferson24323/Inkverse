package eu.kanade.tachiyomi.ui.inicio.discovery

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import app.inkverse.feature.home.discovery.HomeCatalogSearchCoordinator
import app.inkverse.feature.home.discovery.HomeCatalogSearchProvider
import app.inkverse.feature.home.discovery.HomeCatalogSearchResult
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
import tachiyomi.domain.source.service.SourceManager

/** UI state for the INKVERSE discovery section. */
data class DiscoveryUiState(
    val query: String = "",
    val isSearching: Boolean = false,
    val result: HomeCatalogSearchResult? = null,
    val errorMessage: String? = null,
)

@Inject
@ViewModelKey
@ContributesIntoMap(AppScope::class, binding = binding<ViewModel>())
class DiscoveryViewModel(
    private val sourceManager: SourceManager,
) : ViewModel() {

    private val coordinator = HomeCatalogSearchCoordinator()
    private val _state = MutableStateFlow(DiscoveryUiState())
    private var searchJob: Job? = null
    val state: StateFlow<DiscoveryUiState> = _state.asStateFlow()

    fun updateQuery(query: String) {
        _state.update { it.copy(query = query.take(120), errorMessage = null) }
    }

    fun search() {
        val query = state.value.query.trim().take(120)
        if (query.isBlank()) {
            _state.update { it.copy(result = null, isSearching = false, errorMessage = null) }
            return
        }

        searchJob?.cancel()
        searchJob = viewModelScope.launch {
            _state.update { it.copy(isSearching = true, errorMessage = null) }
            try {
                val providers: List<HomeCatalogSearchProvider> =
                    InstalledSourceHomeSearchProviderFactory(sourceManager).create()
                val result = coordinator.search(query, providers)
                _state.update { it.copy(isSearching = false, result = result) }
            } catch (error: CancellationException) {
                throw error
            } catch (error: Exception) {
                _state.update {
                    it.copy(
                        isSearching = false,
                        errorMessage = error.message?.takeIf(String::isNotBlank)
                            ?: "Não foi possível pesquisar agora.",
                    )
                }
            }
        }
    }
}
