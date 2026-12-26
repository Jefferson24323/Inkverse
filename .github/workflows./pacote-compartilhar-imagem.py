#!/usr/bin/env python3
"""INKVERSE: compartilhar progresso em imagem com o logo.

- O botao "Compartilhar progresso" (Mais > Estatisticas > Seu universo)
  passa a gerar uma imagem 1080x1350 desenhada com Canvas: fundo escuro,
  icone INKVERSE aprovado em anel gradiente, nome, nivel e titulo,
  capitulos, sequencia, conquistas, barra de progresso roxo -> ciano e
  assinatura INKVERSE no rodape.
- Compartilha o PNG do cacheDir via FileProvider que o app ja tem
  (autoridade "<applicationId>.provider", provider_paths ja cobre o
  cache), com o texto junto. Se a imagem falhar, cai pro texto de antes.
- Nenhuma permissao nova, nenhuma dependencia nova.

Uso: aplicar_compartilhar_imagem.py [raiz-do-repositorio]
Idempotente: rodar de novo nao duplica nada.
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
REL = "app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt"

path = ROOT / REL
if not path.exists():
    sys.exit(f"Arquivo nao encontrado: {REL}")
text = path.read_text(encoding="utf-8")


def replace_once(text, old, new, label, marker):
    if marker in text:
        print(f"ja aplicado: {label}")
        return text
    if old not in text:
        sys.exit(f"Trecho nao encontrado ({label}); nada foi alterado alem do ja salvo.")
    print(f"aplicado: {label}")
    return text.replace(old, new, 1)


# ------------------------------------------------------------------- imports
text = replace_once(
    text,
    "import android.content.Intent\n",
    "import android.content.Context\n"
    "import android.content.Intent\n"
    "import android.graphics.Bitmap\n"
    "import android.graphics.BitmapFactory\n"
    "import android.graphics.Canvas\n"
    "import android.graphics.LinearGradient\n"
    "import android.graphics.Paint\n"
    "import android.graphics.Path\n"
    "import android.graphics.RectF\n"
    "import android.graphics.Shader\n"
    "import android.graphics.Typeface\n",
    "imports de desenho",
    "import android.graphics.Canvas",
)

text = replace_once(
    text,
    "import eu.kanade.presentation.more.stats.components.StatsItem\n",
    "import androidx.core.content.FileProvider\n"
    "import eu.kanade.presentation.more.stats.components.StatsItem\n",
    "import do FileProvider",
    "import androidx.core.content.FileProvider",
)

text = replace_once(
    text,
    "import java.util.Locale\n",
    "import java.io.File\n"
    "import java.io.FileOutputStream\n"
    "import java.util.Locale\n",
    "imports de arquivo",
    "import java.io.File\n",
)

# ------------------------------------------------- nome do leitor reutilizavel
import re

if "val nomeLeitor = context" not in text:
    text, n = re.subn(
        r"(    val context = LocalContext\.current\n)\s*(    SectionCard \{)",
        lambda m: m.group(1)
        + "    val nomeLeitor = context\n"
        + '        .getSharedPreferences("inkverse", 0)\n'
        + '        .getString("nome", null)\n'
        + '        ?.ifEmpty { null } ?: "Leitor"\n\n'
        + m.group(2),
        text,
        count=1,
    )
    if n != 1:
        sys.exit("Trecho nao encontrado (nome do leitor em variavel).")
    text, n = re.subn(
        r'text = LocalContext\.current\s*\.getSharedPreferences\("inkverse", 0\)\s*'
        r'\.getString\("nome", null\)\s*\?\.ifEmpty \{ null \}\s*\?: "Leitor",',
        "text = nomeLeitor,",
        text,
        count=1,
    )
    if n != 1:
        sys.exit("Trecho nao encontrado (nome no perfil).")

# ------------------------------------------------------------ botao compartilhar
old_botao = """            onClick = {
                val texto = "Meu universo no INKVERSE: nível $nivel ($tituloNivel), " +
                    "${formatarNumeroInkverse(capitulosLidos)} capítulos lidos, " +
                    "${state.overview.libraryMangaCount} obras na biblioteca e " +
                    "sequência de ${state.profile.currentStreak} dias lendo."
                val intent = Intent(Intent.ACTION_SEND).apply {
                    type = "text/plain"
                    putExtra(Intent.EXTRA_TEXT, texto)
                }
                context.startActivity(Intent.createChooser(intent, "Compartilhar progresso"))
            },"""
new_botao = """            onClick = {
                val texto = "Meu universo no INKVERSE: nível $nivel ($tituloNivel), " +
                    "${formatarNumeroInkverse(capitulosLidos)} capítulos lidos, " +
                    "${state.overview.libraryMangaCount} obras na biblioteca e " +
                    "sequência de ${state.profile.currentStreak} dias lendo."
                compartilharProgressoInkverse(
                    context = context,
                    nome = nomeLeitor,
                    nivel = nivel,
                    tituloNivel = tituloNivel,
                    capitulosLidos = capitulosLidos,
                    sequenciaDias = state.profile.currentStreak,
                    conquistasDesbloqueadas = conquistas.count { it.desbloqueada },
                    totalConquistas = conquistas.size,
                    progressoNivel = progressoNivel,
                    faltam = faltam,
                    texto = texto,
                )
            },"""
text = replace_once(
    text,
    old_botao,
    new_botao,
    "botao compartilha imagem",
    "compartilharProgressoInkverse(\n                    context = context,",
)

# ------------------------------------------------------- funcoes de imagem
funcoes = '''

private fun compartilharProgressoInkverse(
    context: Context,
    nome: String,
    nivel: Int,
    tituloNivel: String,
    capitulosLidos: Int,
    sequenciaDias: Int,
    conquistasDesbloqueadas: Int,
    totalConquistas: Int,
    progressoNivel: Float,
    faltam: Int,
    texto: String,
) {
    try {
        val imagem = gerarImagemProgressoInkverse(
            context = context,
            nome = nome,
            nivel = nivel,
            tituloNivel = tituloNivel,
            capitulosLidos = capitulosLidos,
            sequenciaDias = sequenciaDias,
            conquistasDesbloqueadas = conquistasDesbloqueadas,
            totalConquistas = totalConquistas,
            progressoNivel = progressoNivel,
            faltam = faltam,
        )
        val arquivo = File(context.cacheDir, "inkverse-progresso.png")
        FileOutputStream(arquivo).use { saida ->
            imagem.compress(Bitmap.CompressFormat.PNG, 100, saida)
        }
        val uri = FileProvider.getUriForFile(
            context,
            context.packageName + ".provider",
            arquivo,
        )
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "image/png"
            putExtra(Intent.EXTRA_STREAM, uri)
            putExtra(Intent.EXTRA_TEXT, texto)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        val seletor = Intent.createChooser(intent, "Compartilhar progresso")
        seletor.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        context.startActivity(seletor)
    } catch (e: Exception) {
        // Se a imagem falhar por qualquer motivo, compartilha so o texto.
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_TEXT, texto)
        }
        context.startActivity(Intent.createChooser(intent, "Compartilhar progresso"))
    }
}

private fun gerarImagemProgressoInkverse(
    context: Context,
    nome: String,
    nivel: Int,
    tituloNivel: String,
    capitulosLidos: Int,
    sequenciaDias: Int,
    conquistasDesbloqueadas: Int,
    totalConquistas: Int,
    progressoNivel: Float,
    faltam: Int,
): Bitmap {
    val largura = 1080
    val altura = 1350
    val imagem = Bitmap.createBitmap(largura, altura, Bitmap.Config.ARGB_8888)
    val canvas = Canvas(imagem)
    val roxo = 0xFF7C3AED.toInt()
    val ciano = 0xFF06B6D4.toInt()
    val centroX = largura / 2f

    fun pincel(cor: Int, tamanho: Float, negrito: Boolean = false): Paint {
        return Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = cor
            textSize = tamanho
            textAlign = Paint.Align.CENTER
            if (negrito) typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        }
    }

    fun gradiente(x0: Float, x1: Float): LinearGradient {
        return LinearGradient(x0, 0f, x1, 0f, roxo, ciano, Shader.TileMode.CLAMP)
    }

    // Fundo escuro e cartao com borda em gradiente.
    canvas.drawColor(0xFF090B12.toInt())
    val cartao = RectF(48f, 48f, largura - 48f, altura - 48f)
    canvas.drawRoundRect(cartao, 56f, 56f, Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = 0xFF171B2B.toInt()
    })
    canvas.drawRoundRect(cartao, 56f, 56f, Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 4f
        shader = gradiente(cartao.left, cartao.right)
    })

    // Icone INKVERSE aprovado, redondo, com anel em gradiente.
    val icone = BitmapFactory.decodeResource(context.resources, R.drawable.ink_icon)
    val raioIcone = 140f
    val centroIconeY = 250f
    if (icone != null) {
        canvas.save()
        val circulo = Path().apply {
            addCircle(centroX, centroIconeY, raioIcone, Path.Direction.CW)
        }
        canvas.clipPath(circulo)
        canvas.drawBitmap(
            icone,
            null,
            RectF(
                centroX - raioIcone,
                centroIconeY - raioIcone,
                centroX + raioIcone,
                centroIconeY + raioIcone,
            ),
            Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG),
        )
        canvas.restore()
    }
    canvas.drawCircle(centroX, centroIconeY, raioIcone, Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 8f
        shader = gradiente(centroX - raioIcone, centroX + raioIcone)
    })

    canvas.drawText(
        "SEU UNIVERSO",
        centroX,
        478f,
        pincel(ciano, 40f, negrito = true).apply { letterSpacing = 0.25f },
    )
    val nomeExibido = if (nome.length > 18) nome.take(17) + "…" else nome
    canvas.drawText(nomeExibido, centroX, 572f, pincel(0xFFFFFFFF.toInt(), 84f, negrito = true))
    canvas.drawText(
        "Nível $nivel · $tituloNivel",
        centroX,
        644f,
        pincel(0xFFB79CFF.toInt(), 48f, negrito = true),
    )

    // Tres numeros: capitulos, sequencia e conquistas.
    val numeros = listOf(
        formatarNumeroInkverse(capitulosLidos) to "capítulos lidos",
        sequenciaDias.toString() to if (sequenciaDias == 1) "dia seguido" else "dias seguidos",
        "$conquistasDesbloqueadas de $totalConquistas" to "conquistas",
    )
    numeros.forEachIndexed { indice, (valor, rotulo) ->
        val x = 270f + indice * 270f
        canvas.drawText(valor, x, 786f, pincel(0xFFFFFFFF.toInt(), 62f, negrito = true))
        canvas.drawText(rotulo, x, 836f, pincel(0xFF9AA3B8.toInt(), 34f))
    }

    // Barra de progresso ate o proximo nivel.
    val barraEsquerda = 120f
    val barraDireita = largura - 120f
    val barra = RectF(barraEsquerda, 920f, barraDireita, 948f)
    canvas.drawRoundRect(barra, 14f, 14f, Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = 0xFF262B3D.toInt()
    })
    val preenchimento = RectF(
        barraEsquerda,
        920f,
        barraEsquerda + (barraDireita - barraEsquerda) * progressoNivel.coerceIn(0.02f, 1f),
        948f,
    )
    canvas.drawRoundRect(preenchimento, 14f, 14f, Paint(Paint.ANTI_ALIAS_FLAG).apply {
        shader = gradiente(barraEsquerda, barraDireita)
    })
    canvas.drawText(
        "Faltam ${formatarNumeroInkverse(faltam)} capítulos para o nível ${nivel + 1}",
        centroX,
        1016f,
        pincel(0xFF9AA3B8.toInt(), 38f),
    )

    // Assinatura no rodape.
    canvas.drawText(
        "INKVERSE",
        centroX,
        1180f,
        pincel(0xFFFFFFFF.toInt(), 60f, negrito = true).apply {
            letterSpacing = 0.3f
            shader = gradiente(centroX - 220f, centroX + 220f)
        },
    )
    canvas.drawText(
        "meu universo de leitura",
        centroX,
        1240f,
        pincel(0xFF9AA3B8.toInt(), 34f),
    )

    return imagem
}
'''

if "private fun gerarImagemProgressoInkverse(" in text:
    print("ja aplicado: funcoes de imagem")
else:
    text = text.rstrip("\n") + "\n" + funcoes
    print("aplicado: funcoes de imagem")

path.write_text(text, encoding="utf-8")
print("Compartilhar em imagem aplicado: botao gera PNG com o logo e compartilha.")
