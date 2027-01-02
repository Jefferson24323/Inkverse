package eu.kanade.tachiyomi.ui.player

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import eu.kanade.tachiyomi.ui.browse.anime.EpisodioSalvo
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.FormatListBulleted
import mihon.icons.materialsymbols.rounded.Block
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.SkipNext
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import kotlin.math.cos
import kotlin.math.sin

// Acao da fileira de baixo e do topo: icone branco com texto
// pequeno embaixo, sem fundo, igual a Netflix.
@Composable
internal fun AcaoPlayer(
    texto: String,
    icone: ImageVector,
    onClick: () -> Unit,
) {
    Column(
        modifier = Modifier
            .semantics(mergeDescendants = true) {
                role = Role.Button
            }
            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 8.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(
            imageVector = icone,
            contentDescription = null,
            tint = Color.White,
            modifier = Modifier.size(26.dp),
        )
        Spacer(Modifier.height(3.dp))
        Text(
            text = texto,
            color = Color.White,
            style = MaterialTheme.typography.labelSmall,
            maxLines = 1,
        )
    }
}

// INKVERSE pacote 350: um botao das fileiras
// do player, desenhado igual em cima ou
// embaixo, pra ordem arrastada nas
// Configuracoes (editor igual ao do AniZen)
// valer nas duas fileiras. Botao sem o que
// mostrar neste episodio nao aparece:
// Episodios sem lista, Proximo sem proximo,
// HQ sem servidor e Transmitir/HQ com o
// interruptor deles desligado.
@Composable
internal fun BotaoRegiaoPlayer(
    botao: String,
    velocidade: Float,
    mostrarHq: Boolean,
    mostrarTransmitir: Boolean,
    controladorCast: ControladorChromecast,
    episodiosDisponivel: Boolean,
    proximoDisponivel: Boolean,
    onHq: () -> Unit,
    onVelocidade: () -> Unit,
    onBloquear: () -> Unit,
    onEpisodios: () -> Unit,
    onAudioLegendas: () -> Unit,
    onProximo: () -> Unit,
    onMaisOpcoes: () -> Unit,
) {
    when (botao) {
        "transmitir" -> {
            if (mostrarTransmitir) {
                BotaoTransmitirTv(controladorCast)
            }
        }
        "hq" -> {
            if (mostrarHq) {
                val nomeHq = stringResource(
                    MR.strings.ink_a11y_servidor_qualidade,
                )
                Box(
                    modifier = Modifier
                        .size(48.dp)
                        .semantics(mergeDescendants = true) {
                            role = Role.Button
                            contentDescription = nomeHq
                        }
                        .clickable { onHq() },
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        text = "HQ",
                        color = Color.White,
                        fontWeight = FontWeight.Bold,
                        style = MaterialTheme
                            .typography.titleMedium,
                    )
                }
            }
        }
        "velocidade" -> {
            AcaoPlayer(
                texto = "Velocidade " +
                    if (velocidade == 1f) {
                        "1x"
                    } else {
                        velocidade.toString() + "x"
                    },
                icone = MaterialSymbols.Rounded.Schedule,
                onClick = onVelocidade,
            )
        }
        "bloquear" -> {
            AcaoPlayer(
                texto = stringResource(MR.strings.ink_bloquear),
                icone = MaterialSymbols.Rounded.Block,
                onClick = onBloquear,
            )
        }
        "episodios" -> {
            if (episodiosDisponivel) {
                AcaoPlayer(
                    texto = stringResource(
                        MR.strings.ink_episodios,
                    ),
                    icone = MaterialSymbols
                        .AutoMirroredRounded
                        .FormatListBulleted,
                    onClick = onEpisodios,
                )
            }
        }
        "audio_legendas" -> {
            AcaoPlayer(
                texto = stringResource(
                    MR.strings.ink_audio_e_legendas,
                ),
                icone = MaterialSymbols.Rounded.Schedule,
                onClick = onAudioLegendas,
            )
        }
        "proximo" -> {
            if (proximoDisponivel) {
                AcaoPlayer(
                    texto = stringResource(
                        MR.strings.ink_proximo_ep,
                    ),
                    icone = MaterialSymbols.Rounded.SkipNext,
                    onClick = onProximo,
                )
            }
        }
        "mais_opcoes" -> {
            AcaoPlayer(
                texto = stringResource(
                    MR.strings.ink_mais_opcoes,
                ),
                icone = MaterialSymbols.Rounded.MoreVert,
                onClick = onMaisOpcoes,
            )
        }
    }
}

// Botao de voltar/avancar: seta circular desenhada com os
// segundos dentro, sem circulo de fundo, igual a Netflix. A colecao
// de icones do projeto nao tem replay/forward 10, entao a seta
// e desenhada aqui.
@Composable
internal fun BotaoPularDez(segundos: Int, onClick: () -> Unit) {
    val nomePular = if (segundos < 0) {
        stringResource(
            MR.strings.ink_a11y_voltar_segundos,
            -segundos,
        )
    } else {
        stringResource(
            MR.strings.ink_a11y_avancar_segundos,
            segundos,
        )
    }
    Box(
        modifier = Modifier
            .size(72.dp)
            .semantics(mergeDescendants = true) {
                role = Role.Button
                contentDescription = nomePular
            }
            .clickable { onClick() },
        contentAlignment = Alignment.Center,
    ) {
        Canvas(modifier = Modifier.size(52.dp)) {
            // INKVERSE (auditoria 70): ponta calculada
            // do fim do arco, colada nele e apontando
            // no sentido do giro, igual a Netflix. O
            // desenho anterior punha a ponta solta no
            // topo, longe das pontas do arco.
            val traco = 3.5.dp.toPx()
            val margem = 6.5.dp.toPx()
            val arco = Size(
                size.width - margem * 2,
                size.height - margem * 2,
            )
            val sentido = if (segundos < 0) -1.0 else 1.0
            val anguloInicio = -90.0 + sentido * 20.0
            val varredura = sentido * 320.0
            drawArc(
                color = Color.White,
                startAngle = anguloInicio.toFloat(),
                sweepAngle = varredura.toFloat(),
                useCenter = false,
                topLeft = Offset(margem, margem),
                size = arco,
                style = Stroke(width = traco, cap = StrokeCap.Round),
            )
            val centroX = size.width / 2.0
            val centroY = size.height / 2.0
            val raio = arco.width / 2.0
            val anguloFim = Math.toRadians(anguloInicio + varredura)
            val fimX = centroX + raio * cos(anguloFim)
            val fimY = centroY + raio * sin(anguloFim)
            // Direcao do giro no fim do arco (tangente).
            val tangente = anguloFim + sentido * Math.PI / 2.0
            val ponta = 11.dp.toPx().toDouble()
            val pontaX = fimX + ponta * cos(tangente)
            val pontaY = fimY + ponta * sin(tangente)
            val asa = 8.5.dp.toPx().toDouble()
            val aberturaAsa = Math.toRadians(38.0)
            for (lado in listOf(-1.0, 1.0)) {
                val direcaoAsa = tangente + Math.PI +
                    lado * aberturaAsa
                drawLine(
                    color = Color.White,
                    start = Offset(pontaX.toFloat(), pontaY.toFloat()),
                    end = Offset(
                        (pontaX + asa * cos(direcaoAsa)).toFloat(),
                        (pontaY + asa * sin(direcaoAsa)).toFloat(),
                    ),
                    strokeWidth = traco,
                    cap = StrokeCap.Round,
                )
            }
        }
        Text(
            text = (if (segundos < 0) -segundos else segundos).toString(),
            color = Color.White,
            fontWeight = FontWeight.Bold,
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.padding(top = 6.dp),
        )
    }
}

/**
 * Barra de progresso estilo streaming: trilho fino que engrossa
 * ao arrastar, bolinha arrastavel e previa do tempo sobre ela.
 */
@Composable
internal fun BarraProgressoStreaming(
    fracao: Float,
    arrastando: Boolean,
    textoPrevia: String,
    miniatura: ImageBitmap? = null,
    onArrastar: (Float) -> Unit,
    onSoltar: () -> Unit,
) {
    BoxWithConstraints(
        modifier = Modifier
            .fillMaxWidth()
            .height(36.dp)
            .pointerInput(Unit) {
                detectTapGestures(
                    onTap = { toque ->
                        onArrastar((toque.x / size.width).coerceIn(0f, 1f))
                        onSoltar()
                    },
                )
            }
            .pointerInput(Unit) {
                detectHorizontalDragGestures(
                    onDragStart = { inicio ->
                        onArrastar((inicio.x / size.width).coerceIn(0f, 1f))
                    },
                    onDragEnd = { onSoltar() },
                    onDragCancel = { onSoltar() },
                    onHorizontalDrag = { mudanca, _ ->
                        onArrastar(
                            (mudanca.position.x / size.width).coerceIn(0f, 1f),
                        )
                    },
                )
            },
        contentAlignment = Alignment.CenterStart,
    ) {
        val largura = maxWidth
        val posicaoBolinha = (largura * fracao.coerceIn(0f, 1f) - 9.dp)
            .coerceIn(0.dp, (largura - 18.dp).coerceAtLeast(0.dp))
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(if (arrastando) 6.dp else 3.dp)
                .background(Color(0x4DFFFFFF), RoundedCornerShape(50)),
        )
        Box(
            modifier = Modifier
                .width(largura * fracao.coerceIn(0f, 1f))
                .height(if (arrastando) 6.dp else 3.dp)
                .background(
                    brush = Brush.horizontalGradient(
                        listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                    ),
                    shape = RoundedCornerShape(50),
                ),
        )
        Box(
            modifier = Modifier
                .offset(x = posicaoBolinha)
                .size(if (arrastando) 20.dp else 16.dp)
                .background(Color(0xFF06B6D4), CircleShape)
                .border(2.dp, Color.White, CircleShape),
        )
        if (arrastando) {
            // INKVERSE (auditoria 65): previa acima da
            // bolinha com a imagem do quadro e o tempo
            // embaixo, igual a Netflix; sem imagem (torrent,
            // servidor local, DASH ou fonte que nao
            // entregou o quadro), so o tempo, como antes.
            val larguraPrevia = if (miniatura != null) {
                168.dp
            } else {
                64.dp
            }
            Column(
                modifier = Modifier
                    .offset(
                        x = (
                            posicaoBolinha -
                                larguraPrevia / 2 + 9.dp
                            )
                            .coerceIn(
                                0.dp,
                                (largura - larguraPrevia)
                                    .coerceAtLeast(0.dp),
                            ),
                        y = if (miniatura != null) {
                            (-132).dp
                        } else {
                            (-30).dp
                        },
                    )
                    .background(
                        Color(0xE6171B2B),
                        RoundedCornerShape(10.dp),
                    )
                    .border(
                        1.dp,
                        Color(0x337C3AED),
                        RoundedCornerShape(10.dp),
                    )
                    .padding(4.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                if (miniatura != null) {
                    Image(
                        bitmap = miniatura,
                        contentDescription = null,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier
                            .size(width = 160.dp, height = 90.dp)
                            .clip(RoundedCornerShape(7.dp)),
                    )
                }
                Text(
                    text = textoPrevia,
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }
    }
}

@Composable
internal fun LinhaEpisodioPlayer(
    episodio: EpisodioSalvo,
    atual: Boolean,
    onClick: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp)
            .background(
                if (atual) Color(0x337C3AED) else Color.Transparent,
                RoundedCornerShape(12.dp),
            )
            .semantics(mergeDescendants = true) {
                role = Role.Button
                selected = atual
            }
            .clickable { onClick() }
            .padding(horizontal = 12.dp, vertical = 10.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = episodio.nome.ifBlank { stringResource(MR.strings.ink_episodio) },
                    color = if (atual) Color(0xFF06B6D4) else Color.White,
                    fontWeight = if (atual) FontWeight.Bold else FontWeight.Normal,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    text = when {
                        atual -> stringResource(MR.strings.ink_tocando_agora)
                        episodio.assistido -> stringResource(MR.strings.ink_assistido)
                        episodio.posicaoMs > 0 ->
                            "Continuar de " + formatarTempo(episodio.posicaoMs)
                        else -> stringResource(MR.strings.ink_nao_assistido)
                    },
                    color = Color(0xFFB9BED6),
                    style = MaterialTheme.typography.bodySmall,
                )
            }
            if (episodio.assistido) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Check,
                    contentDescription = stringResource(MR.strings.ink_assistido),
                    tint = Color(0xFF06B6D4),
                    modifier = Modifier.size(22.dp),
                )
            }
        }
        if (episodio.duracaoMs > 0 && episodio.posicaoMs > 0) {
            Spacer(Modifier.height(6.dp))
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(3.dp)
                    .background(Color(0x33FFFFFF), RoundedCornerShape(50)),
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth(
                            (episodio.posicaoMs.toFloat() / episodio.duracaoMs)
                                .coerceIn(0f, 1f),
                        )
                        .height(3.dp)
                        .background(Color(0xFF06B6D4), RoundedCornerShape(50)),
                )
            }
        }
    }
}

@Composable
internal fun LinhaFaixa(rotulo: String, selecionada: Boolean, onClick: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp)
            .background(
                if (selecionada) Color(0x337C3AED) else Color.Transparent,
                RoundedCornerShape(12.dp),
            )
            .semantics(mergeDescendants = true) {
                role = Role.Button
                selected = selecionada
            }
            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            text = rotulo,
            color = if (selecionada) Color.White else Color(0xFFB9BED6),
            fontWeight = if (selecionada) FontWeight.Bold else FontWeight.Normal,
            modifier = Modifier.weight(1f),
        )
        if (selecionada) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Check,
                contentDescription = stringResource(MR.strings.ink_selecionada),
                tint = Color(0xFF06B6D4),
                modifier = Modifier.size(22.dp),
            )
        }
    }
}
