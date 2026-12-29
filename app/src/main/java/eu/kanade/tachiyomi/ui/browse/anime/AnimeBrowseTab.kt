package eu.kanade.tachiyomi.ui.browse.anime

import android.content.BroadcastReceiver
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.drawable.BitmapDrawable
import android.net.Uri
import android.os.Build
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import coil3.compose.AsyncImage
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.components.TabContent
import eu.kanade.tachiyomi.animesource.model.SAnime
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.AnimeSourcePreferencesRoute
import mihon.core.navigation.AnimeSourceRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.rounded.Add
import mihon.icons.materialsymbols.rounded.ContentCopy
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.Info
import mihon.icons.materialsymbols.rounded.Keep
import mihon.icons.materialsymbols.rounded.Newspaper
import mihon.icons.materialsymbols.rounded.Public
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Settings
import mihon.icons.materialsymbols.rounded.TravelExplore
import mihon.icons.materialsymbols.roundedfilled.Keep
import mihon.icons.materialsymbols.roundedfilled.Visibility
import mihon.icons.materialsymbols.roundedfilled.VisibilityOff
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.theme.header
import java.io.ByteArrayInputStream
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLDecoder
import java.security.MessageDigest
import java.util.zip.GZIPInputStream

/**
 * INKVERSE - Fontes de anime na aba Navegar (fase 2a, refinamento visual).
 *
 * Em Navegar -> Animes, a aba Fontes mostra as extensões de anime
 * instaladas com ícone e nome de verdade (como nas fontes de mangá)
 * e a aba Extensões lista o catálogo dos repositórios CADASTRADOS
 * pelo usuário, agrupado por idioma, com ícone, selo do repositório
 * e botão de baixar. A navegação dentro da fonte (buscar anime,
 * episódios, vídeos) entra na fase 2b. As extensões são de
 * terceiros; o INKVERSE não hospeda nem distribui nenhum conteúdo.
 */
data class RepositorioAnime(val nome: String, val indiceUrl: String) {
    val baseUrl: String
        get() = indiceUrl
            .removeSuffix("index.min.json")
            .removeSuffix("index.pb")
            .removeSuffix("repo.json")
}

data class MetaRepositorio(
    val nome: String,
    val selo: String,
    val site: String?,
    // Impressao digital da chave que assina as extensoes da loja
    // (repo.json ou cabecalho do index.pb). E ela que diz se uma
    // atualizacao pode entrar por cima da instalada.
    val assinatura: String? = null,
)

private const val PREFS_ANIME = "inkverse_anime"
private const val CHAVE_REPOSITORIOS = "repositorios_anime"
private const val CHAVE_FIXADAS = "fontes_anime_fixadas"

private fun carregarRepositorios(context: Context): List<RepositorioAnime> {
    val prefs = context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
    val texto = prefs.getString(CHAVE_REPOSITORIOS, null) ?: return emptyList()
    return try {
        val array = JSONArray(texto)
        (0 until array.length()).mapNotNull { i ->
            val item = array.optJSONObject(i) ?: return@mapNotNull null
            val url = item.optString("url")
            if (url.isBlank()) {
                null
            } else {
                RepositorioAnime(nome = item.optString("nome").ifBlank { url }, indiceUrl = url)
            }
        }
    } catch (e: Exception) {
        emptyList()
    }
}

private fun salvarRepositorios(context: Context, repositorios: List<RepositorioAnime>) {
    val array = JSONArray()
    for (repositorio in repositorios) {
        array.put(
            JSONObject()
                .put("nome", repositorio.nome)
                .put("url", repositorio.indiceUrl),
        )
    }
    context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
        .edit()
        .putString(CHAVE_REPOSITORIOS, array.toString())
        .apply()
}

private fun carregarFixadas(context: Context): Set<String> {
    return context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
        .getStringSet(CHAVE_FIXADAS, emptySet())
        .orEmpty()
        .toSet()
}

private fun salvarFixadas(context: Context, fixadas: Set<String>) {
    context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
        .edit()
        .putStringSet(CHAVE_FIXADAS, fixadas)
        .apply()
}

/**
 * Aceita o endereço completo do índice (.../index.pb ou
 * .../index.min.json, os dois formatos das lojas de anime), o
 * repo.json da loja, o endereço da pasta do repositório e até um
 * link de adicionar repositório colado inteiro
 * (tachiyomi://add-repo?url=...).
 */
private fun normalizarUrlIndice(entrada: String): String {
    var url = entrada.trim()
    val marcador = "url="
    if (!url.startsWith("http") && url.contains(marcador)) {
        val codificada = url.substringAfter(marcador).substringBefore("&")
        // % inválido no link colado não pode fechar o app: usa como veio,
        // e a validação de https logo abaixo recusa se não for endereço.
        url = runCatching { URLDecoder.decode(codificada, "UTF-8") }
            .getOrDefault(codificada)
            .trim()
    }
    url = url.removeSuffix("/")
    return when {
        url.endsWith("index.pb") -> url
        url.endsWith("index.min.json") -> url
        url.endsWith("repo.json") -> url
        url.endsWith("index.json") -> url.removeSuffix("index.json") + "index.min.json"
        else -> url + "/index.min.json"
    }
}

private fun nomeDoRepositorio(indiceUrl: String): String {
    return try {
        val url = URL(indiceUrl)
        if (url.host == "raw.githubusercontent.com") {
            url.path.trim('/').split('/').firstOrNull()?.ifBlank { null } ?: url.host
        } else {
            url.host.removePrefix("www.")
        }
    } catch (e: Exception) {
        indiceUrl
    }
}

/** Selo curto do repositório, no estilo SB / Yū / Nox da referência. */
private fun seloDoRepositorio(nome: String, apelido: String?): String {
    val base = (apelido?.ifBlank { null } ?: nome).trim()
    val minusculo = base.lowercase()
    return when {
        minusculo.contains("salman") -> "SB"
        minusculo.contains("yuzono") || minusculo.contains("yūzōnō") -> "Yū"
        minusculo.contains("nox") -> "Nox"
        else -> {
            val palavras = base.split(' ', '-', '_').filter { it.isNotBlank() }
            when {
                palavras.isEmpty() -> "?"
                palavras.first().length <= 4 -> palavras.first()
                palavras.size > 1 -> palavras.take(2)
                    .joinToString("") { it.first().uppercase() }
                else -> base.take(2)
            }
        }
    }
}

data class ExtensaoAnime(
    val nome: String,
    val pacote: String,
    val apk: String,
    val idioma: String,
    val codigo: Int,
    val versao: String,
    val adulta: Boolean,
    val repositorio: String,
    val seloRepositorio: String,
    val apkUrl: String,
    val iconeUrl: String,
    val siteUrl: String?,
    // Assinatura da loja de onde esta versao vem, quando a loja
    // informa. Atualizar por cima so funciona com a mesma
    // assinatura da extensao instalada.
    val assinaturaRepositorio: String? = null,
    // Versao maior existe, mas em loja com assinatura diferente
    // da instalada: o Android recusaria a atualizacao.
    val conflitoAssinatura: Boolean = false,
)

private fun prioridadeIdioma(idioma: String): Int = when (idioma) {
    "pt-BR" -> 0
    "all" -> 1
    "en" -> 2
    else -> 3
}

/**
 * Compara versoes por segmentos numericos (16.9 < 16.12 < 16.16).
 * Comparar como texto ou decimal quebra: "16.9" > "16.12" no texto e
 * 16.12 == 16.120 no decimal. Segmento nao numerico conta como 0.
 */
private fun compararVersoes(a: String, b: String): Int {
    val partesA = a.split('.', '-', '_').map { it.toIntOrNull() ?: 0 }
    val partesB = b.split('.', '-', '_').map { it.toIntOrNull() ?: 0 }
    for (i in 0 until maxOf(partesA.size, partesB.size)) {
        val diferenca = partesA.getOrElse(i) { 0 }
            .compareTo(partesB.getOrElse(i) { 0 })
        if (diferenca != 0) return diferenca
    }
    return 0
}

private fun rotuloIdioma(idioma: String): String = when (idioma) {
    "all" -> "Múltiplos"
    "pt-BR" -> "Português (Brasil)"
    "pt" -> "Português"
    "en" -> "Inglês"
    "es" -> "Espanhol"
    "ja" -> "Japonês"
    "ko" -> "Coreano"
    "zh" -> "Chinês"
    else -> idioma.uppercase()
}

private fun baixarTexto(url: String): String {
    require(url.startsWith("https://")) {
        "Endereço sem https recusado por segurança: " + url
    }
    val conexao = URL(url).openConnection() as HttpURLConnection
    conexao.connectTimeout = 15000
    conexao.readTimeout = 30000
    conexao.instanceFollowRedirects = true
    conexao.setRequestProperty("User-Agent", "INKVERSE")
    val codigo = conexao.responseCode
    if (codigo !in 200..299) {
        // O código vai na mensagem pra tela dizer o motivo (ex.: 404).
        throw java.io.IOException("HTTP " + codigo + " ao ler " + url)
    }
    if (conexao.url.protocol != "https") {
        throw java.io.IOException("A leitura saiu do https e foi cancelada por segurança.")
    }
    return conexao.inputStream.bufferedReader().use { it.readText() }
}

/** Nome bonito, selo, site e assinatura da loja, do repo.json dela. */
private fun lerMetaRepositorio(repositorio: RepositorioAnime): MetaRepositorio {
    return try {
        val meta = JSONObject(baixarTexto(repositorio.baseUrl + "repo.json"))
            .optJSONObject("meta")
        val nome = meta?.optString("name")?.ifBlank { null } ?: repositorio.nome
        MetaRepositorio(
            nome = nome,
            selo = seloDoRepositorio(nome, meta?.optString("shortName")),
            site = meta?.optString("website")?.ifBlank { null },
            assinatura = meta?.optString("signingKeyFingerprint")
                ?.ifBlank { null },
        )
    } catch (e: Exception) {
        MetaRepositorio(
            nome = repositorio.nome,
            selo = seloDoRepositorio(repositorio.nome, null),
            site = null,
        )
    }
}

/** Baixa bytes com as mesmas travas do baixarTexto (https e HTTP ok). */
private fun baixarBytes(url: String): ByteArray {
    require(url.startsWith("https://")) {
        "Endereço sem https recusado por segurança: " + url
    }
    val conexao = URL(url).openConnection() as HttpURLConnection
    conexao.connectTimeout = 15000
    conexao.readTimeout = 30000
    conexao.instanceFollowRedirects = true
    conexao.setRequestProperty("User-Agent", "INKVERSE")
    val codigo = conexao.responseCode
    if (codigo !in 200..299) {
        throw java.io.IOException(
            if (codigo == 404) {
                "endereço não encontrado (HTTP 404)"
            } else {
                "a loja respondeu HTTP " + codigo
            },
        )
    }
    if (conexao.url.protocol != "https") {
        throw java.io.IOException("A leitura saiu do https e foi cancelada por segurança.")
    }
    val bytes = conexao.inputStream.use { it.readBytes() }
    // O index.pb vem gzipado; o index.min.json, nao.
    val gzipado = bytes.size > 2 &&
        bytes[0] == 0x1f.toByte() &&
        bytes[1] == 0x8b.toByte()
    return if (gzipado) {
        GZIPInputStream(ByteArrayInputStream(bytes)).use { it.readBytes() }
    } else {
        bytes
    }
}

/** Motivo curto e em português pra falha de leitura de uma loja. */
private fun motivoErroLeitura(e: Exception): String = when (e) {
    is java.net.UnknownHostException -> "sem internet ou endereço não existe"
    is java.net.SocketTimeoutException -> "demorou demais pra responder"
    is java.io.IOException -> e.message?.ifBlank { null } ?: "falha de leitura"
    else -> "formato do índice não reconhecido"
}

// Leitor minimo de protobuf, so pro indice das lojas de anime
// (index.pb, o formato do AniZen/Aniyomi). Campo desconhecido e
// pulado, entao loja com campo novo nao quebra a leitura.
private class LeitorProto(private val dados: ByteArray) {
    private var posicao = 0

    fun campos(): List<Pair<Int, Any>> {
        val lista = mutableListOf<Pair<Int, Any>>()
        while (posicao < dados.size) {
            val tag = varint()
            val numero = (tag shr 3).toInt()
            when ((tag and 7).toInt()) {
                0 -> lista += numero to varint()
                2 -> {
                    val tamanho = varint().toInt()
                    if (tamanho < 0 || posicao + tamanho > dados.size) {
                        throw java.io.IOException("formato do índice não reconhecido")
                    }
                    lista += numero to dados.copyOfRange(posicao, posicao + tamanho)
                    posicao += tamanho
                }
                5 -> {
                    pular(4)
                    lista += numero to ByteArray(0)
                }
                1 -> {
                    pular(8)
                    lista += numero to ByteArray(0)
                }
                else -> throw java.io.IOException("formato do índice não reconhecido")
            }
        }
        return lista
    }

    private fun pular(quantidade: Int) {
        if (posicao + quantidade > dados.size) {
            throw java.io.IOException("formato do índice não reconhecido")
        }
        posicao += quantidade
    }

    private fun varint(): Long {
        var resultado = 0L
        var deslocamento = 0
        while (true) {
            if (posicao >= dados.size || deslocamento > 63) {
                throw java.io.IOException("formato do índice não reconhecido")
            }
            val byte = dados[posicao].toInt() and 0xff
            posicao++
            resultado = resultado or ((byte and 0x7f).toLong() shl deslocamento)
            if (byte and 0x80 == 0) return resultado
            deslocamento += 7
        }
    }
}

private fun List<Pair<Int, Any>>.textoProto(campo: Int): String? {
    val valor = firstOrNull { it.first == campo }?.second as? ByteArray
    return valor?.toString(Charsets.UTF_8)?.ifBlank { null }
}

private fun List<Pair<Int, Any>>.numeroProto(campo: Int): Long? {
    return firstOrNull { it.first == campo }?.second as? Long
}

private fun List<Pair<Int, Any>>.listaProto(campo: Int): List<ByteArray> {
    return filter { it.first == campo }.mapNotNull { it.second as? ByteArray }
}

/** Indice lido: extensoes e a meta que veio junto, quando veio. */
private data class ResultadoIndice(
    val extensoes: List<ExtensaoAnime>,
    val meta: MetaRepositorio?,
)

private fun extensaoDoProto(
    bytes: ByteArray,
    repositorio: RepositorioAnime,
    meta: MetaRepositorio,
): ExtensaoAnime? {
    val campos = LeitorProto(bytes).campos()
    val pacote = campos.textoProto(2) ?: return null
    val recursos = campos.listaProto(3).firstOrNull()
        ?.let { LeitorProto(it).campos() }
    val apkUrl = recursos?.textoProto(1) ?: return null
    val fontes = campos.listaProto(9).map { LeitorProto(it).campos() }
    val idiomas = fontes.mapNotNull { it.textoProto(3) }.toSet()
    val aviso = campos.numeroProto(7)?.toInt() ?: 0
    return ExtensaoAnime(
        nome = campos.textoProto(1)?.removePrefix("Aniyomi: ")
            ?.ifBlank { null } ?: pacote,
        pacote = pacote,
        apk = apkUrl.substringAfterLast('/'),
        idioma = if (idiomas.size == 1) {
            idiomas.first()
        } else if (idiomas.isEmpty()) {
            idiomaDoPacote(pacote)
        } else {
            "all"
        },
        codigo = (campos.numeroProto(5) ?: 0L).toInt(),
        versao = campos.textoProto(6).orEmpty(),
        // Aviso de conteudo: 2 = MIXED, 3 = 18+. No index.min.json
        // os dois viram nsfw=1, entao aqui vale o mesmo.
        adulta = aviso >= 2,
        repositorio = meta.nome,
        seloRepositorio = meta.selo,
        apkUrl = apkUrl,
        iconeUrl = recursos?.textoProto(2)
            ?: (repositorio.baseUrl + "icon/" + pacote + ".png"),
        siteUrl = fontes.firstOrNull()?.textoProto(4),
        assinaturaRepositorio = meta.assinatura,
    )
}

private fun lerIndiceProto(
    bytes: ByteArray,
    repositorio: RepositorioAnime,
    metaBase: MetaRepositorio,
): ResultadoIndice {
    val campos = LeitorProto(bytes).campos()
    val nome = campos.textoProto(1)
    val contato = campos.listaProto(4).firstOrNull()
        ?.let { LeitorProto(it).campos() }
    val meta = if (nome != null) {
        MetaRepositorio(
            nome = nome,
            selo = seloDoRepositorio(nome, campos.textoProto(2)),
            site = contato?.textoProto(1) ?: metaBase.site,
            assinatura = campos.textoProto(3) ?: metaBase.assinatura,
        )
    } else {
        metaBase
    }
    val listaBytes = campos.listaProto(101).firstOrNull()
    val extensoes = if (listaBytes != null) {
        LeitorProto(listaBytes).campos().listaProto(1)
            .mapNotNull { extensaoDoProto(it, repositorio, meta) }
    } else {
        // Loja que aponta a lista pra outro endereco (campo 102).
        val listaUrl = campos.textoProto(102)
            ?: throw java.io.IOException("formato do índice não reconhecido")
        val lista = baixarBytes(listaUrl)
        val primeiro = lista.firstOrNull { it > 32 }?.toInt()?.toChar()
        if (primeiro == '[') {
            lerIndiceJson(lista.toString(Charsets.UTF_8), repositorio, meta)
        } else {
            LeitorProto(lista).campos().listaProto(1)
                .mapNotNull { extensaoDoProto(it, repositorio, meta) }
        }
    }
    return ResultadoIndice(extensoes, meta)
}

private fun lerIndiceJson(
    texto: String,
    repositorio: RepositorioAnime,
    meta: MetaRepositorio,
): List<ExtensaoAnime> {
    val raiz = JSONArray(texto)
    val extensoes = mutableListOf<ExtensaoAnime>()
    for (i in 0 until raiz.length()) {
        val item = raiz.optJSONObject(i) ?: continue
        val pacote = item.optString("pkg")
        val apk = item.optString("apk")
        if (pacote.isBlank() || apk.isBlank()) continue
        val site = item.optJSONArray("sources")
            ?.optJSONObject(0)
            ?.optString("baseUrl")
            ?.ifBlank { null }
        extensoes += ExtensaoAnime(
            nome = item.optString("name").removePrefix("Aniyomi: ").ifBlank { pacote },
            pacote = pacote,
            apk = apk.substringAfterLast('/'),
            idioma = item.optString("lang", "all"),
            codigo = item.optInt("code", 0),
            versao = item.optString("version"),
            adulta = item.optInt("nsfw", 0) == 1,
            repositorio = meta.nome,
            seloRepositorio = meta.selo,
            apkUrl = if (apk.startsWith("https://")) {
                apk
            } else {
                repositorio.baseUrl + "apk/" + apk
            },
            iconeUrl = repositorio.baseUrl + "icon/" + pacote + ".png",
            siteUrl = site,
            assinaturaRepositorio = meta.assinatura,
        )
    }
    return extensoes
}

private fun lerIndiceUrl(
    url: String,
    repositorio: RepositorioAnime,
    metaBase: MetaRepositorio,
    profundidade: Int = 0,
): ResultadoIndice {
    val bytes = baixarBytes(url)
    val primeiro = bytes.firstOrNull { it > 32 }?.toInt()?.toChar()
    return try {
        when (primeiro) {
            '[' -> ResultadoIndice(
                lerIndiceJson(bytes.toString(Charsets.UTF_8), repositorio, metaBase),
                metaBase,
            )
            '{' -> {
                // repo.json: meta da loja e o endereco do indice novo.
                val raiz = JSONObject(bytes.toString(Charsets.UTF_8))
                val metaJson = raiz.optJSONObject("meta")
                val nome = metaJson?.optString("name")?.ifBlank { null }
                    ?: metaBase.nome
                val meta = MetaRepositorio(
                    nome = nome,
                    selo = seloDoRepositorio(nome, metaJson?.optString("shortName")),
                    site = metaJson?.optString("website")?.ifBlank { null }
                        ?: metaBase.site,
                    assinatura = metaJson?.optString("signingKeyFingerprint")
                        ?.ifBlank { null } ?: metaBase.assinatura,
                )
                val indiceNovo = raiz.optString("index_v2").ifBlank { null }
                if (indiceNovo != null && profundidade < 2) {
                    lerIndiceUrl(indiceNovo, repositorio, meta, profundidade + 1)
                } else {
                    throw java.io.IOException("formato do índice não reconhecido")
                }
            }
            else -> lerIndiceProto(bytes, repositorio, metaBase)
        }
    } catch (e: java.io.IOException) {
        throw e
    } catch (e: Exception) {
        throw java.io.IOException("formato do índice não reconhecido")
    }
}

/**
 * Le o indice da loja no formato que ela tiver: tenta o endereco
 * cadastrado e, se ele falhar, o formato irmao ao lado
 * (index.pb <-> index.min.json). Loja cadastrada pelo backup do
 * AniZen vem com index.pb; cadastrada a mao, com index.min.json.
 */
private fun lerIndiceRepositorio(repositorio: RepositorioAnime): ResultadoIndice {
    val metaBase = lerMetaRepositorio(repositorio)
    val candidatos = mutableListOf(repositorio.indiceUrl)
    when {
        repositorio.indiceUrl.endsWith("index.pb") ->
            candidatos += repositorio.baseUrl + "index.min.json"
        repositorio.indiceUrl.endsWith("index.min.json") ->
            candidatos += repositorio.baseUrl + "index.pb"
    }
    val motivos = mutableListOf<String>()
    for (candidato in candidatos.distinct()) {
        try {
            val resultado = lerIndiceUrl(candidato, repositorio, metaBase)
            if (resultado.extensoes.isNotEmpty()) return resultado
            motivos += "índice vazio"
        } catch (e: Exception) {
            motivos += motivoErroLeitura(e)
        }
    }
    throw java.io.IOException(motivos.distinct().joinToString("; "))
}

private fun extensoesInstaladas(context: Context): Map<String, String> {
    val instaladas = mutableMapOf<String, String>()

    @Suppress("DEPRECATION")
    val pacotes = context.packageManager.getInstalledPackages(PackageManager.GET_CONFIGURATIONS)
    for (pacote in pacotes) {
        val ehAnime = pacote.reqFeatures.orEmpty().any { it.name == "tachiyomi.animeextension" }
        if (ehAnime) {
            instaladas[pacote.packageName] = pacote.versionName.orEmpty()
        }
    }
    return instaladas
}

/**
 * Assinaturas (SHA-256 do certificado) de cada extensao de anime
 * instalada, do mesmo jeito que o mangá calcula. E o que decide
 * de qual loja a atualizacao pode vir sem o Android recusar.
 */
private fun lerAssinaturasInstaladas(context: Context): Map<String, List<String>> {
    val resultado = mutableMapOf<String, List<String>>()
    val pm = context.packageManager

    @Suppress("DEPRECATION")
    val pacotes = pm.getInstalledPackages(PackageManager.GET_CONFIGURATIONS)
    for (pacote in pacotes) {
        val ehAnime = pacote.reqFeatures.orEmpty()
            .any { it.name == "tachiyomi.animeextension" }
        if (!ehAnime) continue
        try {
            @Suppress("DEPRECATION")
            val info = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                pm.getPackageInfo(
                    pacote.packageName,
                    PackageManager.GET_SIGNING_CERTIFICATES,
                )
            } else {
                pm.getPackageInfo(pacote.packageName, PackageManager.GET_SIGNATURES)
            }
            val assinaturas = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                val signingInfo = info.signingInfo
                when {
                    signingInfo == null -> null
                    signingInfo.hasMultipleSigners() ->
                        signingInfo.apkContentsSigners
                    else -> signingInfo.signingCertificateHistory
                }
            } else {
                @Suppress("DEPRECATION")
                info.signatures
            }
            resultado[pacote.packageName] = assinaturas.orEmpty().map { assinatura ->
                MessageDigest.getInstance("SHA-256")
                    .digest(assinatura.toByteArray())
                    .joinToString("") { byte -> "%02x".format(byte) }
            }
        } catch (e: Exception) {
            resultado[pacote.packageName] = emptyList()
        }
    }
    return resultado
}

/** Nome bonito da extensão instalada, pelo rótulo do app no Android. */
private fun nomeInstalado(context: Context, pacote: String): String {
    val rotulo = try {
        val info = context.packageManager.getApplicationInfo(pacote, 0)
        context.packageManager.getApplicationLabel(info).toString()
    } catch (e: Exception) {
        ""
    }
    val limpo = rotulo.removePrefix("Aniyomi: ").trim()
    if (limpo.isNotBlank() && limpo != pacote) return limpo
    // Sem rótulo utilizável: enfeita o último pedaço do pacote
    // (ex.: ...all.hentaitorrent vira Hentaitorrent), nunca o pacote inteiro.
    return pacote.substringAfterLast('.')
        .replaceFirstChar { it.uppercase() }
}

/** Idioma pelo próprio pacote (…animeextension.<idioma>.<nome>). */
// Aviso de conteudo da extensao instalada (metadata
// tachiyomix.contentWarning, o mesmo do manga): 1 = MIXED,
// 2 = NSFW/18+. E dele que sai o selo verde MIXED da referencia.
private fun avisoDoPacote(context: Context, pacote: String): Int {
    return try {
        val info = context.packageManager.getApplicationInfo(
            pacote,
            PackageManager.GET_META_DATA,
        )
        info.metaData?.getInt("tachiyomix.contentWarning", 0) ?: 0
    } catch (e: Exception) {
        0
    }
}

private fun idiomaDoPacote(pacote: String): String {
    val partes = pacote.split('.')
    val indice = partes.indexOf("animeextension")
    val idioma = if (indice >= 0) partes.getOrNull(indice + 1) else null
    return when (idioma) {
        null, "" -> "all"
        "pt" -> "pt-BR"
        else -> idioma
    }
}

private fun iconeInstalado(context: Context, pacote: String): Bitmap? {
    return try {
        val drawable = context.packageManager.getApplicationIcon(pacote)
        if (drawable is BitmapDrawable) {
            drawable.bitmap
        } else {
            val largura = drawable.intrinsicWidth.coerceAtLeast(96)
            val altura = drawable.intrinsicHeight.coerceAtLeast(96)
            val bitmap = Bitmap.createBitmap(largura, altura, Bitmap.Config.ARGB_8888)
            val canvas = Canvas(bitmap)
            drawable.setBounds(0, 0, canvas.width, canvas.height)
            drawable.draw(canvas)
            bitmap
        }
    } catch (e: Exception) {
        null
    }
}

private fun baixarEInstalar(context: Context, extensao: ExtensaoAnime) {
    require(extensao.apkUrl.startsWith("https://")) {
        "Este repositório não usa https, então não vou baixar a extensão dele."
    }
    val pasta = File(context.cacheDir, "anime-extensions").apply { mkdirs() }
    val arquivo = File(pasta, File(extensao.apk).name)
    val conexao = URL(extensao.apkUrl).openConnection() as HttpURLConnection
    conexao.connectTimeout = 15000
    conexao.readTimeout = 60000
    conexao.instanceFollowRedirects = true
    conexao.setRequestProperty("User-Agent", "INKVERSE")
    val codigo = conexao.responseCode
    if (codigo !in 200..299) {
        throw java.io.IOException(
            "O repositório respondeu HTTP " + codigo + " ao baixar " +
                extensao.nome + ". Tente de novo mais tarde.",
        )
    }
    if (conexao.url.protocol != "https") {
        throw java.io.IOException("O download saiu do https e foi cancelado por segurança.")
    }
    conexao.inputStream.use { entrada ->
        arquivo.outputStream().use { saida -> entrada.copyTo(saida) }
    }
    val uri = FileProvider.getUriForFile(context, context.packageName + ".provider", arquivo)
    val intent = Intent(Intent.ACTION_VIEW).apply {
        setDataAndType(uri, "application/vnd.android.package-archive")
        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
    context.startActivity(intent)
}

private fun abrirSite(context: Context, url: String) {
    try {
        context.startActivity(
            Intent(Intent.ACTION_VIEW, Uri.parse(url))
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
        )
    } catch (e: Exception) {
        // Sem navegador disponível: ignora.
    }
}

private fun copiarTexto(context: Context, texto: String) {
    val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as? ClipboardManager
    clipboard?.setPrimaryClip(ClipData.newPlainText("INKVERSE", texto))
}

/** Estado compartilhado entre as abas Fontes e Extensões de anime. */
class AnimeCatalogoState {
    var carregando by mutableStateOf(true)
    var erro by mutableStateOf<String?>(null)
    var extensoes by mutableStateOf<List<ExtensaoAnime>>(emptyList())
    var instaladas by mutableStateOf<Map<String, String>>(emptyMap())
    var assinaturasPorPacote by mutableStateOf<Map<String, List<String>>>(emptyMap())

    // Busca no topo igual ao manga: null = fechada.
    var busca by mutableStateOf<String?>(null)
    var buscaFontes by mutableStateOf<String?>(null)

    // INKVERSE (auditoria 62): busca da aba Migrar.
    var buscaMigrar by mutableStateOf<String?>(null)
    var filtroIdioma by mutableStateOf("todas")
    var mostrarAdultas by mutableStateOf(false)
    var soAdultasFontes by mutableStateOf(false)
    var baixando by mutableStateOf<Set<String>>(emptySet())
    var repositorios by mutableStateOf<List<RepositorioAnime>>(emptyList())
    var metas by mutableStateOf<Map<String, MetaRepositorio>>(emptyMap())
    var contagens by mutableStateOf<Map<String, Int>>(emptyMap())
    var ocultos by mutableStateOf<Set<String>>(emptySet())
    var fixadas by mutableStateOf<Set<String>>(emptySet())
    var ultimaFonteId by mutableStateOf<Long?>(null)
    var fontesDesativadas by mutableStateOf<Set<String>>(emptySet())
    var mostrarFiltroFontes by mutableStateOf(false)
    var mostrarFiltroExtensoes by mutableStateOf(false)
    var mostrarBuscaGlobal by mutableStateOf(false)

    // INKVERSE (auditoria 40): feed de buscas salvas.
    var mostrarFeed by mutableStateOf(false)

    // INKVERSE fase 2b: fontes de anime carregadas de verdade.
    var fontesCarregadas by mutableStateOf<List<FonteAnimeCarregada>>(emptyList())
    var errosFontes by mutableStateOf<List<ErroExtensaoAnime>>(emptyList())
    var carregandoFontes by mutableStateOf(false)
    var mostrarRepositorios by mutableStateOf(false)
    var adicionandoRepositorio by mutableStateOf(false)
    var mensagemRepositorio by mutableStateOf<String?>(null)
    var iniciou = false

    // INKVERSE (auditoria 51): evita conferir as instaladas
    // duas vezes ao mesmo tempo (voltar do instalador dispara
    // o aviso do Android e o retorno pra tela juntos).
    var recarregandoInstaladas = false

    fun atualizar(context: Context, escopo: CoroutineScope) {
        iniciou = true
        carregando = true
        erro = null
        repositorios = carregarRepositorios(context)
        fixadas = carregarFixadas(context)
        ultimaFonteId = AnimeFontes.ultimaFonte(context)
        fontesDesativadas = context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .getStringSet("fontes_desativadas", emptySet())
            .orEmpty()
            .toSet()
        ocultos = context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .getStringSet("repositorios_ocultos", emptySet())
            .orEmpty()
            .toSet()
        val cadastrados = repositorios
        val escondidos = ocultos
        // Fase 2b: instancia as fontes das extensoes instaladas.
        carregandoFontes = true
        escopo.launch {
            AnimeFontes.carregar(context, forcar = true)
            fontesCarregadas = AnimeFontes.fontes
            errosFontes = AnimeFontes.erros
            carregandoFontes = false
        }
        escopo.launch {
            val falhas = mutableListOf<String>()
            val contagem = mutableMapOf<String, Int>()
            val metasLidas = mutableMapOf<String, MetaRepositorio>()
            val todas = withContext(Dispatchers.IO) {
                val lista = mutableListOf<ExtensaoAnime>()
                for (repositorio in cadastrados) {
                    if (repositorio.indiceUrl in escondidos) {
                        metasLidas[repositorio.indiceUrl] =
                            lerMetaRepositorio(repositorio)
                        continue
                    }
                    try {
                        val resultado = lerIndiceRepositorio(repositorio)
                        val meta = resultado.meta
                            ?: lerMetaRepositorio(repositorio)
                        metasLidas[repositorio.indiceUrl] = meta
                        contagem[repositorio.indiceUrl] = resultado.extensoes.size
                        lista += resultado.extensoes
                    } catch (e: Exception) {
                        val meta = lerMetaRepositorio(repositorio)
                        metasLidas[repositorio.indiceUrl] = meta
                        falhas += meta.nome + " (" + motivoErroLeitura(e) + ")"
                    }
                }
                lista
            }
            metas = metasLidas
            contagens = contagem
            val instaladasLidas = withContext(Dispatchers.IO) {
                extensoesInstaladas(context)
            }
            instaladas = instaladasLidas
            val assinaturasLidas = withContext(Dispatchers.IO) {
                lerAssinaturasInstaladas(context)
            }
            assinaturasPorPacote = assinaturasLidas
            // A mesma extensão pode estar em mais de um repositório.
            // Se ela ja esta instalada, a versao oferecida e a da
            // loja com a MESMA assinatura da instalada (senao o
            // Android recusa a atualizacao por conflito de pacote);
            // versao maior so em outra loja vira aviso, nao download
            // quebrado. Sem instalada, fica a de maior versao.
            fun maiorVersao(versoes: List<ExtensaoAnime>): ExtensaoAnime {
                return versoes.maxWithOrNull { x, y ->
                    val porVersao = compararVersoes(x.versao, y.versao)
                    if (porVersao != 0) porVersao else x.codigo.compareTo(y.codigo)
                } ?: versoes.first()
            }
            extensoes = todas
                .groupBy { it.pacote }
                .values
                .map { versoes ->
                    val pacote = versoes.first().pacote
                    val assinaturas = assinaturasLidas[pacote].orEmpty()
                    val mesmaAssinatura = versoes.filter {
                        it.assinaturaRepositorio != null &&
                            it.assinaturaRepositorio in assinaturas
                    }
                    val escolhida = if (mesmaAssinatura.isNotEmpty()) {
                        maiorVersao(mesmaAssinatura)
                    } else {
                        maiorVersao(versoes)
                    }
                    val conflito = pacote in instaladasLidas &&
                        escolhida.assinaturaRepositorio != null &&
                        escolhida.assinaturaRepositorio !in assinaturas
                    escolhida.copy(conflitoAssinatura = conflito)
                }
                // Repositorios diferentes as vezes publicam a MESMA
                // extensao com pacotes diferentes (ex.: 4KHDHub no SB
                // e no Yu): na lista ela aparece uma vez so, a de
                // maior versao. Se uma delas ja esta instalada, fica
                // a instalada, pra atualizacao continuar no mesmo
                // pacote e nao instalar outra copia do lado.
                .groupBy { it.nome.trim().lowercase() + "|" + it.idioma }
                .values
                .map { iguais ->
                    val instaladasDoGrupo = iguais.filter {
                        it.pacote in instaladasLidas
                    }
                    if (instaladasDoGrupo.isNotEmpty()) {
                        maiorVersao(instaladasDoGrupo)
                    } else {
                        maiorVersao(iguais)
                    }
                }
                .sortedWith(
                    compareBy<ExtensaoAnime> { prioridadeIdioma(it.idioma) }
                        .thenBy { it.nome.lowercase() },
                )
            if (falhas.isNotEmpty()) {
                erro = "Não consegui ler: " + falhas.joinToString("; ") +
                    ". Confira a internet e toque em Atualizar."
            }
            carregando = false
        }
    }

    // INKVERSE (auditoria 51): extensao recem-instalada nao
    // aparecia em Instalada nem em Fontes. Causa: a lista de
    // instaladas so era lida no primeiro atualizar() e nada
    // recarregava ao voltar do instalador do Android; ela so
    // surgia depois, ao reiniciar o app ou tocar em Atualizar.
    // Agora, ao voltar pra tela ou ao Android avisar que um
    // pacote foi instalado/removido/atualizado, confere de
    // novo: se mudou, recarrega catalogo e fontes na hora.
    fun recarregarInstaladas(
        context: Context,
        escopo: CoroutineScope,
        forcar: Boolean = false,
    ) {
        if (!iniciou || carregando || recarregandoInstaladas) return
        recarregandoInstaladas = true
        escopo.launch {
            try {
                val lidas = withContext(Dispatchers.IO) {
                    extensoesInstaladas(context)
                }
                if (forcar || lidas != instaladas) {
                    atualizar(context, escopo)
                }
            } catch (e: Exception) {
                // Conferir as instaladas nunca derruba a tela;
                // o botao Atualizar continua valendo.
            } finally {
                recarregandoInstaladas = false
            }
        }
    }

    fun instalar(context: Context, escopo: CoroutineScope, extensao: ExtensaoAnime) {
        if (extensao.conflitoAssinatura) {
            erro = extensao.nome + ": a versão nova está em outra loja, com " +
                "assinatura diferente da instalada. O Android não aceita " +
                "atualizar por cima; desinstale a extensão antes e instale " +
                "de novo pela loja."
            return
        }
        baixando = baixando + extensao.pacote
        escopo.launch {
            try {
                withContext(Dispatchers.IO) { baixarEInstalar(context, extensao) }
            } catch (e: Exception) {
                erro = e.message?.takeIf { it.isNotBlank() }
                    ?: "Falha ao baixar " + extensao.nome + ". Tente de novo."
            }
            baixando = baixando - extensao.pacote
        }
    }

    fun alternarFixada(context: Context, pacote: String) {
        fixadas = if (pacote in fixadas) fixadas - pacote else fixadas + pacote
        salvarFixadas(context, fixadas)
    }

    fun alternarFonteDesativada(context: Context, chave: String) {
        fontesDesativadas = if (chave in fontesDesativadas) {
            fontesDesativadas - chave
        } else {
            fontesDesativadas + chave
        }
        salvarFontesDesativadas(context)
    }

    fun definirGrupoFontes(context: Context, chaves: List<String>, ativar: Boolean) {
        fontesDesativadas = if (ativar) {
            fontesDesativadas - chaves.toSet()
        } else {
            fontesDesativadas + chaves
        }
        salvarFontesDesativadas(context)
    }

    private fun salvarFontesDesativadas(context: Context) {
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putStringSet("fontes_desativadas", fontesDesativadas)
            .apply()
    }

    fun alternarOculto(context: Context, escopo: CoroutineScope, repositorio: RepositorioAnime) {
        ocultos = if (repositorio.indiceUrl in ocultos) {
            ocultos - repositorio.indiceUrl
        } else {
            ocultos + repositorio.indiceUrl
        }
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putStringSet("repositorios_ocultos", ocultos)
            .apply()
        atualizar(context, escopo)
    }

    /** Valida lendo o índice antes de salvar, igual ao mangá. */
    fun adicionarRepositorio(
        context: Context,
        escopo: CoroutineScope,
        entrada: String,
        aoCadastrar: () -> Unit = {},
    ) {
        val indiceUrl = normalizarUrlIndice(entrada)
        if (!indiceUrl.startsWith("https://")) {
            mensagemRepositorio = "Endereço inválido. Use o endereço https do " +
                "índice do repositório, terminando em index.pb ou " +
                "index.min.json. Repositório sem https não é aceito por " +
                "segurança."
            return
        }
        if (repositorios.any { it.indiceUrl == indiceUrl }) {
            mensagemRepositorio = "Esse repositório já está cadastrado."
            return
        }
        adicionandoRepositorio = true
        mensagemRepositorio = null
        escopo.launch {
            val resultado: Result<Pair<RepositorioAnime, Int>> = withContext(Dispatchers.IO) {
                try {
                    val candidato = RepositorioAnime(
                        nome = nomeDoRepositorio(indiceUrl),
                        indiceUrl = indiceUrl,
                    )
                    val resultado = lerIndiceRepositorio(candidato)
                    val meta = resultado.meta ?: lerMetaRepositorio(candidato)
                    val lidas = resultado.extensoes
                    val deAnime = lidas.count { it.pacote.contains("animeextension") }
                    when {
                        lidas.isEmpty() -> Result.failure(
                            IllegalStateException(
                                "O índice está vazio ou não é um índice de extensões.",
                            ),
                        )
                        deAnime == 0 -> Result.failure(
                            IllegalStateException(
                                "Isso não parece um índice de extensões de anime. " +
                                    "Confira se copiou o endereço certo.",
                            ),
                        )
                        else -> Result.success(
                            candidato.copy(nome = meta.nome) to lidas.size,
                        )
                    }
                } catch (e: Exception) {
                    Result.failure(
                        IllegalStateException(
                            "Não consegui ler esse endereço (" +
                                motivoErroLeitura(e) + "). Confira se ele " +
                                "termina em index.pb ou index.min.json e se " +
                                "a internet está funcionando.",
                        ),
                    )
                }
            }
            adicionandoRepositorio = false
            resultado
                .onSuccess { (repositorio, quantidade) ->
                    repositorios = repositorios + repositorio
                    salvarRepositorios(context, repositorios)
                    mensagemRepositorio = "Repositório " + repositorio.nome +
                        " cadastrado, com " + quantidade.toString() + " extensões."
                    aoCadastrar()
                    atualizar(context, escopo)
                }
                .onFailure { falha ->
                    mensagemRepositorio = falha.message
                }
        }
    }

    fun removerRepositorio(context: Context, escopo: CoroutineScope, repositorio: RepositorioAnime) {
        repositorios = repositorios.filter { it.indiceUrl != repositorio.indiceUrl }
        salvarRepositorios(context, repositorios)
        mensagemRepositorio = "Repositório " + repositorio.nome + " removido."
        atualizar(context, escopo)
    }
}

@Composable
fun animeSourcesTab(estado: AnimeCatalogoState): TabContent {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    return TabContent(
        titleRes = MR.strings.label_sources,
        searchEnabled = true,
        actions = listOf(
            // INKVERSE (auditoria 40): feed de buscas salvas
            // no topo de Fontes, ao lado da busca global. No
            // AniZen o Feed e aba propria; aqui fica neste
            // icone pra nao mexer na barra unica Mangas|Animes
            // nem nas abas Fontes/Extensoes.
            AppBar.Action(
                title = "Feed de buscas salvas",
                icon = MaterialSymbols.Rounded.Newspaper,
                onClick = { estado.mostrarFeed = true },
            ),
            AppBar.Action(
                title = stringResource(MR.strings.action_global_search),
                icon = MaterialSymbols.Rounded.TravelExplore,
                onClick = { estado.mostrarBuscaGlobal = true },
            ),
            AppBar.Action(
                title = stringResource(MR.strings.action_filter),
                icon = MaterialSymbols.Rounded.FilterList,
                onClick = { estado.mostrarFiltroFontes = true },
            ),
            AppBar.OverflowAction(
                title = if (estado.soAdultasFontes) {
                    "Mostrar todas as fontes"
                } else {
                    "Mostrar só 18+"
                },
                onClick = { estado.soAdultasFontes = !estado.soAdultasFontes },
            ),
            AppBar.OverflowAction(
                title = "Atualizar",
                onClick = { estado.atualizar(context, escopo) },
            ),
        ),
        content = { contentPadding, _ ->
            AnimeFontesContent(estado = estado, contentPadding = contentPadding)
        },
    )
}

@Composable
fun animeExtensionsTab(estado: AnimeCatalogoState): TabContent {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    return TabContent(
        titleRes = MR.strings.label_extensions,
        searchEnabled = true,
        actions = listOf(
            AppBar.OverflowAction(
                title = stringResource(MR.strings.action_filter),
                onClick = { estado.mostrarFiltroExtensoes = true },
            ),
            AppBar.OverflowAction(
                title = stringResource(MR.strings.extensionStores),
                onClick = { estado.mostrarRepositorios = true },
            ),
            AppBar.OverflowAction(
                title = if (estado.mostrarAdultas) {
                    "Ocultar extensões 18+"
                } else {
                    "Mostrar extensões 18+"
                },
                onClick = { estado.mostrarAdultas = !estado.mostrarAdultas },
            ),
            AppBar.OverflowAction(
                title = "Atualizar",
                onClick = { estado.atualizar(context, escopo) },
            ),
        ),
        content = { contentPadding, _ ->
            AnimeExtensoesContent(estado = estado, contentPadding = contentPadding)
        },
    )
}

// INKVERSE (auditoria 62): aba Migrar no Navegar ->
// Animes, igual ao print de referencia (Fontes |
// Extensoes | Migrar) e ao lado manga. Lista as fontes
// com animes na biblioteca, contagem direto no banco,
// selo com a contagem e aviso quando a fonte nao esta
// instalada. Tocar numa fonte lista os animes dela e
// abre o mesmo fluxo de migracao dos detalhes.
@Composable
fun animeMigrateTab(estado: AnimeCatalogoState): TabContent {
    return TabContent(
        titleRes = MR.strings.label_migration,
        searchEnabled = true,
        content = { contentPadding, _ ->
            AnimeMigrarContent(estado = estado, contentPadding = contentPadding)
        },
    )
}

@Composable
private fun AnimeMigrarContent(
    estado: AnimeCatalogoState,
    contentPadding: PaddingValues,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val navigator = LocalNavigator.current
    var carregando by remember { mutableStateOf(true) }
    var contagens by remember {
        mutableStateOf<Map<Long, Long>>(emptyMap())
    }
    var ordenacao by remember { mutableStateOf(0) }
    // INKVERSE (auditoria 69): fonte escolhida pelo
    // id + nome, pra fonte nao instalada tambem abrir
    // a lista dos animes salvos dela.
    var fonteEscolhida by remember {
        mutableStateOf<Pair<Long, String>?>(null)
    }
    var animes by remember { mutableStateOf<List<AnimeSalvo>>(emptyList()) }
    var carregandoAnimes by remember { mutableStateOf(false) }
    var erroAnimes by remember { mutableStateOf(false) }
    var buscaAnime by remember { mutableStateOf("") }
    var escolhido by remember { mutableStateOf<AnimeSalvo?>(null) }

    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
        try {
            contagens = withContext(Dispatchers.IO) {
                AnimeBanco.contagemBibliotecaPorFonte(context)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            contagens = emptyMap()
        }
        carregando = false
    }
    ObservarInstalacoesAnime(estado)

    val busca = estado.buscaMigrar.orEmpty()
    val linhas = contagens.entries
        .filter { it.value > 0 }
        .map { (fonteId, total) ->
            val carregada = estado.fontesCarregadas
                .firstOrNull { it.id == fonteId }
            Triple(fonteId, total, carregada)
        }
        .filter { (_, _, carregada) ->
            busca.isBlank() ||
                (carregada?.nome ?: "Fonte não instalada")
                    .contains(busca, ignoreCase = true)
        }
        .let { lista ->
            when (ordenacao) {
                1 -> lista.sortedBy {
                    (it.third?.nome ?: "Fonte não instalada")
                        .lowercase()
                }
                else -> lista.sortedByDescending { it.second }
            }
        }

    Column(modifier = Modifier.fillMaxSize()) {
        Text(
            text = "Selecione uma fonte da qual migrar",
            style = MaterialTheme.typography.titleMedium,
            modifier = Modifier.padding(
                horizontal = 16.dp,
                vertical = 12.dp,
            ),
        )
        Row(
            modifier = Modifier.padding(horizontal = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            FilterChip(
                selected = ordenacao == 0,
                onClick = { ordenacao = 0 },
                label = { Text("Mais animes") },
            )
            FilterChip(
                selected = ordenacao == 1,
                onClick = { ordenacao = 1 },
                label = { Text("Nome (A-Z)") },
            )
        }
        Spacer(Modifier.height(8.dp))
        when {
            carregando || estado.carregandoFontes -> {
                Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = Alignment.Center,
                ) {
                    CircularProgressIndicator()
                }
            }
            linhas.isEmpty() -> {
                Text(
                    text = "Nenhuma fonte com animes na " +
                        "biblioteca ainda. Salve animes na " +
                        "biblioteca pra poder migrar.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 16.dp),
                )
            }
            else -> {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(
                        bottom = contentPadding
                            .calculateBottomPadding() + 16.dp,
                    ),
                ) {
                    items(linhas, key = { it.first }) { linha ->
                        val fonteId = linha.first
                        val total = linha.second
                        val carregada = linha.third
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    fonteEscolhida = fonteId to
                                        (
                                            carregada?.nome
                                                ?: "Fonte não instalada"
                                            )
                                    buscaAnime = ""
                                    animes = emptyList()
                                    erroAnimes = false
                                    carregandoAnimes = true
                                    escopo.launch {
                                        try {
                                            animes = withContext(
                                                Dispatchers.IO,
                                            ) {
                                                AnimeBanco
                                                    .bibliotecaDaFonte(
                                                        context,
                                                        fonteId,
                                                    )
                                            }
                                        } catch (
                                            e: CancellationException,
                                        ) {
                                            throw e
                                        } catch (e: Exception) {
                                            animes = emptyList()
                                            erroAnimes = true
                                        }
                                        carregandoAnimes = false
                                    }
                                }
                                .padding(
                                    horizontal = 16.dp,
                                    vertical = 8.dp,
                                ),
                        ) {
                            IconeExtensao(
                                nome = carregada?.nome ?: "?",
                                iconeUrl = null,
                                pacoteInstalado = carregada?.pacote,
                            )
                            Column(
                                modifier = Modifier
                                    .padding(horizontal = 16.dp)
                                    .weight(1f),
                            ) {
                                Text(
                                    text = carregada?.nome
                                        ?: "Fonte não instalada",
                                    style = MaterialTheme.typography
                                        .bodyMedium,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                                Text(
                                    text = if (carregada != null) {
                                        rotuloIdioma(carregada.idioma)
                                    } else {
                                        "Toque pra ver e migrar " +
                                            "estes animes"
                                    },
                                    style = MaterialTheme.typography
                                        .bodySmall,
                                    color = MaterialTheme.colorScheme
                                        .onSurfaceVariant,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                            }
                            Surface(
                                shape = RoundedCornerShape(50),
                                color = MaterialTheme.colorScheme
                                    .primaryContainer,
                            ) {
                                Text(
                                    text = total.toString(),
                                    style = MaterialTheme.typography
                                        .labelMedium,
                                    fontWeight = FontWeight.Bold,
                                    color = MaterialTheme.colorScheme
                                        .onPrimaryContainer,
                                    modifier = Modifier.padding(
                                        horizontal = 10.dp,
                                        vertical = 4.dp,
                                    ),
                                )
                            }
                        }
                    }
                }
            }
        }
    }

    fonteEscolhida?.let { fonte ->
        val visiveis = if (buscaAnime.isBlank()) {
            animes
        } else {
            animes.filter {
                it.titulo.contains(buscaAnime, ignoreCase = true)
            }
        }
        AlertDialog(
            onDismissRequest = { fonteEscolhida = null },
            title = { Text("Migrar de " + fonte.second) },
            text = {
                Column {
                    when {
                        carregandoAnimes -> {
                            Row(
                                verticalAlignment =
                                Alignment.CenterVertically,
                            ) {
                                CircularProgressIndicator(
                                    modifier = Modifier.size(20.dp),
                                )
                                Spacer(Modifier.width(12.dp))
                                Text("Lendo sua biblioteca...")
                            }
                        }
                        erroAnimes -> {
                            Text(
                                text = "Não consegui ler os " +
                                    "animes desta fonte. Feche " +
                                    "e tente de novo.",
                            )
                        }
                        animes.isEmpty() -> {
                            Text(
                                text = "Nenhum anime da biblioteca " +
                                    "esta nesta fonte.",
                            )
                        }
                        else -> {
                            Text(
                                text = animes.size.toString() +
                                    " anime(s) na biblioteca " +
                                    "nesta fonte. Toque no anime " +
                                    "pra migrar pra outra fonte, " +
                                    "ou no i pra ver os detalhes " +
                                    "salvos.",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                            Spacer(Modifier.height(8.dp))
                            OutlinedTextField(
                                value = buscaAnime,
                                onValueChange = { buscaAnime = it },
                                label = { Text("Buscar pelo titulo") },
                                singleLine = true,
                                modifier = Modifier.fillMaxWidth(),
                            )
                            Spacer(Modifier.height(8.dp))
                            LazyColumn(
                                modifier = Modifier.height(320.dp),
                            ) {
                                items(
                                    visiveis.take(200),
                                    key = { it.id },
                                ) { anime ->
                                    Row(
                                        verticalAlignment =
                                        Alignment.CenterVertically,
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .clickable {
                                                escolhido = anime
                                                fonteEscolhida = null
                                            }
                                            .padding(vertical = 6.dp),
                                    ) {
                                        Box(
                                            modifier = Modifier
                                                .width(42.dp)
                                                .height(60.dp)
                                                .clip(
                                                    RoundedCornerShape(
                                                        6.dp,
                                                    ),
                                                )
                                                .background(
                                                    MaterialTheme
                                                        .colorScheme
                                                        .surfaceVariant,
                                                ),
                                        ) {
                                            if (!anime.capa
                                                    .isNullOrBlank()
                                            ) {
                                                AsyncImage(
                                                    model = anime.capa,
                                                    contentDescription =
                                                    null,
                                                    contentScale =
                                                    ContentScale.Crop,
                                                    modifier = Modifier
                                                        .fillMaxSize(),
                                                )
                                            }
                                        }
                                        Spacer(Modifier.width(12.dp))
                                        Text(
                                            text = anime.titulo,
                                            style = MaterialTheme
                                                .typography.bodyMedium,
                                            maxLines = 2,
                                            overflow = TextOverflow.Ellipsis,
                                            modifier = Modifier.weight(1f),
                                        )
                                        IconButton(
                                            onClick = {
                                                fonteEscolhida = null
                                                navigator.push(
                                                    AnimeDetailsRoute(
                                                        anime.fonteId,
                                                        anime.url,
                                                    ),
                                                )
                                            },
                                        ) {
                                            Icon(
                                                imageVector =
                                                MaterialSymbols.Rounded
                                                    .Info,
                                                contentDescription =
                                                "Ver detalhes salvos",
                                            )
                                        }
                                    }
                                }
                            }
                            if (visiveis.size > 200) {
                                Text(
                                    text = "Mostrando os primeiros " +
                                        "200. Use a busca pra achar " +
                                        "o anime.",
                                    style = MaterialTheme.typography
                                        .bodySmall,
                                    color = MaterialTheme.colorScheme
                                        .onSurfaceVariant,
                                )
                            }
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { fonteEscolhida = null }) {
                    Text("Fechar")
                }
            },
        )
    }
    escolhido?.let { anime ->
        DialogoMigracaoAnime(
            fonteAtualId = anime.fonteId,
            fonteAtualNome = estado.fontesCarregadas
                .firstOrNull { it.id == anime.fonteId }?.nome
                ?: "Fonte não instalada",
            animeAtual = SAnime.create().apply {
                url = anime.url
                title = anime.titulo
                thumbnail_url = anime.capa
            },
            animeAtualId = anime.id,
            onFechar = { escolhido = null },
            onConcluido = { _, _ ->
                contagens = contagens.mapValues { (id, total) ->
                    if (id == anime.fonteId && total > 0) {
                        total - 1
                    } else {
                        total
                    }
                }
            },
            onAbrirDestino = { fonteDestinoId, urlDestino ->
                escolhido = null
                navigator.push(
                    AnimeDetailsRoute(fonteDestinoId, urlDestino),
                )
            },
        )
    }
}

/** Fonte instalada já resolvida pra exibição (nome, idioma, ícone). */
private data class FonteAnime(
    val pacote: String,
    val nome: String,
    val idioma: String,
    val adulta: Boolean,
    val iconeUrl: String?,
    // Fase 2b: id da fonte carregada (null = extensao com erro).
    val fonteId: Long? = null,
    val erro: String? = null,
    // Site da fonte no catalogo, pra tela de configuracoes
    // do INKVERSE (auditoria 54).
    val siteUrl: String? = null,
    // Selo da referencia: "MIXED" (verde) ou "18+" (vermelho).
    val aviso: String? = null,
    val suportaRecentes: Boolean = true,
    // Nome da extensao, quando difere do nome da fonte
    // (subtitulo "Multiplos - Nyaa (Torrent) MIXED").
    val nomeExtensao: String? = null,
) {
    val chave: String get() = pacote + "|" + (fonteId?.toString() ?: nome)
    val chaveFixada: String get() = fonteId?.let { "fonte:" + it } ?: pacote
}

// INKVERSE (auditoria 51): observa instalacao/remocao de
// extensao e o retorno pra tela (voltar do instalador do
// Android), pra fonte nova aparecer em Instalada e em
// Fontes sem reiniciar o app.
@Composable
private fun ObservarInstalacoesAnime(estado: AnimeCatalogoState) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        estado.recarregarInstaladas(context, escopo)
    }
    DisposableEffect(context, estado) {
        val receptor = object : BroadcastReceiver() {
            override fun onReceive(ctx: Context?, intent: Intent?) {
                estado.recarregarInstaladas(
                    context,
                    escopo,
                    forcar = true,
                )
            }
        }
        val filtro = IntentFilter().apply {
            addAction(Intent.ACTION_PACKAGE_ADDED)
            addAction(Intent.ACTION_PACKAGE_REMOVED)
            addAction(Intent.ACTION_PACKAGE_REPLACED)
            addDataScheme("package")
        }
        runCatching { context.registerReceiver(receptor, filtro) }
        onDispose {
            runCatching { context.unregisterReceiver(receptor) }
        }
    }
}

@Composable
private fun AnimeFontesContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val navigator = LocalNavigator.current

    // Fase 2b: tocar numa fonte abre a fonte; extensao com erro tenta
    // carregar de novo.
    fun abrirFonte(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            if (!modoAnonimoAtivo(context)) estado.ultimaFonteId = id
            AnimeFontes.registrarUltimaFonte(context, id)
            navigator.push(AnimeSourceRoute(id))
        } else {
            estado.atualizar(context, escopo)
        }
    }

    fun abrirFonteRecentes(fonte: FonteAnime) {
        val id = fonte.fonteId
        if (id != null) {
            if (!modoAnonimoAtivo(context)) estado.ultimaFonteId = id
            AnimeFontes.registrarUltimaFonte(context, id)
            navigator.push(AnimeSourceRoute(id, recentes = true))
        } else {
            estado.atualizar(context, escopo)
        }
    }

    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
    }
    ObservarInstalacoesAnime(estado)

    // Fase 2b: fontes carregadas de verdade (nome/idioma da propria
    // fonte) + extensoes que falharam, com o motivo.
    val fontes = remember(
        estado.fontesCarregadas,
        estado.errosFontes,
        estado.extensoes,
        estado.instaladas,
        estado.carregandoFontes,
    ) {
        val carregadas = estado.fontesCarregadas.map { carregada ->
            val doCatalogo = estado.extensoes.firstOrNull { it.pacote == carregada.pacote }
            FonteAnime(
                pacote = carregada.pacote,
                nome = carregada.nome,
                idioma = carregada.idioma,
                adulta = carregada.adulta || (doCatalogo?.adulta ?: false),
                iconeUrl = doCatalogo?.iconeUrl,
                fonteId = carregada.id,
                siteUrl = doCatalogo?.siteUrl,
                aviso = when {
                    carregada.adulta || (doCatalogo?.adulta ?: false) -> "18+"
                    avisoDoPacote(context, carregada.pacote) == 1 -> "MIXED"
                    else -> null
                },
                suportaRecentes = carregada.suportaRecentes,
                nomeExtensao = doCatalogo?.nome?.takeIf { it != carregada.nome },
            )
        }
        val comErro = estado.errosFontes.map { falha ->
            val doCatalogo = estado.extensoes.firstOrNull { it.pacote == falha.pacote }
            FonteAnime(
                pacote = falha.pacote,
                nome = doCatalogo?.nome ?: falha.nome,
                idioma = doCatalogo?.idioma ?: idiomaDoPacote(falha.pacote),
                adulta = doCatalogo?.adulta ?: false,
                iconeUrl = doCatalogo?.iconeUrl,
                siteUrl = doCatalogo?.siteUrl,
                erro = falha.motivo,
                aviso = when {
                    doCatalogo?.adulta ?: false -> "18+"
                    avisoDoPacote(context, falha.pacote) == 1 -> "MIXED"
                    else -> null
                },
                suportaRecentes = false,
            )
        }
        // Nenhuma instalada some: se ela nao esta entre as
        // carregadas nem entre as com erro (loja que nao leu,
        // carregamento que falhou no meio), ela aparece com o
        // aviso em vez de sumir da lista, que era o erro do AniZen.
        val representados = (
            carregadas.map { it.pacote } +
                comErro.map { it.pacote }
            ).toSet()
        val naoCarregadas = if (estado.carregandoFontes) {
            emptyList()
        } else {
            estado.instaladas.keys
                .filter { it !in representados }
                .map { pacote ->
                    val aviso = avisoDoPacote(context, pacote)
                    FonteAnime(
                        pacote = pacote,
                        nome = nomeInstalado(context, pacote),
                        idioma = idiomaDoPacote(pacote),
                        adulta = aviso == 2,
                        iconeUrl = null,
                        erro = "Instalada, mas não carregou.",
                        aviso = when (aviso) {
                            2 -> "18+"
                            1 -> "MIXED"
                            else -> null
                        },
                        suportaRecentes = false,
                    )
                }
        }
        (carregadas + comErro + naoCarregadas).sortedBy { it.nome.lowercase() }
    }
    val visiveis = fontes.filter { fonte ->
        fonte.chaveFixada !in estado.fontesDesativadas &&
            (!estado.soAdultasFontes || fonte.adulta) &&
            (
                estado.buscaFontes.isNullOrBlank() ||
                    fonte.nome.contains(estado.buscaFontes.orEmpty(), ignoreCase = true)
                )
    }
    // Ultima utilizada (igual ao manga): secao no topo com a
    // fonte aberta por ultimo, sem tirar ela do lugar dela na
    // lista (fixadas/idioma continuam mostrando a mesma fonte).
    val ultimaUtilizada = visiveis.firstOrNull {
        it.fonteId != null && it.fonteId == estado.ultimaFonteId
    }
    // Pin por id da fonte; pin antigo por pacote continua valendo.
    val fixadas = visiveis.filter {
        it.chaveFixada in estado.fixadas || it.pacote in estado.fixadas
    }
    val demais = visiveis.filter {
        it.chaveFixada !in estado.fixadas && it.pacote !in estado.fixadas
    }
        .groupBy { it.idioma }
        .entries
        .sortedBy { prioridadeIdioma(it.key) }

    if (estado.mostrarFiltroFontes) {
        FiltroFontesAnimeContent(
            estado = estado,
            fontes = fontes,
            contentPadding = contentPadding,
        )
        return
    }

    if (estado.mostrarFeed) {
        AnimeFeedContent(
            estado = estado,
            contentPadding = contentPadding,
        )
        return
    }

    if (estado.mostrarBuscaGlobal) {
        AnimeBuscaGlobalContent(
            estado = estado,
            contentPadding = contentPadding,
        )
        return
    }

    Column(modifier = Modifier.fillMaxSize()) {
        if (estado.carregandoFontes) {
            Text(
                text = "Carregando fontes instaladas...",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
        }
        estado.erro?.let { erro ->
            Text(
                text = erro,
                color = MaterialTheme.colorScheme.error,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
        }
        val ocultasPeloFiltro = fontes.count {
            it.chaveFixada in estado.fontesDesativadas
        }
        if (ocultasPeloFiltro > 0) {
            Text(
                text = ocultasPeloFiltro.toString() +
                    " fonte(s) oculta(s) pelo filtro de fontes. " +
                    "Toque no funil aqui em cima para mostrar.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
        }
        when {
            estado.carregando -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            fontes.isEmpty() -> {
                Text(
                    text = "Nenhuma fonte de anime instalada ainda. " +
                        "Instale uma na aba Extensões, aqui do lado.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
                )
            }
            visiveis.isEmpty() -> {
                Text(
                    text = "Nenhuma fonte encontrada com esse filtro.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
                )
            }
            else -> {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(
                        top = 8.dp,
                        bottom = contentPadding.calculateBottomPadding() + 16.dp,
                    ),
                ) {
                    if (ultimaUtilizada != null) {
                        item(key = "secao-ultima-utilizada") {
                            TituloSecao("Última utilizada")
                        }
                        item(key = "ultima|" + ultimaUtilizada.chave) {
                            ItemFonteAnime(
                                fonte = ultimaUtilizada,
                                fixada = ultimaUtilizada.chaveFixada in
                                    estado.fixadas ||
                                    ultimaUtilizada.pacote in estado.fixadas,
                                onFixar = {
                                    estado.alternarFixada(
                                        context,
                                        ultimaUtilizada.chaveFixada,
                                    )
                                },
                                onClick = { abrirFonte(ultimaUtilizada) },
                                onRecentes = {
                                    abrirFonteRecentes(ultimaUtilizada)
                                },
                            )
                        }
                    }
                    if (fixadas.isNotEmpty()) {
                        item(key = "secao-fixadas") { TituloSecao("Fixadas") }
                        items(fixadas, key = { it.chave }) { fonte ->
                            ItemFonteAnime(
                                fonte = fonte,
                                fixada = true,
                                onFixar = {
                                    estado.alternarFixada(context, fonte.chaveFixada)
                                },
                                onClick = { abrirFonte(fonte) },
                                onRecentes = { abrirFonteRecentes(fonte) },
                            )
                        }
                    }
                    for ((idioma, doIdioma) in demais) {
                        item(key = "secao-" + idioma) {
                            TituloSecao(rotuloIdioma(idioma))
                        }
                        items(doIdioma, key = { it.chave }) { fonte ->
                            ItemFonteAnime(
                                fonte = fonte,
                                fixada = false,
                                onFixar = {
                                    estado.alternarFixada(context, fonte.chaveFixada)
                                },
                                onClick = { abrirFonte(fonte) },
                                onRecentes = { abrirFonteRecentes(fonte) },
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun ItemFonteAnime(
    fonte: FonteAnime,
    fixada: Boolean,
    onFixar: () -> Unit,
    onClick: () -> Unit = {},
    onRecentes: () -> Unit = {},
) {
    val navigator = LocalNavigator.current
    // Linha plana igual as fontes de manga: sem cartao em volta,
    // icone quadrado arredondado, nome e idioma, Recentes e pin.
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick)
            .padding(horizontal = 16.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        IconeExtensao(
            nome = fonte.nome,
            iconeUrl = fonte.iconeUrl,
            pacoteInstalado = fonte.pacote,
        )
        Column(
            modifier = Modifier
                .padding(horizontal = 16.dp)
                .weight(1f),
        ) {
            Text(
                text = fonte.nome,
                style = MaterialTheme.typography.bodyMedium,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            // Subtitulo numa linha so: o texto encolhe com
            // reticencias e o selo nunca quebra na vertical
            // (era o cartao "Nyaa Sukebein" quebrado).
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = rotuloIdioma(fonte.idioma) +
                        (fonte.nomeExtensao?.let { " \u2022 " + it } ?: ""),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.weight(1f, fill = false),
                )
                fonte.aviso?.let { aviso ->
                    Spacer(Modifier.width(6.dp))
                    Text(
                        text = aviso,
                        style = MaterialTheme.typography.bodySmall,
                        fontWeight = FontWeight.Bold,
                        color = if (aviso == "MIXED") {
                            Color(0xFF8FE388)
                        } else {
                            MaterialTheme.colorScheme.error
                        },
                        maxLines = 1,
                        softWrap = false,
                    )
                }
            }
            if (fonte.erro != null) {
                Text(
                    text = fonte.erro + " Toque para tentar de novo.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.error,
                )
            }
        }
        if (fonte.erro == null && fonte.suportaRecentes) {
            TextButton(onClick = onRecentes) {
                Text(
                    text = "Recentes",
                    color = MaterialTheme.colorScheme.primary,
                )
            }
        }
        // INKVERSE (auditoria 54): engrenagem em toda fonte
        // instalada, tenha ela configuracoes proprias ou nao.
        IconButton(
            onClick = {
                navigator.push(
                    AnimeSourcePreferencesRoute(
                        sourceId = fonte.fonteId ?: 0L,
                        pacote = fonte.pacote,
                        nome = fonte.nome,
                        siteUrl = fonte.siteUrl,
                    ),
                )
            },
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Settings,
                contentDescription = "Configurações da fonte",
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        IconButton(onClick = onFixar) {
            Icon(
                imageVector = if (fixada) {
                    MaterialSymbols.RoundedFilled.Keep
                } else {
                    MaterialSymbols.Rounded.Keep
                },
                contentDescription = if (fixada) "Desafixar" else "Fixar",
                tint = if (fixada) {
                    MaterialTheme.colorScheme.primary
                } else {
                    MaterialTheme.colorScheme.onSurfaceVariant
                },
            )
        }
    }
}

@Composable
private fun AnimeExtensoesContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()

    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
    }
    ObservarInstalacoesAnime(estado)

    if (estado.mostrarRepositorios) {
        RepositoriosAnimeContent(estado = estado, contentPadding = contentPadding)
        return
    }

    fun combinaBusca(extensao: ExtensaoAnime): Boolean {
        return estado.busca.isNullOrBlank() ||
            extensao.nome.contains(estado.busca.orEmpty(), ignoreCase = true) ||
            extensao.pacote.contains(estado.busca.orEmpty(), ignoreCase = true)
    }
    // Instalada cuja loja nao leu (ou que saiu do catalogo) nao
    // some da secao Instalada: entra com nome, idioma e versao do
    // proprio aparelho.
    val instaladasForaDoCatalogo = estado.instaladas
        .filterKeys { pacote -> estado.extensoes.none { it.pacote == pacote } }
        .map { (pacote, versao) ->
            ExtensaoAnime(
                nome = nomeInstalado(context, pacote),
                pacote = pacote,
                apk = "",
                idioma = idiomaDoPacote(pacote),
                codigo = 0,
                versao = versao,
                adulta = avisoDoPacote(context, pacote) == 2,
                repositorio = "Instalada neste aparelho",
                seloRepositorio = "Instalada",
                apkUrl = "",
                iconeUrl = "",
                siteUrl = null,
            )
        }
    val instaladasVisiveis = (
        estado.extensoes.filter { extensao ->
            extensao.pacote in estado.instaladas
        } + instaladasForaDoCatalogo
        ).filter { extensao ->
        (estado.mostrarAdultas || !extensao.adulta) &&
            combinaBusca(extensao)
    }.sortedBy { it.nome.lowercase() }
    val demais = estado.extensoes.filter { extensao ->
        extensao.pacote !in estado.instaladas &&
            (estado.mostrarAdultas || !extensao.adulta) &&
            (estado.filtroIdioma == "todas" || extensao.idioma == estado.filtroIdioma) &&
            combinaBusca(extensao)
    }.groupBy { it.idioma }
        .entries
        .sortedBy { prioridadeIdioma(it.key) }
    // INKVERSE (auditoria 61): extensao escondida pelo
    // filtro (18+ desligado ou idioma escolhido) nao
    // some em silencio: a lista avisa quantas sao e
    // oferece mostrar tudo, igual ao aviso de Fontes.
    val ocultasAdultas = if (estado.mostrarAdultas) {
        0
    } else {
        estado.extensoes.count { extensao ->
            extensao.adulta && combinaBusca(extensao)
        }
    }
    val ocultasIdioma = if (estado.filtroIdioma == "todas") {
        0
    } else {
        estado.extensoes.count { extensao ->
            extensao.pacote !in estado.instaladas &&
                extensao.idioma != estado.filtroIdioma &&
                (estado.mostrarAdultas || !extensao.adulta) &&
                combinaBusca(extensao)
        }
    }

    Column(modifier = Modifier.fillMaxSize()) {
        if (estado.mostrarFiltroExtensoes) {
            AlertDialog(
                onDismissRequest = { estado.mostrarFiltroExtensoes = false },
                title = { Text("Filtrar") },
                text = {
                    Column {
                        Text(
                            text = "Idioma",
                            style = MaterialTheme.typography.titleSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                        Spacer(Modifier.height(8.dp))
                        Row(
                            modifier = Modifier.horizontalScroll(rememberScrollState()),
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            for ((valor, rotulo) in listOf(
                                "todas" to "Todas",
                                "pt-BR" to "Português",
                                "all" to "Múltiplos",
                                "en" to "Inglês",
                            )) {
                                FilterChip(
                                    selected = estado.filtroIdioma == valor,
                                    onClick = { estado.filtroIdioma = valor },
                                    label = { Text(rotulo) },
                                )
                            }
                        }
                        Spacer(Modifier.height(12.dp))
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text(
                                text = "Mostrar extensões 18+",
                                modifier = Modifier.weight(1f),
                            )
                            Switch(
                                checked = estado.mostrarAdultas,
                                onCheckedChange = { estado.mostrarAdultas = it },
                            )
                        }
                    }
                },
                confirmButton = {
                    TextButton(
                        onClick = { estado.mostrarFiltroExtensoes = false },
                    ) {
                        Text("Pronto")
                    }
                },
            )
        }
        estado.erro?.let { erro ->
            Text(
                text = erro,
                color = MaterialTheme.colorScheme.error,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
        }
        when {
            estado.carregando -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            estado.repositorios.isEmpty() -> {
                Text(
                    text = "Nenhuma loja de extensões de anime cadastrada ainda. Toque em " +
                        "\"Lojas de extensões\" no menu e cole o endereço do índice " +
                        "(terminando em index.pb ou index.min.json), igual ao " +
                        "cadastro dos repositórios de mangá.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
                )
            }
            else -> {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(
                        top = 8.dp,
                        bottom = contentPadding.calculateBottomPadding() + 16.dp,
                    ),
                ) {
                    // Lista simples igual as extensoes de manga:
                    // cabecalho de secao e linhas planas, sem
                    // cartao agrupado em volta.
                    if (ocultasAdultas > 0 || ocultasIdioma > 0) {
                        item(key = "aviso-ocultas") {
                            Column(
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                    vertical = 8.dp,
                                ),
                            ) {
                                if (ocultasAdultas > 0) {
                                    Text(
                                        text = ocultasAdultas.toString() +
                                            " extensão(ões) 18+ oculta(s) " +
                                            "pelo filtro.",
                                        style = MaterialTheme.typography
                                            .bodyMedium,
                                        color = MaterialTheme.colorScheme
                                            .onSurfaceVariant,
                                    )
                                }
                                if (ocultasIdioma > 0) {
                                    Text(
                                        text = ocultasIdioma.toString() +
                                            " extensão(ões) de outro " +
                                            "idioma oculta(s) pelo filtro.",
                                        style = MaterialTheme.typography
                                            .bodyMedium,
                                        color = MaterialTheme.colorScheme
                                            .onSurfaceVariant,
                                    )
                                }
                                TextButton(
                                    onClick = {
                                        estado.mostrarAdultas = true
                                        estado.filtroIdioma = "todas"
                                    },
                                ) {
                                    Text("Mostrar todas as extensões")
                                }
                            }
                        }
                    }
                    if (instaladasVisiveis.isNotEmpty()) {
                        item(key = "secao-instalada") { TituloSecao("Instalada") }
                        items(
                            instaladasVisiveis,
                            key = { extensao -> extensao.pacote },
                        ) { extensao ->
                            ItemExtensaoAnime(
                                estado = estado,
                                extensao = extensao,
                                secaoInstalada = true,
                            )
                        }
                    }
                    for ((idioma, doIdioma) in demais) {
                        item(key = "secao-" + idioma) {
                            TituloSecao(rotuloIdioma(idioma))
                        }
                        items(
                            doIdioma,
                            key = { extensao -> extensao.pacote },
                        ) { extensao ->
                            ItemExtensaoAnime(
                                estado = estado,
                                extensao = extensao,
                                secaoInstalada = false,
                            )
                        }
                    }
                    if (instaladasVisiveis.isEmpty() && demais.isEmpty()) {
                        item(key = "vazio") {
                            Text(
                                text = "Nenhuma extensão encontrada com esse filtro. " +
                                    "Tente \"Todas\" ou mostrar as 18+ no menu.",
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                    vertical = 8.dp,
                                ),
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun ItemExtensaoAnime(
    estado: AnimeCatalogoState,
    extensao: ExtensaoAnime,
    secaoInstalada: Boolean = false,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val navigator = LocalNavigator.current
    val versaoInstalada = estado.instaladas[extensao.pacote]
    val temAtualizacao = versaoInstalada != null &&
        compararVersoes(extensao.versao, versaoInstalada) > 0
    var mostrarConflito by remember { mutableStateOf(false) }
    if (mostrarConflito) {
        AlertDialog(
            onDismissRequest = { mostrarConflito = false },
            title = { Text("Atualização de outra loja") },
            text = {
                Text(
                    text = "A versão " + extensao.versao + " de " +
                        extensao.nome + " está na loja " +
                        extensao.repositorio + ", com assinatura " +
                        "diferente da instalada (" + versaoInstalada +
                        "). O Android não aceita atualizar por cima " +
                        "nesse caso. Para usar essa versão, desinstale " +
                        "a extensão antes e instale de novo pela loja. " +
                        "Sua biblioteca e seu histórico no INKVERSE não " +
                        "são apagados.",
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        mostrarConflito = false
                        try {
                            context.startActivity(
                                Intent(
                                    Intent.ACTION_DELETE,
                                    Uri.parse("package:" + extensao.pacote),
                                ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
                            )
                        } catch (e: Exception) {
                            // Sem tela de desinstalar: a pessoa faz
                            // pelas configuracoes do Android.
                        }
                    },
                ) {
                    Text("Desinstalar")
                }
            },
            dismissButton = {
                TextButton(onClick = { mostrarConflito = false }) {
                    Text("Cancelar")
                }
            },
        )
    }
    // Linha plana igual as extensoes de manga: sem cartao em
    // volta, icone quadrado arredondado, nome, loja e
    // idioma/versao nas mesmas proporcoes.
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        IconeExtensao(
            nome = extensao.nome,
            iconeUrl = extensao.iconeUrl,
            pacoteInstalado = if (versaoInstalada != null) extensao.pacote else null,
        )
        Column(
            modifier = Modifier
                .padding(start = 16.dp)
                .weight(1f),
        ) {
            Text(
                text = extensao.nome,
                style = MaterialTheme.typography.bodyMedium,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                text = extensao.seloRepositorio,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = when {
                        temAtualizacao && extensao.conflitoAssinatura ->
                            "instalada " + versaoInstalada +
                                " \u2022 nova " + extensao.versao +
                                " em outra loja"
                        temAtualizacao ->
                            "instalada " + versaoInstalada +
                                " \u2022 nova " + extensao.versao
                        secaoInstalada && versaoInstalada != null ->
                            rotuloIdioma(extensao.idioma) +
                                " \u2022 " + versaoInstalada
                        else -> rotuloIdioma(extensao.idioma) +
                            " \u2022 " + extensao.versao
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = if (temAtualizacao) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.weight(1f, fill = false),
                )
                if (extensao.adulta) {
                    Spacer(Modifier.width(6.dp))
                    SeloAdultoAnime()
                }
            }
        }
        if (!secaoInstalada) {
            extensao.siteUrl?.let { site ->
                IconButton(onClick = { abrirSite(context, site) }) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Public,
                        contentDescription = "Abrir site da fonte",
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
        when {
            extensao.pacote in estado.baixando -> {
                Box(
                    modifier = Modifier.size(48.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    CircularProgressIndicator(modifier = Modifier.size(24.dp))
                }
            }
            versaoInstalada != null && !temAtualizacao -> {
                // INKVERSE (auditoria 54): instalada sempre com
                // engrenagem, igual as outras; fonte sem
                // configuracoes proprias abre a tela do
                // INKVERSE em vez da bolinha de check.
                val carregada = estado.fontesCarregadas.firstOrNull {
                    it.pacote == extensao.pacote
                }
                IconButton(
                    onClick = {
                        navigator.push(
                            AnimeSourcePreferencesRoute(
                                sourceId = carregada?.id ?: 0L,
                                pacote = extensao.pacote,
                                nome = extensao.nome,
                                siteUrl = extensao.siteUrl,
                            ),
                        )
                    },
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Settings,
                        contentDescription = "Configurações da fonte",
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            else -> {
                // INKVERSE (auditoria 54): instalada com
                // atualizacao esperando mantem a engrenagem
                // do lado do botao de atualizar.
                if (versaoInstalada != null) {
                    val carregada = estado.fontesCarregadas.firstOrNull {
                        it.pacote == extensao.pacote
                    }
                    IconButton(
                        onClick = {
                            navigator.push(
                                AnimeSourcePreferencesRoute(
                                    sourceId = carregada?.id ?: 0L,
                                    pacote = extensao.pacote,
                                    nome = extensao.nome,
                                    siteUrl = extensao.siteUrl,
                                ),
                            )
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Settings,
                            contentDescription = "Configurações da fonte",
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
                IconButton(
                    onClick = {
                        if (temAtualizacao && extensao.conflitoAssinatura) {
                            mostrarConflito = true
                        } else {
                            estado.instalar(context, escopo, extensao)
                        }
                    },
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Download,
                        contentDescription = if (temAtualizacao) {
                            "Atualizar extensão"
                        } else {
                            "Instalar extensão"
                        },
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
    }
}

@Composable
private fun RepositoriosAnimeContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var entrada by remember { mutableStateOf("") }
    var mostrarFormulario by remember {
        mutableStateOf(estado.repositorios.isEmpty())
    }

    Box(modifier = Modifier.fillMaxSize()) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(horizontal = 16.dp),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                IconButton(onClick = { estado.mostrarRepositorios = false }) {
                    Icon(
                        imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                        contentDescription = "Voltar",
                    )
                }
                Text(
                    text = "Lojas de extensões",
                    style = MaterialTheme.typography.titleLarge,
                    color = MaterialTheme.colorScheme.onSurface,
                    modifier = Modifier.weight(1f),
                )
                IconButton(onClick = { estado.atualizar(context, escopo) }) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Refresh,
                        contentDescription = "Atualizar",
                    )
                }
            }
            Spacer(Modifier.height(8.dp))
            if (mostrarFormulario) {
                Text(
                    text = "Cole o endereço do índice do repositório (terminando em " +
                        "index.pb ou index.min.json), igual ao cadastro dos " +
                        "repositórios de mangá. O app lê o índice antes de " +
                        "salvar, pra confirmar que é de anime.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(12.dp))
                OutlinedTextField(
                    value = entrada,
                    onValueChange = { entrada = it },
                    label = { Text("Endereço do repositório") },
                    placeholder = { Text("https://.../index.pb") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                Spacer(Modifier.height(8.dp))
                Button(
                    onClick = {
                        // Só limpa o campo se cadastrar de verdade: se a
                        // validação falhar, o endereço fica pra corrigir.
                        estado.adicionarRepositorio(context, escopo, entrada) {
                            entrada = ""
                        }
                    },
                    enabled = entrada.isNotBlank() && !estado.adicionandoRepositorio,
                    colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(
                            brush = Brush.horizontalGradient(
                                listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                            ),
                            shape = RoundedCornerShape(50),
                        ),
                ) {
                    Text(
                        text = if (estado.adicionandoRepositorio) {
                            "Lendo o índice..."
                        } else {
                            "Adicionar repositório"
                        },
                        color = Color.White,
                    )
                }
                Spacer(Modifier.height(8.dp))
            }
            estado.mensagemRepositorio?.let { mensagem ->
                Text(
                    text = mensagem,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Spacer(Modifier.height(8.dp))
            }
            if (estado.repositorios.isEmpty()) {
                Text(
                    text = "Nenhum repositório cadastrado. Adicione um aqui em cima " +
                        "pra ver as extensões dele na aba Extensões.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            } else {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(
                        bottom = contentPadding.calculateBottomPadding() + 88.dp,
                    ),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    items(estado.repositorios, key = { it.indiceUrl }) { repositorio ->
                        CartaoRepositorioAnime(estado = estado, repositorio = repositorio)
                    }
                }
            }
        }
        Button(
            onClick = { mostrarFormulario = !mostrarFormulario },
            modifier = Modifier
                .align(Alignment.BottomEnd)
                .padding(
                    end = 16.dp,
                    bottom = contentPadding.calculateBottomPadding() + 16.dp,
                ),
            shape = RoundedCornerShape(16.dp),
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Add,
                contentDescription = null,
            )
            Spacer(Modifier.width(8.dp))
            Text(text = "Adicionar")
        }
    }
}

@Composable
private fun CartaoRepositorioAnime(
    estado: AnimeCatalogoState,
    repositorio: RepositorioAnime,
) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val meta = estado.metas[repositorio.indiceUrl]
    val nome = meta?.nome ?: repositorio.nome
    val selo = meta?.selo ?: seloDoRepositorio(nome, null)
    val oculto = repositorio.indiceUrl in estado.ocultos
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surfaceVariant, RoundedCornerShape(16.dp))
            .padding(16.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(
                modifier = Modifier
                    .size(48.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .background(
                        brush = Brush.horizontalGradient(
                            listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                        ),
                    ),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = selo,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    color = Color.White,
                )
            }
            Spacer(Modifier.width(16.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = nome,
                    style = MaterialTheme.typography.titleMedium,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Text(
                    text = selo,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.primary,
                )
            }
        }
        Spacer(Modifier.height(8.dp))
        Text(
            text = repositorio.indiceUrl,
            style = MaterialTheme.typography.bodySmall,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        estado.contagens[repositorio.indiceUrl]?.let { quantidade ->
            Text(
                text = quantidade.toString() + " extensões" +
                    if (oculto) " • oculto do catálogo" else "",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.End,
        ) {
            meta?.site?.let { site ->
                IconButton(onClick = { abrirSite(context, site) }) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Public,
                        contentDescription = "Abrir site do repositório",
                    )
                }
            }
            IconButton(onClick = { copiarTexto(context, repositorio.indiceUrl) }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.ContentCopy,
                    contentDescription = "Copiar endereço",
                )
            }
            IconButton(
                onClick = { estado.alternarOculto(context, escopo, repositorio) },
            ) {
                Icon(
                    imageVector = if (oculto) {
                        MaterialSymbols.RoundedFilled.VisibilityOff
                    } else {
                        MaterialSymbols.RoundedFilled.Visibility
                    },
                    contentDescription = if (oculto) {
                        "Mostrar no catálogo"
                    } else {
                        "Ocultar do catálogo"
                    },
                )
            }
            IconButton(
                onClick = { estado.removerRepositorio(context, escopo, repositorio) },
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Delete,
                    contentDescription = "Remover repositório",
                )
            }
        }
    }
}

@Composable
private fun TituloSecao(texto: String) {
    // Cabecalho igual ao das fontes/extensoes de manga.
    Text(
        text = texto,
        style = MaterialTheme.typography.header,
        modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
    )
}

// Tela de filtrar fontes, igual a da referencia: grupos por idioma
// com interruptor, e caixa de selecao por fonte. Fonte desmarcada
// some da aba Fontes (continua instalada).
@Composable
private fun FiltroFontesAnimeContent(
    estado: AnimeCatalogoState,
    fontes: List<FonteAnime>,
    contentPadding: PaddingValues,
) {
    val context = LocalContext.current
    val grupos = fontes.groupBy { it.idioma }
        .entries
        .sortedBy { prioridadeIdioma(it.key) }
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconButton(onClick = { estado.mostrarFiltroFontes = false }) {
                Icon(
                    imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                    contentDescription = "Voltar",
                )
            }
            Text(
                text = "Fontes",
                style = MaterialTheme.typography.titleLarge,
                color = MaterialTheme.colorScheme.onSurface,
            )
        }
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(
                bottom = contentPadding.calculateBottomPadding() + 16.dp,
            ),
        ) {
            for ((idioma, doIdioma) in grupos) {
                val chaves = doIdioma.map { it.chaveFixada }
                val grupoAtivo = chaves.any { it !in estado.fontesDesativadas }
                item(key = "filtro-grupo-" + idioma) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(top = 16.dp, bottom = 4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text(
                            text = rotuloIdioma(idioma),
                            style = MaterialTheme.typography.titleMedium,
                            color = MaterialTheme.colorScheme.onSurface,
                            modifier = Modifier.weight(1f),
                        )
                        Switch(
                            checked = grupoAtivo,
                            onCheckedChange = { ativar ->
                                estado.definirGrupoFontes(context, chaves, ativar)
                            },
                        )
                    }
                }
                if (grupoAtivo) {
                    items(doIdioma, key = { "filtro-" + it.chave }) { fonte ->
                        val ativa = fonte.chaveFixada !in estado.fontesDesativadas
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    estado.alternarFonteDesativada(
                                        context,
                                        fonte.chaveFixada,
                                    )
                                }
                                .padding(vertical = 8.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            IconeExtensao(
                                nome = fonte.nome,
                                iconeUrl = fonte.iconeUrl,
                                pacoteInstalado = fonte.pacote,
                            )
                            Spacer(Modifier.width(16.dp))
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = fonte.nome,
                                    style = MaterialTheme.typography.bodyMedium,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                    color = MaterialTheme.colorScheme.onSurface,
                                )
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Text(
                                        text = rotuloIdioma(fonte.idioma) +
                                            (
                                                fonte.nomeExtensao?.let {
                                                    " \u2022 " + it
                                                } ?: ""
                                                ),
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme
                                            .onSurfaceVariant,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis,
                                        modifier = Modifier.weight(1f, fill = false),
                                    )
                                    fonte.aviso?.let { aviso ->
                                        Spacer(Modifier.width(6.dp))
                                        Text(
                                            text = aviso,
                                            style = MaterialTheme.typography.bodySmall,
                                            fontWeight = FontWeight.Bold,
                                            color = if (aviso == "MIXED") {
                                                Color(0xFF8FE388)
                                            } else {
                                                MaterialTheme.colorScheme.error
                                            },
                                            maxLines = 1,
                                            softWrap = false,
                                        )
                                    }
                                }
                            }
                            Checkbox(
                                checked = ativa,
                                onCheckedChange = {
                                    estado.alternarFonteDesativada(
                                        context,
                                        fonte.chaveFixada,
                                    )
                                },
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun SeloAdultoAnime() {
    // Pill enxuta no padrao dos selos das extensoes de manga.
    Text(
        text = "18+",
        style = MaterialTheme.typography.labelSmall,
        color = MaterialTheme.colorScheme.error,
        maxLines = 1,
        softWrap = false,
        modifier = Modifier
            .background(
                color = MaterialTheme.colorScheme.error.copy(alpha = 0.12f),
                shape = MaterialTheme.shapes.small,
            )
            .padding(horizontal = 8.dp, vertical = 2.dp),
    )
}

/**
 * Ícone da extensão: o do app instalado quando existe, senão o
 * ícone do repositório (icon/<pacote>.png) via Coil, senão a inicial.
 */
@Composable
private fun IconeExtensao(
    nome: String,
    iconeUrl: String?,
    pacoteInstalado: String?,
) {
    val context = LocalContext.current
    // Quadrado arredondado igual ao icone das fontes de manga.
    val forma = RoundedCornerShape(8.dp)
    val bitmap = remember(pacoteInstalado) {
        pacoteInstalado?.let { iconeInstalado(context, it) }
    }
    Box(
        modifier = Modifier
            .size(48.dp)
            .clip(forma)
            .background(MaterialTheme.colorScheme.surfaceVariant),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text = nome.firstOrNull()?.uppercase() ?: "?",
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        when {
            bitmap != null -> {
                Image(
                    bitmap = bitmap.asImageBitmap(),
                    contentDescription = null,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier
                        .fillMaxSize()
                        .clip(forma),
                )
            }
            !iconeUrl.isNullOrBlank() -> {
                AsyncImage(
                    model = iconeUrl,
                    contentDescription = null,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier
                        .fillMaxSize()
                        .clip(forma),
                )
            }
        }
    }
}
