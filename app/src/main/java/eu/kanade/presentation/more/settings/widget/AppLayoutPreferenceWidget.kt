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
import eu.kanade.presentation.theme.cantoCapa
import tachiyomi.presentation.core.components.material.padding

// Seletor de layout do app: cada opcao mostra uma previa da cara dela
// (capas com o canto do layout e a barra de baixo no formato dele).
// Tocar troca na hora; a escolha fica guardada na preferencia.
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
                            text = layout.descricao,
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
private fun PreviaLayout(
    layout: AppLayout,
    selected: Boolean,
    onClick: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .aspectRatio(9f / 16f)
            .border(
                width = 4.dp,
                color = if (selected) {
                    MaterialTheme.colorScheme.primary
                } else {
                    DividerDefaults.color
                },
                shape = RoundedCornerShape(17.dp),
            )
            .padding(4.dp)
            .clip(RoundedCornerShape(13.dp))
            .background(MaterialTheme.colorScheme.background)
            .clickable(onClick = onClick)
            .padding(horizontal = 8.dp, vertical = 10.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        // Fileira de capas com o canto do layout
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
                        .background(MaterialTheme.colorScheme.surfaceContainerHigh),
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
                        .background(MaterialTheme.colorScheme.surfaceContainer),
                )
            }
        }
        Spacer(modifier = Modifier.weight(1f))
        // Barra de baixo no formato do layout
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
                .background(
                    if (layout == AppLayout.NETFLIX) {
                        Color.Black
                    } else {
                        MaterialTheme.colorScheme.surfaceContainer
                    },
                )
                .padding(horizontal = 8.dp),
            horizontalArrangement = Arrangement.SpaceEvenly,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            repeat(5) { indice ->
                val fundo = when {
                    indice != 0 -> Color.Transparent
                    layout == AppLayout.INKVERSE -> Color(0xFF7C3AED)
                    layout == AppLayout.NETFLIX -> Color.White
                    else -> MaterialTheme.colorScheme.primary
                }
                Box(
                    modifier = Modifier
                        .width(16.dp)
                        .fillMaxHeight(0.55f)
                        .clip(CircleShape)
                        .background(fundo),
                )
            }
        }
        if (layout == AppLayout.INKVERSE) {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(2.dp)
                    .background(
                        brush = Brush.horizontalGradient(
                            listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                        ),
                    ),
            )
        }
    }
}
