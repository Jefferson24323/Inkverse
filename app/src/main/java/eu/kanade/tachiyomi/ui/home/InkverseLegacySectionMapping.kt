package eu.kanade.tachiyomi.ui.home

import app.inkverse.feature.home.navigation.InkverseDestination
import app.inkverse.feature.home.navigation.InkverseSection

/**
 * Transitional mapping between the current Mihon-derived tabs and INKVERSE areas.
 * WATCH has no dedicated tab by design (package 214 inventory): anime lives in
 * the Mangas | Animes split of these tabs, so no tab maps to WATCH here.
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
 * INKVERSE pacotes 215/221/222/223/224: adaptador
 * destino -> rota atual, uma secao de cada vez. HOME
 * resolve pra rota do Inicio. READ e DISCOVER cobrem
 * duas rotas atuais cada e PROFILE cobre o Mais,
 * entao a chave do destino diz qual:
 * "library"/"history", "updates"/"browse" e "more".
 * WATCH nao tem aba dedicada (inventario do pacote
 * 214): resolve pras rotas atuais que ja hospedam o
 * anime ("discover"/"library"/"history"/"updates"),
 * e o lado anime segue escolhido pelo fluxo
 * existente. Chave desconhecida devolve null, pra
 * quem chama manter a rota atual em vez de adivinhar
 * destino.
 */
internal fun InkverseDestination.toTopLevelRoute(): TopLevelRoute? = when {
    section == InkverseSection.HOME -> TopLevelRoute.Inicio
    section == InkverseSection.READ && key == "library" ->
        TopLevelRoute.Library
    section == InkverseSection.READ && key == "history" ->
        TopLevelRoute.History
    section == InkverseSection.DISCOVER && key == "updates" ->
        TopLevelRoute.Updates
    section == InkverseSection.DISCOVER && key == "browse" ->
        TopLevelRoute.Browse
    section == InkverseSection.PROFILE && key == "more" ->
        TopLevelRoute.More
    section == InkverseSection.WATCH && key == "discover" ->
        TopLevelRoute.Browse
    section == InkverseSection.WATCH && key == "library" ->
        TopLevelRoute.Library
    section == InkverseSection.WATCH && key == "history" ->
        TopLevelRoute.History
    section == InkverseSection.WATCH && key == "updates" ->
        TopLevelRoute.Updates
    else -> null
}
