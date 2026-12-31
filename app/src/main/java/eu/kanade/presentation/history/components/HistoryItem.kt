package eu.kanade.presentation.history.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.tooling.preview.PreviewLightDark
import androidx.compose.ui.tooling.preview.PreviewParameter
import androidx.compose.ui.unit.dp
import app.inkverse.feature.read.domain.ReadHistoryPolicy
import coil3.compose.AsyncImage
import eu.kanade.presentation.manga.components.MangaCover
import eu.kanade.presentation.theme.TachiyomiPreviewTheme
import eu.kanade.presentation.util.formatChapterNumber
import eu.kanade.tachiyomi.util.lang.toTimestampString
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Favorite
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import tachiyomi.domain.history.model.HistoryWithRelations
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.padding
import tachiyomi.presentation.core.i18n.stringResource
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle

private val HistoryItemHeight = 96.dp

@Composable
fun HistoryItem(
    history: HistoryWithRelations,
    timeFormatter: DateTimeFormatter,
    onClickCover: () -> Unit,
    onClickResume: () -> Unit,
    onClickDelete: () -> Unit,
    onClickFavorite: () -> Unit,
    modifier: Modifier = Modifier,
    principal: Boolean = false,
) {
    if (principal) {
        // INKVERSE pacote 184: no layout principal o item do
        // historico de mangas e o mesmo cartao do historico
        // de animes do print (miniatura em paisagem, capitulo
        // e pagina ou concluido, hora, progresso e continuar
        // em gradiente, lixeira).
        HistoryItemPrincipal(
            history = history,
            timeFormatter = timeFormatter,
            onClickCover = onClickCover,
            onClickResume = onClickResume,
            onClickDelete = onClickDelete,
            onClickFavorite = onClickFavorite,
            modifier = modifier,
        )
        return
    }
    Row(
        modifier = modifier
            .clickable(onClick = onClickResume)
            .height(HistoryItemHeight)
            .padding(horizontal = MaterialTheme.padding.medium, vertical = MaterialTheme.padding.small),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        MangaCover.Book(
            modifier = Modifier.fillMaxHeight(),
            data = history.coverData,
            onClick = onClickCover,
        )
        Column(
            modifier = Modifier
                .weight(1f)
                .padding(start = MaterialTheme.padding.medium, end = MaterialTheme.padding.small),
        ) {
            val textStyle = MaterialTheme.typography.bodyMedium
            Text(
                text = history.title,
                fontWeight = FontWeight.SemiBold,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
                style = textStyle,
            )
            val readAt = remember(timeFormatter, history.readAt) {
                history.readAt?.toTimestampString(timeFormatter) ?: ""
            }
            val chapterAndDate = if (history.chapterNumber > -1) {
                stringResource(
                    MR.strings.recent_manga_time,
                    formatChapterNumber(history.chapterNumber),
                    readAt,
                )
            } else {
                readAt
            }
            Text(
                text = chapterAndDate,
                modifier = Modifier.padding(top = 4.dp),
                style = textStyle,
            )
            // Textos fixos em portugues (limite do pacote 75).
            val readingStatus = when {
                history.chapterRead -> "Concluído"
                history.lastPageRead > 0 -> "Em andamento"
                else -> "Acessado"
            }
            Text(
                text = readingStatus,
                modifier = Modifier.padding(top = 2.dp),
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.primary,
            )
            if (history.lastPageRead > 0 && !history.chapterRead) {
                Text(
                    text = "Página ${ReadHistoryPolicy.toVisiblePageNumber(history.lastPageRead)}",
                    modifier = Modifier.padding(top = 2.dp),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }

        if (!history.coverData.isMangaFavorite) {
            IconButton(onClick = onClickFavorite) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Favorite,
                    contentDescription = stringResource(MR.strings.add_to_library),
                    tint = MaterialTheme.colorScheme.onSurface,
                )
            }
        }

        IconButton(onClick = onClickDelete) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Delete,
                contentDescription = stringResource(MR.strings.action_delete),
                tint = MaterialTheme.colorScheme.onSurface,
            )
        }
    }
}

@Composable
private fun HistoryItemPrincipal(
    history: HistoryWithRelations,
    timeFormatter: DateTimeFormatter,
    onClickCover: () -> Unit,
    onClickResume: () -> Unit,
    onClickDelete: () -> Unit,
    onClickFavorite: () -> Unit,
    modifier: Modifier = Modifier,
) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
            width = 1.dp,
            brush = Brush.horizontalGradient(
                listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
            ),
        ),
        modifier = modifier
            .fillMaxWidth()
            .clickable(onClick = onClickResume),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(12.dp),
        ) {
            Box(
                modifier = Modifier
                    .size(width = 80.dp, height = 96.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant)
                    .clickable(onClick = onClickCover),
                contentAlignment = Alignment.Center,
            ) {
                AsyncImage(
                    model = history.coverData,
                    contentDescription = history.title,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
                if (history.chapterRead) {
                    // Concluido e 100% de verdade; em
                    // andamento nao ha percentual real
                    // (total de paginas nao fica salvo).
                    Box(
                        modifier = Modifier
                            .align(Alignment.BottomStart)
                            .padding(6.dp)
                            .clip(RoundedCornerShape(50))
                            .background(
                                brush = Brush.horizontalGradient(
                                    listOf(
                                        Color(0xFF7C3AED),
                                        Color(0xFF06B6D4),
                                    ),
                                ),
                            )
                            .padding(
                                horizontal = 8.dp,
                                vertical = 2.dp,
                            ),
                    ) {
                        Text(
                            text = "100%",
                            color = Color.White,
                            style = MaterialTheme
                                .typography.labelSmall,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                }
            }
            Spacer(Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = history.title,
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                if (history.chapterNumber > -1) {
                    Text(
                        text = stringResource(MR.strings.ink_capitulo) + " " +
                            formatChapterNumber(history.chapterNumber),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                Spacer(Modifier.height(4.dp))
                val readAt = remember(timeFormatter, history.readAt) {
                    history.readAt?.toTimestampString(timeFormatter) ?: ""
                }
                // INKVERSE pacote 185 (v53): status
                // colorido do conceito (concluido verde,
                // em andamento ciano, acessado roxo).
                val estado = when {
                    history.chapterRead ->
                        stringResource(MR.strings.ink_concluido)
                    history.lastPageRead > 0 ->
                        stringResource(MR.strings.ink_em_andamento) +
                            " • " +
                            stringResource(MR.strings.ink_pagina) +
                            " " +
                            ReadHistoryPolicy.toVisiblePageNumber(
                                history.lastPageRead,
                            )
                    else ->
                        stringResource(MR.strings.ink_acessado_agora)
                }
                val corEstado = when {
                    history.chapterRead -> Color(0xFF22C55E)
                    history.lastPageRead > 0 -> Color(0xFF06B6D4)
                    else -> Color(0xFFA78BFA)
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    if (history.chapterRead) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Check,
                            contentDescription = null,
                            tint = corEstado,
                            modifier = Modifier.size(16.dp),
                        )
                        Spacer(Modifier.width(4.dp))
                    }
                    Text(
                        text = listOf(estado, readAt)
                            .filter { it.isNotBlank() }
                            .joinToString(" • "),
                        style = MaterialTheme.typography.bodySmall,
                        color = corEstado,
                        fontWeight = FontWeight.SemiBold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                if (history.chapterRead || history.lastPageRead > 0) {
                    Spacer(Modifier.height(6.dp))
                    // O total de paginas do capitulo nao fica
                    // salvo, entao nao ha fracao real pra
                    // mostrar: concluido enche a barra em
                    // gradiente; em andamento o gradiente fica
                    // suave, sem inventar percentual.
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(4.dp)
                            .clip(RoundedCornerShape(50))
                            .background(
                                MaterialTheme.colorScheme.surfaceVariant,
                            ),
                    ) {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(4.dp)
                                .background(
                                    Brush.horizontalGradient(
                                        listOf(
                                            Color(0xFF7C3AED),
                                            Color(0xFF06B6D4),
                                        ),
                                    ),
                                    alpha = if (history.chapterRead) {
                                        1f
                                    } else {
                                        0.35f
                                    },
                                ),
                        )
                    }
                }
            }
            Spacer(Modifier.width(8.dp))
            if (!history.coverData.isMangaFavorite) {
                IconButton(onClick = onClickFavorite) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Favorite,
                        contentDescription = stringResource(
                            MR.strings.add_to_library,
                        ),
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Box(
                modifier = Modifier
                    .size(40.dp)
                    .clip(CircleShape)
                    .background(
                        brush = Brush.horizontalGradient(
                            listOf(
                                Color(0xFF7C3AED),
                                Color(0xFF06B6D4),
                            ),
                        ),
                    )
                    .clickable(onClick = onClickResume),
                contentAlignment = Alignment.Center,
            ) {
                Icon(
                    imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                    contentDescription = stringResource(
                        MR.strings.ink_continuar_lendo,
                    ),
                    tint = Color.White,
                )
            }
            IconButton(onClick = onClickDelete) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Delete,
                    contentDescription = stringResource(
                        MR.strings.action_delete,
                    ),
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
    }
}

@PreviewLightDark
@Composable
private fun HistoryItemPreviews(
    @PreviewParameter(HistoryWithRelationsProvider::class)
    historyWithRelations: HistoryWithRelations,
) {
    TachiyomiPreviewTheme {
        Surface {
            HistoryItem(
                history = historyWithRelations,
                timeFormatter = DateTimeFormatter.ofLocalizedTime(FormatStyle.SHORT),
                onClickCover = {},
                onClickResume = {},
                onClickDelete = {},
                onClickFavorite = {},
            )
        }
    }
}
