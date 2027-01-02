package eu.kanade.tachiyomi.ui.browse.anime

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInfo
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.drawable.BitmapDrawable
import android.net.Uri
import android.os.Build
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.core.content.FileProvider
import androidx.core.content.pm.PackageInfoCompat
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.util.system.toast
import mihon.core.navigation.Navigator
import mihon.core.navigation.WebViewRoute
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.i18n.MR
import java.io.ByteArrayInputStream
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLDecoder
import java.security.MessageDigest
import java.util.zip.GZIPInputStream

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

internal const val PREFS_ANIME = "inkverse_anime"
internal const val CHAVE_REPOSITORIOS = "repositorios_anime"
internal const val CHAVE_FIXADAS = "fontes_anime_fixadas"

internal fun carregarRepositorios(context: Context): List<RepositorioAnime> {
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

internal fun salvarRepositorios(context: Context, repositorios: List<RepositorioAnime>) {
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

internal fun carregarFixadas(context: Context): Set<String> {
    return context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
        .getStringSet(CHAVE_FIXADAS, emptySet())
        .orEmpty()
        .toSet()
}

internal fun salvarFixadas(context: Context, fixadas: Set<String>) {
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
internal fun normalizarUrlIndice(entrada: String): String {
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

internal fun nomeDoRepositorio(indiceUrl: String): String {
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
internal fun seloDoRepositorio(nome: String, apelido: String?): String {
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

// INKVERSE pacote 190: fonte do catalogo da loja, com o
// id que os animes salvos guardam. E ele que resolve o
// nome de uma fonte nao instalada no Migrar, em vez de
// mostrar so o numero.
data class FonteCatalogoAnime(
    val id: Long,
    val nome: String,
    val idioma: String,
)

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
    // Fontes que esta extensao traz, como o indice da
    // loja lista (id/nome/idioma de cada uma).
    val fontesDoCatalogo: List<FonteCatalogoAnime> = emptyList(),
)

internal fun prioridadeIdioma(idioma: String): Int = when (idioma) {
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
internal fun compararVersoes(a: String, b: String): Int {
    val partesA = a.split('.', '-', '_').map { it.toIntOrNull() ?: 0 }
    val partesB = b.split('.', '-', '_').map { it.toIntOrNull() ?: 0 }
    for (i in 0 until maxOf(partesA.size, partesB.size)) {
        val diferenca = partesA.getOrElse(i) { 0 }
            .compareTo(partesB.getOrElse(i) { 0 })
        if (diferenca != 0) return diferenca
    }
    return 0
}

// INKVERSE pacote 363: atualizacao de verdade e
// nome da versao maior OU codigo da versao maior,
// igual ao isUpdateFor do AniZen (Apache 2.0,
// adaptar com credito). So o nome escondia a
// atualizacao quando a loja sobe o codigo sem
// mudar o nome do jeito que a comparacao espera.
internal fun temAtualizacaoAnime(
    extensao: ExtensaoAnime,
    versaoInstalada: String?,
    codigoInstalado: Int?,
): Boolean {
    if (versaoInstalada == null) return false
    return compararVersoes(extensao.versao, versaoInstalada) > 0 ||
        (codigoInstalado != null && extensao.codigo > codigoInstalado)
}

// INKVERSE pacote 190: mesmo id que a fonte gera na API
// (MD5 de "nome/idioma/versaoId", bit de sinal zerado).
// Serve pra casar fonte nao instalada com o catalogo
// mesmo quando o indice nao traz o id da fonte.
internal fun idGeradoFonteAnime(
    nome: String,
    idioma: String,
    versaoId: Int = 1,
): Long {
    val chave = nome.lowercase() + "/" + idioma + "/" + versaoId
    val bytes = MessageDigest.getInstance("MD5")
        .digest(chave.toByteArray())
    return (0..7).map {
        bytes[it].toLong() and 0xff shl 8 * (7 - it)
    }.reduce(Long::or) and Long.MAX_VALUE
}

internal fun rotuloIdioma(idioma: String): String = when (idioma) {
    // INKVERSE pacote 296: codigo vazio tinha
    // nome vazio e o idioma sumia da folha.
    "" -> "Idioma da fonte"
    "all" -> "Múltiplos"
    "pt-BR" -> "Português (Brasil)"
    "pt" -> "Português"
    "en" -> "Inglês"
    "es" -> "Espanhol"
    "ja" -> "Japonês"
    "ko" -> "Coreano"
    "zh" -> "Chinês"
    // INKVERSE pacote 190: idioma fora da lista curta
    // mostra o nome de verdade (ex.: "es" vira Espanhol
    // pela lista, "de" vira Alemão), nao so o codigo.
    else -> runCatching {
        java.util.Locale.forLanguageTag(idioma)
            .getDisplayLanguage(
                java.util.Locale.forLanguageTag("pt-BR"),
            )
            .replaceFirstChar { it.uppercase() }
            .ifBlank { idioma.uppercase() }
    }.getOrDefault(idioma.uppercase())
}

internal fun baixarTexto(url: String): String {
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
internal fun lerMetaRepositorio(repositorio: RepositorioAnime): MetaRepositorio {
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
internal fun baixarBytes(url: String): ByteArray {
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
internal fun motivoErroLeitura(e: Exception): String = when (e) {
    is java.net.UnknownHostException -> "sem internet ou endereço não existe"
    is java.net.SocketTimeoutException -> "demorou demais pra responder"
    is java.io.IOException -> e.message?.ifBlank { null } ?: "falha de leitura"
    else -> "formato do índice não reconhecido"
}

// Leitor minimo de protobuf, so pro indice das lojas de anime
// (index.pb, o formato do AniZen/Aniyomi). Campo desconhecido e
// pulado, entao loja com campo novo nao quebra a leitura.
internal class LeitorProto(private val dados: ByteArray) {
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

internal fun List<Pair<Int, Any>>.textoProto(campo: Int): String? {
    val valor = firstOrNull { it.first == campo }?.second as? ByteArray
    return valor?.toString(Charsets.UTF_8)?.ifBlank { null }
}

internal fun List<Pair<Int, Any>>.numeroProto(campo: Int): Long? {
    return firstOrNull { it.first == campo }?.second as? Long
}

internal fun List<Pair<Int, Any>>.listaProto(campo: Int): List<ByteArray> {
    return filter { it.first == campo }.mapNotNull { it.second as? ByteArray }
}

/** Indice lido: extensoes e a meta que veio junto, quando veio. */
internal data class ResultadoIndice(
    val extensoes: List<ExtensaoAnime>,
    val meta: MetaRepositorio?,
)

internal fun extensaoDoProto(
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
    val nomeExtensao = campos.textoProto(1)
        ?.removePrefix("Aniyomi: ")
        ?.ifBlank { null } ?: pacote
    // INKVERSE pacote 190: fonte do indice proto e
    // id(1)/nome(2)/idioma(3)/site(4); guardar os tres
    // primeiros pra resolver fonte nao instalada.
    val fontesDoCatalogo = fontes.mapNotNull { fonte ->
        val id = fonte.numeroProto(1)
            ?: fonte.textoProto(1)?.toLongOrNull()
            ?: return@mapNotNull null
        FonteCatalogoAnime(
            id = id,
            nome = fonte.textoProto(2)?.ifBlank { null }
                ?: nomeExtensao,
            idioma = fonte.textoProto(3).orEmpty(),
        )
    }
    return ExtensaoAnime(
        nome = nomeExtensao,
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
        fontesDoCatalogo = fontesDoCatalogo,
    )
}

internal fun lerIndiceProto(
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

internal fun lerIndiceJson(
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
        val fontesJson = item.optJSONArray("sources")
        val site = fontesJson
            ?.optJSONObject(0)
            ?.optString("baseUrl")
            ?.ifBlank { null }
        // INKVERSE pacote 190: id/nome/idioma de cada
        // fonte do indice, pra resolver fonte nao
        // instalada no Migrar pelo catalogo.
        val fontesDoCatalogo = buildList {
            if (fontesJson != null) {
                for (j in 0 until fontesJson.length()) {
                    val fonte = fontesJson.optJSONObject(j)
                        ?: continue
                    val id = fonte.optString("id")
                        .toLongOrNull() ?: continue
                    add(
                        FonteCatalogoAnime(
                            id = id,
                            nome = fonte.optString("name")
                                .ifBlank {
                                    item.optString("name")
                                        .removePrefix("Aniyomi: ")
                                },
                            idioma = fonte.optString(
                                "lang",
                                item.optString("lang", "all"),
                            ),
                        ),
                    )
                }
            }
        }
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
            fontesDoCatalogo = fontesDoCatalogo,
        )
    }
    return extensoes
}

internal fun lerIndiceUrl(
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
internal fun lerIndiceRepositorio(repositorio: RepositorioAnime): ResultadoIndice {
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

internal fun extensoesInstaladas(context: Context): Map<String, String> {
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
internal fun lerAssinaturasInstaladas(context: Context): Map<String, List<String>> {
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

// INKVERSE pacote 271: instaladas e assinaturas
// numa passada so do PackageManager. Antes o
// catalogo varria todos os apps do aparelho duas
// vezes por atualizacao (extensoesInstaladas e
// lerAssinaturasInstaladas, que continuam existindo
// pros outros chamadores).
internal fun instaladasEAssinaturasAnime(
    context: Context,
): Triple<
    Map<String, String>,
    Map<String, List<String>>,
    Map<String, Int>,
    > {
    val instaladas = mutableMapOf<String, String>()
    val assinaturas = mutableMapOf<String, List<String>>()
    val codigos = mutableMapOf<String, Int>()
    val pm = context.packageManager
    val bandeiraAssinatura =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            PackageManager.GET_SIGNING_CERTIFICATES
        } else {
            @Suppress("DEPRECATION")
            PackageManager.GET_SIGNATURES
        }

    @Suppress("DEPRECATION")
    val pacotes = pm.getInstalledPackages(
        PackageManager.GET_CONFIGURATIONS or bandeiraAssinatura,
    )
    for (pacote in pacotes) {
        val ehAnime = pacote.reqFeatures.orEmpty()
            .any { it.name == "tachiyomi.animeextension" }
        if (!ehAnime) continue
        instaladas[pacote.packageName] =
            pacote.versionName.orEmpty()
        // INKVERSE pacote 363: codigo da versao
        // instalada, pra comparacao do AniZen.
        codigos[pacote.packageName] =
            if (Build.VERSION.SDK_INT >=
                Build.VERSION_CODES.P
            ) {
                pacote.longVersionCode.toInt()
            } else {
                @Suppress("DEPRECATION")
                pacote.versionCode
            }
        assinaturas[pacote.packageName] = try {
            val certificados =
                if (Build.VERSION.SDK_INT >=
                    Build.VERSION_CODES.P
                ) {
                    val signingInfo = pacote.signingInfo
                    when {
                        signingInfo == null -> null
                        signingInfo.hasMultipleSigners() ->
                            signingInfo.apkContentsSigners
                        else ->
                            signingInfo.signingCertificateHistory
                    }
                } else {
                    @Suppress("DEPRECATION")
                    pacote.signatures
                }
            certificados.orEmpty().map { assinatura ->
                MessageDigest.getInstance("SHA-256")
                    .digest(assinatura.toByteArray())
                    .joinToString("") { byte ->
                        "%02x".format(byte)
                    }
            }
        } catch (e: Exception) {
            emptyList()
        }
    }
    return Triple(instaladas, assinaturas, codigos)
}

/** Nome bonito da extensão instalada, pelo rótulo do app no Android. */
internal fun nomeInstalado(context: Context, pacote: String): String {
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
internal fun avisoDoPacote(context: Context, pacote: String): Int {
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

internal fun idiomaDoPacote(pacote: String): String {
    val partes = pacote.split('.')
    val indice = partes.indexOf("animeextension")
    val idioma = if (indice >= 0) partes.getOrNull(indice + 1) else null
    return when (idioma) {
        null, "" -> "all"
        "pt" -> "pt-BR"
        else -> idioma
    }
}

internal fun iconeInstalado(context: Context, pacote: String): Bitmap? {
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

// INKVERSE pacote 349: identidade da instalacao
// de anime por loja + pacote + endereco, pra copia
// de outra loja nao dividir estado nem arquivo.
internal fun chaveInstalacaoAnime(extensao: ExtensaoAnime): String {
    return extensao.repositorio + "|" + extensao.pacote +
        "|" + extensao.apkUrl
}

private class ErroInstalacaoAnime(message: String) :
    java.io.IOException(message)

private fun assinaturasDoPacoteAnime(info: PackageInfo): List<String> {
    val certificados = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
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
    return certificados.orEmpty().map { assinatura ->
        MessageDigest.getInstance("SHA-256")
            .digest(assinatura.toByteArray())
            .joinToString("") { byte -> "%02x".format(byte) }
    }
}

private fun libDoPacoteAnime(info: PackageInfo): Double? {
    val meta = info.applicationInfo?.metaData
    val doMeta = listOf("aniyomix.extensionLib", "tachiyomix.extensionLib")
        .firstNotNullOfOrNull { chave ->
            when (val valor = meta?.get(chave)) {
                is Number -> valor.toString().toDoubleOrNull()
                is String -> valor.toDoubleOrNull()
                else -> null
            }
        }
    return doMeta ?: info.versionName
        ?.substringBefore('.')
        ?.toDoubleOrNull()
}

// INKVERSE pacote 349: conferir o APK de anime
// antes de abrir o instalador, igual ao manga:
// arquivo legivel, pacote escolhido, ser extensao
// de anime, lib 12 a 17, assinatura da loja quando
// a loja informa, e conflito com a instalada.
private fun conferirApkAnime(
    context: Context,
    extensao: ExtensaoAnime,
    arquivo: File,
) {
    fun falhar(motivo: String): Nothing {
        arquivo.delete()
        throw ErroInstalacaoAnime(motivo)
    }
    if (!arquivo.isFile || arquivo.length() == 0L) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_arquivo_invalido,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
            ),
        )
    }
    @Suppress("DEPRECATION")
    val bandeiras = PackageManager.GET_CONFIGURATIONS or
        PackageManager.GET_META_DATA or
        PackageManager.GET_SIGNATURES or
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            PackageManager.GET_SIGNING_CERTIFICATES
        } else {
            0
        }
    val info = context.packageManager
        .getPackageArchiveInfo(arquivo.absolutePath, bandeiras)
        ?: falhar(
            context.stringResource(
                MR.strings.ink_extensao_arquivo_invalido,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
            ),
        )
    if (info.packageName != extensao.pacote) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_pacote_diferente,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
                extensao.pacote,
                info.packageName,
            ),
        )
    }
    val ehAnime = info.reqFeatures.orEmpty()
        .any { it.name == "tachiyomi.animeextension" }
    if (!ehAnime) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_nao_e_extensao,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
            ),
        )
    }
    val lib = libDoPacoteAnime(info)
    if (lib == null || lib < 12.0 || lib >= 18.0) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_lib_incompativel,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
                lib?.let {
                    if (it % 1.0 == 0.0) it.toInt().toString() else it.toString()
                } ?: "?",
                "12 a 17",
            ),
        )
    }
    val assinaturas = assinaturasDoPacoteAnime(info)
    val assinaturaLoja = extensao.assinaturaRepositorio
        ?.replace(":", "")
        ?.replace(" ", "")
        ?.lowercase()
        ?.takeIf { it.isNotEmpty() }
    if (assinaturaLoja != null && assinaturaLoja !in assinaturas) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_assinatura_diferente,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
            ),
        )
    }
    val instalada = runCatching {
        context.packageManager.getPackageInfo(extensao.pacote, bandeiras)
    }.getOrNull() ?: return
    val assinaturasInstalada = assinaturasDoPacoteAnime(instalada)
    if (assinaturasInstalada.isNotEmpty() &&
        !assinaturas.containsAll(assinaturasInstalada)
    ) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_outra_loja,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
            ),
        )
    }
    if (PackageInfoCompat.getLongVersionCode(info) <
        PackageInfoCompat.getLongVersionCode(instalada)
    ) {
        falhar(
            context.stringResource(
                MR.strings.ink_extensao_versao_antiga,
                extensao.nome,
                extensao.repositorio,
                extensao.versao,
                instalada.versionName.orEmpty(),
            ),
        )
    }
}

internal fun baixarEInstalar(context: Context, extensao: ExtensaoAnime) {
    if (!extensao.apkUrl.startsWith("https://")) {
        throw ErroInstalacaoAnime(
            context.stringResource(
                MR.strings.ink_extensao_https_recusado,
                extensao.nome,
                extensao.repositorio,
            ),
        )
    }
    val pasta = File(context.cacheDir, "anime-extensions").apply { mkdirs() }
    // INKVERSE pacote 349: arquivo proprio de cada
    // loja; so o nome do APK fazia copias de lojas
    // diferentes disputarem o mesmo arquivo.
    val arquivo = File(
        pasta,
        "extension_" + extensao.pacote + "_" +
            chaveInstalacaoAnime(extensao).hashCode().toUInt() + ".apk",
    )
    try {
        val conexao = URL(extensao.apkUrl).openConnection() as HttpURLConnection
        conexao.connectTimeout = 15000
        conexao.readTimeout = 60000
        conexao.instanceFollowRedirects = true
        conexao.setRequestProperty("User-Agent", "INKVERSE")
        val codigo = conexao.responseCode
        if (codigo !in 200..299) {
            throw ErroInstalacaoAnime(
                context.stringResource(
                    MR.strings.ink_extensao_http_erro,
                    extensao.nome,
                    extensao.repositorio,
                    extensao.versao,
                    codigo.toString(),
                ),
            )
        }
        if (conexao.url.protocol != "https") {
            throw ErroInstalacaoAnime(
                context.stringResource(
                    MR.strings.ink_extensao_https_saiu,
                    extensao.nome,
                    extensao.repositorio,
                ),
            )
        }
        conexao.inputStream.use { entrada ->
            arquivo.outputStream().use { saida -> entrada.copyTo(saida) }
        }
    } catch (e: ErroInstalacaoAnime) {
        arquivo.delete()
        throw e
    } catch (e: java.io.IOException) {
        arquivo.delete()
        throw ErroInstalacaoAnime(
            context.stringResource(
                MR.strings.ink_extensao_rede_erro,
                extensao.nome,
                extensao.repositorio,
            ),
        )
    }
    conferirApkAnime(context, extensao, arquivo)
    val uri = FileProvider.getUriForFile(context, context.packageName + ".provider", arquivo)
    val intent = Intent(Intent.ACTION_VIEW).apply {
        setDataAndType(uri, "application/vnd.android.package-archive")
        clipData = ClipData.newUri(context.contentResolver, "extension", uri)
        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
    try {
        context.startActivity(intent)
    } catch (e: Exception) {
        throw ErroInstalacaoAnime(
            context.stringResource(
                MR.strings.ink_extensao_instalador_recusou,
            ),
        )
    }
}

internal fun abrirSite(context: Context, url: String) {
    try {
        context.startActivity(
            Intent(Intent.ACTION_VIEW, Uri.parse(url))
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
        )
    } catch (e: Exception) {
        // Sem navegador disponível: ignora.
    }
}

// INKVERSE pacote 177: WebView de dentro do app pro site
// da fonte de anime, igual ao lado manga (globo Public ->
// WebViewRoute com getHomeUrl). O endereco vem da fonte
// carregada, entao o dominio atual dela vale (troca de
// dominio nas configuracoes recria a instancia, pacote
// 23); sem fonte carregada, vale o endereco do catalogo.
// Endereco sem http/https ou sem host nao abre nada:
// aviso em portugues em vez de cair em busca externa.
internal fun abrirWebViewFonteAnime(
    context: Context,
    navigator: Navigator,
    nome: String,
    fonteHttp: AnimeHttpSource?,
    siteUrl: String?,
    sourceId: Long?,
    mensagemSemEndereco: String,
) {
    val url = listOf(
        runCatching { fonteHttp?.getHomeUrl() }.getOrNull(),
        siteUrl,
    ).firstNotNullOfOrNull { candidato ->
        val texto = candidato?.trim().orEmpty()
        val uri = runCatching { Uri.parse(texto) }.getOrNull()
        texto.takeIf {
            (uri?.scheme == "http" || uri?.scheme == "https") &&
                !uri.host.isNullOrBlank()
        }
    }
    if (url == null) {
        context.toast(mensagemSemEndereco)
        return
    }
    navigator.push(
        WebViewRoute(
            url = url,
            initialTitle = nome,
            // INKVERSE pacote 200: id de anime vai no campo
            // proprio, pra WebView pegar os cabecalhos da
            // fonte de anime (e nao de um manga com o
            // mesmo id).
            animeSourceId = sourceId,
        ),
    )
}

internal fun copiarTexto(context: Context, texto: String) {
    val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as? ClipboardManager
    clipboard?.setPrimaryClip(ClipData.newPlainText("INKVERSE", texto))
}

// INKVERSE pacote 254: lojas conhecidas de anime, as
// tres que o proprietario escolheu no comeco. A lista
// so serve pra oferecer o cadastro quando uma extensao
// instalada esta sem repositorio: nada e cadastrado
// sozinho e nenhum catalogo aparece sem ele tocar em
// cadastrar, com a mesma validacao de sempre.
internal val LOJAS_CONHECIDAS_ANIME = listOf(
    RepositorioAnime(
        nome = "Project Nox",
        indiceUrl = "https://raw.githubusercontent.com/" +
            "ProjectNox-org/anime-extensoes/repo/index.min.json",
    ),
    RepositorioAnime(
        nome = "Yuzono",
        indiceUrl = "https://raw.githubusercontent.com/" +
            "yuzono/anime-repo/repo/index.min.json",
    ),
    RepositorioAnime(
        nome = "SalmanBappi",
        indiceUrl = "https://raw.githubusercontent.com/" +
            "salmanbappi/extensions-repo/main/index.min.json",
    ),
)

// Procura o pacote nas lojas conhecidas que ainda nao
// estao cadastradas (mesma pasta conta como cadastrada,
// qualquer que seja o formato do indice). Leitura que
// falha so pula a loja: sem internet, o dialogo fica
// com o caminho manual pra tela de lojas.
internal fun procurarLojaConhecidaAnime(
    pacote: String,
    cadastradas: List<RepositorioAnime>,
): RepositorioAnime? {
    val basesCadastradas = cadastradas.map { it.baseUrl }.toSet()
    for (loja in LOJAS_CONHECIDAS_ANIME) {
        if (loja.baseUrl in basesCadastradas) continue
        val achou = try {
            lerIndiceRepositorio(loja).extensoes.any {
                it.pacote == pacote
            }
        } catch (e: Exception) {
            false
        }
        if (achou) return loja
    }
    return null
}
