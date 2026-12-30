package eu.kanade.tachiyomi.ui.home

import app.inkverse.feature.home.navigation.InkverseSection

/**
 * Transitional mapping between the current Mihon-derived tabs and INKVERSE areas.
 * WATCH remains reachable through the existing anime flows until its dedicated tab
 * is integrated; it is intentionally not inferred from the generic Browse tab.
 */
internal fun TopLevelRoute.toInkverseSection(): InkverseSection = when (this) {
    TopLevelRoute.Inicio -> InkverseSection.HOME
    TopLevelRoute.Library -> InkverseSection.READ
    TopLevelRoute.Updates -> InkverseSection.DISCOVER
    TopLevelRoute.History -> InkverseSection.READ
    TopLevelRoute.Browse -> InkverseSection.DISCOVER
    TopLevelRoute.More -> InkverseSection.PROFILE
}
