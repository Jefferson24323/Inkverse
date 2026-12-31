package eu.kanade.presentation.manga

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import app.inkverse.feature.read.ReadContentType
import app.inkverse.feature.read.domain.ReadContentClassifier
import app.inkverse.feature.read.domain.ReadContentTypeOverride
import tachiyomi.domain.manga.model.Manga

/** INKVERSE overview using only metadata and chapter state already loaded by MangaScreen. */
@Composable
internal fun InkverseMangaOverview(
    manga: Manga,
    totalChapters: Int,
    readChapters: Int,
    onSetContentType: (ReadContentType?) -> Unit = {},
    modifier: Modifier = Modifier,
) {
    val contentType = ReadContentClassifier.classify(
        title = manga.title,
        genres = manga.genre.orEmpty(),
        manualOverride = ReadContentTypeOverride.read(manga.notes),
    )
    val typeLabel = when (contentType) {
        ReadContentType.MANGA -> "Mangá"
        ReadContentType.MANHWA -> "Manhwa"
        ReadContentType.MANHUA -> "Manhua"
        ReadContentType.COMIC -> "HQ"
    }
    var showContentTypeDialog by remember { mutableStateOf(false) }
    var chosenType by remember(manga.notes) {
        mutableStateOf<ReadContentType?>(ReadContentTypeOverride.read(manga.notes))
    }
    val safeTotal = totalChapters.coerceAtLeast(0)
    val safeRead = readChapters.coerceIn(0, safeTotal.coerceAtLeast(0))
    val progress = if (safeTotal > 0) safeRead.toFloat() / safeTotal else 0f

    Card(modifier = modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp)) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text("INKVERSE", style = MaterialTheme.typography.labelLarge)
                // INKVERSE pacote 210: classificar o formato
                // desta obra tocando no formato do cartao,
                // igual ao classificar em lote da biblioteca.
                // Textos fixos em portugues (limite do 75).
                TextButton(onClick = { showContentTypeDialog = true }) {
                    Text(
                        "Classificar: $typeLabel",
                        style = MaterialTheme.typography.labelLarge,
                    )
                }
            }
            if (safeTotal > 0) {
                LinearProgressIndicator(progress = { progress }, modifier = Modifier.fillMaxWidth())
                // INKVERSE: textos fixos em portugues (limite do pacote 75).
                Text(
                    "$safeRead de $safeTotal capítulos lidos · ${(progress * 100).toInt()}%",
                    style = MaterialTheme.typography.bodySmall,
                )
            } else {
                Text("Progresso de leitura indisponível", style = MaterialTheme.typography.bodySmall)
            }
        }
    }

    if (showContentTypeDialog) {
        AlertDialog(
            onDismissRequest = { showContentTypeDialog = false },
            title = { Text("Formato desta obra") },
            text = {
                Column {
                    listOf(
                        ReadContentType.MANGA to "Mangá",
                        ReadContentType.MANHWA to "Manhwa",
                        ReadContentType.MANHUA to "Manhua",
                        ReadContentType.COMIC to "HQ",
                        null to "Automático",
                    ).forEach { (type, label) ->
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            RadioButton(
                                selected = chosenType == type,
                                onClick = { chosenType = type },
                            )
                            Text(label)
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        onSetContentType(chosenType)
                        showContentTypeDialog = false
                    },
                ) { Text("Salvar") }
            },
            dismissButton = {
                TextButton(onClick = { showContentTypeDialog = false }) { Text("Cancelar") }
            },
        )
    }
}
