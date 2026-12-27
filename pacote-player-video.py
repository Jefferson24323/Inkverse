# INKVERSE - Player de video, fase 1
# Adiciona a biblioteca Media3, a tela do player (link direto ou
# arquivo do celular, controles, velocidade) e a entrada
# "Player de video" na tela Mais. Idempotente.

import pathlib
import sys

raiz = pathlib.Path(__file__).resolve().parent

PLAYER_KOTLIN = 'package eu.kanade.tachiyomi.ui.player\n\nimport android.net.Uri\nimport android.os.Bundle\nimport android.view.WindowManager\nimport androidx.activity.ComponentActivity\nimport androidx.activity.compose.rememberLauncherForActivityResult\nimport androidx.activity.compose.setContent\nimport androidx.activity.result.contract.ActivityResultContracts\nimport androidx.compose.foundation.background\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Box\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.Spacer\nimport androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.shape.RoundedCornerShape\nimport androidx.compose.material3.Button\nimport androidx.compose.material3.ButtonDefaults\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.OutlinedTextField\nimport androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\nimport androidx.compose.material3.darkColorScheme\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.DisposableEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableFloatStateOf\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.graphics.Brush\nimport androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.text.font.FontWeight\nimport androidx.compose.ui.unit.dp\nimport androidx.compose.ui.viewinterop.AndroidView\nimport androidx.core.net.toUri\nimport androidx.media3.common.MediaItem\nimport androidx.media3.exoplayer.ExoPlayer\nimport androidx.media3.ui.PlayerView\n\n/**\n * INKVERSE - Player de video (fase 1).\n * Toca video de link direto (mp4, mkv, m3u8) ou arquivo do celular.\n */\nclass PlayerActivity : ComponentActivity() {\n\n    override fun onCreate(savedInstanceState: Bundle?) {\n        super.onCreate(savedInstanceState)\n        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)\n        val uriInicial = intent?.getStringExtra(EXTRA_URI)?.toUri()\n        setContent {\n            MaterialTheme(\n                colorScheme = darkColorScheme(\n                    primary = Color(0xFF7C3AED),\n                    secondary = Color(0xFF06B6D4),\n                    background = Color(0xFF090B12),\n                    surface = Color(0xFF171B2B),\n                ),\n            ) {\n                TelaPlayerInkverse(uriInicial = uriInicial, onVoltar = { finish() })\n            }\n        }\n    }\n\n    companion object {\n        const val EXTRA_URI = "inkverse_player_uri"\n    }\n}\n\n@Composable\nprivate fun TelaPlayerInkverse(uriInicial: Uri?, onVoltar: () -> Unit) {\n    var uriVideo by remember { mutableStateOf(uriInicial) }\n    val uriAtual = uriVideo\n\n    Box(\n        modifier = Modifier\n            .fillMaxSize()\n            .background(Color(0xFF090B12)),\n    ) {\n        if (uriAtual == null) {\n            EscolherVideoInkverse(\n                onAssistir = { uriVideo = it },\n                onVoltar = onVoltar,\n            )\n        } else {\n            PlayerInkverse(uri = uriAtual, onVoltar = onVoltar)\n        }\n    }\n}\n\n@Composable\nprivate fun EscolherVideoInkverse(onAssistir: (Uri) -> Unit, onVoltar: () -> Unit) {\n    var link by remember { mutableStateOf("") }\n    val seletorArquivo = rememberLauncherForActivityResult(\n        ActivityResultContracts.OpenDocument(),\n    ) { uri ->\n        if (uri != null) onAssistir(uri)\n    }\n\n    Column(\n        modifier = Modifier\n            .fillMaxSize()\n            .padding(24.dp),\n        verticalArrangement = Arrangement.Center,\n    ) {\n        Text(\n            text = "Player de vídeo",\n            style = MaterialTheme.typography.headlineMedium,\n            fontWeight = FontWeight.Bold,\n            color = Color.White,\n        )\n        Text(\n            text = "Cole o link direto de um vídeo ou abra um arquivo do celular.",\n            style = MaterialTheme.typography.bodyMedium,\n            color = Color(0xFFB9BED6),\n        )\n        Spacer(Modifier.height(24.dp))\n        OutlinedTextField(\n            value = link,\n            onValueChange = { link = it },\n            label = { Text("Link do vídeo") },\n            placeholder = { Text("https://.../video.mp4") },\n            singleLine = true,\n            modifier = Modifier.fillMaxWidth(),\n        )\n        Spacer(Modifier.height(16.dp))\n        Button(\n            onClick = { if (link.isNotBlank()) onAssistir(link.trim().toUri()) },\n            enabled = link.isNotBlank(),\n            colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),\n            modifier = Modifier\n                .fillMaxWidth()\n                .background(\n                    brush = Brush.horizontalGradient(\n                        listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),\n                    ),\n                    shape = RoundedCornerShape(50),\n                ),\n        ) {\n            Text(text = "Assistir", color = Color.White)\n        }\n        Spacer(Modifier.height(8.dp))\n        TextButton(\n            onClick = { seletorArquivo.launch(arrayOf("video/*")) },\n            modifier = Modifier.fillMaxWidth(),\n        ) {\n            Text(text = "Abrir arquivo do celular")\n        }\n        TextButton(onClick = onVoltar, modifier = Modifier.fillMaxWidth()) {\n            Text(text = "Voltar")\n        }\n    }\n}\n\n@Composable\nprivate fun PlayerInkverse(uri: Uri, onVoltar: () -> Unit) {\n    val context = LocalContext.current\n    var velocidade by remember { mutableFloatStateOf(1f) }\n\n    val player = remember(uri) {\n        ExoPlayer.Builder(context).build().apply {\n            setMediaItem(MediaItem.fromUri(uri))\n            prepare()\n            playWhenReady = true\n        }\n    }\n    DisposableEffect(player) {\n        onDispose { player.release() }\n    }\n\n    Box(modifier = Modifier.fillMaxSize()) {\n        AndroidView(\n            factory = { ctx ->\n                PlayerView(ctx).apply {\n                    this.player = player\n                    useController = true\n                    controllerShowTimeoutMs = 3000\n                    setShowNextButton(false)\n                    setShowPreviousButton(false)\n                }\n            },\n            modifier = Modifier.fillMaxSize(),\n        )\n        Row(\n            modifier = Modifier\n                .fillMaxWidth()\n                .padding(8.dp),\n            horizontalArrangement = Arrangement.SpaceBetween,\n            verticalAlignment = Alignment.CenterVertically,\n        ) {\n            TextButton(onClick = onVoltar) {\n                Text(text = "‹ Voltar", color = Color.White)\n            }\n            TextButton(\n                onClick = {\n                    velocidade = when (velocidade) {\n                        1f -> 1.25f\n                        1.25f -> 1.5f\n                        1.5f -> 2f\n                        2f -> 0.5f\n                        else -> 1f\n                    }\n                    player.setPlaybackSpeed(velocidade)\n                },\n            ) {\n                Text(text = "${velocidade}x", color = Color.White)\n            }\n        }\n    }\n}\n'

AJUSTES = [
    ("import androidx.compose.foundation.layout.padding\n",
     "import androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.statusBarsPadding\n"),
    ("import androidx.compose.ui.viewinterop.AndroidView\n",
     "import androidx.compose.ui.viewinterop.AndroidView\nimport androidx.lifecycle.Lifecycle\nimport androidx.lifecycle.compose.LifecycleEventEffect\n"),
    ("            prepare()\n",
     '            seekTo(context.getSharedPreferences("inkverse_videos", 0).getLong("ms:$uri", 0L))\n            prepare()\n'),
    ("        onDispose { player.release() }\n",
     "        onDispose {\n            salvarPosicao(context, uri, player)\n            player.release()\n        }\n"),
    ("    Box(modifier = Modifier.fillMaxSize()) {\n        AndroidView(",
     "    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {\n        salvarPosicao(context, uri, player)\n        player.pause()\n    }\n\n    Box(modifier = Modifier.fillMaxSize()) {\n        AndroidView("),
    ("                .fillMaxWidth()\n                .padding(8.dp),",
     "                .fillMaxWidth()\n                .statusBarsPadding()\n                .padding(8.dp),"),
]
for antigo, novo in AJUSTES:
    if antigo not in PLAYER_KOTLIN:
        sys.exit("ERRO: ajuste do player nao encontrado: " + antigo.strip()[:50])
    PLAYER_KOTLIN = PLAYER_KOTLIN.replace(antigo, novo, 1)
PLAYER_KOTLIN += """
private fun salvarPosicao(context: android.content.Context, uri: Uri, player: ExoPlayer) {
    val terminou = player.duration > 0 && player.currentPosition >= player.duration - 5000
    context.getSharedPreferences("inkverse_videos", 0).edit()
        .putLong("ms:$uri", if (terminou) 0L else player.currentPosition)
        .apply()
}
"""

def editar(relativo, trocas):
    caminho = raiz / relativo
    if not caminho.exists():
        print(f"ERRO: nao encontrei {relativo}")
        sys.exit(1)
    texto = caminho.read_text(encoding="utf-8")
    for marcador, antigo, novo in trocas:
        if marcador in texto:
            print(f"  ja aplicado: {marcador}")
            continue
        if antigo not in texto:
            print(f"ERRO: trecho nao encontrado em {relativo}: {antigo[:70]!r}")
            sys.exit(1)
        texto = texto.replace(antigo, novo, 1)
        print(f"  aplicado: {marcador}")
    caminho.write_text(texto, encoding="utf-8")

print("1/5 Biblioteca Media3 no catalogo de versoes")
editar("gradle/libs.versions.toml", [
    (
        "androidx-media3 =",
        'androidx-lifecycle = "2.11.1"\n',
        'androidx-lifecycle = "2.11.1"\nandroidx-media3 = "1.8.0"\n',
    ),
    (
        "androidx-media3-exoplayer =",
        'androidx-lifecycle-viewmodel = { module = "androidx.lifecycle:lifecycle-viewmodel", version.ref = "androidx-lifecycle" }\n',
        'androidx-lifecycle-viewmodel = { module = "androidx.lifecycle:lifecycle-viewmodel", version.ref = "androidx-lifecycle" }\n'
        'androidx-media3-exoplayer = { module = "androidx.media3:media3-exoplayer", version.ref = "androidx-media3" }\n'
        'androidx-media3-exoplayer-hls = { module = "androidx.media3:media3-exoplayer-hls", version.ref = "androidx-media3" }\n'
        'androidx-media3-ui = { module = "androidx.media3:media3-ui", version.ref = "androidx-media3" }\n',
    ),
])

print("2/5 Dependencias no app")
editar("app/build.gradle.kts", [
    (
        "libs.androidx.media3.exoplayer",
        "    implementation(libs.androidx.work)\n",
        "    implementation(libs.androidx.work)\n"
        "    implementation(libs.androidx.media3.exoplayer)\n"
        "    implementation(libs.androidx.media3.exoplayer.hls)\n"
        "    implementation(libs.androidx.media3.ui)\n",
    ),
])

print("3/5 Tela do player")
destino = raiz / "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
destino.parent.mkdir(parents=True, exist_ok=True)
destino.write_text(PLAYER_KOTLIN, encoding="utf-8")
print("  PlayerActivity.kt gravada")

print("4/5 Activity no manifesto")
editar("app/src/main/AndroidManifest.xml", [
    (
        "ui.player.PlayerActivity",
        "    </application>",
        '        <activity\n'
        '            android:name=".ui.player.PlayerActivity"\n'
        '            android:configChanges="keyboardHidden|orientation|screenSize|smallestScreenSize|screenLayout"\n'
        '            android:exported="false"\n'
        '            android:label="Player de vídeo"\n'
        '            android:theme="@style/Theme.Tachiyomi" />\n\n'
        "    </application>",
    ),
])

print("5/5 Entrada na tela Mais")
editar("app/src/main/java/eu/kanade/presentation/more/MoreScreen.kt", [
    (
        "import android.content.Intent",
        "import androidx.compose.foundation.layout.PaddingValues\n",
        "import android.content.Intent\nimport androidx.compose.foundation.layout.PaddingValues\n",
    ),
    (
        "import androidx.compose.ui.platform.LocalContext",
        "import androidx.compose.runtime.Composable\n",
        "import androidx.compose.runtime.Composable\n"
        "import androidx.compose.ui.platform.LocalContext\n",
    ),
    (
        "import mihon.icons.materialsymbols.roundedfilled.PlayArrow",
        "import mihon.icons.materialsymbols.rounded.Storage\n",
        "import mihon.icons.materialsymbols.rounded.Storage\n"
        "import mihon.icons.materialsymbols.roundedfilled.PlayArrow\n",
    ),
    (
        "Player de vídeo",
        """            item {
                TextPreferenceWidget(
                    title = stringResource(MR.strings.label_data_storage),""",
        """            item {
                val context = LocalContext.current
                TextPreferenceWidget(
                    title = "Player de vídeo",
                    subtitle = "Assistir vídeo de link ou arquivo",
                    icon = MaterialSymbols.RoundedFilled.PlayArrow,
                    onPreferenceClick = {
                        context.startActivity(
                            Intent(
                                context,
                                eu.kanade.tachiyomi.ui.player.PlayerActivity::class.java,
                            ),
                        )
                    },
                )
            }
            item {
                TextPreferenceWidget(
                    title = stringResource(MR.strings.label_data_storage),""",
    ),
])

lista = raiz / "app/src/main/java/eu/kanade/tachiyomi/ui/video/VideosActivity.kt"
if lista.exists():
    texto = lista.read_text(encoding="utf-8")
    antigo = "Intent(this@VideosActivity, PlayerActivity::class.java)"
    if antigo in texto:
        novo = "Intent(this@VideosActivity, eu.kanade.tachiyomi.ui.player.PlayerActivity::class.java)"
        texto = texto.replace(antigo, novo)
        texto = texto.replace(".setData(video.uri),", '.putExtra("inkverse_player_uri", video.uri.toString())\n                                            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION),')
        lista.write_text(texto, encoding="utf-8")
        print("  area Videos ligada ao player novo")

print("Pronto: player de video (fase 1) aplicado.")
