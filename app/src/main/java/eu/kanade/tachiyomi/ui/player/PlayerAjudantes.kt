package eu.kanade.tachiyomi.ui.player

import android.app.Activity
import android.content.ContentValues
import android.content.Context
import android.content.ContextWrapper
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.os.ParcelFileDescriptor
import android.provider.MediaStore
import android.provider.OpenableColumns
import androidx.compose.foundation.layout.size
import androidx.core.net.toUri
import eu.kanade.tachiyomi.ui.browse.anime.apagarDepoisAssistirMantendo
import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
import `is`.xyz.mpv.MPV
import `is`.xyz.mpv.Utils
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.nio.ByteBuffer
import java.nio.charset.CodingErrorAction

internal fun Context.encontrarActivity(): Activity? {
    var atual: Context? = this
    while (atual is ContextWrapper) {
        if (atual is Activity) return atual
        atual = atual.baseContext
    }
    return atual as? Activity
}

// INKVERSE (auditoria 37): proporcao pelas propriedades do
// MPV. Ajustar mantem a proporcao com tarjas; preencher usa
// panscan pra cortar as bordas; esticar desliga o keepaspect
// e deforma ate encher a tela.
internal fun aplicarProporcao(motor: MPV, modo: String) {
    runCatching {
        when (modo) {
            "preencher" -> {
                motor.setPropertyString("keepaspect", "yes")
                motor.setPropertyDouble("panscan", 1.0)
            }
            "esticar" -> {
                motor.setPropertyString("keepaspect", "no")
                motor.setPropertyDouble("panscan", 0.0)
                motor.setPropertyDouble(
                    "video-aspect-override",
                    -1.0,
                )
            }
            // INKVERSE pacote 347: proporcao fixa
            // personalizada, igual as salvas do
            // AniZen.
            "16_9", "4_3", "21_9" -> {
                motor.setPropertyString("keepaspect", "yes")
                motor.setPropertyDouble("panscan", 0.0)
                motor.setPropertyDouble(
                    "video-aspect-override",
                    when (modo) {
                        "16_9" -> 16.0 / 9.0
                        "4_3" -> 4.0 / 3.0
                        else -> 21.0 / 9.0
                    },
                )
            }
            else -> {
                motor.setPropertyString("keepaspect", "yes")
                motor.setPropertyDouble("panscan", 0.0)
                motor.setPropertyDouble(
                    "video-aspect-override",
                    -1.0,
                )
            }
        }
    }
}

internal fun rotuloProporcao(modo: String): String {
    return when (modo) {
        "preencher" -> "Preencher"
        "esticar" -> "Esticar"
        "16_9" -> "16:9"
        "4_3" -> "4:3"
        "21_9" -> "21:9"
        else -> "Ajustar"
    }
}

// Captura vai pra Pictures/INKVERSE pelo MediaStore, sem
// permissao ampla no Android atual; aparelho antigo guarda
// na pasta do app (auditoria 37).
internal fun salvarCapturaNaGaleria(context: Context, arquivo: File): Boolean {
    return runCatching {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val valores = ContentValues().apply {
                put(MediaStore.MediaColumns.DISPLAY_NAME, arquivo.name)
                put(MediaStore.MediaColumns.MIME_TYPE, "image/png")
                put(
                    MediaStore.MediaColumns.RELATIVE_PATH,
                    Environment.DIRECTORY_PICTURES + "/INKVERSE",
                )
            }
            val destino = context.contentResolver.insert(
                MediaStore.Images.Media.EXTERNAL_CONTENT_URI,
                valores,
            ) ?: return@runCatching false
            context.contentResolver.openOutputStream(destino)?.use { saida ->
                arquivo.inputStream().use { entrada ->
                    entrada.copyTo(saida)
                }
            } ?: return@runCatching false
            true
        } else {
            val pasta = File(
                context.getExternalFilesDir(Environment.DIRECTORY_PICTURES),
                "INKVERSE",
            )
            pasta.mkdirs()
            arquivo.copyTo(File(pasta, arquivo.name), overwrite = true)
            true
        }
    }.getOrDefault(false)
}

// INKVERSE (auditoria 45): leitura do estado do motor de
// uma vez so, feita fora da thread principal no ciclo de
// estado do player. capitulosLidos so vem quando era hora
// de ler os capitulos; null = nao leu neste ciclo.
internal data class LeituraMotorPlayer(
    val duracaoSeg: Double,
    val posicaoSeg: Double,
    val pausado: Boolean,
    val pausadoCache: Boolean,
    val terminou: Boolean,
    val capitulosLidos: List<CapituloPlayer>?,
    // INKVERSE pacote 252: tamanho de exibicao do video
    // (dwidth/dheight do MPV). Zero = ainda nao sabe.
    val larguraVideo: Int = 0,
    val alturaVideo: Int = 0,
)

// INKVERSE (auditoria 38): capitulo do MPV, ja com o tipo
// reconhecido pelo titulo ("abertura", "encerramento" ou
// null quando o titulo nao indica nenhum dos dois).
internal data class CapituloPlayer(
    val indice: Int,
    val titulo: String,
    val tempoSeg: Double,
    val tipo: String?,
)

// Le os capitulos de chapter-list/N/... , mesmo padrao de
// track-list (a lib nao expoe node). Titulo vazio vira
// "Capitulo N"; capitulo sem tempo e pulado, sem derrubar
// a leitura dos outros.
internal fun lerCapitulos(motor: MPV): List<CapituloPlayer> {
    val capitulos = mutableListOf<CapituloPlayer>()
    runCatching {
        val total = (motor.getPropertyInt("chapter-list/count") ?: 0)
            .coerceIn(0, 200)
        for (indice in 0 until total) {
            val tempo = motor.getPropertyDouble(
                "chapter-list/$indice/time",
            ) ?: continue
            if (tempo < 0) continue
            val tituloBruto = motor.getPropertyString(
                "chapter-list/$indice/title",
            )?.trim().orEmpty()
            val titulo = tituloBruto.ifBlank {
                "Capítulo " + (indice + 1)
            }
            capitulos.add(
                CapituloPlayer(
                    indice = indice,
                    titulo = titulo,
                    tempoSeg = tempo,
                    tipo = tipoCapitulo(tituloBruto),
                ),
            )
        }
    }
    return capitulos.sortedBy { it.tempoSeg }
}

// INKVERSE (auditoria 45): padroes do titulo de capitulo
// compilados uma vez so, e nao a cada capitulo lido.
internal val regexSeparadorCapitulo = Regex("[^a-z0-9]+")
internal val regexAberturaCapitulo = Regex("op[0-9]*")
internal val regexEncerramentoCapitulo = Regex("ed[0-9]*")

// Reconhece abertura/encerramento pelo titulo, por palavra
// inteira: OP, opening, intro e abertura; ED, ending e
// encerramento (com numero colado, tipo OP1/ED2). Palavra
// inteira evita falso positivo em titulo comum, tipo
// "Episode" ou "Introducao" nao contam.
internal fun tipoCapitulo(titulo: String): String? {
    if (titulo.isBlank()) return null
    val palavras = titulo.lowercase()
        .split(regexSeparadorCapitulo)
        .filter { it.isNotEmpty() }
    val abertura = palavras.any { palavra ->
        palavra in setOf("opening", "intro", "abertura") ||
            palavra.matches(regexAberturaCapitulo)
    }
    if (abertura) return "abertura"
    val encerramento = palavras.any { palavra ->
        palavra in setOf("ending", "encerramento") ||
            palavra.matches(regexEncerramentoCapitulo)
    }
    return if (encerramento) "encerramento" else null
}

// Posicao do capitulo atual na lista ordenada, ou -1 se a
// reproducao ainda esta antes do primeiro capitulo.
internal fun capituloAtualIndice(
    capitulos: List<CapituloPlayer>,
    posicaoSeg: Double,
): Int {
    var atual = -1
    capitulos.forEachIndexed { posicao, capitulo ->
        if (capitulo.tempoSeg <= posicaoSeg + 0.5) atual = posicao
    }
    return atual
}

// Destino do pulo por capitulo: fim do capitulo de
// abertura/encerramento atual, ou do proximo se ele comeca
// em ate 2 min (prologo antes da abertura). Encerramento como
// ultimo capitulo pula pro fim do episodio. Sem capitulo
// reconhecido devolve null e o botao usa o avanco
// configurado, igual a antes do pacote.
internal fun destinoPuloCapitulo(
    capitulos: List<CapituloPlayer>,
    posicaoSeg: Double,
    duracaoSeg: Double,
): Pair<Double, String>? {
    if (capitulos.isEmpty()) return null
    val atual = capituloAtualIndice(capitulos, posicaoSeg)
    for (posicao in listOf(atual, atual + 1)) {
        val capitulo = capitulos.getOrNull(posicao) ?: continue
        val tipo = capitulo.tipo ?: continue
        if (posicao == atual + 1 &&
            capitulo.tempoSeg - posicaoSeg > 120.0
        ) {
            continue
        }
        val proximo = capitulos.getOrNull(posicao + 1)
        val destino = proximo?.tempoSeg ?: when {
            duracaoSeg > capitulo.tempoSeg + 2 -> duracaoSeg - 1
            else -> return null
        }
        if (destino > posicaoSeg + 1) return destino to tipo
    }
    return null
}

/** Faixa de audio ou legenda do MPV, ja com rotulo pronto. */
internal data class FaixaPlayer(
    val id: Int,
    val rotulo: String,
    val selecionada: Boolean,
    // INKVERSE (sugestoes 8): idioma e nome crus da
    // faixa, pra lembrar a escolha por anime sem
    // depender do numero da faixa no episodio.
    val idioma: String? = null,
    val tituloFaixa: String? = null,
)

/**
 * Le audio e legenda de track-list/N/... (a lib nao expoe node).
 * Propriedade que some no meio da leitura so pula a faixa.
 */
internal fun lerFaixas(motor: MPV): Pair<List<FaixaPlayer>, List<FaixaPlayer>> {
    val audios = mutableListOf<FaixaPlayer>()
    val legendas = mutableListOf<FaixaPlayer>()
    runCatching {
        val total = motor.getPropertyInt("track-list/count") ?: 0
        for (indice in 0 until total) {
            val tipo = motor.getPropertyString("track-list/$indice/type")
                ?: continue
            if (tipo != "audio" && tipo != "sub") continue
            val id = motor.getPropertyInt("track-list/$indice/id") ?: continue
            val idioma = motor.getPropertyString("track-list/$indice/lang")
                ?.takeIf { it.isNotBlank() }
            val tituloFaixa = motor.getPropertyString("track-list/$indice/title")
                ?.takeIf { it.isNotBlank() }
            val externa =
                motor.getPropertyBoolean("track-list/$indice/external") == true
            val selecionada =
                motor.getPropertyBoolean("track-list/$indice/selected") == true
            val nome = listOfNotNull(tituloFaixa, idioma?.uppercase())
                .joinToString(" · ")
                .ifBlank {
                    if (tipo == "audio") "Áudio $id" else "Legenda $id"
                }
            val rotulo = if (externa) "$nome (externa)" else nome
            val faixa = FaixaPlayer(
                id,
                rotulo,
                selecionada,
                idioma,
                tituloFaixa,
            )
            if (tipo == "audio") audios.add(faixa) else legendas.add(faixa)
        }
    }
    return audios to legendas
}

// INKVERSE (sugestoes 8): acha, nas faixas deste
// episodio, a que corresponde a escolha guardada do
// anime (idioma|nome). Prefere idioma e nome iguais,
// depois so o idioma, depois so o nome. Sem igual,
// devolve null e fica o padrao das Configuracoes.
internal fun faixaGuardadaCorrespondente(
    faixas: List<FaixaPlayer>,
    guardado: String,
): FaixaPlayer? {
    val partes = guardado.split("|", limit = 2)
    val idioma = partes.getOrNull(0).orEmpty()
    val titulo = partes.getOrNull(1).orEmpty()
    fun idiomaDaFaixa(faixa: FaixaPlayer): String {
        return PlayerPreferencias
            .normalizarIdiomaFaixa(faixa.idioma)
    }
    fun tituloDaFaixa(faixa: FaixaPlayer): String {
        return faixa.tituloFaixa?.trim()?.lowercase()
            .orEmpty()
    }
    return faixas.firstOrNull { faixa ->
        idioma.isNotBlank() && titulo.isNotBlank() &&
            idiomaDaFaixa(faixa) == idioma &&
            tituloDaFaixa(faixa) == titulo
    } ?: faixas.firstOrNull { faixa ->
        idioma.isNotBlank() &&
            idiomaDaFaixa(faixa) == idioma
    } ?: faixas.firstOrNull { faixa ->
        titulo.isNotBlank() &&
            tituloDaFaixa(faixa) == titulo
    }
}

/** Link colado so vale http/https com host, content:// ou file://. */
internal fun validarLinkVideo(link: String): Uri? {
    val texto = link.trim()
    if (texto.isEmpty() || texto.any { it.isWhitespace() }) return null
    val uri = runCatching { texto.toUri() }.getOrNull() ?: return null
    return when (uri.scheme?.lowercase()) {
        "http", "https" -> uri.takeIf { !it.host.isNullOrBlank() }
        "content", "file", "magnet" -> uri
        else -> null
    }
}

/** Link, arquivo ou content:// viram caminho que o MPV abre. */
internal fun resolverCaminho(context: Context, uri: Uri): String? {
    return when (uri.scheme?.lowercase()) {
        "file" -> uri.path
        "content" -> runCatching {
            context.contentResolver.openFileDescriptor(uri, "r")
                ?.detachFd()?.let { fd ->
                    val caminhoReal = Utils.findRealPath(fd)
                    if (caminhoReal != null && File(caminhoReal).canRead()) {
                        ParcelFileDescriptor.adoptFd(fd).close()
                        caminhoReal
                    } else {
                        "fd://$fd"
                    }
                }
        }.getOrNull()
        else -> uri.toString()
    }
}

/** Opcoes do loadfile com escape por tamanho, igual ao AniZen. */
internal fun formatarOpcoes(opcoes: List<Pair<String, String>>): String {
    val simples = Regex("^[a-zA-Z0-9_.:/+-]*$")
    return opcoes.joinToString(",") { (nome, valor) ->
        if (simples.matches(valor)) {
            "$nome=$valor"
        } else {
            "$nome=%${valor.toByteArray().size}%$valor"
        }
    }
}

internal fun formatarTempo(ms: Long): String {
    if (ms <= 0) return "00:00"
    val totalSegundos = ms / 1000
    val horas = totalSegundos / 3600
    val minutos = (totalSegundos % 3600) / 60
    val segundos = totalSegundos % 60
    return if (horas > 0) {
        "%d:%02d:%02d".format(horas, minutos, segundos)
    } else {
        "%02d:%02d".format(minutos, segundos)
    }
}

internal fun lerHeaders(json: String?): Map<String, String> {
    if (json.isNullOrBlank()) return emptyMap()
    return try {
        val objeto = JSONObject(json)
        objeto.keys().asSequence().associateWith { objeto.optString(it) }
            .filterValues { it.isNotBlank() }
    } catch (e: Exception) {
        emptyMap()
    }
}

internal fun lerLegendas(json: String?): List<Pair<String, String>> {
    if (json.isNullOrBlank()) return emptyList()
    return try {
        val lista = JSONArray(json)
        (0 until lista.length()).mapNotNull { indice ->
            val item = lista.optJSONObject(indice) ?: return@mapNotNull null
            val url = item.optString("url")
            if (url.isBlank()) null else url to item.optString("lang", "pt")
        }
    } catch (e: Exception) {
        emptyList()
    }
}

// INKVERSE (auditoria 52): leitura defensiva dos extras
// que a fonte manda no video. Qualquer formato estranho
// vira lista vazia e o episodio toca do jeito de antes;
// nada daqui pode derrubar o player.
internal fun lerMpvArgs(
    json: String?,
): List<Pair<String, String>> {
    if (json.isNullOrBlank()) return emptyList()
    return try {
        val lista = JSONArray(json)
        (0 until lista.length()).mapNotNull { indice ->
            val item = lista.optJSONObject(indice)
                ?: return@mapNotNull null
            val chave = item.optString("chave")
            if (chave.isBlank()) {
                null
            } else {
                chave to item.optString("valor")
            }
        }
    } catch (e: Exception) {
        emptyList()
    }
}

internal fun lerTimestamps(
    json: String?,
): List<Triple<Double, Double, String>> {
    if (json.isNullOrBlank()) return emptyList()
    return try {
        val lista = JSONArray(json)
        (0 until lista.length()).mapNotNull { indice ->
            val item = lista.optJSONObject(indice)
                ?: return@mapNotNull null
            val inicio = item.optDouble("inicio", -1.0)
            val fim = item.optDouble("fim", -1.0)
            if (inicio < 0 || fim <= inicio) {
                null
            } else {
                Triple(inicio, fim, item.optString("tipo"))
            }
        }
    } catch (e: Exception) {
        emptyList()
    }
}

// INKVERSE pacote 259: alternativas de
// servidor/qualidade vindas dos detalhes. Formato
// estranho vira lista vazia; a folha HQ busca na
// fonte quando nao veio nada.
internal fun lerAlternativas(
    json: String?,
): List<AlternativaVideoPlayer> {
    if (json.isNullOrBlank()) return emptyList()
    return try {
        val lista = JSONArray(json)
        (0 until lista.length()).mapNotNull { indice ->
            val item = lista.optJSONObject(indice)
                ?: return@mapNotNull null
            val url = item.optString("url").trim()
            if (url.isBlank() || url == "null") {
                null
            } else {
                AlternativaVideoPlayer(
                    servidor = item.optString("servidor"),
                    titulo = item.optString("titulo"),
                    url = url,
                    resolucao = item.optInt("resolucao", -1)
                        .takeIf { it > 0 },
                    bitrate = item.optInt("bitrate", -1)
                        .takeIf { it > 0 },
                    preferido = item.optBoolean("preferido"),
                    headers = lerHeaders(
                        item.optString("headers"),
                    ),
                    legendas = lerLegendas(
                        item.optString("legendas"),
                    ),
                    audios = lerLegendas(
                        item.optString("audios"),
                    ),
                    mpvArgs = lerMpvArgs(
                        item.optString("mpvArgs"),
                    ),
                    timestamps = lerTimestamps(
                        item.optString("timestamps"),
                    ),
                )
            }
        }
    } catch (e: Exception) {
        emptyList()
    }
}

// Destino do pulo pelos tempos da fonte: so vale se a
// posicao esta dentro do trecho de abertura ou
// encerramento (com folga de 2s antes) e o destino nao
// passa do fim do episodio.
internal fun destinoPuloTimestamps(
    timestamps: List<Triple<Double, Double, String>>,
    posicaoSeg: Double,
    duracaoSeg: Double,
): Pair<Double, String>? {
    for ((inicio, fim, tipo) in timestamps) {
        val rotulo = when (tipo) {
            "Opening", "MixedOp" -> "abertura"
            "Ending" -> "encerramento"
            else -> continue
        }
        if (posicaoSeg < inicio - 2.0 || posicaoSeg >= fim) {
            continue
        }
        if (duracaoSeg > 0 && fim >= duracaoSeg) continue
        return fim to rotulo
    }
    return null
}

// INKVERSE (auditoria 67): mesma gravacao de
// historico/posicao do salvarPosicao, mas com os
// valores ja lidos (os da TV ao transmitir).
internal fun salvarPosicaoValores(
    context: Context,
    uri: Uri,
    posicaoMs: Long,
    duracaoMs: Long,
    animeId: Long = -1L,
    episodioId: Long = -1L,
) {
    if (modoAnonimoAtivo(context)) return
    if (duracaoMs <= 0) return
    val terminou = posicaoMs >= duracaoMs - 5000
    context.getSharedPreferences("inkverse_videos", 0).edit()
        .putLong("ms:$uri", if (terminou) 0L else posicaoMs)
        .apply()
    if (episodioId >= 0) {
        val appContext = context.applicationContext
        CoroutineScope(Dispatchers.IO).launch {
            if (animeId >= 0) {
                runCatching {
                    // INKVERSE pacote 213: Chromecast grava
                    // pelo adaptador Watch, fora da thread
                    // da tela, igual ao MPV.
                    AdaptadorPlayerWatch.salvar(
                        context = appContext,
                        animeId = animeId,
                        episodioId = episodioId,
                        posicaoMs = posicaoMs,
                        duracaoMs = duracaoMs,
                    )
                }
            }
            // INKVERSE pacote 198: apagar depois de
            // assistir mantendo os ultimos N, depois de
            // gravar o progresso.
            if (terminou) {
                runCatching {
                    apagarDepoisAssistirMantendo(
                        appContext,
                        episodioId,
                    )
                }
            }
        }
    }
}

internal fun salvarPosicao(
    context: Context,
    uri: Uri,
    motor: MPV,
    animeId: Long = -1L,
    episodioId: Long = -1L,
) {
    // Pacote 35: em modo anonimo nada daqui grava — nem a
    // posicao do inkverse_videos, nem historico/assistido/
    // posicao no banco, nem apagar o download ao terminar.
    // O avanco automatico nao passa por aqui pra avancar (so
    // chama salvar antes), entao ele continua avancando.
    if (modoAnonimoAtivo(context)) return
    val posicaoMs = (
        runCatching {
            motor.getPropertyDouble("time-pos")
        }.getOrNull() ?: 0.0
        ).let { (it * 1000).toLong() }
    val duracaoMs = (
        runCatching {
            motor.getPropertyDouble("duration")
        }.getOrNull() ?: 0.0
        ).let { (it * 1000).toLong() }
    if (duracaoMs <= 0) return
    val terminou = posicaoMs >= duracaoMs - 5000
    context.getSharedPreferences("inkverse_videos", 0).edit()
        .putLong("ms:$uri", if (terminou) 0L else posicaoMs)
        .apply()
    if (episodioId >= 0) {
        val appContext = context.applicationContext
        CoroutineScope(Dispatchers.IO).launch {
            if (animeId >= 0) {
                runCatching {
                    // INKVERSE pacote 213: MPV grava pelo
                    // adaptador Watch, fora da thread da
                    // tela (Dispatchers.IO de quem chama).
                    AdaptadorPlayerWatch.salvar(
                        context = appContext,
                        animeId = animeId,
                        episodioId = episodioId,
                        posicaoMs = posicaoMs,
                        duracaoMs = duracaoMs,
                    )
                }
            }
            // INKVERSE pacote 198: terminou de assistir,
            // apaga o download mantendo os ultimos N se
            // a opcao estiver ligada por ele.
            if (terminou) {
                runCatching {
                    apagarDepoisAssistirMantendo(
                        appContext,
                        episodioId,
                    )
                }
            }
        }
    }
}

/** URL da lib 17 esperando o servidor local da fonte subir. */
internal fun usaPlaceholderLocal(url: String): Boolean {
    return url.contains("localhost:1") || url.contains("127.0.0.1:1")
}

/** Troca o placeholder localhost:1 pela porta real do servidor. */
internal fun trocarPlaceholderLocal(url: String, porta: Int): String {
    return url
        .replace("http://localhost:1", "http://localhost:$porta")
        .replace("http://127.0.0.1:1", "http://127.0.0.1:$porta")
        .replace("https://localhost:1", "http://localhost:$porta")
        .replace("https://127.0.0.1:1", "http://127.0.0.1:$porta")
}

// INKVERSE (sugestoes 14): copia a legenda escolhida
// no celular (.srt, .ass, .vtt) pro cache do app,
// conferindo extensao e conteudo, e devolve o arquivo
// com o nome pra mostrar. Arquivo invalido, grande
// demais ou ilegivel devolve null, sem lancar. O
// texto sai em UTF-8: legenda antiga em ANSI
// (windows-1252), comum em .srt brasileiro, e
// convertida pra acento nao virar simbolo estranho.
internal fun copiarLegendaArquivo(
    context: Context,
    uri: Uri,
): Pair<File, String>? {
    return runCatching {
        val nomeOriginal = nomeArquivoLegenda(context, uri)
        val limite = 10 * 1024 * 1024
        val bytes = context.contentResolver
            .openInputStream(uri)?.use { entrada ->
                val buffer = ByteArray(limite + 1)
                var lidos = 0
                while (lidos <= limite) {
                    val lido = entrada.read(
                        buffer,
                        lidos,
                        buffer.size - lidos,
                    )
                    if (lido < 0) break
                    lidos += lido
                }
                if (lidos > limite) {
                    return@runCatching null
                }
                buffer.copyOf(lidos)
            } ?: return@runCatching null
        if (bytes.isEmpty()) return@runCatching null
        val texto = decodificarLegenda(bytes)
        val extensaoNome = nomeOriginal
            .substringAfterLast('.', "")
            .lowercase()
        val extensao = when {
            extensaoNome in setOf("srt", "ass", "ssa", "vtt") ->
                extensaoNome
            texto.startsWith("WEBVTT") -> "vtt"
            texto.contains("[Script Info]") ||
                texto.contains("Dialogue:") -> "ass"
            texto.contains("-->") -> "srt"
            else -> return@runCatching null
        }
        val formatoOk = when (extensao) {
            "vtt" -> texto.startsWith("WEBVTT") ||
                texto.contains("-->")
            "ass", "ssa" -> texto.contains("Dialogue:") ||
                texto.contains("[Events]")
            else -> texto.contains("-->")
        }
        if (!formatoOk) return@runCatching null
        val nomeLimpo = nomeOriginal
            .replace('/', '_')
            .replace('\\', '_')
            .trim()
            .ifBlank { "legenda" }
        val nomeFinal = if (
            nomeLimpo.lowercase().endsWith("." + extensao)
        ) {
            nomeLimpo
        } else {
            nomeLimpo + "." + extensao
        }
        val pasta = File(context.cacheDir, "legendas-inkverse")
        pasta.mkdirs()
        val arquivo = File(pasta, nomeFinal)
        arquivo.writeText(texto, Charsets.UTF_8)
        arquivo to nomeFinal
    }.getOrNull()
}

private fun nomeArquivoLegenda(context: Context, uri: Uri): String {
    val doProvedor = runCatching {
        context.contentResolver.query(
            uri,
            arrayOf(OpenableColumns.DISPLAY_NAME),
            null,
            null,
            null,
        )?.use { cursor ->
            if (cursor.moveToFirst()) {
                cursor.getString(0)
            } else {
                null
            }
        }
    }.getOrNull()
    return doProvedor?.takeIf { it.isNotBlank() }
        ?: uri.lastPathSegment
            ?.substringAfterLast('/')
            ?.takeIf { it.isNotBlank() }
        ?: "legenda"
}

private fun decodificarLegenda(bytes: ByteArray): String {
    if (bytes.size >= 2 &&
        (
            (
                bytes[0] == 0xFF.toByte() &&
                    bytes[1] == 0xFE.toByte()
                ) ||
                (
                    bytes[0] == 0xFE.toByte() &&
                        bytes[1] == 0xFF.toByte()
                    )
            )
    ) {
        return String(bytes, Charsets.UTF_16)
    }
    val semBom = if (bytes.size >= 3 &&
        bytes[0] == 0xEF.toByte() &&
        bytes[1] == 0xBB.toByte() &&
        bytes[2] == 0xBF.toByte()
    ) {
        bytes.copyOfRange(3, bytes.size)
    } else {
        bytes
    }
    return runCatching {
        Charsets.UTF_8.newDecoder()
            .onMalformedInput(CodingErrorAction.REPORT)
            .onUnmappableCharacter(CodingErrorAction.REPORT)
            .decode(ByteBuffer.wrap(semBom))
            .toString()
    }.getOrElse {
        String(semBom, charset("windows-1252"))
    }
}
