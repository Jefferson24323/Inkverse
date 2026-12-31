package eu.kanade.tachiyomi.ui.home

import app.inkverse.feature.home.navigation.InkverseDestination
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

/**
 * INKVERSE pacote 215: adaptador destino -> rota atual,
 * uma secao de cada vez. Comeca pela HOME: destino dessa
 * secao resolve pra rota do Inicio. Secao ainda nao
 * adaptada devolve null, pra quem chama manter a rota
 * atual em vez de adivinhar destino.
 */
internal fun InkverseDestination.toTopLevelRoute(): TopLevelRoute? = when (section) {
    InkverseSection.HOME -> TopLevelRoute.Inicio
    InkverseSection.READ,
    InkverseSection.WATCH,
    InkverseSection.DISCOVER,
    InkverseSection.PROFILE,
    -> null
}
