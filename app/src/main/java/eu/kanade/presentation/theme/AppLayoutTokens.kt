package eu.kanade.presentation.theme

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Shapes
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import eu.kanade.domain.ui.model.AppLayout

// Layout escolhido, disponivel pra qualquer tela sem passar parametro.
// Quem fornece e o TachiyomiTheme, lendo a preferencia: trocar em
// Configuracoes -> Aparencia muda na hora, sem reiniciar o app.
val LocalAppLayout = compositionLocalOf { AppLayout.INKVERSE }

// Cantos de cada layout. As cores continuam vindo do tema de cor
// escolhido (pacote 72); o layout so decide a forma.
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
