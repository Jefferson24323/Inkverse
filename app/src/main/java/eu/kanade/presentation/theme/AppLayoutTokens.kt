package eu.kanade.presentation.theme

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.runtime.Composable
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.domain.ui.model.EstiloContainer
import eu.kanade.domain.ui.model.FormaCapa

// Layout escolhido, disponivel pra qualquer tela sem passar parametro.
// Quem fornece e o TachiyomiTheme, lendo a preferencia: trocar em
// Configuracoes -> Aparencia muda na hora, sem reiniciar o app.
val LocalAppLayout = compositionLocalOf { AppLayout.INKVERSE }

// INKVERSE pacote 288 (editotsu): forma da
// capa escolhida, disponivel pra qualquer
// tela sem passar parametro. Quem fornece
// e o TachiyomiTheme, lendo a preferencia.
val LocalFormaCapa = compositionLocalOf { FormaCapa.PADRAO }

// INKVERSE pacote 351: estilo de container
// da aba aberta, igual ao container do
// AniZen. Quem fornece e a tela principal,
// lendo a preferencia por aba: trocar em
// Configuracoes -> Aparencia muda na hora.
val LocalEstiloContainerAba = compositionLocalOf {
    EstiloContainer.PADRAO
}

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
// INKVERSE pacote 239: com o preto absoluto ligado, fundo,
// superficie e containers baixos sao preto puro em qualquer layout
// (antes a paleta sobrescrevia o AMOLED do tema base e o fundo
// continuava azul-marinho no Disney+). Destaque, cartoes, texto e
// bordas continuam os da paleta, legiveis sobre o preto.
fun ColorScheme.aplicarLayout(
    layout: AppLayout,
    pretoAbsoluto: Boolean = false,
): ColorScheme {
    val paleta = layout.paletaLayout
    if (paleta == null) {
        if (!pretoAbsoluto) return this
        return copy(
            background = Color.Black,
            onBackground = Color.White,
            surface = Color.Black,
            onSurface = Color.White,
            surfaceContainerLowest = Color.Black,
            surfaceContainerLow = Color.Black,
        )
    }
    val manterDestaque = layout == AppLayout.KOTOTORO
    val fundo = if (pretoAbsoluto) Color.Black else paleta.fundo
    val superficie = if (pretoAbsoluto) Color.Black else paleta.superficie
    val container = if (pretoAbsoluto) Color(0xFF0C0C0C) else paleta.cartao
    return copy(
        primary = if (manterDestaque) primary else paleta.destaque,
        onPrimary = if (manterDestaque) onPrimary else paleta.sobreDestaque,
        primaryContainer = paleta.cartaoAlto,
        onPrimaryContainer = paleta.texto,
        secondary = if (manterDestaque) secondary else paleta.secundaria,
        onSecondary = if (manterDestaque) onSecondary else fundo,
        secondaryContainer = paleta.cartaoAlto,
        onSecondaryContainer = paleta.texto,
        surfaceTint = paleta.destaque,
        background = fundo,
        onBackground = paleta.texto,
        surface = superficie,
        onSurface = paleta.texto,
        surfaceVariant = paleta.cartao,
        onSurfaceVariant = paleta.textoSuave,
        surfaceContainerLowest = fundo,
        surfaceContainerLow = superficie,
        surfaceContainer = container,
        surfaceContainerHigh = paleta.cartaoAlto,
        surfaceContainerHighest = paleta.cartaoAlto,
        outline = paleta.borda,
        outlineVariant = paleta.borda,
        inverseSurface = paleta.texto,
        inverseOnSurface = fundo,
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
        AppLayout.INKVERSE -> listOf(Color(0xFF1B0F3B), Color(0xFF05070F))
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
        AppLayout.INKVERSE -> 12.dp
        AppLayout.NETFLIX -> 14.dp
        AppLayout.CRUNCHYROLL -> 12.dp
        AppLayout.KOTOTORO -> 14.dp
        AppLayout.PRIME_VIDEO -> 12.dp
        AppLayout.DISNEY -> 14.dp
    }

val AppLayout.espacamentoGrade: Dp
    get() = when (this) {
        AppLayout.INKVERSE -> 8.dp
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
        AppLayout.INKVERSE -> 140.dp
        AppLayout.NETFLIX -> 140.dp
        AppLayout.CRUNCHYROLL -> 132.dp
        AppLayout.KOTOTORO -> 124.dp
        AppLayout.PRIME_VIDEO -> 136.dp
        AppLayout.DISNEY -> 140.dp
    }

// Largura da capa nas fileiras do Inicio.
val AppLayout.larguraCapaFileira: Dp
    get() = when (this) {
        AppLayout.INKVERSE -> 104.dp
        AppLayout.NETFLIX -> 112.dp
        AppLayout.CRUNCHYROLL -> 104.dp
        AppLayout.KOTOTORO -> 100.dp
        AppLayout.PRIME_VIDEO -> 108.dp
        AppLayout.DISNEY -> 108.dp
    }

// Titulo de secao grande e forte, como nos streamings.
val AppLayout.tituloSecaoGrande: Boolean
    get() = when (this) {
        AppLayout.INKVERSE, AppLayout.KOTOTORO -> false
        AppLayout.NETFLIX, AppLayout.CRUNCHYROLL,
        AppLayout.PRIME_VIDEO, AppLayout.DISNEY,
        -> true
    }

// Borda sutil na capa, pra destacar do fundo escuro.
val AppLayout.bordaCapa: Color?
    get() = when (this) {
        AppLayout.INKVERSE -> Color(0x667C3AED)
        AppLayout.KOTOTORO -> null
        AppLayout.NETFLIX, AppLayout.CRUNCHYROLL -> Color(0x2EFFFFFF)
        AppLayout.PRIME_VIDEO -> Color(0x3300A8E1)
        AppLayout.DISNEY -> Color(0x332E6BFF)
    }

// Cantos de cada layout. As cores continuam vindo do tema de cor
// escolhido (pacote 72) onde o layout nao define as dele.
// INKVERSE pacote 288 (editotsu): a forma da
// capa escolhida vale por cima do layout em
// toda capa; PADRAO mantem o canto do layout.
val FormaCapa.cantoFixo: Dp?
    get() = when (this) {
        FormaCapa.PADRAO -> null
        FormaCapa.RETA -> 0.dp
        FormaCapa.SUAVE -> 6.dp
        FormaCapa.REDONDA -> 20.dp
    }

val AppLayout.cantoCapa: Dp
    @Composable
    get() = LocalFormaCapa.current.cantoFixo ?: cantoDoLayout

val AppLayout.cantoDoLayout: Dp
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
