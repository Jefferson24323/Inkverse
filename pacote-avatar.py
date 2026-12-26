# INKVERSE - Avatar com foto propria
# Tocar no circulo do perfil (Mais -> Estatisticas) abre a galeria;
# a foto escolhida e recortada em quadrado, salva no app e passa a
# aparecer no perfil e no compartilhar progresso. Sem foto, continua
# a logo. Idempotente.

import pathlib
import sys

raiz = pathlib.Path(__file__).resolve().parent
caminho = raiz / "app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt"
if not caminho.exists():
    print("ERRO: StatsScreenContent.kt nao encontrado")
    sys.exit(1)
texto = caminho.read_text(encoding="utf-8")


def trocar(marcador, antigo, novo):
    global texto
    if marcador in texto:
        print(f"  ja aplicado: {marcador}")
        return
    if antigo not in texto:
        print(f"ERRO: trecho nao encontrado: {antigo[:80]!r}")
        sys.exit(1)
    texto = texto.replace(antigo, novo, 1)
    print(f"  aplicado: {marcador}")


trocar(
    "import androidx.activity.result.PickVisualMediaRequest",
    "import android.content.Context\n",
    "import android.content.Context\n"
    "import androidx.activity.compose.rememberLauncherForActivityResult\n"
    "import androidx.activity.result.PickVisualMediaRequest\n"
    "import androidx.activity.result.contract.ActivityResultContracts\n",
)
trocar(
    "import androidx.compose.foundation.clickable",
    "import androidx.compose.foundation.border\n",
    "import androidx.compose.foundation.border\nimport androidx.compose.foundation.clickable\n",
)
trocar(
    "import androidx.compose.runtime.mutableStateOf",
    "import androidx.compose.runtime.Composable\n",
    "import androidx.compose.runtime.Composable\n"
    "import androidx.compose.runtime.getValue\n"
    "import androidx.compose.runtime.mutableStateOf\n"
    "import androidx.compose.runtime.setValue\n",
)
trocar(
    "import androidx.compose.ui.graphics.asImageBitmap",
    "import androidx.compose.ui.graphics.Color\n",
    "import androidx.compose.ui.graphics.Color\n"
    "import androidx.compose.ui.graphics.asImageBitmap\n",
)
trocar(
    "import androidx.compose.ui.layout.ContentScale",
    "import androidx.compose.ui.draw.clip\n",
    "import androidx.compose.ui.draw.clip\nimport androidx.compose.ui.layout.ContentScale\n",
)

trocar(
    "avatarBitmap",
    """            Image(
                painter = painterResource(R.drawable.ink_icon),
                contentDescription = null,
                modifier = Modifier
                    .size(72.dp)
                    .clip(CircleShape)
                    .border(
                        width = 3.dp,
                        brush = Brush.horizontalGradient(listOf(InkRoxo, InkCiano)),
                        shape = CircleShape,
                    ),
            )""",
    """            var avatarBitmap by remember { mutableStateOf(carregarAvatarInkverse(context)) }
            val seletorFoto = rememberLauncherForActivityResult(
                ActivityResultContracts.PickVisualMedia(),
            ) { uri ->
                if (uri != null) {
                    avatarBitmap = salvarAvatarInkverse(context, uri) ?: avatarBitmap
                }
            }
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                val modificadorAvatar = Modifier
                    .size(72.dp)
                    .clip(CircleShape)
                    .border(
                        width = 3.dp,
                        brush = Brush.horizontalGradient(listOf(InkRoxo, InkCiano)),
                        shape = CircleShape,
                    )
                    .clickable {
                        seletorFoto.launch(
                            PickVisualMediaRequest(
                                ActivityResultContracts.PickVisualMedia.ImageOnly,
                            ),
                        )
                    }
                val fotoAtual = avatarBitmap
                if (fotoAtual != null) {
                    Image(
                        bitmap = fotoAtual.asImageBitmap(),
                        contentDescription = "Foto do perfil",
                        contentScale = ContentScale.Crop,
                        modifier = modificadorAvatar,
                    )
                } else {
                    Image(
                        painter = painterResource(R.drawable.ink_icon),
                        contentDescription = "Foto do perfil",
                        modifier = modificadorAvatar,
                    )
                }
                Spacer(Modifier.height(4.dp))
                Text(
                    text = "Toque p/ trocar",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }""",
)

trocar(
    "avatar no compartilhar progresso",
    "    val icone = BitmapFactory.decodeResource(context.resources, R.drawable.ink_icon)",
    "    // Avatar com foto propria, se houver; senao a logo. (avatar no compartilhar progresso)\n"
    "    val icone = carregarAvatarInkverse(context)\n"
    "        ?: BitmapFactory.decodeResource(context.resources, R.drawable.ink_icon)",
)

if "fun carregarAvatarInkverse" not in texto:
    texto += '''

private fun arquivoAvatarInkverse(context: Context): File {
    return File(context.filesDir, "avatar_inkverse.jpg")
}

private fun carregarAvatarInkverse(context: Context): Bitmap? {
    val arquivo = arquivoAvatarInkverse(context)
    if (!arquivo.exists()) return null
    return try {
        BitmapFactory.decodeFile(arquivo.absolutePath)
    } catch (e: Exception) {
        null
    }
}

private fun salvarAvatarInkverse(context: Context, uri: android.net.Uri): Bitmap? {
    return try {
        val original = lerFotoInkverse(context, uri) ?: return null
        val lado = minOf(original.width, original.height)
        val recorte = Bitmap.createBitmap(
            original,
            (original.width - lado) / 2,
            (original.height - lado) / 2,
            lado,
            lado,
        )
        val avatar = Bitmap.createScaledBitmap(recorte, 512, 512, true)
        FileOutputStream(arquivoAvatarInkverse(context)).use { saida ->
            avatar.compress(Bitmap.CompressFormat.JPEG, 90, saida)
        }
        avatar
    } catch (e: Exception) {
        null
    } catch (e: OutOfMemoryError) {
        null
    }
}

// Le a foto ja reduzida, para fotos grandes nao estourarem a memoria.
private fun lerFotoInkverse(context: Context, uri: android.net.Uri): Bitmap? {
    if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.P) {
        // ImageDecoder tambem respeita a rotacao da camera
        val fonte = android.graphics.ImageDecoder.createSource(context.contentResolver, uri)
        return android.graphics.ImageDecoder.decodeBitmap(fonte) { decoder, info, _ ->
            val menor = minOf(info.size.width, info.size.height)
            decoder.setTargetSampleSize(maxOf(1, menor / 512))
            decoder.allocator = android.graphics.ImageDecoder.ALLOCATOR_SOFTWARE
        }
    }
    val limites = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, limites) }
    val opcoes = BitmapFactory.Options().apply {
        inSampleSize = maxOf(1, minOf(limites.outWidth, limites.outHeight) / 512)
    }
    return context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, opcoes) }
}
'''
    print("  aplicado: funcoes do avatar")
else:
    print("  ja aplicado: funcoes do avatar")

caminho.write_text(texto, encoding="utf-8")
print("Pronto: avatar com foto propria aplicado.")
