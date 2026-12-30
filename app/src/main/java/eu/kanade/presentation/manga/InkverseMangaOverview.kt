package eu.kanade.presentation.manga

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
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
            ) {
                Text("INKVERSE", style = MaterialTheme.typography.labelLarge)
                Text(
                    typeLabel,
                    style = MaterialTheme.typography.labelLarge,
                    color = MaterialTheme.colorScheme.primary,
                )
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
}
