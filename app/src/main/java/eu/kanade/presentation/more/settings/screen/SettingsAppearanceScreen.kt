package eu.kanade.presentation.more.settings.screen

import androidx.appcompat.app.AppCompatDelegate
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLocale
import androidx.compose.ui.unit.dp
import eu.kanade.domain.ui.HomeConfig
import eu.kanade.domain.ui.MenuConfig
import eu.kanade.domain.ui.UiPreferences
import eu.kanade.domain.ui.model.ABAS_CONTAINER
import eu.kanade.domain.ui.model.EstiloContainer
import eu.kanade.domain.ui.model.FormaCapa
import eu.kanade.domain.ui.model.TabletUiMode
import eu.kanade.domain.ui.model.ThemeMode
import eu.kanade.domain.ui.model.TimeFormat
import eu.kanade.domain.ui.model.analisarEstilosContainer
import eu.kanade.domain.ui.model.codificarEstilosContainer
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.presentation.more.settings.widget.AppIconPreferenceWidget
import eu.kanade.presentation.more.settings.widget.AppLayoutPreferenceWidget
import eu.kanade.presentation.more.settings.widget.AppThemeModePreferenceWidget
import eu.kanade.presentation.more.settings.widget.AppThemePreferenceWidget
import eu.kanade.presentation.util.rememberIs24HourSystem
import eu.kanade.tachiyomi.util.system.LocaleHelper
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.datetime.TimeZone
import kotlinx.datetime.toJavaLocalDateTime
import kotlinx.datetime.toLocalDateTime
import kotlinx.serialization.Serializable
import mihon.app.di.appGraph
import mihon.core.navigation.AppLanguageRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.KeyboardArrowDown
import mihon.icons.materialsymbols.rounded.KeyboardArrowUp
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.util.collectAsState
import kotlin.time.Clock

@Serializable
data object SettingsAppearanceScreen : SearchableSettings {

    @ReadOnlyComposable
    @Composable
    override fun getTitleRes() = MR.strings.pref_category_appearance

    @Composable
    override fun getPreferences(): List<Preference> {
        val context = LocalContext.current
        val uiPreferences = remember { context.appGraph.uiPreferences }

        return listOf(
            getThemeGroup(uiPreferences = uiPreferences),
            getLayoutGroup(uiPreferences = uiPreferences),
            getIconGroup(),
            getDisplayGroup(uiPreferences = uiPreferences),
            getHomeGroup(uiPreferences = uiPreferences),
            getVisualGroup(uiPreferences = uiPreferences),
            getContentGroup(uiPreferences = uiPreferences),
            getRecommendationsGroup(
                uiPreferences = uiPreferences,
            ),
            getMenuGroup(uiPreferences = uiPreferences),
        )
    }

    @Composable
    private fun getThemeGroup(
        uiPreferences: UiPreferences,
    ): Preference.PreferenceGroup {
        val themeModePref = uiPreferences.themeMode
        val themeMode by themeModePref.collectAsState()

        val appThemePref = uiPreferences.appTheme
        val appTheme by appThemePref.collectAsState()

        val amoledPref = uiPreferences.themeDarkAmoled
        val amoled by amoledPref.collectAsState()

        return Preference.PreferenceGroup(
            title = stringResource(MR.strings.pref_category_theme),
            preferenceItems = listOf(
                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(MR.strings.pref_app_theme),
                ) {
                    Column {
                        AppThemeModePreferenceWidget(
                            value = themeMode,
                            onItemClick = { themeModePref.set(it) },
                        )

                        AppThemePreferenceWidget(
                            value = appTheme,
                            amoled = amoled,
                            onItemClick = { appThemePref.set(it) },
                        )
                    }
                },
                Preference.PreferenceItem.SwitchPreference(
                    preference = amoledPref,
                    title = stringResource(MR.strings.pref_dark_theme_pure_black),
                    visible = themeMode != ThemeMode.LIGHT,
                ),
            ),
        )
    }

    @Composable
    private fun getLayoutGroup(
        uiPreferences: UiPreferences,
    ): Preference.PreferenceGroup {
        val appLayoutPref = uiPreferences.appLayout
        val appLayout by appLayoutPref.collectAsState()

        return Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_layout_do_app),
            preferenceItems = listOf(
                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(MR.strings.ink_estilo_das_telas),
                ) {
                    AppLayoutPreferenceWidget(
                        value = appLayout,
                        onItemClick = { appLayoutPref.set(it) },
                    )
                },
                // INKVERSE pacote 288 (editotsu):
                // forma da capa por cima do layout.
                Preference.PreferenceItem.ListPreference(
                    preference = uiPreferences.formaCapa,
                    entries = mapOf(
                        FormaCapa.PADRAO to stringResource(
                            MR.strings.ink_forma_capa_padrao,
                        ),
                        FormaCapa.RETA to stringResource(
                            MR.strings.ink_forma_capa_reta,
                        ),
                        FormaCapa.SUAVE to stringResource(
                            MR.strings.ink_forma_capa_suave,
                        ),
                        FormaCapa.REDONDA to stringResource(
                            MR.strings.ink_forma_capa_redonda,
                        ),
                    ),
                    title = stringResource(MR.strings.ink_forma_da_capa),
                ),
            ),
        )
    }

    // INKVERSE pacote 165 (item 50 do PDF): opcoes de icone.
    @Composable
    private fun getIconGroup(): Preference.PreferenceGroup {
        return Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_icone_do_app),
            preferenceItems = listOf(
                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(
                        MR.strings.ink_icone_escolher,
                    ),
                ) {
                    AppIconPreferenceWidget()
                },
            ),
        )
    }

    @Composable
    private fun getDisplayGroup(
        uiPreferences: UiPreferences,
    ): Preference.PreferenceGroup {
        val context = LocalContext.current
        val navigator = LocalNavigator.current
        val locale = LocalLocale.current
        val is24HourSystem = rememberIs24HourSystem()

        val now = remember { Clock.System.now().toLocalDateTime(TimeZone.currentSystemDefault()).toJavaLocalDateTime() }

        val dateFormat by uiPreferences.dateFormat.collectAsState()
        val formattedDateNow = remember(dateFormat) {
            UiPreferences.dateFormat(dateFormat, locale.platformLocale).format(now)
        }

        return Preference.PreferenceGroup(
            title = stringResource(MR.strings.pref_category_display),
            preferenceItems = listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(MR.strings.pref_app_language),
                    subtitle = AppCompatDelegate.getApplicationLocales().get(0)
                        ?.let { LocaleHelper.getLocalizedDisplayName(it.toLanguageTag()) }
                        ?: stringResource(MR.strings.ink_idioma_automatico),
                    onClick = { navigator.push(AppLanguageRoute) },
                ),
                Preference.PreferenceItem.ListPreference(
                    preference = uiPreferences.tabletUiMode,
                    entries = TabletUiMode.entries
                        .associateWith { stringResource(it.titleRes) },
                    title = stringResource(MR.strings.pref_tablet_ui_mode),
                    onValueChanged = {
                        context.toast(MR.strings.requires_app_restart)
                        true
                    },
                ),
                Preference.PreferenceItem.ListPreference(
                    preference = uiPreferences.dateFormat,
                    entries = DateFormats
                        .associateWith {
                            val formattedDate = UiPreferences.dateFormat(it, locale.platformLocale).format(now)
                            "${it.ifEmpty { stringResource(MR.strings.label_default) }} ($formattedDate)"
                        },
                    title = stringResource(MR.strings.pref_date_format),
                ),
                Preference.PreferenceItem.ListPreference(
                    preference = uiPreferences.timeFormat,
                    entries = TimeFormat.entries
                        .associateWith {
                            val formattedTime = UiPreferences.timeFormat(
                                it,
                                locale.platformLocale,
                                is24HourSystem,
                            ).format(now)
                            "${stringResource(it.titleRes)} ($formattedTime)"
                        },
                    title = stringResource(MR.strings.pref_time_format),
                ),
                Preference.PreferenceItem.SwitchPreference(
                    preference = uiPreferences.relativeTime,
                    title = stringResource(MR.strings.pref_relative_format),
                    subtitle = stringResource(
                        MR.strings.pref_relative_format_summary,
                        stringResource(MR.strings.relative_time_today),
                        formattedDateNow,
                    ),
                ),
                Preference.PreferenceItem.SwitchPreference(
                    preference = uiPreferences.imagesInDescription,
                    title = stringResource(MR.strings.pref_display_images_description),
                ),
                // INKVERSE pacote 217 (Etapa 1): reduzir
                // animacoes, nasce desligado.
                Preference.PreferenceItem.SwitchPreference(
                    preference = uiPreferences.reduceAnimations,
                    title = stringResource(MR.strings.ink_reduzir_animacoes),
                    subtitle = stringResource(
                        MR.strings.ink_reduzir_animacoes_resumo,
                    ),
                ),
                // INKVERSE pacote 351: estilo de
                // container por aba e vidro fosco
                // nas barras, igual ao AniZen.
                // Padrao e desligado nao mudam o
                // visual de quem nao mexer.
                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(
                        MR.strings.ink_estilo_container_abas,
                    ),
                ) {
                    EditorEstiloContainerAbas(uiPreferences)
                },
                Preference.PreferenceItem.SwitchPreference(
                    preference = uiPreferences.vidroFoscoBarra,
                    title = stringResource(
                        MR.strings.ink_vidro_fosco,
                    ),
                    subtitle = stringResource(
                        MR.strings.ink_vidro_fosco_resumo,
                    ),
                ),
            ),
        )
    }

    // INKVERSE pacote 232 (Etapa 7): Home configuravel.
    @Composable
    private fun getHomeGroup(
        uiPreferences: UiPreferences,
    ): Preference.PreferenceGroup {
        val ordemSecoesSalva by uiPreferences
            .homeSectionsOrder.collectAsState()
        val ocultasSecoesSalva by uiPreferences
            .homeSectionsHidden.collectAsState()
        val ordemAtalhosSalva by uiPreferences
            .homeShortcutsOrder.collectAsState()
        val ocultosAtalhosSalva by uiPreferences
            .homeShortcutsHidden.collectAsState()
        val rotulosSecoes = mapOf(
            "banner" to stringResource(
                MR.strings.ink_home_secao_banner,
            ),
            "atalhos" to stringResource(
                MR.strings.ink_home_secao_atalhos,
            ),
            "descoberta" to stringResource(
                MR.strings.ink_home_secao_descoberta,
            ),
            "continuar" to stringResource(
                MR.strings.ink_continuar,
            ),
            "temporada" to stringResource(
                MR.strings.ink_temporada_titulo,
            ),
            "depois" to stringResource(
                MR.strings.ink_home_secao_depois,
            ),
            "sortear" to stringResource(MR.strings.ink_sortear),
            "novidades" to stringResource(MR.strings.ink_novidades),
            "universo" to stringResource(MR.strings.ink_seu_universo),
            "descubra" to stringResource(
                MR.strings.ink_home_secao_descubra,
            ),
        )
        val rotulosAtalhos = mapOf(
            "mangas" to stringResource(MR.strings.ink_mangas),
            "animes" to stringResource(MR.strings.ink_animes),
            "favoritos" to stringResource(MR.strings.ink_favoritos),
            "historico" to stringResource(MR.strings.ink_historico),
            "calendario" to stringResource(
                MR.strings.ink_calendario_de_lancamentos,
            ),
        )
        return Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_home_configuravel),
            preferenceItems = listOf(
                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(
                        MR.strings.ink_home_configuravel,
                    ),
                ) {
                    Column {
                        Text(
                            text = stringResource(
                                MR.strings.ink_home_configuravel_resumo,
                            ),
                            style = MaterialTheme.typography.bodySmall,
                        )
                        LinhasOrdemInicio(
                            ordem = HomeConfig.ordem(
                                ordemSecoesSalva,
                                HomeConfig.secoesPadrao,
                            ),
                            ocultos = HomeConfig.ocultos(
                                ocultasSecoesSalva,
                                HomeConfig.secoesPadrao,
                            ),
                            rotulos = rotulosSecoes,
                            onOrdem = {
                                uiPreferences.homeSectionsOrder
                                    .set(it.joinToString(","))
                            },
                            onOcultos = {
                                uiPreferences.homeSectionsHidden
                                    .set(it.joinToString(","))
                            },
                        )
                        Text(
                            text = stringResource(
                                MR.strings.ink_home_secao_atalhos,
                            ),
                            style = MaterialTheme.typography.titleSmall,
                            modifier = Modifier.padding(top = 12.dp),
                        )
                        LinhasOrdemInicio(
                            ordem = HomeConfig.ordem(
                                ordemAtalhosSalva,
                                HomeConfig.atalhosPadrao,
                            ),
                            ocultos = HomeConfig.ocultos(
                                ocultosAtalhosSalva,
                                HomeConfig.atalhosPadrao,
                            ),
                            rotulos = rotulosAtalhos,
                            onOrdem = {
                                uiPreferences.homeShortcutsOrder
                                    .set(it.joinToString(","))
                            },
                            onOcultos = {
                                uiPreferences.homeShortcutsHidden
                                    .set(it.joinToString(","))
                            },
                        )
                        TextButton(
                            onClick = {
                                uiPreferences.homeSectionsOrder.set("")
                                uiPreferences.homeSectionsHidden.set("")
                                uiPreferences.homeShortcutsOrder.set("")
                                uiPreferences.homeShortcutsHidden.set("")
                            },
                        ) {
                            Text(
                                stringResource(
                                    MR.strings.ink_home_restaurar_padrao,
                                ),
                            )
                        }
                    }
                },
            ),
        )
    }

    // INKVERSE pacote 234 (Etapa 7): densidade e
    // tamanho de texto com previa ao vivo. O tema
    // global aplica na hora, inclusive nesta tela.
    @Composable
    private fun getVisualGroup(
        uiPreferences: UiPreferences,
    ): Preference.PreferenceGroup {
        val densidade by uiPreferences.visualDensityPercent
            .collectAsState()
        val texto by uiPreferences.textSizePercent
            .collectAsState()
        return Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_visual_titulo),
            preferenceItems = listOf(
                Preference.PreferenceItem.SliderPreference(
                    preference = uiPreferences.visualDensityPercent,
                    title = stringResource(
                        MR.strings.ink_visual_densidade,
                    ),
                    subtitle = stringResource(
                        MR.strings.ink_visual_densidade_resumo,
                    ),
                    valueText = { "$it%" },
                    valueRange = 85..115 step 5,
                ),
                Preference.PreferenceItem.SliderPreference(
                    preference = uiPreferences.textSizePercent,
                    title = stringResource(
                        MR.strings.ink_visual_texto,
                    ),
                    subtitle = stringResource(
                        MR.strings.ink_visual_texto_resumo,
                    ),
                    valueText = { "$it%" },
                    valueRange = 85..130 step 5,
                ),
                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(
                        MR.strings.ink_visual_previa,
                    ),
                ) {
                    Column {
                        Text(
                            text = stringResource(
                                MR.strings.ink_visual_resumo,
                            ),
                            style = MaterialTheme
                                .typography.bodySmall,
                        )
                        Card(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(top = 12.dp),
                        ) {
                            Column(
                                modifier = Modifier.padding(16.dp),
                            ) {
                                Text(
                                    text = stringResource(
                                        MR.strings
                                            .ink_visual_previa_titulo,
                                    ),
                                    style = MaterialTheme
                                        .typography.titleMedium,
                                )
                                Text(
                                    text = stringResource(
                                        MR.strings
                                            .ink_visual_previa_texto,
                                    ),
                                    style = MaterialTheme
                                        .typography.bodyMedium,
                                    modifier = Modifier
                                        .padding(top = 4.dp),
                                )
                                Row(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(top = 8.dp),
                                    verticalAlignment =
                                    Alignment.CenterVertically,
                                ) {
                                    Text(
                                        text = "$densidade% · $texto%",
                                        style = MaterialTheme
                                            .typography.bodySmall,
                                        modifier = Modifier.weight(1f),
                                    )
                                    TextButton(
                                        onClick = {
                                            uiPreferences
                                                .visualDensityPercent
                                                .set(100)
                                            uiPreferences
                                                .textSizePercent
                                                .set(100)
                                        },
                                    ) {
                                        Text(
                                            stringResource(
                                                MR.strings
                                                    .ink_home_restaurar_padrao,
                                            ),
                                        )
                                    }
                                }
                            }
                        }
                    }
                },
            ),
        )
    }

    // INKVERSE pacote 233 (Etapa 7): preferencias de
    // conteudo que influenciam o Para voce local.
    @Composable
    private fun getContentGroup(
        uiPreferences: UiPreferences,
    ): Preference.PreferenceGroup {
        var generos by remember {
            mutableStateOf(uiPreferences.contentGenres.get())
        }
        var categorias by remember {
            mutableStateOf(uiPreferences.contentCategories.get())
        }
        val tiposSalvos by uiPreferences.contentTypes
            .collectAsState()
        val tipos = tiposSalvos.split(",")
            .map { it.trim() }
            .filter { it.isNotEmpty() }
            .toSet()
        val rotulosTipos = listOf(
            "manga" to stringResource(MR.strings.ink_mangas),
            "manhwa" to stringResource(
                MR.strings.ink_retro_formato_manhwa,
            ),
            "manhua" to stringResource(
                MR.strings.ink_retro_formato_manhua,
            ),
            "comic" to stringResource(
                MR.strings.ink_retro_formato_hq,
            ),
            "anime" to stringResource(MR.strings.ink_animes),
        )
        return Preference.PreferenceGroup(
            title = stringResource(
                MR.strings.ink_conteudo_preferencias,
            ),
            preferenceItems = listOf(
                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(
                        MR.strings.ink_conteudo_preferencias,
                    ),
                ) {
                    Column {
                        Text(
                            text = stringResource(
                                MR.strings.ink_conteudo_resumo,
                            ),
                            style = MaterialTheme
                                .typography.bodySmall,
                        )
                        OutlinedTextField(
                            value = generos,
                            onValueChange = {
                                generos = it
                                uiPreferences.contentGenres.set(it)
                            },
                            label = {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_conteudo_generos,
                                    ),
                                )
                            },
                            placeholder = {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_conteudo_generos_dica,
                                    ),
                                )
                            },
                            singleLine = true,
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(top = 12.dp),
                        )
                        OutlinedTextField(
                            value = categorias,
                            onValueChange = {
                                categorias = it
                                uiPreferences.contentCategories
                                    .set(it)
                            },
                            label = {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_conteudo_categorias,
                                    ),
                                )
                            },
                            placeholder = {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_conteudo_categorias_dica,
                                    ),
                                )
                            },
                            singleLine = true,
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(top = 12.dp),
                        )
                        Text(
                            text = stringResource(
                                MR.strings.ink_conteudo_tipos,
                            ),
                            style = MaterialTheme
                                .typography.titleSmall,
                            modifier = Modifier.padding(top = 12.dp),
                        )
                        rotulosTipos.forEach { (chave, rotulo) ->
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                verticalAlignment =
                                Alignment.CenterVertically,
                            ) {
                                Text(
                                    text = rotulo,
                                    modifier = Modifier.weight(1f),
                                )
                                Switch(
                                    checked = chave in tipos,
                                    onCheckedChange = { ligado ->
                                        val novos = if (ligado) {
                                            tipos + chave
                                        } else {
                                            tipos - chave
                                        }
                                        uiPreferences.contentTypes
                                            .set(
                                                novos
                                                    .joinToString(","),
                                            )
                                    },
                                )
                            }
                        }
                        TextButton(
                            onClick = {
                                generos = ""
                                categorias = ""
                                uiPreferences.contentGenres.set("")
                                uiPreferences.contentCategories
                                    .set("")
                                uiPreferences.contentTypes.set("")
                            },
                        ) {
                            Text(
                                stringResource(
                                    MR.strings.ink_conteudo_limpar,
                                ),
                            )
                        }
                    }
                },
            ),
        )
    }

    // INKVERSE pacote 235 (Etapa 7): recomendacoes
    // controladas, ultima fatia da etapa.
    @Composable
    private fun getRecommendationsGroup(
        uiPreferences: UiPreferences,
    ): Preference.PreferenceGroup {
        val context = LocalContext.current
        var confirmarLimpar by remember {
            mutableStateOf(false)
        }
        if (confirmarLimpar) {
            AlertDialog(
                onDismissRequest = {
                    confirmarLimpar = false
                },
                title = {
                    Text(
                        stringResource(
                            MR.strings
                                .ink_recomendacoes_limpar_titulo,
                        ),
                    )
                },
                text = {
                    Text(
                        stringResource(
                            MR.strings
                                .ink_recomendacoes_limpar_texto,
                        ),
                    )
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            confirmarLimpar = false
                            uiPreferences
                                .clearRecommendationData()
                            context.toast(
                                MR.strings
                                    .ink_recomendacoes_limpo,
                            )
                        },
                    ) {
                        Text(
                            stringResource(
                                MR.strings
                                    .ink_recomendacoes_limpar,
                            ),
                        )
                    }
                },
                dismissButton = {
                    TextButton(
                        onClick = {
                            confirmarLimpar = false
                        },
                    ) {
                        Text(
                            stringResource(
                                MR.strings
                                    .ink_recomendacoes_cancelar,
                            ),
                        )
                    }
                },
            )
        }
        return Preference.PreferenceGroup(
            title = stringResource(
                MR.strings.ink_recomendacoes_titulo,
            ),
            preferenceItems = listOf(
                Preference.PreferenceItem.SwitchPreference(
                    preference = uiPreferences
                        .recommendationsPersonalization,
                    title = stringResource(
                        MR.strings
                            .ink_recomendacoes_personalizacao,
                    ),
                    subtitle = stringResource(
                        MR.strings
                            .ink_recomendacoes_personalizacao_resumo,
                    ),
                ),
                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(
                        MR.strings.ink_recomendacoes_limpar,
                    ),
                ) {
                    Column {
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_recomendacoes_limpar_resumo,
                            ),
                            style = MaterialTheme
                                .typography.bodySmall,
                        )
                        TextButton(
                            onClick = {
                                confirmarLimpar = true
                            },
                        ) {
                            Text(
                                stringResource(
                                    MR.strings
                                        .ink_recomendacoes_limpar,
                                ),
                            )
                        }
                    }
                },
            ),
        )
    }

    // INKVERSE pacote 236 (Etapa 7, documento do
    // menu): personalizar o menu inferior com
    // previa, salvar, cancelar e restaurar padrao.
    // Nada muda na barra ate salvar.
    @Composable
    private fun getMenuGroup(
        uiPreferences: UiPreferences,
    ): Preference.PreferenceGroup {
        val context = LocalContext.current
        val ordemSalva by uiPreferences.bottomMenuOrder
            .collectAsState()
        val ocultosSalvos by uiPreferences
            .bottomMenuHidden.collectAsState()
        var ordem by remember(ordemSalva) {
            mutableStateOf(MenuConfig.ordem(ordemSalva))
        }
        var ocultos by remember(ocultosSalvos) {
            mutableStateOf(
                MenuConfig.ocultos(ocultosSalvos),
            )
        }
        val rotulos = mapOf(
            "inicio" to stringResource(
                MR.strings.ink_inicio,
            ),
            "biblioteca" to stringResource(
                MR.strings.label_library,
            ),
            "historico" to stringResource(
                MR.strings.ink_historico,
            ),
            "navegar" to stringResource(MR.strings.browse),
            "atualizacoes" to stringResource(
                MR.strings.label_recent_updates,
            ),
            "mais" to stringResource(MR.strings.label_more),
        )
        val visiveis = ordem.filter { it !in ocultos }
        return Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_menu_titulo),
            preferenceItems = listOf(
                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(
                        MR.strings.ink_menu_titulo,
                    ),
                ) {
                    Column {
                        Text(
                            text = stringResource(
                                MR.strings.ink_menu_resumo,
                            ),
                            style = MaterialTheme
                                .typography.bodySmall,
                        )
                        Text(
                            text = stringResource(
                                MR.strings.ink_menu_previa,
                            ),
                            style = MaterialTheme
                                .typography.titleSmall,
                            modifier = Modifier
                                .padding(top = 12.dp),
                        )
                        Card(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(vertical = 8.dp),
                        ) {
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(12.dp),
                            ) {
                                visiveis.forEach { chave ->
                                    Text(
                                        text = rotulos[chave]
                                            ?: chave,
                                        style = MaterialTheme
                                            .typography
                                            .labelSmall,
                                        modifier = Modifier
                                            .weight(1f),
                                    )
                                }
                            }
                        }
                        LinhasMenuInferior(
                            ordem = ordem,
                            ocultos = ocultos,
                            rotulos = rotulos,
                            onOrdem = { ordem = it },
                            onOcultos = { ocultos = it },
                        )
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                        ) {
                            TextButton(
                                onClick = {
                                    uiPreferences
                                        .bottomMenuOrder.set(
                                            ordem.joinToString(
                                                ",",
                                            ),
                                        )
                                    uiPreferences
                                        .bottomMenuHidden.set(
                                            ocultos
                                                .joinToString(
                                                    ",",
                                                ),
                                        )
                                    context.toast(
                                        MR.strings
                                            .ink_menu_salvo,
                                    )
                                },
                                modifier = Modifier.weight(1f),
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_menu_salvar,
                                    ),
                                )
                            }
                            TextButton(
                                onClick = {
                                    ordem = MenuConfig
                                        .ordem(ordemSalva)
                                    ocultos = MenuConfig
                                        .ocultos(
                                            ocultosSalvos,
                                        )
                                },
                                modifier = Modifier.weight(1f),
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_menu_cancelar,
                                    ),
                                )
                            }
                            TextButton(
                                onClick = {
                                    ordem = MenuConfig
                                        .destinosPadrao
                                    ocultos = MenuConfig
                                        .ocultosPadrao
                                },
                                modifier = Modifier.weight(1f),
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_home_restaurar_padrao,
                                    ),
                                )
                            }
                        }
                    }
                },
            ),
        )
    }
}

@Composable
private fun LinhasMenuInferior(
    ordem: List<String>,
    ocultos: Set<String>,
    rotulos: Map<String, String>,
    onOrdem: (List<String>) -> Unit,
    onOcultos: (Set<String>) -> Unit,
) {
    val visiveis = ordem.count { it !in ocultos }
    ordem.forEachIndexed { indice, chave ->
        val essencial = chave in MenuConfig.essenciais
        val mostrando = chave !in ocultos
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(text = rotulos[chave] ?: chave)
                if (essencial) {
                    Text(
                        text = stringResource(
                            MR.strings.ink_menu_essencial,
                        ),
                        style = MaterialTheme
                            .typography.bodySmall,
                    )
                }
            }
            IconButton(
                onClick = {
                    onOrdem(HomeConfig.mover(ordem, chave, -1))
                },
                enabled = indice > 0,
            ) {
                Icon(
                    imageVector =
                    MaterialSymbols.Rounded.KeyboardArrowUp,
                    contentDescription = stringResource(
                        MR.strings.ink_home_subir,
                    ),
                )
            }
            IconButton(
                onClick = {
                    onOrdem(HomeConfig.mover(ordem, chave, 1))
                },
                enabled = indice < ordem.lastIndex,
            ) {
                Icon(
                    imageVector =
                    MaterialSymbols.Rounded.KeyboardArrowDown,
                    contentDescription = stringResource(
                        MR.strings.ink_home_descer,
                    ),
                )
            }
            Switch(
                checked = mostrando,
                onCheckedChange = { mostrar ->
                    onOcultos(
                        if (mostrar) {
                            ocultos - chave
                        } else {
                            ocultos + chave
                        },
                    )
                },
                enabled = !essencial && if (mostrando) {
                    visiveis > MenuConfig.MINIMO_VISIVEL
                } else {
                    visiveis < MenuConfig.MAXIMO_VISIVEL
                },
            )
        }
    }
}

@Composable
private fun LinhasOrdemInicio(
    ordem: List<String>,
    ocultos: Set<String>,
    rotulos: Map<String, String>,
    onOrdem: (List<String>) -> Unit,
    onOcultos: (Set<String>) -> Unit,
) {
    ordem.forEachIndexed { indice, chave ->
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = rotulos[chave] ?: chave,
                modifier = Modifier.weight(1f),
            )
            IconButton(
                onClick = {
                    onOrdem(HomeConfig.mover(ordem, chave, -1))
                },
                enabled = indice > 0,
            ) {
                Icon(
                    imageVector =
                    MaterialSymbols.Rounded.KeyboardArrowUp,
                    contentDescription = stringResource(
                        MR.strings.ink_home_subir,
                    ),
                )
            }
            IconButton(
                onClick = {
                    onOrdem(HomeConfig.mover(ordem, chave, 1))
                },
                enabled = indice < ordem.lastIndex,
            ) {
                Icon(
                    imageVector =
                    MaterialSymbols.Rounded.KeyboardArrowDown,
                    contentDescription = stringResource(
                        MR.strings.ink_home_descer,
                    ),
                )
            }
            Switch(
                checked = chave !in ocultos,
                onCheckedChange = { mostrar ->
                    onOcultos(
                        if (mostrar) {
                            ocultos - chave
                        } else {
                            ocultos + chave
                        },
                    )
                },
            )
        }
    }
}

// INKVERSE pacote 351: editor do estilo de
// container por aba, igual ao container do
// AniZen (Apache 2.0, adaptado com credito).
// Tocar no estilo troca Padrao, Container
// e Simples daquela aba, valendo na hora.
@Composable
private fun EditorEstiloContainerAbas(
    uiPreferences: UiPreferences,
) {
    val salvo by uiPreferences.estiloContainerAbas
        .collectAsState()
    val estilos = analisarEstilosContainer(salvo)
    val nomes = mapOf(
        "inicio" to stringResource(MR.strings.ink_inicio),
        "biblioteca" to stringResource(
            MR.strings.ink_minha_lista,
        ),
        "atualizacoes" to stringResource(
            MR.strings.ink_atualizacoes,
        ),
        "historico" to stringResource(
            MR.strings.ink_historico,
        ),
        "navegar" to stringResource(MR.strings.ink_navegar),
        "mais" to stringResource(MR.strings.label_more),
    )
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
    ) {
        Text(
            text = stringResource(
                MR.strings.ink_estilo_container_abas_ajuda,
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        ABAS_CONTAINER.forEach { chave ->
            val estilo = estilos[chave]
                ?: EstiloContainer.PADRAO
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    text = nomes[chave] ?: chave,
                    modifier = Modifier.weight(1f),
                    style = MaterialTheme.typography.bodyMedium,
                )
                TextButton(
                    onClick = {
                        val proximo = when (estilo) {
                            EstiloContainer.PADRAO ->
                                EstiloContainer.CONTAINER
                            EstiloContainer.CONTAINER ->
                                EstiloContainer.SIMPLES
                            EstiloContainer.SIMPLES ->
                                EstiloContainer.PADRAO
                        }
                        uiPreferences.estiloContainerAbas.set(
                            codificarEstilosContainer(
                                estilos + (chave to proximo),
                            ),
                        )
                    },
                ) {
                    Text(
                        text = when (estilo) {
                            EstiloContainer.PADRAO ->
                                stringResource(
                                    MR.strings
                                        .ink_container_padrao,
                                )
                            EstiloContainer.CONTAINER ->
                                stringResource(
                                    MR.strings
                                        .ink_container_cartao,
                                )
                            EstiloContainer.SIMPLES ->
                                stringResource(
                                    MR.strings
                                        .ink_container_simples,
                                )
                        },
                    )
                }
            }
        }
    }
}

private val DateFormats = listOf(
    "", // Default
    "MM/dd/yy",
    "dd/MM/yy",
    "yyyy-MM-dd",
    "dd MMM yyyy",
    "MMM dd, yyyy",
)
