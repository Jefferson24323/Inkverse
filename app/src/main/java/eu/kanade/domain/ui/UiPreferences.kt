package eu.kanade.domain.ui

import android.text.format.DateFormat
import app.inkverse.feature.home.discovery.PersistentHomePreferenceInteractionStore
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.SingleIn
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.domain.ui.model.AppTheme
import eu.kanade.domain.ui.model.FormaCapa
import eu.kanade.domain.ui.model.TabletUiMode
import eu.kanade.domain.ui.model.ThemeMode
import eu.kanade.domain.ui.model.TimeFormat
import eu.kanade.tachiyomi.util.system.isDynamicColorAvailable
import logcat.LogPriority
import tachiyomi.core.common.preference.Preference
import tachiyomi.core.common.preference.PreferenceStore
import tachiyomi.core.common.preference.getEnum
import tachiyomi.core.common.util.system.logcat
import java.time.format.DateTimeFormatter
import java.time.format.DateTimeFormatterBuilder
import java.time.format.FormatStyle
import java.util.Locale

@Inject
@SingleIn(AppScope::class)
class UiPreferences(
    private val preferenceStore: PreferenceStore,
) {

    val themeMode: Preference<ThemeMode> = preferenceStore.getEnum("pref_theme_mode_key", ThemeMode.SYSTEM)

    // Padrao do INKVERSE: roxo/ciano. O tema dinamico continua na lista.
    val appTheme: Preference<AppTheme> = preferenceStore.getEnum(
        "pref_app_theme",
        AppTheme.DEFAULT,
    )

    val themeDarkAmoled: Preference<Boolean> = preferenceStore.getBoolean("pref_theme_dark_amoled_key", false)

    // Layout do app (INKVERSE, Netflix, Crunchyroll, Kototoro...).
    // So a cara das telas; o tema de cor continua valendo por cima.
    val appLayout: Preference<AppLayout> = preferenceStore.getEnum(
        "pref_app_layout",
        AppLayout.INKVERSE,
    )

    // INKVERSE pacote 288 (editotsu): forma da
    // capa por cima do layout; PADRAO mantem o
    // canto de cada layout.
    val formaCapa: Preference<FormaCapa> = preferenceStore.getEnum(
        "pref_forma_capa",
        FormaCapa.PADRAO,
    )

    val relativeTime: Preference<Boolean> = preferenceStore.getBoolean("relative_time_v2", true)

    // INKVERSE pacote 217 (Etapa 1): reduzir animacoes,
    // nasce desligado; quem liga ve espera parada.
    val reduceAnimations: Preference<Boolean> =
        preferenceStore.getBoolean("pref_reduce_animations", false)

    // INKVERSE pacote 351: estilo de container
    // por aba, igual ao container do AniZen.
    // Vazio = padrao em todas, visual de antes.
    val estiloContainerAbas: Preference<String> =
        preferenceStore.getString(
            "pref_estilo_container_abas",
            "",
        )

    // INKVERSE pacote 351: vidro fosco nas
    // barras, nasce desligado.
    val vidroFoscoBarra: Preference<Boolean> =
        preferenceStore.getBoolean(
            "pref_vidro_fosco_barra",
            false,
        )

    // INKVERSE pacote 232 (Etapa 7): Home configuravel,
    // ordem/ocultos vazios = padrao dos prints.
    val homeSectionsOrder: Preference<String> =
        preferenceStore.getString("pref_home_sections_order", "")
    val homeSectionsHidden: Preference<String> =
        preferenceStore.getString("pref_home_sections_hidden", "")
    val homeShortcutsOrder: Preference<String> =
        preferenceStore.getString("pref_home_shortcuts_order", "")
    val homeShortcutsHidden: Preference<String> =
        preferenceStore.getString("pref_home_shortcuts_hidden", "")

    // INKVERSE pacote 233 (Etapa 7): preferencias de
    // conteudo, vazias = sem preferencia declarada.
    val contentGenres: Preference<String> =
        preferenceStore.getString("pref_content_genres", "")
    val contentCategories: Preference<String> =
        preferenceStore.getString("pref_content_categories", "")
    val contentTypes: Preference<String> =
        preferenceStore.getString("pref_content_types", "")

    // INKVERSE pacote 234 (Etapa 7): personalizacao
    // visual fina. 100 = visual aprovado nos prints.
    val visualDensityPercent: Preference<Int> =
        preferenceStore.getInt("pref_visual_density_percent", 100)
    val textSizePercent: Preference<Int> =
        preferenceStore.getInt("pref_text_size_percent", 100)

    // INKVERSE pacote 235 (Etapa 7): recomendacoes
    // controladas. Personalizacao ligada por padrao
    // como ja era; desligada, nada e coletado e o
    // Para voce volta a ordem normal.
    val recommendationsPersonalization: Preference<Boolean> =
        preferenceStore.getBoolean(
            "pref_recommendations_personalization",
            true,
        )
    val recommendationsClearedAt: Preference<Long> =
        preferenceStore.getLong(
            "pref_recommendations_cleared_at",
            0L,
        )

    // INKVERSE pacote 236 (Etapa 7, documento do
    // menu): menu inferior personalizavel, ordem e
    // ocultos vazios = padrao dos prints.
    val bottomMenuOrder: Preference<String> =
        preferenceStore.getString(
            "pref_bottom_menu_order",
            "",
        )
    val bottomMenuHidden: Preference<String> =
        preferenceStore.getString(
            "pref_bottom_menu_hidden",
            "",
        )

    // Apaga so as interacoes locais aprendidas e marca
    // o instante: historico antigo nao recoletado, so
    // leitura/episodio novo alimenta o perfil de novo.
    // Biblioteca, historico e progresso nao sao tocados.
    fun clearRecommendationData() {
        PersistentHomePreferenceInteractionStore(
            preferenceStore,
        ).clear()
        recommendationsClearedAt.set(
            System.currentTimeMillis(),
        )
    }

    val dateFormat: Preference<String> = preferenceStore.getString("app_date_format", "")

    val timeFormat: Preference<TimeFormat> = preferenceStore.getEnum("app_time_format", TimeFormat.FOLLOW_LANGUAGE)

    val tabletUiMode: Preference<TabletUiMode> = preferenceStore.getEnum("tablet_ui_mode", TabletUiMode.AUTOMATIC)

    val imagesInDescription: Preference<Boolean> = preferenceStore.getBoolean("pref_render_images_description", true)

    companion object {
        fun dateFormat(format: String, locale: Locale): DateTimeFormatter = when (format) {
            "" -> DateTimeFormatter.ofLocalizedDate(FormatStyle.SHORT).withLocale(locale)
            else -> DateTimeFormatter.ofPattern(format, locale)
        }

        fun timeFormat(timeFormat: TimeFormat, locale: Locale, is24HourSystem: Boolean): DateTimeFormatter {
            val use24Hours = when (timeFormat) {
                TimeFormat.FOLLOW_LANGUAGE -> {
                    return DateTimeFormatter.ofLocalizedTime(FormatStyle.SHORT).withLocale(locale)
                }

                TimeFormat.FOLLOW_SYSTEM -> is24HourSystem
                TimeFormat.HOURS_24 -> true
                TimeFormat.HOURS_12 -> false
            }

            val skeleton = if (use24Hours) "Hm" else "hm"
            val pattern = DateFormat.getBestDateTimePattern(locale, skeleton)
            return try {
                DateTimeFormatter.ofPattern(pattern, locale)
            } catch (e: IllegalArgumentException) {
                val fallbackPattern = if (use24Hours) "HH:mm" else "h:mm a"
                logcat(LogPriority.ERROR, e) {
                    "Failed to apply best pattern ('$pattern'), falling back to '$fallbackPattern'"
                }
                DateTimeFormatter.ofPattern(fallbackPattern, locale)
            }
        }

        fun dateTimeFormat(
            dateFormat: String,
            timeFormat: TimeFormat,
            locale: Locale,
            is24HourSystem: Boolean,
        ): DateTimeFormatter {
            return DateTimeFormatterBuilder()
                .append(dateFormat(dateFormat, locale))
                .appendLiteral(' ')
                .append(timeFormat(timeFormat, locale, is24HourSystem))
                .toFormatter(locale)
        }
    }
}
