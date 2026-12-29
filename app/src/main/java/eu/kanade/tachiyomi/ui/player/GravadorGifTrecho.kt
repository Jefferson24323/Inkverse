package eu.kanade.tachiyomi.ui.player

import android.content.ContentValues
import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import androidx.core.content.FileProvider
import `is`.xyz.mpv.MPV
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File
import java.io.FileOutputStream
import java.io.OutputStream

// INKVERSE (sugestoes 13): gravar um trecho do episodio
// como GIF pra compartilhar. Os quadros vem do mesmo
// screenshot-to-file da captura de tela (com legenda),
// 5 por segundo, reduzidos pra 360 de largura; a
// codificacao GIF89a (paleta por corte mediano + LZW) e
// do proprio app, sem biblioteca nova. Funciona em
// qualquer fonte (HLS, torrent, servidor local,
// download), porque grava o que esta na tela. Tudo fora
// da thread da tela; o episodio continua tocando.
internal object GravadorGifTrecho {

    private const val INTERVALO_MS = 200L
    private const val LARGURA_GIF = 360

    // Grava os proximos [segundos] do episodio e devolve o
    // arquivo GIF no cache, ou null se nao deu (quadro nao
    // saiu, cancelou cedo demais etc.). [cancelado] e
    // conferido a cada quadro; parando com pelo menos 5
    // quadros, o trecho gravado ate ali e aproveitado.
    suspend fun gravar(
        motor: MPV,
        pastaCache: File,
        segundos: Int,
        cancelado: () -> Boolean,
        progresso: (Int) -> Unit,
    ): File? = withContext(Dispatchers.IO) {
        runCatching {
            gravarInterno(
                motor,
                pastaCache,
                segundos,
                cancelado,
                progresso,
            )
        }.getOrNull()
    }

    private fun gravarInterno(
        motor: MPV,
        pastaCache: File,
        segundos: Int,
        cancelado: () -> Boolean,
        progresso: (Int) -> Unit,
    ): File? {
        pastaCache.mkdirs()
        val totalQuadros = (segundos * 1000 / INTERVALO_MS)
            .toInt()
            .coerceIn(5, 100)
        val quadros = mutableListOf<Bitmap>()
        val atrasos = mutableListOf<Int>()
        val temporarios = mutableListOf<File>()
        // JPG leve pros quadros; o formato que estava
        // volta no fim, pra captura de tela nao mudar.
        val formatoAntes = runCatching {
            motor.getPropertyString("screenshot-format")
        }.getOrNull()
        val qualidadeAntes = runCatching {
            motor.getPropertyString("screenshot-jpeg-quality")
        }.getOrNull()
        runCatching {
            motor.setPropertyString("screenshot-format", "jpg")
        }
        runCatching {
            motor.setPropertyString("screenshot-jpeg-quality", "80")
        }
        try {
            var falhasSeguidas = 0
            var ultimoQuadroMs = System.currentTimeMillis()
            for (indice in 0 until totalQuadros) {
                if (cancelado()) break
                val inicioMs = System.currentTimeMillis()
                val arquivo = File(
                    pastaCache,
                    "quadro-" + indice + ".jpg",
                )
                temporarios.add(arquivo)
                arquivo.delete()
                val mandou = runCatching {
                    motor.command(
                        "screenshot-to-file",
                        arquivo.absolutePath,
                        "subtitles",
                    )
                }.isSuccess
                var pronto = false
                if (mandou) {
                    var esperaMs = 0L
                    while (esperaMs < 800) {
                        if (arquivo.exists() &&
                            arquivo.length() > 0
                        ) {
                            pronto = true
                            break
                        }
                        Thread.sleep(20)
                        esperaMs += 20
                    }
                }
                val quadro = if (pronto) {
                    decodificarReduzido(arquivo, quadros)
                } else {
                    null
                }
                if (quadro == null) {
                    falhasSeguidas++
                    if (quadros.isEmpty() && falhasSeguidas >= 3) {
                        return null
                    }
                } else {
                    falhasSeguidas = 0
                    val agoraMs = System.currentTimeMillis()
                    val atraso = if (quadros.isEmpty()) {
                        (INTERVALO_MS / 10).toInt()
                    } else {
                        ((agoraMs - ultimoQuadroMs) / 10)
                            .toInt()
                            .coerceIn(2, 100)
                    }
                    ultimoQuadroMs = agoraMs
                    quadros.add(quadro)
                    atrasos.add(atraso)
                    progresso(quadros.size)
                }
                val gastoMs = System.currentTimeMillis() - inicioMs
                val dormirMs = INTERVALO_MS - gastoMs
                if (dormirMs > 0) Thread.sleep(dormirMs)
            }
        } finally {
            if (formatoAntes != null) {
                runCatching {
                    motor.setPropertyString(
                        "screenshot-format",
                        formatoAntes,
                    )
                }
            }
            if (qualidadeAntes != null) {
                runCatching {
                    motor.setPropertyString(
                        "screenshot-jpeg-quality",
                        qualidadeAntes,
                    )
                }
            }
            temporarios.forEach { it.delete() }
        }
        if (quadros.size < 5) {
            quadros.forEach { it.recycle() }
            return null
        }
        val destino = File(
            pastaCache,
            "inkverse-trecho-" +
                System.currentTimeMillis() + ".gif",
        )
        return try {
            FileOutputStream(destino).use { saida ->
                codificarGif(quadros, atrasos, saida)
            }
            destino
        } catch (e: Exception) {
            destino.delete()
            null
        } finally {
            quadros.forEach { it.recycle() }
        }
    }

    // Decodifica ja reduzido (amostragem) e acerta pro
    // tamanho do primeiro quadro, pra todos os quadros do
    // GIF terem a mesma largura e altura.
    private fun decodificarReduzido(
        arquivo: File,
        quadros: List<Bitmap>,
    ): Bitmap? {
        val limites = BitmapFactory.Options().apply {
            inJustDecodeBounds = true
        }
        BitmapFactory.decodeFile(arquivo.absolutePath, limites)
        if (limites.outWidth <= 0 || limites.outHeight <= 0) {
            return null
        }
        var amostra = 1
        while (limites.outWidth / (amostra * 2) >= LARGURA_GIF) {
            amostra *= 2
        }
        val opcoes = BitmapFactory.Options().apply {
            inSampleSize = amostra
        }
        val bruto = BitmapFactory.decodeFile(
            arquivo.absolutePath,
            opcoes,
        ) ?: return null
        val largura = quadros.firstOrNull()?.width ?: LARGURA_GIF
        val altura = quadros.firstOrNull()?.height
            ?: (LARGURA_GIF * bruto.height / bruto.width)
                .coerceAtLeast(2)
        if (bruto.width == largura && bruto.height == altura) {
            return bruto
        }
        val reduzido = Bitmap.createScaledBitmap(
            bruto,
            largura,
            altura,
            true,
        )
        if (reduzido !== bruto) bruto.recycle()
        return reduzido
    }

    // Salva o GIF em Pictures/INKVERSE, igual a captura
    // de tela, e devolve o endereco pra compartilhar.
    fun salvarNaGaleria(context: Context, arquivo: File): Uri? {
        return runCatching {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val valores = ContentValues().apply {
                    put(
                        MediaStore.MediaColumns.DISPLAY_NAME,
                        arquivo.name,
                    )
                    put(MediaStore.MediaColumns.MIME_TYPE, "image/gif")
                    put(
                        MediaStore.MediaColumns.RELATIVE_PATH,
                        Environment.DIRECTORY_PICTURES + "/INKVERSE",
                    )
                }
                val destino = context.contentResolver.insert(
                    MediaStore.Images.Media.EXTERNAL_CONTENT_URI,
                    valores,
                ) ?: return@runCatching null
                val copiou = runCatching {
                    context.contentResolver
                        .openOutputStream(destino)?.use { saida ->
                            arquivo.inputStream().use { entrada ->
                                entrada.copyTo(saida)
                            }
                        } != null
                }.getOrDefault(false)
                if (!copiou) {
                    runCatching {
                        context.contentResolver.delete(destino, null, null)
                    }
                    return@runCatching null
                }
                destino
            } else {
                val pasta = File(
                    context.getExternalFilesDir(
                        Environment.DIRECTORY_PICTURES,
                    ),
                    "INKVERSE",
                )
                pasta.mkdirs()
                val copia = File(pasta, arquivo.name)
                arquivo.copyTo(copia, overwrite = true)
                FileProvider.getUriForFile(
                    context,
                    context.packageName + ".provider",
                    copia,
                )
            }
        }.getOrNull()
    }

    private fun codificarGif(
        quadros: List<Bitmap>,
        atrasos: List<Int>,
        saida: OutputStream,
    ) {
        val largura = quadros.first().width
        val altura = quadros.first().height
        saida.write("GIF89a".toByteArray(Charsets.US_ASCII))
        escreverCurto(saida, largura)
        escreverCurto(saida, altura)
        // Sem paleta global; cada quadro leva a sua.
        saida.write(0x70)
        saida.write(0)
        saida.write(0)
        // Repetir pra sempre.
        saida.write(0x21)
        saida.write(0xFF)
        saida.write(11)
        saida.write("NETSCAPE2.0".toByteArray(Charsets.US_ASCII))
        saida.write(3)
        saida.write(1)
        escreverCurto(saida, 0)
        saida.write(0)
        quadros.forEachIndexed { indice, quadro ->
            val pixels = IntArray(largura * altura)
            quadro.getPixels(
                pixels,
                0,
                largura,
                0,
                0,
                largura,
                altura,
            )
            val paleta = paletaCorteMediano(pixels)
            val indices = indicesDaPaleta(pixels, paleta)
            // Controle grafico: atraso do quadro.
            saida.write(0x21)
            saida.write(0xF9)
            saida.write(4)
            saida.write(0)
            escreverCurto(
                saida,
                atrasos.getOrElse(indice) { 20 },
            )
            saida.write(0)
            saida.write(0)
            // Descricao da imagem com paleta local de 256.
            saida.write(0x2C)
            escreverCurto(saida, 0)
            escreverCurto(saida, 0)
            escreverCurto(saida, largura)
            escreverCurto(saida, altura)
            saida.write(0x87)
            paleta.forEach { cor ->
                saida.write((cor shr 16) and 0xFF)
                saida.write((cor shr 8) and 0xFF)
                saida.write(cor and 0xFF)
            }
            saida.write(8)
            val comprimido = comprimirLzw(indices)
            var posicao = 0
            while (posicao < comprimido.size) {
                val bloco = minOf(255, comprimido.size - posicao)
                saida.write(bloco)
                saida.write(comprimido, posicao, bloco)
                posicao += bloco
            }
            saida.write(0)
        }
        saida.write(0x3B)
        saida.flush()
    }

    private fun escreverCurto(saida: OutputStream, valor: Int) {
        saida.write(valor and 0xFF)
        saida.write((valor shr 8) and 0xFF)
    }

    // Paleta de 256 cores por corte mediano sobre uma
    // amostra dos pixels do quadro.
    private fun paletaCorteMediano(pixels: IntArray): IntArray {
        val passo = maxOf(1, pixels.size / 20000)
        val amostra = mutableListOf<Int>()
        var i = 0
        while (i < pixels.size) {
            amostra.add(pixels[i] and 0xFFFFFF)
            i += passo
        }
        val caixas = mutableListOf(amostra)
        val alcances = mutableListOf(alcanceDaCaixa(amostra))
        while (caixas.size < 256) {
            var melhor = -1
            var melhorAlcance = 0
            var melhorCanal = 0
            for (indice in caixas.indices) {
                if (caixas[indice].size < 2) continue
                val alcance = alcances[indice]
                for (canal in 0..2) {
                    if (alcance[canal] > melhorAlcance) {
                        melhorAlcance = alcance[canal]
                        melhor = indice
                        melhorCanal = canal
                    }
                }
            }
            if (melhor < 0) break
            val caixa = caixas.removeAt(melhor)
            alcances.removeAt(melhor)
            val deslocamento = intArrayOf(16, 8, 0)[melhorCanal]
            caixa.sortBy { (it shr deslocamento) and 0xFF }
            val meio = caixa.size / 2
            val primeira = caixa.subList(0, meio).toMutableList()
            val segunda = caixa.subList(meio, caixa.size)
                .toMutableList()
            caixas.add(primeira)
            alcances.add(alcanceDaCaixa(primeira))
            caixas.add(segunda)
            alcances.add(alcanceDaCaixa(segunda))
        }
        val paleta = IntArray(256)
        caixas.forEachIndexed { indice, caixa ->
            var somaR = 0L
            var somaG = 0L
            var somaB = 0L
            caixa.forEach { cor ->
                somaR += (cor shr 16) and 0xFF
                somaG += (cor shr 8) and 0xFF
                somaB += cor and 0xFF
            }
            val total = caixa.size.coerceAtLeast(1)
            paleta[indice] = ((somaR / total).toInt() shl 16) or
                ((somaG / total).toInt() shl 8) or
                (somaB / total).toInt()
        }
        return paleta
    }

    private fun alcanceDaCaixa(caixa: List<Int>): IntArray {
        val minimo = intArrayOf(255, 255, 255)
        val maximo = intArrayOf(0, 0, 0)
        caixa.forEach { cor ->
            for (canal in 0..2) {
                val deslocamento = intArrayOf(16, 8, 0)[canal]
                val valor = (cor shr deslocamento) and 0xFF
                if (valor < minimo[canal]) minimo[canal] = valor
                if (valor > maximo[canal]) maximo[canal] = valor
            }
        }
        return intArrayOf(
            maximo[0] - minimo[0],
            maximo[1] - minimo[1],
            maximo[2] - minimo[2],
        )
    }

    // Cada pixel vira o indice da cor mais perto da
    // paleta, com cache por cor reduzida (5 bits por
    // canal) pra nao comparar 256 cores por pixel.
    private fun indicesDaPaleta(
        pixels: IntArray,
        paleta: IntArray,
    ): ByteArray {
        val cache = IntArray(32768) { -1 }
        val indices = ByteArray(pixels.size)
        for (i in pixels.indices) {
            val cor = pixels[i]
            val chave = (((cor shr 19) and 0x1F) shl 10) or
                (((cor shr 11) and 0x1F) shl 5) or
                ((cor shr 3) and 0x1F)
            var indice = cache[chave]
            if (indice < 0) {
                val r = (cor shr 16) and 0xFF
                val g = (cor shr 8) and 0xFF
                val b = cor and 0xFF
                var melhorDistancia = Int.MAX_VALUE
                indice = 0
                for (candidato in paleta.indices) {
                    val corPaleta = paleta[candidato]
                    val dr = r - ((corPaleta shr 16) and 0xFF)
                    val dg = g - ((corPaleta shr 8) and 0xFF)
                    val db = b - (corPaleta and 0xFF)
                    val distancia = dr * dr + dg * dg + db * db
                    if (distancia < melhorDistancia) {
                        melhorDistancia = distancia
                        indice = candidato
                    }
                }
                cache[chave] = indice
            }
            indices[i] = indice.toByte()
        }
        return indices
    }

    // LZW do GIF: codigo minimo de 8 bits, dicionario ate
    // 4096 entradas e recomeco com codigo de limpeza.
    private fun comprimirLzw(indices: ByteArray): ByteArray {
        val saida = mutableListOf<Byte>()
        var buffer = 0
        var bits = 0
        var tamanhoCodigo = 9
        var proximoCodigo = 258
        val tabela = HashMap<Int, Int>()
        fun emitir(codigo: Int) {
            buffer = buffer or (codigo shl bits)
            bits += tamanhoCodigo
            while (bits >= 8) {
                saida.add((buffer and 0xFF).toByte())
                buffer = buffer shr 8
                bits -= 8
            }
        }
        emitir(256)
        var prefixo = indices[0].toInt() and 0xFF
        for (i in 1 until indices.size) {
            val atual = indices[i].toInt() and 0xFF
            val chave = (prefixo shl 8) or atual
            val existente = tabela[chave]
            if (existente != null) {
                prefixo = existente
            } else {
                emitir(prefixo)
                if (proximoCodigo < 4096) {
                    tabela[chave] = proximoCodigo
                    proximoCodigo++
                    if (proximoCodigo > (1 shl tamanhoCodigo) &&
                        tamanhoCodigo < 12
                    ) {
                        tamanhoCodigo++
                    }
                } else {
                    emitir(256)
                    tabela.clear()
                    proximoCodigo = 258
                    tamanhoCodigo = 9
                }
                prefixo = atual
            }
        }
        emitir(prefixo)
        emitir(257)
        if (bits > 0) {
            saida.add((buffer and 0xFF).toByte())
        }
        return saida.toByteArray()
    }
}
