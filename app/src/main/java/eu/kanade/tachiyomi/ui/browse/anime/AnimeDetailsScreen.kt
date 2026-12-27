package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import mihon.core.navigation.LocalNavigator

/**
 * INKVERSE - Detalhes do anime (fase 2b).
 *
 * Neste pacote (2b-1) é só a tela de espera: detalhes, episódios e
 * assistir chegam no pacote 2b-2, aplicado em seguida, que substitui
 * este arquivo inteiro.
 */
@Composable
fun AnimeDetailsScreen(fonteId: Long, animeUrl: String) {
    val navigator = LocalNavigator.current
    val anime = AnimeFontes.animeVisto(fonteId, animeUrl)
    Box(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding()
            .padding(24.dp),
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text(
                text = anime?.title ?: "Anime",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
            )
            Spacer(Modifier.height(12.dp))
            Text(
                text = "Detalhes, episódios e assistir chegam no próximo pacote (2b-2).",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Spacer(Modifier.height(24.dp))
            Button(onClick = { navigator.pop() }) {
                Text("Voltar")
            }
        }
    }
}
