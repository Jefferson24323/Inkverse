#!/usr/bin/env python3
# INKVERSE - Correcao do player: video toca mas a imagem nao aparece.
#
# Sobe este arquivo sozinho na raiz do repositorio (nenhum outro
# pacote*.py junto): o workflow "Aplicar pacote" roda, aplica, formata
# e commita, sem compilar. Depois rode o "Montar INKVERSE".
# Pode subir antes ou depois do pacote de layout da area de animes,
# um de cada vez: este mexe so no player.
#
# Causa provavel: a superficie padrao do PlayerView do Media3 e um
# SurfaceView, que dentro do Compose (AndroidView) pode ficar atras
# do fundo/overlay com o shutter preto por cima: o audio toca, o
# tempo avanca, nenhum erro e lancado, mas a imagem nao aparece.
# Correcao: superficie em TextureView (compoe como view normal),
# PlayerView sem superficie propria so pros controles, fallback de
# decoder ligado e aviso visivel se o primeiro frame nao chegar.
# Construido sobre a fase 1 + 2b, sem desfazer nada e sem tocar no
# fluxo de manga. Idempotente: rodar de novo nao duplica.
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
PLAYER = RAIZ / "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
LAYOUT = RAIZ / "app/src/main/res/layout/inkverse_player_view.xml"

LAYOUT_XML = """<?xml version="1.0" encoding="utf-8"?>
<!-- INKVERSE: PlayerView sem superficie propria (a imagem vai num
     TextureView ao lado, que compoe direito dentro do Compose);
     aqui ficam so os controles. -->
<androidx.media3.ui.PlayerView xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@android:color/transparent"
    app:resize_mode="fit"
    app:shutter_background_color="@android:color/transparent"
    app:surface_type="none"
    app:use_controller="true" />
"""

EDICOES = [
    (
        "import android.view.WindowManager\n",
        "import android.view.LayoutInflater\n"
        "import android.view.TextureView\n"
        "import android.view.WindowManager\n",
    ),
    (
        "import androidx.compose.foundation.layout.Spacer\n",
        "import androidx.compose.foundation.layout.Spacer\n"
        "import androidx.compose.foundation.layout.aspectRatio\n",
    ),
    (
        "import androidx.compose.runtime.DisposableEffect\n",
        "import androidx.compose.runtime.DisposableEffect\n"
        "import androidx.compose.runtime.LaunchedEffect\n",
    ),
    (
        "import androidx.media3.common.Player\n",
        "import androidx.media3.common.Player\n"
        "import androidx.media3.common.VideoSize\n",
    ),
    (
        "import androidx.media3.exoplayer.ExoPlayer\n",
        "import androidx.media3.exoplayer.DefaultRenderersFactory\n"
        "import androidx.media3.exoplayer.ExoPlayer\n",
    ),
    (
        "import androidx.media3.ui.PlayerView\n",
        "import androidx.media3.ui.PlayerView\n"
        "import eu.kanade.tachiyomi.R\n",
    ),
    (
        "import org.json.JSONObject\n",
        "import kotlinx.coroutines.delay\n"
        "import org.json.JSONObject\n",
    ),
    (
        "    var erroPlayer by remember { mutableStateOf<String?>(null) }\n",
        "    var erroPlayer by remember { mutableStateOf<String?>(null) }\n"
        "    var primeiroFrame by remember { mutableStateOf(false) }\n"
        "    var semImagem by remember { mutableStateOf<String?>(null) }\n"
        "    var proporcaoVideo by remember { mutableFloatStateOf(16f / 9f) }\n",
    ),
    (
        "        ExoPlayer.Builder(context)\n",
        "        ExoPlayer.Builder(context)\n"
        "            .setRenderersFactory(\n"
        "                DefaultRenderersFactory(context)\n"
        "                    .setEnableDecoderFallback(true),\n"
        "            )\n",
    ),
    (
        """                        override fun onPlayerError(error: PlaybackException) {
                            erroPlayer = "Não consegui tocar este vídeo. " +
                                "Volte e tente outro servidor ou qualidade."
                        }
""",
        """                        override fun onPlayerError(error: PlaybackException) {
                            erroPlayer = "Não consegui tocar este vídeo. " +
                                "Volte e tente outro servidor ou qualidade."
                        }

                        override fun onRenderedFirstFrame() {
                            primeiroFrame = true
                            semImagem = null
                        }

                        override fun onVideoSizeChanged(videoSize: VideoSize) {
                            if (videoSize.width > 0 && videoSize.height > 0) {
                                proporcaoVideo = videoSize.width.toFloat() /
                                    videoSize.height.toFloat()
                            }
                        }
""",
    ),
    (
        """    Box(modifier = Modifier.fillMaxSize()) {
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
""",
        """    // Se o audio tocar mas o primeiro frame nao chegar, avisa na
    // tela com o formato do video em vez de tela preta silenciosa.
    LaunchedEffect(player) {
        delay(10000)
        if (!primeiroFrame && erroPlayer == null) {
            val formato = player.videoFormat
            semImagem = "O vídeo está tocando, mas a imagem não chegou. " +
                "Volte e tente outro servidor ou qualidade." +
                if (formato != null) {
                    " (${formato.codecs ?: formato.sampleMimeType ?: "codec?"}" +
                        " ${formato.width}x${formato.height})"
                } else {
                    " (sem faixa de vídeo)"
                }
        }
    }

    Box(modifier = Modifier.fillMaxSize()) {
        // Imagem num TextureView: compoe como view normal dentro do
        // Compose, sem o buraco do SurfaceView atras do fundo/overlay
        // (era a tela preta com o tempo avancando).
        AndroidView(
            factory = { ctx ->
                TextureView(ctx).also { textura ->
                    player.setVideoTextureView(textura)
                }
            },
            update = { textura ->
                player.setVideoTextureView(textura)
            },
            modifier = Modifier
                .align(Alignment.Center)
                .aspectRatio(proporcaoVideo),
        )
        AndroidView(
            factory = { ctx ->
                val visao = LayoutInflater.from(ctx)
                    .inflate(R.layout.inkverse_player_view, null) as PlayerView
                visao.apply {
                    this.player = player
                    useController = true
                    controllerShowTimeoutMs = 3000
                    setShowNextButton(false)
                    setShowPreviousButton(false)
                }
            },
            update = { visao ->
                if (visao.player !== player) visao.player = player
            },
            modifier = Modifier.fillMaxSize(),
        )
        if (semImagem != null && erroPlayer == null) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = semImagem.orEmpty(),
                    color = Color.White,
                    style = MaterialTheme.typography.bodyLarge,
                )
                Spacer(Modifier.height(16.dp))
                Button(onClick = onVoltar) {
                    Text("Voltar e escolher outro servidor")
                }
            }
        }
""",
    ),
]


def main() -> int:
    if not PLAYER.exists():
        print(f"Nao achei {PLAYER}", file=sys.stderr)
        return 1

    texto = PLAYER.read_text(encoding="utf-8")
    if "setVideoTextureView" in texto and LAYOUT.exists():
        print("Correcao do player ja aplicada, nada a fazer.")
        return 0

    for antigo, novo in EDICOES:
        if novo in texto:
            continue
        if antigo not in texto:
            print(f"Trecho nao encontrado, abortando: {antigo[:60]!r}", file=sys.stderr)
            return 1
        texto = texto.replace(antigo, novo, 1)

    PLAYER.write_text(texto, encoding="utf-8")
    LAYOUT.parent.mkdir(parents=True, exist_ok=True)
    if not LAYOUT.exists() or LAYOUT.read_text(encoding="utf-8") != LAYOUT_XML:
        LAYOUT.write_text(LAYOUT_XML, encoding="utf-8")
    print("Correcao do player aplicada: imagem em TextureView.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
