package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.net.Uri
import android.provider.DocumentsContract
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext
import java.io.File
import java.io.IOException

// INKVERSE pacote 161 (item 40 do PDF de sugestoes):
// exportar o episodio ja baixado pra onde ele escolher
// pelo seletor de arquivos do Android, copiando sem
// apagar o download original. Arquivo direto (mp4, mkv,
// webm...) copia como esta. HLS guardado em trechos:
// sem protecao e sem audio separado, os trechos sao
// juntados na ordem da playlist num arquivo so (.ts ou
// .mp4); protegido ou com audio separado nao vira
// arquivo unico sem remontar o video, entao avisa com
// clareza em vez de exportar algo que nao toca.

// Plano pronto pra exportar: nome sugerido no seletor,
// tamanho total e as partes locais na ordem de copia.
data class ExportacaoEpisodio(
    val nomeArquivo: String,
    val totalBytes: Long,
    val partes: List<File>,
)

// Erro ja com mensagem pronta em portugues pra tela.
class ExportacaoNaoPossivelException(
    mensagem: String,
) : IOException(mensagem)

object ExportarEpisodioAnime {

    // Confere o download e monta o plano. Le a playlist
    // local no caso HLS: chamar fora da thread da tela.
    fun preparar(item: DownloadAnimeItem): ExportacaoEpisodio {
        val caminho = item.arquivo
        if (caminho.isNullOrBlank()) {
            throw ExportacaoNaoPossivelException(
                "Este episódio ainda não terminou de baixar. " +
                    "Exportar só funciona com o download concluído.",
            )
        }
        val arquivo = File(caminho)
        if (!arquivo.isFile || arquivo.length() == 0L) {
            throw ExportacaoNaoPossivelException(
                "O arquivo deste episódio não foi encontrado " +
                    "no aparelho. Apague o download e baixe de novo.",
            )
        }
        val base = nomeBase(item)
        if (!arquivo.name.endsWith(".m3u8", ignoreCase = true)) {
            val extensao = arquivo.extension.lowercase()
                .ifBlank { "mp4" }
            return ExportacaoEpisodio(
                nomeArquivo = base + "." + extensao,
                totalBytes = arquivo.length(),
                partes = listOf(arquivo),
            )
        }
        return prepararHls(arquivo, base)
    }

    private fun prepararHls(
        playlist: File,
        base: String,
    ): ExportacaoEpisodio {
        val pasta = playlist.parentFile
            ?: throw ExportacaoNaoPossivelException(
                "Não consegui ler os trechos deste episódio. " +
                    "Apague o download e baixe de novo.",
            )
        val linhas = try {
            playlist.readLines()
        } catch (e: IOException) {
            throw ExportacaoNaoPossivelException(
                "Não consegui ler os trechos deste episódio. " +
                    "Apague o download e baixe de novo.",
            )
        }
        var inicializacao: File? = null
        val trechos = mutableListOf<File>()
        for (linhaBruta in linhas) {
            val linha = linhaBruta.trim()
            when {
                linha.isBlank() -> Unit
                linha.startsWith("#EXT-X-STREAM-INF") ||
                    (
                        linha.startsWith("#EXT-X-MEDIA") &&
                            linha.contains("TYPE=AUDIO")
                        ) -> throw ExportacaoNaoPossivelException(
                    "Este episódio foi baixado com o áudio " +
                        "separado do vídeo, então não dá pra " +
                        "juntar num arquivo só. Ele continua " +
                        "tocando offline dentro do INKVERSE.",
                )
                linha.startsWith("#EXT-X-KEY") -> {
                    val metodo = atributo(linha, "METHOD")
                    if (metodo != null && metodo != "NONE") {
                        throw ExportacaoNaoPossivelException(
                            "Este episódio foi baixado protegido " +
                                "pelo servidor, então não dá pra " +
                                "exportar como arquivo. Ele " +
                                "continua tocando offline dentro " +
                                "do INKVERSE.",
                        )
                    }
                }
                linha.startsWith("#EXT-X-MAP") -> {
                    val uri = atributo(linha, "URI")
                    if (uri != null) {
                        val arquivoInit = File(pasta, uri)
                        if (inicializacao != null &&
                            inicializacao != arquivoInit
                        ) {
                            throw ExportacaoNaoPossivelException(
                                "Este episódio muda de formato no " +
                                    "meio, então não dá pra juntar " +
                                    "num arquivo só. Ele continua " +
                                    "tocando offline dentro do " +
                                    "INKVERSE.",
                            )
                        }
                        inicializacao = arquivoInit
                    }
                }
                linha.startsWith("#") -> Unit
                else -> trechos += File(pasta, linha)
            }
        }
        if (trechos.isEmpty() ||
            trechos.any { !it.isFile || it.length() == 0L } ||
            (
                inicializacao != null &&
                    (
                        !inicializacao.isFile ||
                            inicializacao.length() == 0L
                        )
                )
        ) {
            throw ExportacaoNaoPossivelException(
                "Faltam trechos deste episódio no aparelho. " +
                    "Apague o download e baixe de novo.",
            )
        }
        val extensoes = trechos
            .map { it.extension.lowercase() }
            .toSet()
        val extensaoFinal = when {
            extensoes.all { it in setOf("ts", "m2ts", "mts") } ->
                "ts"
            extensoes.all { it in setOf("m4s", "mp4", "m4v") } ->
                "mp4"
            else -> throw ExportacaoNaoPossivelException(
                "Os trechos deste episódio estão num formato " +
                    "que não dá pra juntar num arquivo só. Ele " +
                    "continua tocando offline dentro do INKVERSE.",
            )
        }
        if (extensaoFinal == "mp4" &&
            extensoes.contains("m4s") &&
            inicializacao == null
        ) {
            throw ExportacaoNaoPossivelException(
                "Falta o começo deste episódio no aparelho. " +
                    "Apague o download e baixe de novo.",
            )
        }
        val partes = listOfNotNull(inicializacao) + trechos
        return ExportacaoEpisodio(
            nomeArquivo = base + "." + extensaoFinal,
            totalBytes = partes.sumOf { it.length() },
            partes = partes,
        )
    }

    // Copia as partes na ordem pro destino escolhido,
    // fora da thread da tela e com progresso de 0 a 1.
    // O download original nao e tocado. Se falhar ou
    // cancelar no meio, tenta apagar o arquivo parcial
    // do destino pra nao deixar lixo pra tras.
    suspend fun exportar(
        context: Context,
        plano: ExportacaoEpisodio,
        destino: Uri,
        onProgresso: (Float) -> Unit,
    ) {
        val app = context.applicationContext
        try {
            withContext(Dispatchers.IO) {
                val saida = app.contentResolver
                    .openOutputStream(destino, "wt")
                    ?: throw ExportacaoNaoPossivelException(
                        "Não consegui abrir o lugar escolhido " +
                            "pra salvar. Tente outro lugar.",
                    )
                saida.use { fluxo ->
                    val buffer = ByteArray(256 * 1024)
                    var copiados = 0L
                    var ultimoPercentual = -1
                    for (parte in plano.partes) {
                        parte.inputStream().use { entrada ->
                            while (true) {
                                currentCoroutineContext()
                                    .ensureActive()
                                val lidos = entrada.read(buffer)
                                if (lidos < 0) break
                                fluxo.write(buffer, 0, lidos)
                                copiados += lidos
                                if (plano.totalBytes > 0) {
                                    val percentual = (
                                        copiados * 100 /
                                            plano.totalBytes
                                        ).toInt()
                                    if (percentual !=
                                        ultimoPercentual
                                    ) {
                                        ultimoPercentual =
                                            percentual
                                        onProgresso(
                                            percentual / 100f,
                                        )
                                    }
                                }
                            }
                        }
                    }
                    fluxo.flush()
                }
            }
            onProgresso(1f)
        } catch (e: CancellationException) {
            apagarParcial(app, destino)
            throw e
        } catch (e: ExportacaoNaoPossivelException) {
            apagarParcial(app, destino)
            throw e
        } catch (e: Exception) {
            apagarParcial(app, destino)
            throw ExportacaoNaoPossivelException(
                "Não consegui exportar o episódio. Confira " +
                    "se há espaço livre no lugar escolhido e " +
                    "tente de novo.",
            )
        }
    }

    private fun apagarParcial(context: Context, destino: Uri) {
        runCatching {
            DocumentsContract.deleteDocument(
                context.contentResolver,
                destino,
            )
        }
    }

    private fun atributo(linha: String, nome: String): String? {
        val trecho = linha.substringAfter(':', "")
        val achado = Regex(
            nome + "=\"([^\"]*)\"|" + nome + "=([^,]+)",
        ).find(trecho) ?: return null
        return (
            achado.groupValues[1].ifBlank {
                achado.groupValues[2]
            }
            ).trim().ifBlank { null }
    }

    private fun nomeBase(item: DownloadAnimeItem): String {
        val episodio = item.episodioNome.ifBlank {
            if (item.episodioNumero > 0) {
                val numero = if (item.episodioNumero % 1.0 == 0.0) {
                    item.episodioNumero.toInt().toString()
                } else {
                    item.episodioNumero.toString()
                }
                "Episódio " + numero
            } else {
                "Episódio"
            }
        }
        val bruto = listOf(item.animeTitulo, episodio)
            .filter { it.isNotBlank() }
            .joinToString(" - ")
            .ifBlank { "Episódio" }
        val limpo = bruto
            .replace(Regex("[\\\\/:*?\"<>|\\p{Cntrl}]"), " ")
            .replace(Regex("\\s+"), " ")
            .trim()
            .trim('.')
            .ifBlank { "Episódio" }
        return limpo.take(120).trim().trim('.')
            .ifBlank { "Episódio" }
    }
}
