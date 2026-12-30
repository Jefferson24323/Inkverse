# Pacote 156 - layout muda o app todo (pedido do Jefferson, 2026-12-30:
# "Layout so muda a barra de baix, em vez dele todo, quando mudasse
# ficasse igual ao tema escolhido").
#
# Sobre o main com 11-155, sem desfazer nada. O pacote 74 so trocava
# barra de baixo, cantos e formas; agora cada layout aplica a
# identidade dele no app inteiro pelo tema global (TachiyomiTheme):
# fundo, superficies, cartoes, destaque, texto, bordas e tipografia
# de todas as telas (Inicio, Biblioteca, Navegar, Historico, Mais,
# detalhes, listas e grades), alem de gradiente de heroi e fileiras
# maiores no Inicio, espacamento/tamanho de capa na grade da
# Biblioteca, borda sutil nas capas e previa fiel no seletor.
# INKVERSE continua o padrao e intocado. Kototoro mantem a cor de
# destaque do tema de cor escolhido (pacote 72); nos layouts de
# streaming o destaque e o da identidade deles e o fundo e escuro
# como nos apps de referencia, mesmo com tema claro. Inspiracao
# visual generica, sem logo nem marca. Descricoes do seletor viram
# recurso de idioma (pacote 75). Nao altera .github/workflows/.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()

APP_LAYOUT = r'''package eu.kanade.domain.ui.model

// Layout do app escolhido em Configuracoes -> Aparencia. Muda a cara
// do app inteiro (fundo, cartoes, destaque, tipografia, espacamento,
// capas e barra de baixo); nenhuma funcao muda. Os nomes sao
// referencia visual generica, sem logo nem marca de outro app dentro
// do INKVERSE. As descricoes do seletor ficam nos recursos de idioma.
enum class AppLayout(val nome: String) {
    INKVERSE("INKVERSE"),
    NETFLIX("Netflix"),
    CRUNCHYROLL("Crunchyroll"),
    KOTOTORO("Kototoro"),
    PRIME_VIDEO("Prime Video"),
    DISNEY("Disney+"),
}
'''

TOKENS = r'''package eu.kanade.presentation.theme

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import eu.kanade.domain.ui.model.AppLayout

// Layout escolhido, disponivel pra qualquer tela sem passar parametro.
// Quem fornece e o TachiyomiTheme, lendo a preferencia: trocar em
// Configuracoes -> Aparencia muda na hora, sem reiniciar o app.
val LocalAppLayout = compositionLocalOf { AppLayout.INKVERSE }

// Paleta completa de cada layout: e ela que pinta o app inteiro
// (fundo, superficies, cartoes, destaque, texto e bordas) pelo tema
// global, nao so a barra de baixo. Inspiracao visual generica dos
// servicos de streaming, sem logo nem marca.
data class PaletaLayout(
    val fundo: Color,
    val superficie: Color,
    val cartao: Color,
    val cartaoAlto: Color,
    val destaque: Color,
    val sobreDestaque: Color,
    val secundaria: Color,
    val texto: Color,
    val textoSuave: Color,
    val borda: Color,
    val barra: Color,
)

// INKVERSE nao tem paleta propria: usa o tema de cor escolhido do
// jeito que sempre foi.
val AppLayout.paletaLayout: PaletaLayout?
    get() = when (this) {
        AppLayout.INKVERSE -> null

        AppLayout.NETFLIX -> PaletaLayout(
            fundo = Color(0xFF000000),
            superficie = Color(0xFF141414),
            cartao = Color(0xFF1F1F1F),
            cartaoAlto = Color(0xFF2A2A2A),
            destaque = Color(0xFFE50914),
            sobreDestaque = Color(0xFFFFFFFF),
            secundaria = Color(0xFFB3B3B3),
            texto = Color(0xFFFFFFFF),
            textoSuave = Color(0xFFB3B3B3),
            borda = Color(0xFF4D4D4D),
            barra = Color(0xFF000000),
        )

        AppLayout.CRUNCHYROLL -> PaletaLayout(
            fundo = Color(0xFF0B1622),
            superficie = Color(0xFF101C2B),
            cartao = Color(0xFF16263A),
            cartaoAlto = Color(0xFF1E334D),
            destaque = Color(0xFFF47521),
            sobreDestaque = Color(0xFFFFFFFF),
            secundaria = Color(0xFF8ECAE6),
            texto = Color(0xFFFFFFFF),
            textoSuave = Color(0xFFA8BCD0),
            borda = Color(0xFF2E4A66),
            barra = Color(0xFF0B1622),
        )

        AppLayout.KOTOTORO -> PaletaLayout(
            fundo = Color(0xFF121018),
            superficie = Color(0xFF1B1826),
            cartao = Color(0xFF241F33),
            cartaoAlto = Color(0xFF2F2845),
            destaque = Color(0xFF8B7CF6),
            sobreDestaque = Color(0xFF17102E),
            secundaria = Color(0xFF7DD3FC),
            texto = Color(0xFFF4F1FF),
            textoSuave = Color(0xFFB8B2CC),
            borda = Color(0xFF3D3557),
            barra = Color(0xFF1B1826),
        )

        AppLayout.PRIME_VIDEO -> PaletaLayout(
            fundo = Color(0xFF0F171E),
            superficie = Color(0xFF1A242F),
            cartao = Color(0xFF232F3E),
            cartaoAlto = Color(0xFF2E3D4F),
            destaque = Color(0xFF00A8E1),
            sobreDestaque = Color(0xFF04222E),
            secundaria = Color(0xFF79B8F3),
            texto = Color(0xFFFFFFFF),
            textoSuave = Color(0xFFA9B7C6),
            borda = Color(0xFF37475A),
            barra = Color(0xFF131A22),
        )

        AppLayout.DISNEY -> PaletaLayout(
            fundo = Color(0xFF040714),
            superficie = Color(0xFF0C1226),
            cartao = Color(0xFF141B36),
            cartaoAlto = Color(0xFF1D2748),
            destaque = Color(0xFF2E6BFF),
            sobreDestaque = Color(0xFFFFFFFF),
            secundaria = Color(0xFF7DD3FC),
            texto = Color(0xFFFFFFFF),
            textoSuave = Color(0xFFAAB6D8),
            borda = Color(0xFF2A3560),
            barra = Color(0xFF070B1D),
        )
    }

// Aplica a paleta do layout sobre o esquema do tema de cor escolhido.
// O terciario continua sendo o do tema de cor (pacote 72) e o
// Kototoro mantem tambem o destaque dele; nos layouts de streaming o
// fundo e escuro como nos apps de referencia, mesmo com tema claro.
fun ColorScheme.aplicarLayout(layout: AppLayout): ColorScheme {
    val paleta = layout.paletaLayout ?: return this
    val manterDestaque = layout == AppLayout.KOTOTORO
    return copy(
        primary = if (manterDestaque) primary else paleta.destaque,
        onPrimary = if (manterDestaque) onPrimary else paleta.sobreDestaque,
        primaryContainer = paleta.cartaoAlto,
        onPrimaryContainer = paleta.texto,
        secondary = if (manterDestaque) secondary else paleta.secundaria,
        onSecondary = if (manterDestaque) onSecondary else paleta.fundo,
        secondaryContainer = paleta.cartaoAlto,
        onSecondaryContainer = paleta.texto,
        surfaceTint = paleta.destaque,
        background = paleta.fundo,
        onBackground = paleta.texto,
        surface = paleta.superficie,
        onSurface = paleta.texto,
        surfaceVariant = paleta.cartao,
        onSurfaceVariant = paleta.textoSuave,
        surfaceContainerLowest = paleta.fundo,
        surfaceContainerLow = paleta.superficie,
        surfaceContainer = paleta.cartao,
        surfaceContainerHigh = paleta.cartaoAlto,
        surfaceContainerHighest = paleta.cartaoAlto,
        outline = paleta.borda,
        outlineVariant = paleta.borda,
        inverseSurface = paleta.texto,
        inverseOnSurface = paleta.fundo,
        inversePrimary = paleta.destaque,
    )
}

// Tipografia de cada layout: titulos de secao maiores e mais fortes
// nos streamings, leitura mais relaxada no Kototoro.
fun AppLayout.tipografia(base: Typography): Typography = when (this) {
    AppLayout.INKVERSE -> base

    AppLayout.NETFLIX -> base.copy(
        headlineMedium = base.headlineMedium.copy(
            fontWeight = FontWeight.Bold,
            letterSpacing = (-0.5).sp,
        ),
        titleLarge = base.titleLarge.copy(
            fontSize = 24.sp,
            fontWeight = FontWeight.Bold,
            letterSpacing = (-0.5).sp,
        ),
        titleMedium = base.titleMedium.copy(
            fontSize = 17.sp,
            fontWeight = FontWeight.Bold,
        ),
        bodyMedium = base.bodyMedium.copy(fontSize = 15.sp),
    )

    AppLayout.CRUNCHYROLL -> base.copy(
        headlineMedium = base.headlineMedium.copy(fontWeight = FontWeight.ExtraBold),
        titleLarge = base.titleLarge.copy(
            fontSize = 23.sp,
            fontWeight = FontWeight.ExtraBold,
        ),
        titleMedium = base.titleMedium.copy(
            fontSize = 17.sp,
            fontWeight = FontWeight.Bold,
        ),
    )

    AppLayout.KOTOTORO -> base.copy(
        titleLarge = base.titleLarge.copy(
            fontSize = 23.sp,
            fontWeight = FontWeight.SemiBold,
        ),
        titleMedium = base.titleMedium.copy(
            fontSize = 17.sp,
            fontWeight = FontWeight.SemiBold,
        ),
        bodyMedium = base.bodyMedium.copy(
            fontSize = 15.sp,
            lineHeight = 22.sp,
        ),
    )

    AppLayout.PRIME_VIDEO -> base.copy(
        headlineMedium = base.headlineMedium.copy(fontWeight = FontWeight.Bold),
        titleLarge = base.titleLarge.copy(
            fontSize = 23.sp,
            fontWeight = FontWeight.Bold,
        ),
        titleMedium = base.titleMedium.copy(
            fontSize = 17.sp,
            fontWeight = FontWeight.SemiBold,
        ),
    )

    AppLayout.DISNEY -> base.copy(
        headlineMedium = base.headlineMedium.copy(fontWeight = FontWeight.Bold),
        titleLarge = base.titleLarge.copy(
            fontSize = 24.sp,
            fontWeight = FontWeight.Bold,
        ),
        titleMedium = base.titleMedium.copy(
            fontSize = 17.sp,
            fontWeight = FontWeight.SemiBold,
        ),
        bodyMedium = base.bodyMedium.copy(fontSize = 15.sp),
    )
}

// Gradiente de heroi do Inicio: tom da identidade no topo caindo pro
// fundo. INKVERSE transparente, do jeito que sempre foi.
val AppLayout.gradienteHeroi: List<Color>
    get() = when (this) {
        AppLayout.INKVERSE -> listOf(Color.Transparent, Color.Transparent)
        AppLayout.NETFLIX -> listOf(Color(0xFF2A0508), Color(0xFF000000))
        AppLayout.CRUNCHYROLL -> listOf(Color(0xFF1B2A3D), Color(0xFF0B1622))
        AppLayout.KOTOTORO -> listOf(Color(0xFF241E3A), Color(0xFF121018))
        AppLayout.PRIME_VIDEO -> listOf(Color(0xFF14324A), Color(0xFF0F171E))
        AppLayout.DISNEY -> listOf(Color(0xFF12275E), Color(0xFF040714))
    }

// Gradiente de destaque (borda de cartao, previa do seletor).
val AppLayout.gradienteDestaque: List<Color>
    get() = when (this) {
        AppLayout.INKVERSE -> listOf(Color(0xFF7C3AED), Color(0xFF06B6D4))
        AppLayout.NETFLIX -> listOf(Color(0xFFE50914), Color(0xFF831010))
        AppLayout.CRUNCHYROLL -> listOf(Color(0xFFF47521), Color(0xFFFFB25E))
        AppLayout.KOTOTORO -> listOf(Color(0xFF8B7CF6), Color(0xFF7DD3FC))
        AppLayout.PRIME_VIDEO -> listOf(Color(0xFF00A8E1), Color(0xFF146EB4))
        AppLayout.DISNEY -> listOf(Color(0xFF2E6BFF), Color(0xFF7DD3FC))
    }

// Espacamento entre secoes do Inicio e entre capas da grade.
val AppLayout.espacamentoSecoes: Dp
    get() = when (this) {
        AppLayout.INKVERSE -> 16.dp
        AppLayout.NETFLIX -> 20.dp
        AppLayout.CRUNCHYROLL -> 18.dp
        AppLayout.KOTOTORO -> 20.dp
        AppLayout.PRIME_VIDEO -> 18.dp
        AppLayout.DISNEY -> 20.dp
    }

val AppLayout.espacamentoGrade: Dp
    get() = when (this) {
        AppLayout.INKVERSE -> 4.dp
        AppLayout.NETFLIX -> 6.dp
        AppLayout.CRUNCHYROLL -> 8.dp
        AppLayout.KOTOTORO -> 10.dp
        AppLayout.PRIME_VIDEO -> 8.dp
        AppLayout.DISNEY -> 10.dp
    }

// Largura minima da capa na grade adaptativa da Biblioteca: capas
// maiores nos streamings, como nas fileiras deles.
val AppLayout.larguraMinimaGrade: Dp
    get() = when (this) {
        AppLayout.INKVERSE -> 128.dp
        AppLayout.NETFLIX -> 140.dp
        AppLayout.CRUNCHYROLL -> 132.dp
        AppLayout.KOTOTORO -> 124.dp
        AppLayout.PRIME_VIDEO -> 136.dp
        AppLayout.DISNEY -> 140.dp
    }

// Largura da capa nas fileiras do Inicio.
val AppLayout.larguraCapaFileira: Dp
    get() = when (this) {
        AppLayout.INKVERSE -> 110.dp
        AppLayout.NETFLIX -> 132.dp
        AppLayout.CRUNCHYROLL -> 124.dp
        AppLayout.KOTOTORO -> 118.dp
        AppLayout.PRIME_VIDEO -> 128.dp
        AppLayout.DISNEY -> 128.dp
    }

// Titulo de secao grande e forte, como nos streamings.
val AppLayout.tituloSecaoGrande: Boolean
    get() = when (this) {
        AppLayout.INKVERSE, AppLayout.KOTOTORO -> false
        AppLayout.NETFLIX, AppLayout.CRUNCHYROLL,
        AppLayout.PRIME_VIDEO, AppLayout.DISNEY -> true
    }

// Borda sutil na capa, pra destacar do fundo escuro.
val AppLayout.bordaCapa: Color?
    get() = when (this) {
        AppLayout.INKVERSE, AppLayout.KOTOTORO -> null
        AppLayout.NETFLIX, AppLayout.CRUNCHYROLL -> Color(0x2EFFFFFF)
        AppLayout.PRIME_VIDEO -> Color(0x3300A8E1)
        AppLayout.DISNEY -> Color(0x332E6BFF)
    }

// Cantos de cada layout. As cores continuam vindo do tema de cor
// escolhido (pacote 72) onde o layout nao define as dele.
val AppLayout.cantoCapa: Dp
    get() = when (this) {
        AppLayout.INKVERSE -> 12.dp
        AppLayout.NETFLIX -> 4.dp
        AppLayout.CRUNCHYROLL -> 8.dp
        AppLayout.KOTOTORO -> 16.dp
        AppLayout.PRIME_VIDEO -> 10.dp
        AppLayout.DISNEY -> 12.dp
    }

val AppLayout.cantoCartao: Dp
    get() = when (this) {
        AppLayout.INKVERSE -> 24.dp
        AppLayout.NETFLIX -> 8.dp
        AppLayout.CRUNCHYROLL -> 12.dp
        AppLayout.KOTOTORO -> 28.dp
        AppLayout.PRIME_VIDEO -> 14.dp
        AppLayout.DISNEY -> 20.dp
    }

// Barra de baixo flutuante (pilula solta) ou reta colada na borda.
val AppLayout.barraFlutuante: Boolean
    get() = when (this) {
        AppLayout.INKVERSE, AppLayout.KOTOTORO, AppLayout.DISNEY -> true
        AppLayout.NETFLIX, AppLayout.CRUNCHYROLL, AppLayout.PRIME_VIDEO -> false
    }

fun AppLayout.formas(): Shapes = when (this) {
    AppLayout.INKVERSE -> Shapes(
        extraSmall = RoundedCornerShape(8.dp),
        small = RoundedCornerShape(12.dp),
        medium = RoundedCornerShape(16.dp),
        large = RoundedCornerShape(24.dp),
        extraLarge = RoundedCornerShape(32.dp),
    )

    AppLayout.NETFLIX -> Shapes(
        extraSmall = RoundedCornerShape(2.dp),
        small = RoundedCornerShape(4.dp),
        medium = RoundedCornerShape(6.dp),
        large = RoundedCornerShape(8.dp),
        extraLarge = RoundedCornerShape(12.dp),
    )

    AppLayout.CRUNCHYROLL -> Shapes(
        extraSmall = RoundedCornerShape(4.dp),
        small = RoundedCornerShape(8.dp),
        medium = RoundedCornerShape(12.dp),
        large = RoundedCornerShape(16.dp),
        extraLarge = RoundedCornerShape(20.dp),
    )

    AppLayout.KOTOTORO -> Shapes(
        extraSmall = RoundedCornerShape(12.dp),
        small = RoundedCornerShape(16.dp),
        medium = RoundedCornerShape(24.dp),
        large = RoundedCornerShape(32.dp),
        extraLarge = RoundedCornerShape(40.dp),
    )

    AppLayout.PRIME_VIDEO -> Shapes(
        extraSmall = RoundedCornerShape(6.dp),
        small = RoundedCornerShape(10.dp),
        medium = RoundedCornerShape(14.dp),
        large = RoundedCornerShape(18.dp),
        extraLarge = RoundedCornerShape(24.dp),
    )

    AppLayout.DISNEY -> Shapes(
        extraSmall = RoundedCornerShape(8.dp),
        small = RoundedCornerShape(12.dp),
        medium = RoundedCornerShape(20.dp),
        large = RoundedCornerShape(28.dp),
        extraLarge = RoundedCornerShape(36.dp),
    )
}
'''

WIDGET = r'''package eu.kanade.presentation.more.settings.widget

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.DividerDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.theme.barraFlutuante
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.presentation.theme.gradienteDestaque
import eu.kanade.presentation.theme.paletaLayout
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.padding
import tachiyomi.presentation.core.i18n.stringResource

// Seletor de layout do app: cada opcao mostra uma previa da cara dela
// no app inteiro (fundo, capas, cartoes e barra de baixo nas cores do
// layout). Tocar troca na hora; a escolha fica guardada na preferencia.
@Composable
internal fun AppLayoutPreferenceWidget(
    value: AppLayout,
    onItemClick: (AppLayout) -> Unit,
) {
    BasePreferenceWidget(
        subcomponent = {
            LazyRow(
                contentPadding = PaddingValues(horizontal = PrefsHorizontalPadding),
                horizontalArrangement = Arrangement.spacedBy(MaterialTheme.padding.small),
            ) {
                items(
                    items = AppLayout.entries,
                    key = { it.name },
                ) { layout ->
                    Column(
                        modifier = Modifier
                            .width(114.dp)
                            .padding(top = 8.dp),
                    ) {
                        PreviaLayout(
                            layout = layout,
                            selected = value == layout,
                            onClick = { onItemClick(layout) },
                        )
                        Spacer(modifier = Modifier.height(8.dp))
                        Text(
                            text = layout.nome,
                            modifier = Modifier.fillMaxWidth(),
                            textAlign = TextAlign.Center,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        Text(
                            text = descricaoLayout(layout),
                            modifier = Modifier.fillMaxWidth(),
                            textAlign = TextAlign.Center,
                            maxLines = 3,
                            minLines = 3,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        },
    )
}

@Composable
private fun descricaoLayout(layout: AppLayout): String = stringResource(
    when (layout) {
        AppLayout.INKVERSE -> MR.strings.ink_layout_desc_inkverse
        AppLayout.NETFLIX -> MR.strings.ink_layout_desc_netflix
        AppLayout.CRUNCHYROLL -> MR.strings.ink_layout_desc_crunchyroll
        AppLayout.KOTOTORO -> MR.strings.ink_layout_desc_kototoro
        AppLayout.PRIME_VIDEO -> MR.strings.ink_layout_desc_prime_video
        AppLayout.DISNEY -> MR.strings.ink_layout_desc_disney
    },
)

@Composable
private fun PreviaLayout(
    layout: AppLayout,
    selected: Boolean,
    onClick: () -> Unit,
) {
    val paleta = layout.paletaLayout
    val fundo = paleta?.fundo ?: MaterialTheme.colorScheme.background
    val cartao = paleta?.cartao ?: MaterialTheme.colorScheme.surfaceContainer
    val cartaoAlto = paleta?.cartaoAlto ?: MaterialTheme.colorScheme.surfaceContainerHigh
    val barra = paleta?.barra ?: MaterialTheme.colorScheme.surfaceContainer
    val destaque = paleta?.destaque ?: Color(0xFF7C3AED)
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .aspectRatio(9f / 16f)
            .border(
                width = 4.dp,
                color = if (selected) destaque else DividerDefaults.color,
                shape = RoundedCornerShape(17.dp),
            )
            .padding(4.dp)
            .clip(RoundedCornerShape(13.dp))
            .background(fundo)
            .clickable(onClick = onClick)
            .padding(horizontal = 8.dp, vertical = 10.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        // Fileira de capas com o canto e as cores do layout
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            repeat(3) {
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .aspectRatio(2f / 3f)
                        .clip(RoundedCornerShape(layout.cantoCapa))
                        .background(cartaoAlto),
                )
            }
        }
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            repeat(3) {
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .aspectRatio(2f / 3f)
                        .clip(RoundedCornerShape(layout.cantoCapa))
                        .background(cartao),
                )
            }
        }
        Spacer(modifier = Modifier.weight(1f))
        // Barra de baixo no formato e na cor do layout
        val formaBarra = if (layout.barraFlutuante) {
            RoundedCornerShape(50)
        } else {
            RoundedCornerShape(0.dp)
        }
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .height(26.dp)
                .clip(formaBarra)
                .background(barra)
                .padding(horizontal = 8.dp),
            horizontalArrangement = Arrangement.SpaceEvenly,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            repeat(5) { indice ->
                Box(
                    modifier = Modifier
                        .width(16.dp)
                        .fillMaxHeight(0.55f)
                        .clip(CircleShape)
                        .background(if (indice == 0) destaque else Color.Transparent),
                )
            }
        }
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(2.dp)
                .background(brush = Brush.horizontalGradient(layout.gradienteDestaque)),
        )
    }
}
'''

# (caminho, marcador de ja aplicado, ancoras exigidas, conteudo novo)
REESCRITAS = [
    (
        "app/src/main/java/eu/kanade/domain/ui/model/AppLayout.kt",
        "recursos de idioma",
        ["enum class AppLayout", "DISNEY"],
        APP_LAYOUT,
    ),
    (
        "app/src/main/java/eu/kanade/presentation/theme/AppLayoutTokens.kt",
        "paletaLayout",
        ["val LocalAppLayout", "fun AppLayout.formas"],
        TOKENS,
    ),
    (
        "app/src/main/java/eu/kanade/presentation/more/settings/widget/AppLayoutPreferenceWidget.kt",
        "paletaLayout",
        ["PreviaLayout", "AppLayout.entries"],
        WIDGET,
    ),
]

STRINGS_EN = """    <string name="ink_layout_desc_inkverse">Whole app in the INKVERSE look, floating purple/cyan pill</string>
    <string name="ink_layout_desc_netflix">Whole app dark like streaming, red accent, near-square corners</string>
    <string name="ink_layout_desc_crunchyroll">Whole app dark navy with orange accent</string>
    <string name="ink_layout_desc_kototoro">Whole app soft and rounded, keeping your color theme accent</string>
    <string name="ink_layout_desc_prime_video">Whole app deep blue with cyan accent</string>
    <string name="ink_layout_desc_disney">Whole app deep navy blue with soft cards</string>
"""

STRINGS_PT = """    <string name="ink_layout_desc_inkverse">App inteiro no visual INKVERSE, pílula flutuante roxo/ciano</string>
    <string name="ink_layout_desc_netflix">App inteiro escuro de streaming, destaque vermelho e cantos quase quadrados</string>
    <string name="ink_layout_desc_crunchyroll">App inteiro azul-marinho escuro com destaque laranja</string>
    <string name="ink_layout_desc_kototoro">App inteiro suave e arredondado, mantendo o destaque do seu tema de cor</string>
    <string name="ink_layout_desc_prime_video">App inteiro azul profundo com destaque ciano</string>
    <string name="ink_layout_desc_disney">App inteiro azul-marinho profundo com cartões suaves</string>
"""

# (caminho, trecho antigo unico, trecho novo)
EDICOES = [
    (
        "app/src/main/java/eu/kanade/presentation/theme/TachiyomiTheme.kt",
        """        content = {
            CompositionLocalProvider(LocalAppLayout provides appLayout) {
                MaterialTheme(
                    colorScheme = MaterialTheme.colorScheme,
                    typography = MaterialTheme.typography,
                    shapes = appLayout.formas(),
                    content = content,
                )
            }
        },""",
        """        content = {
            CompositionLocalProvider(LocalAppLayout provides appLayout) {
                // Layout pinta o app inteiro: paleta e tipografia dele
                // sobre o tema de cor escolhido, em todas as telas.
                val esquemaBase = MaterialTheme.colorScheme
                val tipografiaBase = MaterialTheme.typography
                val esquema = remember(appLayout, esquemaBase) {
                    esquemaBase.aplicarLayout(appLayout)
                }
                val tipografia = remember(appLayout, tipografiaBase) {
                    appLayout.tipografia(tipografiaBase)
                }
                MaterialTheme(
                    colorScheme = esquema,
                    typography = tipografia,
                    shapes = appLayout.formas(),
                    content = content,
                )
            }
        },""",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        """import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement""",
        """import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement""",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        """import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext""",
        """import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.platform.LocalContext""",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        """import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.components.AppBar""",
        """import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.presentation.components.AppBar""",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        """import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCartao""",
        """import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCartao
import eu.kanade.presentation.theme.espacamentoGrade
import eu.kanade.presentation.theme.espacamentoSecoes
import eu.kanade.presentation.theme.gradienteDestaque
import eu.kanade.presentation.theme.gradienteHeroi
import eu.kanade.presentation.theme.larguraCapaFileira
import eu.kanade.presentation.theme.tituloSecaoGrande""",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        """            modifier = Modifier
                .fillMaxSize()
                .padding(contentPadding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp),""",
        """            modifier = Modifier
                .fillMaxSize()
                .background(Brush.verticalGradient(layout.gradienteHeroi))
                .padding(contentPadding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(layout.espacamentoSecoes),""",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        """                Text(
                    text = stringResource(MR.strings.ink_novidades_pra_voce),
                    style = MaterialTheme.typography.titleMedium,
                    modifier = Modifier.weight(1f),
                )""",
        """                Text(
                    text = stringResource(MR.strings.ink_novidades_pra_voce),
                    style = if (layout.tituloSecaoGrande) {
                        MaterialTheme.typography.titleLarge
                    } else {
                        MaterialTheme.typography.titleMedium
                    },
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f),
                )""",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        """                LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    items(novidades, key = { it.mangaId }) { item ->
                        Column(modifier = Modifier.width(110.dp)) {""",
        """                LazyRow(
                    horizontalArrangement = Arrangement.spacedBy(layout.espacamentoGrade),
                ) {
                    items(novidades, key = { it.mangaId }) { item ->
                        Column(modifier = Modifier.width(layout.larguraCapaFileira)) {""",
    ),
    (
        "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
        """                border = if (layout == AppLayout.INKVERSE) {
                    BorderStroke(
                        width = 1.dp,
                        brush = Brush.horizontalGradient(
                            listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                        ),
                    )
                } else {
                    null
                },""",
        """                border = BorderStroke(
                    width = 1.dp,
                    brush = Brush.horizontalGradient(layout.gradienteDestaque),
                ),""",
    ),
    (
        "app/src/main/java/eu/kanade/presentation/library/components/LazyLibraryGrid.kt",
        """import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import tachiyomi.presentation.core.components.FastScrollLazyVerticalGrid""",
        """import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.espacamentoGrade
import eu.kanade.presentation.theme.larguraMinimaGrade
import tachiyomi.presentation.core.components.FastScrollLazyVerticalGrid""",
    ),
    (
        "app/src/main/java/eu/kanade/presentation/library/components/LazyLibraryGrid.kt",
        """    FastScrollLazyVerticalGrid(
        columns = if (columns == 0) GridCells.Adaptive(128.dp) else GridCells.Fixed(columns),
        modifier = modifier,
        contentPadding = contentPadding + PaddingValues(8.dp),
        verticalArrangement = Arrangement.spacedBy(CommonMangaItemDefaults.GridVerticalSpacer),
        horizontalArrangement = Arrangement.spacedBy(CommonMangaItemDefaults.GridHorizontalSpacer),
        content = content,
    )""",
        """    val layout = LocalAppLayout.current
    FastScrollLazyVerticalGrid(
        columns = if (columns == 0) {
            GridCells.Adaptive(layout.larguraMinimaGrade)
        } else {
            GridCells.Fixed(columns)
        },
        modifier = modifier,
        contentPadding = contentPadding + PaddingValues(8.dp),
        verticalArrangement = Arrangement.spacedBy(layout.espacamentoGrade),
        horizontalArrangement = Arrangement.spacedBy(layout.espacamentoGrade),
        content = content,
    )""",
    ),
    (
        "app/src/main/java/eu/kanade/presentation/manga/components/MangaCover.kt",
        """import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.aspectRatio""",
        """import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.aspectRatio""",
    ),
    (
        "app/src/main/java/eu/kanade/presentation/manga/components/MangaCover.kt",
        """import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.Role""",
        """import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp""",
    ),
    (
        "app/src/main/java/eu/kanade/presentation/manga/components/MangaCover.kt",
        """import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa""",
        """import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.bordaCapa
import eu.kanade.presentation.theme.cantoCapa""",
    ),
    (
        "app/src/main/java/eu/kanade/presentation/manga/components/MangaCover.kt",
        """    ) {
        AsyncImage(
            model = data,
            placeholder = ColorPainter(CoverPlaceholderColor),
            error = rememberResourceBitmapPainter(id = R.drawable.cover_error),
            contentDescription = contentDescription,
            modifier = modifier
                .aspectRatio(ratio)
                .clip(shape ?: RoundedCornerShape(LocalAppLayout.current.cantoCapa))""",
        """    ) {
        val layout = LocalAppLayout.current
        val forma = shape ?: RoundedCornerShape(layout.cantoCapa)
        val borda = layout.bordaCapa
        AsyncImage(
            model = data,
            placeholder = ColorPainter(CoverPlaceholderColor),
            error = rememberResourceBitmapPainter(id = R.drawable.cover_error),
            contentDescription = contentDescription,
            modifier = modifier
                .aspectRatio(ratio)
                .then(
                    if (borda != null) {
                        Modifier.border(width = 1.dp, color = borda, shape = forma)
                    } else {
                        Modifier
                    },
                )
                .clip(forma)""",
    ),
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '    <string name="ink_layout_do_app">App layout</string>\n',
        '    <string name="ink_layout_do_app">App layout</string>\n' + STRINGS_EN,
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '    <string name="ink_layout_do_app">Layout do app</string>\n',
        '    <string name="ink_layout_do_app">Layout do app</string>\n' + STRINGS_PT,
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        '    <string name="ink_layout_do_app">Layout do app</string>\n',
        '    <string name="ink_layout_do_app">Layout do app</string>\n' + STRINGS_PT,
    ),
]

CHANGELOG = """
## INKVERSE pacote 156 — layout muda o app todo

- Trocar o layout em Configuracoes -> Aparencia agora muda o app inteiro, nao so a barra de baixo: cada layout aplica a paleta dele (fundo, superficies, cartoes, destaque, texto e bordas) e a tipografia dele pelo tema global, valendo em Inicio, Biblioteca, Navegar, Historico, Mais, detalhes, listas e grades. INKVERSE continua o padrao e intocado; Kototoro mantem a cor de destaque do tema de cor escolhido e o terciario continua vindo dele; nos layouts de streaming o fundo e escuro como nos apps de referencia, mesmo com tema claro.
- Inicio ganha gradiente de heroi na identidade do layout, fileiras com capas maiores, titulos de secao maiores nos streamings e borda em gradiente no cartao "Seu universo"; a grade da Biblioteca usa o espacamento e a largura de capa do layout; capas ganham borda sutil nos layouts escuros. A previa do seletor mostra fundo, capas e barra nas cores reais de cada layout, e as descricoes viraram recurso de idioma.
- Inspiracao visual generica (Netflix, Crunchyroll, Kototoro, Prime Video e Disney+), sem logo nem marca; nenhuma funcao muda.
"""


def main() -> int:
    # Confere tudo antes de escrever: ancora faltando ou repetida
    # aborta sem tocar em nada.
    pendentes = []
    for caminho, marcador, ancoras, conteudo in REESCRITAS:
        arquivo = RAIZ / caminho
        if not arquivo.exists():
            print(f"ERRO: arquivo nao encontrado: {caminho}")
            return 1
        texto = arquivo.read_text(encoding="utf-8")
        if marcador in texto:
            print(f"ja aplicado: {caminho}")
            continue
        for ancora in ancoras:
            if ancora not in texto:
                print(f"ERRO: ancora nao encontrada em {caminho}: {ancora!r}")
                return 1
        pendentes.append((arquivo, conteudo, caminho))

    for caminho, antigo, novo in EDICOES:
        arquivo = RAIZ / caminho
        if not arquivo.exists():
            print(f"ERRO: arquivo nao encontrado: {caminho}")
            return 1
        texto = arquivo.read_text(encoding="utf-8")
        if novo in texto:
            print(f"ja aplicado: {caminho} ({antigo[:40]!r}...)")
            continue
        if texto.count(antigo) != 1:
            print(f"ERRO: ancora aparece {texto.count(antigo)}x em {caminho}: {antigo[:60]!r}")
            return 1
        pendentes.append((arquivo, texto.replace(antigo, novo, 1), caminho))

    changelog = RAIZ / "CHANGELOG.md"
    if not changelog.exists():
        print("ERRO: CHANGELOG.md nao encontrado")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 156" in texto_changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        if "etapa 52" not in texto_changelog:
            print("ERRO: etapa 52 (pacote 155) ainda nao aplicada; suba o 156 depois dela")
            return 1
        pendentes.append(
            (changelog, texto_changelog.rstrip("\n") + "\n" + CHANGELOG, "CHANGELOG.md"),
        )

    # Edicoes no mesmo arquivo: aplica em sequencia sobre o resultado
    # anterior, pra uma nao apagar a outra.
    finais = {}
    for arquivo, conteudo, caminho in pendentes:
        finais[arquivo] = conteudo

    # As edicoes foram calculadas sobre o texto original de cada
    # arquivo; quando um arquivo tem varias edicoes, reaplica todas
    # em ordem sobre o original.
    por_arquivo = {}
    for caminho, antigo, novo in EDICOES:
        por_arquivo.setdefault(caminho, []).append((antigo, novo))
    for caminho, lista in por_arquivo.items():
        arquivo = RAIZ / caminho
        texto = arquivo.read_text(encoding="utf-8")
        mudou = False
        for antigo, novo in lista:
            if novo in texto:
                continue
            texto = texto.replace(antigo, novo, 1)
            mudou = True
        if mudou:
            finais[arquivo] = texto

    for arquivo, conteudo in finais.items():
        arquivo.write_text(conteudo, encoding="utf-8")
        print(f"aplicado: {arquivo.relative_to(RAIZ)}")

    print("Pacote 156 pronto: layout muda o app todo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
