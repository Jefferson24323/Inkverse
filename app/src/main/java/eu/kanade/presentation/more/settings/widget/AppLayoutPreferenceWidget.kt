package eu.kanade.presentation.more.settings.widget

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
import eu.kanade.presentation.theme.cantoDoLayout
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
                        .clip(RoundedCornerShape(layout.cantoDoLayout))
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
                        .clip(RoundedCornerShape(layout.cantoDoLayout))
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
