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
 * INKVERSE pacotes 215/221: adaptador destino -> rota
 * atual, uma secao de cada vez. HOME resolve pra rota
 * do Inicio. READ cobre duas rotas atuais, entao a
 * chave do destino diz qual: "library" pra Biblioteca
 * e "history" pro Historico. Secao ainda nao adaptada
 * (e chave READ desconhecida) devolve null, pra quem
 * chama manter a rota atual em vez de adivinhar.
 */
internal fun InkverseDestination.toTopLevelRoute(): TopLevelRoute? = when {
    section == InkverseSection.HOME -> TopLevelRoute.Inicio
    section == InkverseSection.READ && key == "library" ->
        TopLevelRoute.Library
    section == InkverseSection.READ && key == "history" ->
        TopLevelRoute.History
    else -> null
}
