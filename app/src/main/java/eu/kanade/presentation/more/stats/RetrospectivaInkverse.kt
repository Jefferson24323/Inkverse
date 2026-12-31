package eu.kanade.presentation.more.stats

import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.Typeface
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyItemScope
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import eu.kanade.presentation.more.stats.components.StatsItem
import eu.kanade.presentation.more.stats.data.StatsData
import eu.kanade.tachiyomi.R
import mihon.core.navigation.BuscaUnificadaRoute
import mihon.core.navigation.LocalNavigator
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.SectionCard
import tachiyomi.presentation.core.i18n.stringResource
import java.io.File
import java.io.FileOutputStream
import java.util.Locale

// INKVERSE pacote 169 (item 55 do PDF): retrospectiva do
// ano, logo abaixo do Seu universo nas Estatisticas.
// Numeros reais de leitura e anime, compactos, no visual
// do layout escolhido (cores do tema, gradiente roxo/ciano
// da identidade). Tempo assistido e estimativa com teto
// por episodio: duracao absurda de backup importado nao
// vira numero. Compartilha como imagem, no mesmo espirito
// do compartilhar progresso que ja existe.

private val RetroRoxo = Color(0xFF7C3AED)
private val RetroCiano = Color(0xFF06B6D4)

// Mesma curva e mesmos titulos do perfil Seu universo.
private fun nivelRetrospectiva(capitulosLidos: Int): Pair<Int, String> {
    fun capitulosParaNivel(n: Int): Int {
        val anterior = n - 1
        return 8 * anterior * anterior + 20 * anterior
    }
    var nivel = 1
    while (capitulosLidos >= capitulosParaNivel(nivel + 1)) {
        nivel++
    }
    val titulo = when {
        nivel >= 50 -> "Lenda da Tinta"
        nivel >= 40 -> "Mestre do Universo"
        nivel >= 30 -> "Devorador de Capítulos"
        nivel >= 20 -> "Leitor Voraz"
        nivel >= 12 -> "Explorador de Mundos"
        nivel >= 5 -> "Aprendiz de Tinta"
        else -> "Primeiros Passos"
    }
    return nivel to titulo
}

private fun numeroRetrospectiva(numero: Long): String {
    return java.text.NumberFormat
        .getInstance(Locale("pt", "BR"))
        .format(numero)
}

private fun tempoRetrospectiva(ms: Long): String {
    if (ms <= 0L) return "0min"
    val minutosTotais = ms / 60_000L
    val dias = minutosTotais / (24L * 60L)
    val horas = (minutosTotais % (24L * 60L)) / 60L
    val minutos = minutosTotais % 60L
    return when {
        dias > 0L -> "${dias}d ${horas}h"
        horas > 0L -> "${horas}h ${minutos}min"
        minutos > 0L -> "${minutos}min"
        else -> "menos de 1min"
    }
}

@Composable
internal fun LazyItemScope.RetrospectivaInkverseSection(
    state: StatsScreenState.Success,
) {
    val data = state.retrospectiva ?: return
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val (nivel, tituloNivel) = nivelRetrospectiva(
        state.chapters.readChapterCount,
    )
    val conquistas = conquistasInkverse(state)
    val conquistasDesbloqueadas = conquistas.count { it.desbloqueada }
    val anime = data.anime

    val rotuloTitulo = stringResource(
        MR.strings.ink_retro_titulo,
        data.ano,
    )
    val rotuloNivel = stringResource(
        MR.strings.ink_retro_nivel,
        nivel,
    )
    val rotuloCapitulos = stringResource(
        MR.strings.ink_retro_capitulos_lidos,
    )
    val rotuloEpisodios = stringResource(
        MR.strings.ink_retro_episodios_assistidos,
    )
    val rotuloObras = stringResource(
        MR.strings.ink_retro_obras_biblioteca,
    )
    val rotuloAnimes = stringResource(
        MR.strings.ink_retro_animes_biblioteca,
    )
    val rotuloConquistas = stringResource(
        MR.strings.ink_retro_conquistas,
    )
    val rotuloTempoLeitura = stringResource(
        MR.strings.ink_retro_tempo_leitura,
    )
    val rotuloTempoAssistido = stringResource(
        MR.strings.ink_retro_tempo_assistido,
    )
    val rotuloCompartilhar = stringResource(
        MR.strings.ink_retro_compartilhar,
    )
    val formatoMaisLido = when (data.formatoMaisLido) {
        "MANHWA" -> stringResource(MR.strings.ink_retro_formato_manhwa)
        "MANHUA" -> stringResource(MR.strings.ink_retro_formato_manhua)
        "COMIC" -> stringResource(MR.strings.ink_retro_formato_hq)
        "MANGA" -> stringResource(MR.strings.ink_retro_formato_manga)
        else -> null
    }

    SectionCard {
        Text(
            text = rotuloTitulo,
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
        )
        Spacer(Modifier.height(4.dp))
        Text(
            text = stringResource(MR.strings.ink_retro_subtitulo),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(12.dp))
        Row(modifier = Modifier.height(IntrinsicSize.Min)) {
            StatsItem(
                numeroRetrospectiva(data.capitulosLidos),
                rotuloCapitulos,
            )
            StatsItem(
                numeroRetrospectiva(anime?.episodiosAssistidos ?: 0L),
                rotuloEpisodios,
            )
            StatsItem(
                rotuloNivel,
                tituloNivel,
            )
        }
        Spacer(Modifier.height(12.dp))
        Row(modifier = Modifier.height(IntrinsicSize.Min)) {
            StatsItem(
                numeroRetrospectiva(data.obrasBiblioteca),
                rotuloObras,
            )
            StatsItem(
                numeroRetrospectiva(anime?.animesBiblioteca ?: 0L),
                rotuloAnimes,
            )
            StatsItem(
                "$conquistasDesbloqueadas de ${conquistas.size}",
                rotuloConquistas,
            )
        }
        Spacer(Modifier.height(12.dp))
        Row(modifier = Modifier.height(IntrinsicSize.Min)) {
            StatsItem(
                tempoRetrospectiva(data.tempoLeituraMs),
                rotuloTempoLeitura,
            )
            StatsItem(
                tempoRetrospectiva(anime?.tempoAssistidoMs ?: 0L),
                rotuloTempoAssistido,
            )
            StatsItem(
                formatoMaisLido ?: "—",
                stringResource(
                    MR.strings.ink_retro_formato_mais_lido,
                ),
            )
        }
        if (data.animeCarregando) {
            Spacer(Modifier.height(10.dp))
            Row(verticalAlignment = Alignment.CenterVertically) {
                CircularProgressIndicator(
                    modifier = Modifier.size(16.dp),
                )
                Spacer(Modifier.width(8.dp))
                Text(
                    text = stringResource(
                        MR.strings.ink_retro_carregando_anime,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        } else if (anime == null) {
            Spacer(Modifier.height(10.dp))
            Text(
                text = stringResource(MR.strings.ink_retro_sem_anime),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        data.obraMaisLida?.let { destaque ->
            Spacer(Modifier.height(12.dp))
            DestaqueRetrospectiva(
                rotulo = stringResource(
                    MR.strings.ink_retro_obra_mais_lida,
                ),
                titulo = destaque.titulo,
                detalhe = stringResource(
                    MR.strings.ink_retro_capitulos_qtd,
                    numeroRetrospectiva(destaque.total),
                ),
                // INKVERSE pacote 189 (v56): tocar no
                // destaque busca a obra nas fontes.
                onClick = {
                    navigator.push(
                        BuscaUnificadaRoute(destaque.titulo, 0),
                    )
                },
            )
        }
        anime?.animeMaisAssistido?.let { destaque ->
            Spacer(Modifier.height(8.dp))
            DestaqueRetrospectiva(
                rotulo = stringResource(
                    MR.strings.ink_retro_anime_mais_assistido,
                ),
                titulo = destaque.titulo,
                detalhe = stringResource(
                    MR.strings.ink_retro_episodios_qtd,
                    numeroRetrospectiva(destaque.total),
                ),
                onClick = {
                    navigator.push(
                        BuscaUnificadaRoute(destaque.titulo, 1),
                    )
                },
            )
        }
        if (data.generosLeitura.isNotEmpty()) {
            Spacer(Modifier.height(12.dp))
            GenerosRetrospectiva(
                rotulo = stringResource(
                    MR.strings.ink_retro_generos_leitura,
                ),
                generos = data.generosLeitura,
            )
        }
        val generosAnime = anime?.generos.orEmpty()
        if (generosAnime.isNotEmpty()) {
            Spacer(Modifier.height(8.dp))
            GenerosRetrospectiva(
                rotulo = stringResource(
                    MR.strings.ink_retro_generos_anime,
                ),
                generos = generosAnime,
            )
        }
        Spacer(Modifier.height(10.dp))
        Text(
            text = stringResource(MR.strings.ink_retro_nota),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(12.dp))
        Button(
            onClick = {
                val texto = rotuloTitulo + ": " +
                    numeroRetrospectiva(data.capitulosLidos) + " " +
                    rotuloCapitulos.lowercase() + ", " +
                    numeroRetrospectiva(
                        anime?.episodiosAssistidos ?: 0L,
                    ) + " " + rotuloEpisodios.lowercase() + ", " +
                    rotuloNivel.lowercase() + " (" + tituloNivel + ")."
                compartilharRetrospectiva(
                    context = context,
                    titulo = rotuloTitulo,
                    nivelTexto = rotuloNivel + " · " + tituloNivel,
                    numeros = listOf(
                        numeroRetrospectiva(data.capitulosLidos) to
                            rotuloCapitulos,
                        numeroRetrospectiva(
                            anime?.episodiosAssistidos ?: 0L,
                        ) to rotuloEpisodios,
                        "$conquistasDesbloqueadas/${conquistas.size}" to
                            rotuloConquistas,
                    ),
                    destaques = listOfNotNull(
                        data.obraMaisLida?.titulo,
                        anime?.animeMaisAssistido?.titulo,
                    ),
                    generos = (
                        data.generosLeitura.map { it.nome } +
                            anime?.generos.orEmpty().map { it.nome }
                        ).distinct().take(5),
                    rotuloCompartilhar = rotuloCompartilhar,
                    texto = texto,
                )
            },
            colors = ButtonDefaults.buttonColors(
                containerColor = Color.Transparent,
            ),
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    brush = Brush.horizontalGradient(
                        listOf(RetroRoxo, RetroCiano),
                    ),
                    shape = RoundedCornerShape(50),
                ),
        ) {
            Text(text = rotuloCompartilhar, color = Color.White)
        }
    }
}

@Composable
private fun DestaqueRetrospectiva(
    rotulo: String,
    titulo: String,
    detalhe: String,
    onClick: (() -> Unit)? = null,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = if (onClick != null) {
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(12.dp))
                .clickable(onClick = onClick)
                .padding(vertical = 4.dp)
        } else {
            Modifier
        },
    ) {
        Box(
            modifier = Modifier
                .size(32.dp)
                .clip(CircleShape)
                .background(
                    Brush.horizontalGradient(
                        listOf(RetroRoxo, RetroCiano),
                    ),
                ),
            contentAlignment = Alignment.Center,
        ) {
            Text(
                text = "★",
                color = Color.White,
                fontWeight = FontWeight.Bold,
                style = MaterialTheme.typography.bodySmall,
            )
        }
        Spacer(Modifier.width(12.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = rotulo,
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Text(
                text = titulo,
                style = MaterialTheme.typography.bodyMedium,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
        Text(
            text = detalhe,
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

@Composable
private fun GenerosRetrospectiva(
    rotulo: String,
    generos: List<StatsData.Retrospectiva.Genero>,
) {
    Column {
        Text(
            text = rotulo,
            style = MaterialTheme.typography.labelSmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(6.dp))
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            generos.take(3).forEach { genero ->
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(50))
                        .background(
                            MaterialTheme.colorScheme.surfaceVariant,
                        )
                        .padding(horizontal = 10.dp, vertical = 5.dp),
                ) {
                    Text(
                        text = genero.nome,
                        style = MaterialTheme.typography.bodySmall,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                    )
                }
            }
        }
    }
}

private fun compartilharRetrospectiva(
    context: Context,
    titulo: String,
    nivelTexto: String,
    numeros: List<Pair<String, String>>,
    destaques: List<String>,
    generos: List<String>,
    rotuloCompartilhar: String,
    texto: String,
) {
    try {
        val imagem = gerarImagemRetrospectiva(
            context = context,
            titulo = titulo,
            nivelTexto = nivelTexto,
            numeros = numeros,
            destaques = destaques,
            generos = generos,
        )
        val arquivo = File(context.cacheDir, "inkverse-retrospectiva.png")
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
        val seletor = Intent.createChooser(intent, rotuloCompartilhar)
        seletor.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        context.startActivity(seletor)
    } catch (e: Exception) {
        // Se a imagem falhar, compartilha so o texto, igual
        // ao compartilhar progresso.
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_TEXT, texto)
        }
        context.startActivity(
            Intent.createChooser(intent, rotuloCompartilhar),
        )
    }
}

private fun gerarImagemRetrospectiva(
    context: Context,
    titulo: String,
    nivelTexto: String,
    numeros: List<Pair<String, String>>,
    destaques: List<String>,
    generos: List<String>,
): Bitmap {
    val largura = 1080
    val altura = 1350
    val imagem = Bitmap.createBitmap(
        largura,
        altura,
        Bitmap.Config.ARGB_8888,
    )
    val canvas = Canvas(imagem)
    val roxo = 0xFF7C3AED.toInt()
    val ciano = 0xFF06B6D4.toInt()
    val centroX = largura / 2f

    fun pincel(
        cor: Int,
        tamanho: Float,
        negrito: Boolean = false,
    ): Paint {
        return Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = cor
            textSize = tamanho
            textAlign = Paint.Align.CENTER
            if (negrito) {
                typeface = Typeface.create(
                    Typeface.DEFAULT,
                    Typeface.BOLD,
                )
            }
        }
    }

    fun gradiente(x0: Float, x1: Float): LinearGradient {
        return LinearGradient(
            x0,
            0f,
            x1,
            0f,
            roxo,
            ciano,
            Shader.TileMode.CLAMP,
        )
    }

    fun textoCurto(texto: String, limite: Int): String {
        return if (texto.length > limite) {
            texto.take(limite - 1) + "…"
        } else {
            texto
        }
    }

    canvas.drawColor(0xFF090B12.toInt())
    val cartao = RectF(48f, 48f, largura - 48f, altura - 48f)
    canvas.drawRoundRect(
        cartao,
        56f,
        56f,
        Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFF171B2B.toInt()
        },
    )
    canvas.drawRoundRect(
        cartao,
        56f,
        56f,
        Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = 4f
            shader = gradiente(cartao.left, cartao.right)
        },
    )

    val icone = BitmapFactory.decodeResource(
        context.resources,
        R.drawable.ink_icon,
    )
    val raioIcone = 120f
    val centroIconeY = 220f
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
    canvas.drawCircle(
        centroX,
        centroIconeY,
        raioIcone,
        Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = 8f
            shader = gradiente(centroX - raioIcone, centroX + raioIcone)
        },
    )

    canvas.drawText(
        textoCurto(titulo.uppercase(Locale.ROOT), 30),
        centroX,
        452f,
        pincel(ciano, 46f, negrito = true).apply {
            letterSpacing = 0.12f
        },
    )
    canvas.drawText(
        textoCurto(nivelTexto, 36),
        centroX,
        530f,
        pincel(0xFFB79CFF.toInt(), 48f, negrito = true),
    )

    numeros.forEachIndexed { indice, (valor, rotulo) ->
        val x = 270f + indice * 270f
        canvas.drawText(
            textoCurto(valor, 12),
            x,
            680f,
            pincel(0xFFFFFFFF.toInt(), 60f, negrito = true),
        )
        canvas.drawText(
            textoCurto(rotulo.lowercase(), 18),
            x,
            730f,
            pincel(0xFF9AA3B8.toInt(), 32f),
        )
    }

    var y = 840f
    destaques.take(2).forEach { destaque ->
        canvas.drawText(
            "★ " + textoCurto(destaque, 38),
            centroX,
            y,
            pincel(0xFFFFFFFF.toInt(), 42f, negrito = true),
        )
        y += 64f
    }
    if (generos.isNotEmpty()) {
        canvas.drawText(
            textoCurto(generos.joinToString(" · "), 44),
            centroX,
            y + 16f,
            pincel(0xFF9AA3B8.toInt(), 36f),
        )
    }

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
        "meu universo de leitura e anime",
        centroX,
        1240f,
        pincel(0xFF9AA3B8.toInt(), 34f),
    )

    return imagem
}
