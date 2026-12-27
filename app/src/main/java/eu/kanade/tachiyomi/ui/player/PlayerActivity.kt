package eu.kanade.tachiyomi.ui.player

import android.net.Uri
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.net.toUri
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.media3.common.MediaItem
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.ui.PlayerView

/**
 * INKVERSE - Player de video (fase 1).
 * Toca video de link direto (mp4, mkv, m3u8) ou arquivo do celular.
 */
class PlayerActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        val uriInicial = intent?.getStringExtra(EXTRA_URI)?.toUri()
        setContent {
            MaterialTheme(
                colorScheme = darkColorScheme(
                    primary = Color(0xFF7C3AED),
                    secondary = Color(0xFF06B6D4),
                    background = Color(0xFF090B12),
                    surface = Color(0xFF171B2B),
                ),
            ) {
                TelaPlayerInkverse(uriInicial = uriInicial, onVoltar = { finish() })
            }
        }
    }

    companion object {
        const val EXTRA_URI = "inkverse_player_uri"
    }
}

@Composable
private fun TelaPlayerInkverse(uriInicial: Uri?, onVoltar: () -> Unit) {
    var uriVideo by remember { mutableStateOf(uriInicial) }
    val uriAtual = uriVideo

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFF090B12)),
    ) {
        if (uriAtual == null) {
            EscolherVideoInkverse(
                onAssistir = { uriVideo = it },
                onVoltar = onVoltar,
            )
        } else {
            PlayerInkverse(uri = uriAtual, onVoltar = onVoltar)
        }
    }
}

@Composable
private fun EscolherVideoInkverse(onAssistir: (Uri) -> Unit, onVoltar: () -> Unit) {
    var link by remember { mutableStateOf("") }
    val seletorArquivo = rememberLauncherForActivityResult(
        ActivityResultContracts.OpenDocument(),
    ) { uri ->
        if (uri != null) onAssistir(uri)
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(24.dp),
        verticalArrangement = Arrangement.Center,
    ) {
        Text(
            text = "Player de vídeo",
            style = MaterialTheme.typography.headlineMedium,
            fontWeight = FontWeight.Bold,
            color = Color.White,
        )
        Text(
            text = "Cole o link direto de um vídeo ou abra um arquivo do celular.",
            style = MaterialTheme.typography.bodyMedium,
            color = Color(0xFFB9BED6),
        )
        Spacer(Modifier.height(24.dp))
        OutlinedTextField(
            value = link,
            onValueChange = { link = it },
            label = { Text("Link do vídeo") },
            placeholder = { Text("https://.../video.mp4") },
            singleLine = true,
            modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(16.dp))
        Button(
            onClick = { if (link.isNotBlank()) onAssistir(link.trim().toUri()) },
            enabled = link.isNotBlank(),
            colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    brush = Brush.horizontalGradient(
                        listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                    ),
                    shape = RoundedCornerShape(50),
                ),
        ) {
            Text(text = "Assistir", color = Color.White)
        }
        Spacer(Modifier.height(8.dp))
        TextButton(
            onClick = { seletorArquivo.launch(arrayOf("video/*")) },
            modifier = Modifier.fillMaxWidth(),
        ) {
            Text(text = "Abrir arquivo do celular")
        }
        TextButton(onClick = onVoltar, modifier = Modifier.fillMaxWidth()) {
            Text(text = "Voltar")
        }
    }
}

@Composable
private fun PlayerInkverse(uri: Uri, onVoltar: () -> Unit) {
    val context = LocalContext.current
    var velocidade by remember { mutableFloatStateOf(1f) }

    val player = remember(uri) {
        ExoPlayer.Builder(context).build().apply {
            setMediaItem(MediaItem.fromUri(uri))
            seekTo(context.getSharedPreferences("inkverse_videos", 0).getLong("ms:$uri", 0L))
            prepare()
            playWhenReady = true
        }
    }
    DisposableEffect(player) {
        onDispose {
            salvarPosicao(context, uri, player)
            player.release()
        }
    }

    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {
        salvarPosicao(context, uri, player)
        player.pause()
    }

    Box(modifier = Modifier.fillMaxSize()) {
        AndroidView(
            factory = { ctx ->
                PlayerView(ctx).apply {
                    this.player = player
                    useController = true
                    controllerShowTimeoutMs = 3000
                    setShowNextButton(false)
                    setShowPreviousButton(false)
                }
            },
            modifier = Modifier.fillMaxSize(),
        )
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .statusBarsPadding()
                .padding(8.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            TextButton(onClick = onVoltar) {
                Text(text = "‹ Voltar", color = Color.White)
            }
            TextButton(
                onClick = {
                    velocidade = when (velocidade) {
                        1f -> 1.25f
                        1.25f -> 1.5f
                        1.5f -> 2f
                        2f -> 0.5f
                        else -> 1f
                    }
                    player.setPlaybackSpeed(velocidade)
                },
            ) {
                Text(text = "${velocidade}x", color = Color.White)
            }
        }
    }
}

private fun salvarPosicao(context: android.content.Context, uri: Uri, player: ExoPlayer) {
    val terminou = player.duration > 0 && player.currentPosition >= player.duration - 5000
    context.getSharedPreferences("inkverse_videos", 0).edit()
        .putLong("ms:$uri", if (terminou) 0L else player.currentPosition)
        .apply()
}
