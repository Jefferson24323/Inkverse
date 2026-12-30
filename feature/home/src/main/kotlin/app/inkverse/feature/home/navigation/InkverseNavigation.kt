package app.inkverse.feature.home.navigation

/** Main areas available from the INKVERSE application shell. */
public enum class InkverseSection {
    HOME,
    READ,
    WATCH,
    DISCOVER,
    PROFILE,
}

/** A destination is owned by a feature; the shell only knows its stable identifier. */
public data class InkverseDestination(
    val section: InkverseSection,
    val key: String,
    val contentId: String? = null,
)

/** Immutable navigation state suitable for a ViewModel or a Compose state holder. */
public data class InkverseNavigationState(
    val selectedSection: InkverseSection = InkverseSection.HOME,
    val backStack: List<InkverseDestination> = emptyList(),
) {
    public val currentDestination: InkverseDestination?
        get() = backStack.lastOrNull()
}

/** Events are intentionally UI-framework agnostic. */
public sealed interface InkverseNavigationEvent {
    public data class SelectSection(val section: InkverseSection) : InkverseNavigationEvent
    public data class Open(val destination: InkverseDestination) : InkverseNavigationEvent
    public data object Back : InkverseNavigationEvent
}

/** Pure reducer: navigation transitions can be tested without Android or Compose. */
public fun reduceInkverseNavigation(
    state: InkverseNavigationState,
    event: InkverseNavigationEvent,
): InkverseNavigationState = when (event) {
    is InkverseNavigationEvent.SelectSection -> state.copy(selectedSection = event.section)
    is InkverseNavigationEvent.Open -> state.copy(
        selectedSection = event.destination.section,
        backStack = state.backStack + event.destination,
    )
    InkverseNavigationEvent.Back -> state.copy(
        backStack = state.backStack.dropLast(1),
        selectedSection = state.backStack.dropLast(1).lastOrNull()?.section ?: InkverseSection.HOME,
    )
}
