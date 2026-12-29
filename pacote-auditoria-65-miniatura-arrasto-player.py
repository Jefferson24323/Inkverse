#!/usr/bin/env python3
# INKVERSE - auditoria 65: miniatura ao arrastar a
# barra de tempo do player (pedido do Jefferson em
# 2026-12-29 09:49, proximo item da lista guardada
# depois dos trackers restantes do pacote 64).
# Padrao Netflix/AniZen: ao arrastar a barra, aparece
# a miniatura do quadro naquele tempo acima da
# bolinha, com o tempo; soltar pula pra la (o pulo
# ja existia). A previa do tempo ja existia desde o
# pacote 11; faltava a imagem do quadro.
# Como funciona: um extrator de quadro do Android
# (MediaMetadataRetriever) roda fora da thread
# principal, um pedido por vez, com cache por
# segundo e descarte de pedido velho - arrastar
# rapido nao enfileira trabalho nem trava o episodio
# tocando, e o motor MPV nao e tocado. Quadro
# chave (OPTION_CLOSEST_SYNC) pra responder rapido.
# Onde nao da pra prever (torrent, servidor local da
# fonte e DASH .mpd), mostra so o tempo, como antes,
# sem quebrar nada. HLS e link direto tentam; se a
# fonte nao entregar o quadro, fica so o tempo.
# Interruptor em Configuracoes -> Player, ligado
# por padrao. Visual Netflix, gestos e toque duplo
# intocados.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
PREFS = RAIZ / (PLAYER + "PlayerPreferencias.kt")
ACTIVITY = RAIZ / (PLAYER + "PlayerActivity.kt")
MINIATURA = RAIZ / (PLAYER + "MiniaturaArrasto.kt")
SETTINGS = RAIZ / (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)

ARQUIVO_MINIATURA = '''package eu.kanade.tachiyomi.ui.player

import android.graphics.Bitmap
import android.media.MediaMetadataRetriever
import java.io.File
import java.util.concurrent.atomic.AtomicLong

// INKVERSE (auditoria 65): quadro de previa ao arrastar a
// barra de tempo, no padrao Netflix/AniZen. Roda fora da
// thread principal, um pedido por vez: arrastar rapido
// descarta o pedido velho em vez de enfileirar trabalho, e
// o motor MPV do episodio nao e tocado. Qualquer falha
// vira null e a previa mostra so o tempo, como antes.
internal class MiniaturaArrasto {

    private var extrator: MediaMetadataRetriever? = null
    private var caminhoAtual: String? = null
    private var falhou = false
    private val cache = LinkedHashMap<Long, Bitmap>()
    private val pedidoAtual = AtomicLong(0)

    // Cada arrasto novo invalida o pedido anterior: so o
    // mais recente extrai quadro, o resto volta na hora.
    fun novoPedido(): Long {
        return pedidoAtual.incrementAndGet()
    }

    @Synchronized
    fun quadro(
        caminho: String,
        cabecalhos: Map<String, String>,
        tempoMs: Long,
        pedido: Long,
    ): Bitmap? {
        if (pedido != pedidoAtual.get()) return null
        if (falhou && caminhoAtual == caminho) return null
        val segundo = tempoMs.coerceAtLeast(0L) / 1000
        cache[segundo]?.let { return it }
        return runCatching {
            val atual = extratorDoCaminho(caminho, cabecalhos)
                ?: return null
            if (pedido != pedidoAtual.get()) return null
            // Quadro chave mais perto: responde rapido sem
            // decodificar o trecho inteiro ate o tempo.
            val bruto = atual.getFrameAtTime(
                segundo * 1_000_000L,
                MediaMetadataRetriever.OPTION_CLOSEST_SYNC,
            ) ?: return null
            val quadro = reduzir(bruto)
            cache[segundo] = quadro
            while (cache.size > 24) {
                val maisVelho = cache.keys.firstOrNull() ?: break
                cache.remove(maisVelho)
            }
            quadro
        }.getOrElse {
            falhou = true
            null
        }
    }

    private fun extratorDoCaminho(
        caminho: String,
        cabecalhos: Map<String, String>,
    ): MediaMetadataRetriever? {
        extrator?.let { if (caminhoAtual == caminho) return it }
        liberarExtrator()
        val novo = MediaMetadataRetriever()
        val abriu = runCatching {
            if (caminho.startsWith("http://", ignoreCase = true) ||
                caminho.startsWith("https://", ignoreCase = true)
            ) {
                novo.setDataSource(caminho, cabecalhos)
            } else {
                novo.setDataSource(caminho)
            }
        }.isSuccess
        if (!abriu) {
            runCatching { liberar(novo) }
            falhou = true
            caminhoAtual = caminho
            return null
        }
        extrator = novo
        caminhoAtual = caminho
        falhou = false
        cache.clear()
        return novo
    }

    // Miniatura nao precisa do quadro inteiro: 320px de
    // largura basta pra previa e poupa memoria.
    private fun reduzir(bruto: Bitmap): Bitmap {
        if (bruto.width <= 320 || bruto.height <= 0) return bruto
        val altura = (bruto.height * 320 / bruto.width)
            .coerceAtLeast(1)
        return runCatching {
            Bitmap.createScaledBitmap(bruto, 320, altura, true)
        }.getOrDefault(bruto)
    }

    @Synchronized
    fun liberar() {
        pedidoAtual.incrementAndGet()
        liberarExtrator()
        cache.clear()
        caminhoAtual = null
        falhou = false
    }

    private fun liberarExtrator() {
        extrator?.let { runCatching { liberar(it) } }
        extrator = null
    }

    private fun liberar(extrator: MediaMetadataRetriever) {
        extrator.release()
    }

    companion object {

        // Torrent (stream local do TorrServer), servidor
        // local da fonte e DASH nao dao quadro de previa:
        // nesses a barra mostra so o tempo, como antes.
        fun podePrever(caminho: String): Boolean {
            val texto = caminho.trim()
            if (texto.isBlank() || texto.startsWith("fd://")) {
                return false
            }
            val minusculo = texto.lowercase()
            if ("localhost" in minusculo ||
                "127.0.0.1" in minusculo ||
                ".mpd" in minusculo.substringBefore("?")
            ) {
                return false
            }
            if (minusculo.startsWith("http://") ||
                minusculo.startsWith("https://")
            ) {
                return true
            }
            return runCatching { File(texto).isFile }
                .getOrDefault(false)
        }
    }
}
'''

EDICOES = [
    # Preferencia: campo no ConfigPlayer.
    (
        PREFS,
        "val miniaturaArrasto: Boolean = true,",
        '    val inputConf: String = "",\n)\n',
        '    val inputConf: String = "",\n'
        "    // INKVERSE (auditoria 65): miniatura do quadro\n"
        "    // ao arrastar a barra de tempo, ligado por padrao.\n"
        "    val miniaturaArrasto: Boolean = true,\n"
        ")\n",
    ),
    # Preferencia: leitura guardada.
    (
        PREFS,
        'miniaturaArrasto = guardado.getBoolean("miniatura_arrasto", true),',
        '            inputConf = (guardado.getString("input_conf", "") ?: ""),\n',
        '            inputConf = (guardado.getString("input_conf", "") ?: ""),\n'
        "            miniaturaArrasto = guardado.getBoolean("
        '"miniatura_arrasto", true),\n',
    ),
    # Preferencia: interruptor da tela de configuracoes.
    (
        PREFS,
        "fun prefMiniaturaArrasto(context: Context)",
        "    fun prefTamanhoLegenda(context: Context): Preference<Int> {\n",
        "    fun prefMiniaturaArrasto(context: Context): Preference<Boolean> {\n"
        '        return prefInterruptor(context, "miniatura_arrasto", true)\n'
        "    }\n"
        "\n"
        "    fun prefTamanhoLegenda(context: Context): Preference<Int> {\n",
    ),
    # Configuracoes -> Player: interruptor depois do AniSkip.
    (
        SETTINGS,
        "prefMiniaturaArrasto(context)",
        '                            "configurado acima",\n'
        "                    ),\n"
        "                ),\n",
        '                            "configurado acima",\n'
        "                    ),\n"
        "                    Preference.PreferenceItem.SwitchPreference(\n"
        "                        preference = PlayerPreferencias"
        ".prefMiniaturaArrasto(context),\n"
        '                        title = "Miniatura ao arrastar a barra",\n'
        '                        subtitle = "Ao arrastar a barra de tempo, "\n'
        '                            "mostra a imagem do quadro naquele "\n'
        '                            "momento acima da bolinha, igual a "\n'
        '                            "Netflix. Em torrent, servidor local "\n'
        '                            "e DASH mostra so o tempo",\n'
        "                    ),\n"
        "                ),\n",
    ),
    # Imports novos do PlayerActivity, um por vez e na
    # ordem alfabetica que o ktlint espera.
    (
        ACTIVITY,
        "import androidx.compose.foundation.Image\n",
        "import androidx.compose.foundation.Canvas\n",
        "import androidx.compose.foundation.Canvas\n"
        "import androidx.compose.foundation.Image\n",
    ),
    (
        ACTIVITY,
        "import androidx.compose.ui.draw.clip\n",
        "import androidx.compose.ui.Modifier\n",
        "import androidx.compose.ui.Modifier\n"
        "import androidx.compose.ui.draw.clip\n",
    ),
    (
        ACTIVITY,
        "import androidx.compose.ui.graphics.ImageBitmap\n",
        "import androidx.compose.ui.graphics.Color\n",
        "import androidx.compose.ui.graphics.Color\n"
        "import androidx.compose.ui.graphics.ImageBitmap\n",
    ),
    (
        ACTIVITY,
        "import androidx.compose.ui.graphics.asImageBitmap\n",
        "import androidx.compose.ui.graphics.StrokeCap\n",
        "import androidx.compose.ui.graphics.StrokeCap\n"
        "import androidx.compose.ui.graphics.asImageBitmap\n",
    ),
    (
        ACTIVITY,
        "import androidx.compose.ui.layout.ContentScale\n",
        "import androidx.compose.ui.input.pointer.pointerInput\n",
        "import androidx.compose.ui.input.pointer.pointerInput\n"
        "import androidx.compose.ui.layout.ContentScale\n",
    ),
    # Estado da miniatura, junto do estado do arrasto.
    (
        ACTIVITY,
        "val extratorMiniatura = remember(uri)",
        "    var posicaoArrasto by remember { mutableFloatStateOf(0f) }\n",
        "    var posicaoArrasto by remember { mutableFloatStateOf(0f) }\n"
        "    // INKVERSE (auditoria 65): miniatura do quadro ao\n"
        "    // arrastar a barra. caminhoPrevia so entra quando\n"
        "    // o video da pra prever (fora torrent, servidor\n"
        "    // local e DASH); sem ele, a previa e so o tempo.\n"
        "    var caminhoPrevia by remember(uri) {\n"
        "        mutableStateOf<String?>(null)\n"
        "    }\n"
        "    var miniaturaArrasto by remember(uri) {\n"
        "        mutableStateOf<ImageBitmap?>(null)\n"
        "    }\n"
        "    val extratorMiniatura = remember(uri) {\n"
        "        MiniaturaArrasto()\n"
        "    }\n"
        "    DisposableEffect(extratorMiniatura) {\n"
        "        onDispose {\n"
        "            Thread { extratorMiniatura.liberar() }\n"
        "                .apply { isDaemon = true }.start()\n"
        "        }\n"
        "    }\n",
    ),
    # Caminho efetivo do video vira caminho da previa,
    # quando da pra prever e o interruptor esta ligado.
    (
        ACTIVITY,
        "MiniaturaArrasto.podePrever(caminho)",
        "            val caminho = resolverCaminho(context, uriEfetiva)\n"
        "                ?: return@withContext 1\n",
        "            val caminho = resolverCaminho(context, uriEfetiva)\n"
        "                ?: return@withContext 1\n"
        "            if (configPlayer.miniaturaArrasto &&\n"
        "                MiniaturaArrasto.podePrever(caminho)\n"
        "            ) {\n"
        "                caminhoPrevia = caminho\n"
        "            }\n",
    ),
    # Busca do quadro ao arrastar, fora da thread
    # principal e so pro balde de tempo atual.
    (
        ACTIVITY,
        "val baldeMiniatura =",
        "    // Troca pra qualquer episodio da lista (vizinho ou escolhido\n",
        "    // INKVERSE (auditoria 65): quadro da miniatura ao\n"
        "    // arrastar. Um pedido por balde de tempo (no\n"
        "    // maximo uns 120 quadros por episodio), com respiro\n"
        "    // de 120ms e descarte do pedido velho dentro do\n"
        "    // extrator: arrastar rapido nao trava a tela nem o\n"
        "    // episodio tocando. Falha vira so o tempo na previa.\n"
        "    val tempoArrastoMs = if (arrastandoBarra) {\n"
        "        (posicaoArrasto * duracaoMs).toLong()\n"
        "    } else {\n"
        "        -1L\n"
        "    }\n"
        "    val baldeMiniatura = if (tempoArrastoMs >= 0 &&\n"
        "        duracaoMs > 0\n"
        "    ) {\n"
        "        tempoArrastoMs / maxOf(2_000L, duracaoMs / 120)\n"
        "    } else {\n"
        "        -1L\n"
        "    }\n"
        "    LaunchedEffect(arrastandoBarra, baldeMiniatura, caminhoPrevia) {\n"
        "        val caminho = caminhoPrevia\n"
        "        if (!arrastandoBarra || caminho == null ||\n"
        "            !configPlayer.miniaturaArrasto ||\n"
        "            baldeMiniatura < 0\n"
        "        ) {\n"
        "            return@LaunchedEffect\n"
        "        }\n"
        "        val pedido = extratorMiniatura.novoPedido()\n"
        "        delay(120)\n"
        "        val tempoPedido = tempoArrastoMs\n"
        "        val quadro = withContext(Dispatchers.IO) {\n"
        "            extratorMiniatura.quadro(\n"
        "                caminho,\n"
        "                headers,\n"
        "                tempoPedido,\n"
        "                pedido,\n"
        "            )\n"
        "        }\n"
        "        if (arrastandoBarra && quadro != null) {\n"
        "            miniaturaArrasto = quadro.asImageBitmap()\n"
        "        }\n"
        "    }\n"
        "\n"
        "    // Troca pra qualquer episodio da lista (vizinho ou escolhido\n",
    ),
    # Miniatura entra na chamada da barra.
    (
        ACTIVITY,
        "miniatura = if (arrastandoBarra)",
        "                                textoPrevia = formatarTempo(posicaoExibida),\n",
        "                                textoPrevia = formatarTempo(posicaoExibida),\n"
        "                                miniatura = if (arrastandoBarra) {\n"
        "                                    miniaturaArrasto\n"
        "                                } else {\n"
        "                                    null\n"
        "                                },\n",
    ),
    # Assinatura da barra ganha a miniatura opcional.
    (
        ACTIVITY,
        "    miniatura: ImageBitmap? = null,",
        "private fun BarraProgressoStreaming(\n"
        "    fracao: Float,\n"
        "    arrastando: Boolean,\n"
        "    textoPrevia: String,\n",
        "private fun BarraProgressoStreaming(\n"
        "    fracao: Float,\n"
        "    arrastando: Boolean,\n"
        "    textoPrevia: String,\n"
        "    miniatura: ImageBitmap? = null,\n",
    ),
    # Previa acima da bolinha: imagem do quadro com o
    # tempo embaixo; sem imagem, so o tempo, como antes.
    (
        ACTIVITY,
        "val larguraPrevia =",
        "        if (arrastando) {\n"
        "            Box(\n"
        "                modifier = Modifier\n"
        "                    .offset(\n"
        "                        x = (posicaoBolinha - 14.dp).coerceAtLeast(0.dp),\n"
        "                        y = (-30).dp,\n"
        "                    )\n"
        "                    .background(Color(0xE6171B2B), RoundedCornerShape(8.dp))\n"
        "                    .padding(horizontal = 10.dp, vertical = 4.dp),\n"
        "            ) {\n"
        "                Text(\n"
        "                    text = textoPrevia,\n"
        "                    color = Color.White,\n"
        "                    fontWeight = FontWeight.Bold,\n"
        "                    style = MaterialTheme.typography.bodyMedium,\n"
        "                )\n"
        "            }\n"
        "        }\n",
        "        if (arrastando) {\n"
        "            // INKVERSE (auditoria 65): previa acima da\n"
        "            // bolinha com a imagem do quadro e o tempo\n"
        "            // embaixo, igual a Netflix; sem imagem (torrent,\n"
        "            // servidor local, DASH ou fonte que nao\n"
        "            // entregou o quadro), so o tempo, como antes.\n"
        "            val larguraPrevia = if (miniatura != null) {\n"
        "                168.dp\n"
        "            } else {\n"
        "                64.dp\n"
        "            }\n"
        "            Column(\n"
        "                modifier = Modifier\n"
        "                    .offset(\n"
        "                        x = (posicaoBolinha -\n"
        "                            larguraPrevia / 2 + 9.dp)\n"
        "                            .coerceIn(\n"
        "                                0.dp,\n"
        "                                (largura - larguraPrevia)\n"
        "                                    .coerceAtLeast(0.dp),\n"
        "                            ),\n"
        "                        y = if (miniatura != null) {\n"
        "                            (-132).dp\n"
        "                        } else {\n"
        "                            (-30).dp\n"
        "                        },\n"
        "                    )\n"
        "                    .background(\n"
        "                        Color(0xE6171B2B),\n"
        "                        RoundedCornerShape(10.dp),\n"
        "                    )\n"
        "                    .border(\n"
        "                        1.dp,\n"
        "                        Color(0x337C3AED),\n"
        "                        RoundedCornerShape(10.dp),\n"
        "                    )\n"
        "                    .padding(4.dp),\n"
        "                horizontalAlignment = Alignment.CenterHorizontally,\n"
        "            ) {\n"
        "                if (miniatura != null) {\n"
        "                    Image(\n"
        "                        bitmap = miniatura,\n"
        "                        contentDescription = null,\n"
        "                        contentScale = ContentScale.Crop,\n"
        "                        modifier = Modifier\n"
        "                            .size(width = 160.dp, height = 90.dp)\n"
        "                            .clip(RoundedCornerShape(7.dp)),\n"
        "                    )\n"
        "                }\n"
        "                Text(\n"
        "                    text = textoPrevia,\n"
        "                    color = Color.White,\n"
        "                    fontWeight = FontWeight.Bold,\n"
        "                    style = MaterialTheme.typography.bodyMedium,\n"
        "                )\n"
        "            }\n"
        "        }\n",
    ),
]


def main() -> int:
    for arquivo in (PREFS, ACTIVITY, SETTINGS):
        if not arquivo.exists():
            print(
                "erro: nao encontrado " + str(arquivo),
                file=sys.stderr,
            )
            return 1

    if MINIATURA.exists():
        atual = MINIATURA.read_text(encoding="utf-8")
        if atual == ARQUIVO_MINIATURA:
            print("ja aplicado: MiniaturaArrasto.kt")
        else:
            MINIATURA.write_text(ARQUIVO_MINIATURA, encoding="utf-8")
            print("aplicado: MiniaturaArrasto.kt (reescrito)")
    else:
        MINIATURA.write_text(ARQUIVO_MINIATURA, encoding="utf-8")
        print("aplicado: MiniaturaArrasto.kt (novo)")

    textos = {}
    for arquivo, marca, antes, depois in EDICOES:
        if arquivo not in textos:
            textos[arquivo] = arquivo.read_text(encoding="utf-8")
        texto = textos[arquivo]
        if marca in texto:
            print("ja aplicado: " + marca)
            continue
        if antes not in texto:
            print(
                "erro: ancora nao encontrada em " +
                arquivo.name + ": " + marca,
                file=sys.stderr,
            )
            return 1
        if texto.count(antes) != 1:
            print(
                "erro: ancora repetida em " +
                arquivo.name + ": " + marca,
                file=sys.stderr,
            )
            return 1
        textos[arquivo] = texto.replace(antes, depois, 1)
        print("aplicado: " + marca)

    for arquivo, texto in textos.items():
        arquivo.write_text(texto, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
