package eu.kanade.presentation.more.settings.screen

import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext
import androidx.fragment.app.FragmentActivity
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.tachiyomi.ui.browse.anime.carregarRepositorios
import eu.kanade.tachiyomi.util.BuscaAnimePreferencias
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import eu.kanade.tachiyomi.util.system.AuthenticatorUtil.authenticate
import kotlinx.serialization.Serializable
import mihon.app.di.appGraph
import mihon.core.navigation.AnimeExtensionStoresRoute
import mihon.core.navigation.ExtensionStoresRoute
import mihon.core.navigation.LocalNavigator
import mihon.domain.extension.model.ContentWarning
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.domain.manga.model.ContentRating
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.pluralStringResource
import tachiyomi.presentation.core.i18n.stringResource

@Serializable
data object SettingsBrowseScreen : SearchableSettings {

    @ReadOnlyComposable
    @Composable
    override fun getTitleRes() = MR.strings.browse

    @Composable
    override fun getPreferences(): List<Preference> {
        val context = LocalContext.current
        val navigator = LocalNavigator.current

        val sourcePreferences = remember { context.appGraph.sourcePreferences }
        val getExtensionStoreCountAsFlow = remember { context.appGraph.getExtensionStoreCountAsFlow }

        val reposCount by getExtensionStoreCountAsFlow().collectAsState(0)
        // INKVERSE pacote 199: lojas de anime com a
        // mesma contagem das lojas de manga.
        val reposAnimeCount = carregarRepositorios(context).size

        return listOf(
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.label_sources),
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference = sourcePreferences.hideInLibraryItems,
                        title = stringResource(MR.strings.pref_hide_in_library_items),
                    ),
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(MR.strings.extensionStores),
                        subtitle = pluralStringResource(MR.plurals.num_repos, reposCount.toInt(), reposCount),
                        onClick = {
                            navigator.push(ExtensionStoresRoute)
                        },
                    ),
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_lojas_extensoes_anime,
                        ),
                        subtitle = pluralStringResource(
                            MR.plurals.num_repos,
                            reposAnimeCount,
                            reposAnimeCount,
                        ),
                        onClick = {
                            navigator.push(AnimeExtensionStoresRoute)
                        },
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.pref_category_extensions),
                preferenceItems = listOf(
                    Preference.PreferenceItem.MultiSelectListPreference(
                        preference = sourcePreferences.enabledContentWarnings,
                        entries = mapOf(
                            ContentWarning.SAFE to stringResource(MR.strings.ext_content_warning_safe),
                            ContentWarning.MIXED to stringResource(MR.strings.ext_content_warning_mixed),
                            ContentWarning.NSFW to stringResource(MR.strings.ext_content_warning_nsfw),
                        ),
                        title = stringResource(MR.strings.pref_allowed_content_warnings),
                        subtitleProvider = { value, entries ->
                            remember(value, entries) {
                                entries.filterKeys { it in value }.values.joinToString()
                            }
                                .takeUnless { it.isBlank() }
                                ?: stringResource(MR.strings.none)
                        },
                        onValueChanged = { newValue ->
                            val added = newValue - sourcePreferences.enabledContentWarnings.get()
                            if (added.any { it != ContentWarning.SAFE }) {
                                (context as FragmentActivity).authenticate(
                                    title = context.stringResource(MR.strings.pref_allowed_content_warnings),
                                )
                            } else {
                                true
                            }
                        },
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = sourcePreferences.maxContentRating,
                        entries = mapOf(
                            ContentRating.Everyone to stringResource(MR.strings.content_rating_everyone),
                            ContentRating.Teen to stringResource(MR.strings.content_rating_teen),
                            ContentRating.Mature to stringResource(MR.strings.content_rating_mature),
                            ContentRating.Adults to stringResource(MR.strings.content_rating_adults),
                        ),
                        title = stringResource(MR.strings.pref_max_content_rating),
                        onValueChanged = { newValue ->
                            if (newValue > sourcePreferences.maxContentRating.get()) {
                                (context as FragmentActivity).authenticate(
                                    title = context.stringResource(MR.strings.pref_max_content_rating),
                                )
                            } else {
                                true
                            }
                        },
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = sourcePreferences.applyContentWarningsToInstalled,
                        title = stringResource(MR.strings.pref_apply_content_warnings_to_installed),
                        subtitle = stringResource(MR.strings.pref_apply_content_warnings_to_installed_summary),
                        onValueChanged = { newValue ->
                            if (newValue) {
                                true
                            } else {
                                (context as FragmentActivity).authenticate(
                                    title = context.stringResource(
                                        MR.strings.pref_apply_content_warnings_to_installed,
                                    ),
                                )
                            }
                        },
                    ),
                    Preference.PreferenceItem.InfoPreference(stringResource(MR.strings.content_warnings_info)),
                ),
            ),
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_busca_global),
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference = BuscaAnimePreferencias
                            .preferenciaIncluirFontes18(context),
                        title = stringResource(MR.strings.ink_incluir_fontes_18),
                        subtitle = stringResource(
                            MR.strings.ink_incluir_fontes_18_resumo,
                        ),
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Tradução automática (INKVERSE)",
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference = TraducaoAutomatica.preferenciaAtiva(context),
                        title = "Traduzir títulos e filtros",
                        subtitle = "Títulos da biblioteca (mangás e animes, " +
                            "em lote ao abrir) e textos das fontes " +
                            "traduzidos automaticamente, com o título " +
                            "original guardado. Só o título/rótulo é " +
                            "enviado ao serviço de tradução; desligado, " +
                            "nada sai do aparelho.",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = TraducaoAutomatica.preferenciaIdioma(context),
                        entries = mapOf(
                            "pt" to "Português",
                            "en" to "English",
                            "es" to "Español",
                        ),
                        title = "Idioma da tradução",
                    ),
                ),
            ),
        )
    }
}
