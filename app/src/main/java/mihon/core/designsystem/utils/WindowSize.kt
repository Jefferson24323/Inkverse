package mihon.core.designsystem.utils

import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

@Composable
@ReadOnlyComposable
fun isMediumWidthWindow(): Boolean {
    return LocalWindowInfo.current.containerDpSize.width > MediumWidthWindowSize
}

@Composable
@ReadOnlyComposable
fun isExpandedWidthWindow(): Boolean {
    return LocalWindowInfo.current.containerDpSize.width > ExpandedWidthWindowSize
}

val MediumWidthWindowSize = 600.dp
val ExpandedWidthWindowSize = 840.dp

// INKVERSE pacote 167 (item 52 do PDF): layout pra tablet.
// A largura da janela (nao a menor largura do aparelho) decide:
// tablet e celular deitado entram, celular em pe fica igual.
// O conteudo nao estica ate a borda: para nestas larguras uteis
// e fica centralizado, com as secoes lado a lado onde couber.
val LarguraConteudoTablet = 1200.dp
val LarguraConteudoDetalhes = 1100.dp

@Composable
@ReadOnlyComposable
fun larguraJanela(): Dp {
    return LocalWindowInfo.current.containerDpSize.width
}
