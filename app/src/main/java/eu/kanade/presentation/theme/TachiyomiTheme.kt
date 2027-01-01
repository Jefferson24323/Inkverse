package eu.kanade.presentation.theme

import android.content.Context
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialExpressiveTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.domain.ui.model.AppTheme
import eu.kanade.presentation.theme.colorscheme.BaseColorScheme
import eu.kanade.presentation.theme.colorscheme.CatppuccinColorScheme
import eu.kanade.presentation.theme.colorscheme.CrimsonColorScheme
import eu.kanade.presentation.theme.colorscheme.ForestColorScheme
import eu.kanade.presentation.theme.colorscheme.GoldColorScheme
import eu.kanade.presentation.theme.colorscheme.GreenAppleColorScheme
import eu.kanade.presentation.theme.colorscheme.LavenderColorScheme
import eu.kanade.presentation.theme.colorscheme.MidnightDuskColorScheme
import eu.kanade.presentation.theme.colorscheme.MonetColorScheme
import eu.kanade.presentation.theme.colorscheme.MonochromeColorScheme
import eu.kanade.presentation.theme.colorscheme.NordColorScheme
import eu.kanade.presentation.theme.colorscheme.OceanColorScheme
import eu.kanade.presentation.theme.colorscheme.SakuraColorScheme
import eu.kanade.presentation.theme.colorscheme.StrawberryColorScheme
import eu.kanade.presentation.theme.colorscheme.SunsetColorScheme
import eu.kanade.presentation.theme.colorscheme.TachiyomiColorScheme
import eu.kanade.presentation.theme.colorscheme.TakoColorScheme
import eu.kanade.presentation.theme.colorscheme.TealTurqoiseColorScheme
import eu.kanade.presentation.theme.colorscheme.TidalWaveColorScheme
import eu.kanade.presentation.theme.colorscheme.TokyoNightColorScheme
import eu.kanade.presentation.theme.colorscheme.YinYangColorScheme
import eu.kanade.presentation.theme.colorscheme.YotsubaColorScheme
import mihon.app.di.appGraph
import tachiyomi.presentation.core.util.collectAsState

@Composable
fun TachiyomiTheme(
    appTheme: AppTheme? = null,
    amoled: Boolean? = null,
    content: @Composable () -> Unit,
) {
    val context = LocalContext.current
    val uiPreferences = remember { context.appGraph.uiPreferences }
    val appLayout by uiPreferences.appLayout.collectAsState()
    // INKVERSE pacote 288 (editotsu): forma da
    // capa reativa, igual ao layout.
    val formaCapa by uiPreferences.formaCapa.collectAsState()
    // INKVERSE pacote 239: preto absoluto reativo,
    // igual ao layout; ligar/desligar muda na hora.
    val pretoAbsolutoPref by uiPreferences
        .themeDarkAmoled.collectAsState()
    val sistemaEscuro = isSystemInDarkTheme()
    val pretoAbsoluto = (amoled ?: pretoAbsolutoPref) &&
        (sistemaEscuro || appLayout != AppLayout.INKVERSE)
    val densidadePercentual by uiPreferences
        .visualDensityPercent.collectAsState()
    val textoPercentual by uiPreferences
        .textSizePercent.collectAsState()
    BaseTachiyomiTheme(
        appTheme = appTheme ?: uiPreferences.appTheme.get(),
        isAmoled = amoled ?: pretoAbsolutoPref,
        content = {
            CompositionLocalProvider(
                LocalAppLayout provides appLayout,
                LocalFormaCapa provides formaCapa,
            ) {
                // Layout pinta o app inteiro: paleta e tipografia dele
                // sobre o tema de cor escolhido, em todas as telas.
                val esquemaBase = MaterialTheme.colorScheme
                val tipografiaBase = MaterialTheme.typography
                val esquema = remember(
                    appLayout,
                    esquemaBase,
                    pretoAbsoluto,
                ) {
                    esquemaBase.aplicarLayout(
                        appLayout,
                        pretoAbsoluto,
                    )
                }
                val tipografia = remember(appLayout, tipografiaBase) {
                    appLayout.tipografia(tipografiaBase)
                }
                // INKVERSE pacote 234 (Etapa 7): densidade
                // e texto finos; 100% mantem o visual dos
                // prints e a escala de fonte do sistema.
                val densidadeBase = LocalDensity.current
                val densidade = remember(
                    densidadeBase,
                    densidadePercentual,
                    textoPercentual,
                ) {
                    Density(
                        density = densidadeBase.density *
                            densidadePercentual / 100f,
                        fontScale = densidadeBase.fontScale *
                            textoPercentual / 100f,
                    )
                }
                CompositionLocalProvider(
                    LocalDensity provides densidade,
                ) {
                    MaterialTheme(
                        colorScheme = esquema,
                        typography = tipografia,
                        shapes = appLayout.formas(),
                        content = content,
                    )
                }
            }
        },
    )
}

@Composable
fun TachiyomiPreviewTheme(
    appTheme: AppTheme = AppTheme.DEFAULT,
    isAmoled: Boolean = false,
    content: @Composable () -> Unit,
) = BaseTachiyomiTheme(appTheme, isAmoled, content)

@Composable
private fun BaseTachiyomiTheme(
    appTheme: AppTheme,
    isAmoled: Boolean,
    content: @Composable () -> Unit,
) {
    val context = LocalContext.current
    val isDark = isSystemInDarkTheme()
    MaterialExpressiveTheme(
        colorScheme = remember(appTheme, isDark, isAmoled) {
            getThemeColorScheme(
                context = context,
                appTheme = appTheme,
                isDark = isDark,
                isAmoled = isAmoled,
            )
        },
        content = content,
    )
}

private fun getThemeColorScheme(
    context: Context,
    appTheme: AppTheme,
    isDark: Boolean,
    isAmoled: Boolean,
): ColorScheme {
    val colorScheme = if (appTheme == AppTheme.MONET) {
        MonetColorScheme(context)
    } else {
        colorSchemes.getOrDefault(appTheme, TachiyomiColorScheme)
    }
    return colorScheme.getColorScheme(
        isDark = isDark,
        isAmoled = isAmoled,
        overrideDarkSurfaceContainers = appTheme != AppTheme.MONET,
    )
}

private val colorSchemes: Map<AppTheme, BaseColorScheme> = mapOf(
    AppTheme.DEFAULT to TachiyomiColorScheme,
    AppTheme.CATPPUCCIN to CatppuccinColorScheme,
    AppTheme.TOKYONIGHT to TokyoNightColorScheme,
    AppTheme.GREEN_APPLE to GreenAppleColorScheme,
    AppTheme.LAVENDER to LavenderColorScheme,
    AppTheme.MIDNIGHT_DUSK to MidnightDuskColorScheme,
    AppTheme.MONOCHROME to MonochromeColorScheme,
    AppTheme.NORD to NordColorScheme,
    AppTheme.STRAWBERRY_DAIQUIRI to StrawberryColorScheme,
    AppTheme.TAKO to TakoColorScheme,
    AppTheme.TEALTURQUOISE to TealTurqoiseColorScheme,
    AppTheme.TIDAL_WAVE to TidalWaveColorScheme,
    AppTheme.YINYANG to YinYangColorScheme,
    AppTheme.YOTSUBA to YotsubaColorScheme,
    AppTheme.SAKURA to SakuraColorScheme,
    AppTheme.OCEAN to OceanColorScheme,
    AppTheme.FOREST to ForestColorScheme,
    AppTheme.SUNSET to SunsetColorScheme,
    AppTheme.GOLD to GoldColorScheme,
    AppTheme.CRIMSON to CrimsonColorScheme,
)
