# INKVERSE - pacote-auditoria-19-extensoes-anime
#
# Corrige tres problemas relatados em 2026-12-27:
# 1. Lojas cadastradas com endereco index.pb (protobuf, formato
#    AniZen/Aniyomi, ex.: vindas do backup do AniZen) nao liam: o
#    app so aceitava index.min.json e montava .../index.pb/
#    index.min.json. Agora le index.pb, index.min.json e repo.json,
#    com alternativa automatica entre os formatos.
# 2. Atualizar extensao baixava a maior versao de qualquer loja;
#    se a assinatura era de outra loja, o Android recusava com
#    "conflito com um pacote ja existente". Agora a atualizacao
#    oferecida e a da mesma assinatura da instalada; se so houver
#    versao maior em outra loja, o app avisa em portugues e oferece
#    desinstalar antes, em vez do erro seco do Android.
# 3. Extensao instalada sumia de Fontes/Extensoes quando a loja
#    dela nao lia ou ela nao carregava. Agora toda instalada
#    aparece: carregada, com o erro, ou como instalada fora do
#    catalogo. Fonte oculta pelo filtro de fontes ganha aviso.
#
# Idempotente: rodar de novo nao duplica nem quebra.

import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ALVO = RAIZ / "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt"

if not ALVO.exists():
    print("AnimeBrowseTab.kt nao encontrado; rode na raiz do repositorio.")
    sys.exit(1)

texto = ALVO.read_text(encoding="utf-8")
original = texto


def trocar(antigo, novo, rotulo):
    global texto
    if novo in texto:
        print("ja aplicado:", rotulo)
        return
    if antigo not in texto:
        print("AVISO: trecho nao encontrado:", rotulo)
        return
    texto = texto.replace(antigo, novo, 1)
    print("aplicado:", rotulo)


# --- imports -------------------------------------------------------------
trocar(
    "import android.net.Uri\n",
    "import android.net.Uri\nimport android.os.Build\n",
    "import Build",
)
trocar(
    "import java.io.File\n",
    "import java.io.ByteArrayInputStream\nimport java.io.File\n",
    "import ByteArrayInputStream",
)
trocar(
    "import java.net.URLDecoder\n",
    "import java.net.URLDecoder\nimport java.security.MessageDigest\n"
    "import java.util.zip.GZIPInputStream\n",
    "imports assinatura e gzip",
)

# --- repositorio: baseUrl aceita index.pb e repo.json --------------------
trocar(
    """data class RepositorioAnime(val nome: String, val indiceUrl: String) {
    val baseUrl: String get() = indiceUrl.removeSuffix("index.min.json")
}

data class MetaRepositorio(val nome: String, val selo: String, val site: String?)""",
    """data class RepositorioAnime(val nome: String, val indiceUrl: String) {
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
)""",
    "baseUrl e assinatura da loja",
)

# --- normalizar endereco: aceita index.pb e repo.json --------------------
trocar(
    """/**
 * Aceita o endereço completo do índice (.../index.min.json), o
 * endereço da pasta do repositório e até um link de adicionar
 * repositório colado inteiro (tachiyomi://add-repo?url=...).
 */""",
    """/**
 * Aceita o endereço completo do índice (.../index.pb ou
 * .../index.min.json, os dois formatos das lojas de anime), o
 * repo.json da loja, o endereço da pasta do repositório e até um
 * link de adicionar repositório colado inteiro
 * (tachiyomi://add-repo?url=...).
 */""",
    "comentario normalizar",
)
trocar(
    """    return when {
        url.endsWith("index.min.json") -> url
        url.endsWith("index.json") -> url.removeSuffix("index.json") + "index.min.json"
        else -> url + "/index.min.json"
    }""",
    """    return when {
        url.endsWith("index.pb") -> url
        url.endsWith("index.min.json") -> url
        url.endsWith("repo.json") -> url
        url.endsWith("index.json") -> url.removeSuffix("index.json") + "index.min.json"
        else -> url + "/index.min.json"
    }""",
    "normalizar aceita index.pb",
)

# --- extensao: assinatura da loja e conflito -----------------------------
trocar(
    """    val apkUrl: String,
    val iconeUrl: String,
    val siteUrl: String?,
)""",
    """    val apkUrl: String,
    val iconeUrl: String,
    val siteUrl: String?,
    // Assinatura da loja de onde esta versao vem, quando a loja
    // informa. Atualizar por cima so funciona com a mesma
    // assinatura da extensao instalada.
    val assinaturaRepositorio: String? = null,
    // Versao maior existe, mas em loja com assinatura diferente
    // da instalada: o Android recusaria a atualizacao.
    val conflitoAssinatura: Boolean = false,
)""",
    "campos assinatura na extensao",
)

# --- leitura do indice: json, protobuf e repo.json -----------------------
ANTIGO_LEITURA = '''/** Nome bonito, selo e site do repositório, do repo.json ao lado do índice. */
private fun lerMetaRepositorio(repositorio: RepositorioAnime): MetaRepositorio {
    return try {
        val meta = JSONObject(baixarTexto(repositorio.baseUrl + "repo.json"))
            .optJSONObject("meta")
        val nome = meta?.optString("name")?.ifBlank { null } ?: repositorio.nome
        MetaRepositorio(
            nome = nome,
            selo = seloDoRepositorio(nome, meta?.optString("shortName")),
            site = meta?.optString("website")?.ifBlank { null },
        )
    } catch (e: Exception) {
        MetaRepositorio(
            nome = repositorio.nome,
            selo = seloDoRepositorio(repositorio.nome, null),
            site = null,
        )
    }
}

private fun lerIndice(
    repositorio: RepositorioAnime,
    meta: MetaRepositorio,
): List<ExtensaoAnime> {
    val raiz = JSONArray(baixarTexto(repositorio.indiceUrl))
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
            apk = apk,
            idioma = item.optString("lang", "all"),
            codigo = item.optInt("code", 0),
            versao = item.optString("version"),
            adulta = item.optInt("nsfw", 0) == 1,
            repositorio = meta.nome,
            seloRepositorio = meta.selo,
            apkUrl = repositorio.baseUrl + "apk/" + apk,
            iconeUrl = repositorio.baseUrl + "icon/" + pacote + ".png",
            siteUrl = site,
        )
    }
    return extensoes
}'''

NOVO_LEITURA = '''/** Nome bonito, selo, site e assinatura da loja, do repo.json dela. */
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
}'''

trocar(ANTIGO_LEITURA, NOVO_LEITURA, "leitura index.pb/json/repo.json")

# idiomaDoPacote e usado pela leitura nova, mas definido depois no
# arquivo: funcao de arquivo pode ser chamada antes, sem problema.

# --- assinaturas das instaladas ------------------------------------------
trocar(
    """/** Nome bonito da extensão instalada, pelo rótulo do app no Android. */""",
    """/**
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

/** Nome bonito da extensão instalada, pelo rótulo do app no Android. */""",
    "assinaturas instaladas",
)

# --- estado: assinaturas --------------------------------------------------
trocar(
    "    var instaladas by mutableStateOf<Map<String, String>>(emptyMap())\n",
    "    var instaladas by mutableStateOf<Map<String, String>>(emptyMap())\n"
    "    var assinaturasPorPacote by mutableStateOf<Map<String, List<String>>>(emptyMap())\n",
    "estado assinaturas",
)

# --- atualizar: leitura nova, motivo do erro, dedup por assinatura -------
trocar(
    """                for (repositorio in cadastrados) {
                    val meta = lerMetaRepositorio(repositorio)
                    metasLidas[repositorio.indiceUrl] = meta
                    if (repositorio.indiceUrl in escondidos) continue
                    try {
                        val doRepositorio = lerIndice(repositorio, meta)
                        contagem[repositorio.indiceUrl] = doRepositorio.size
                        lista += doRepositorio
                    } catch (e: Exception) {
                        falhas += meta.nome
                    }
                }""",
    """                for (repositorio in cadastrados) {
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
                }""",
    "atualizar le index.pb e diz o motivo",
)

trocar(
    """            val instaladasLidas = withContext(Dispatchers.IO) {
                extensoesInstaladas(context)
            }
            instaladas = instaladasLidas""",
    """            val instaladasLidas = withContext(Dispatchers.IO) {
                extensoesInstaladas(context)
            }
            instaladas = instaladasLidas
            val assinaturasLidas = withContext(Dispatchers.IO) {
                lerAssinaturasInstaladas(context)
            }
            assinaturasPorPacote = assinaturasLidas""",
    "atualizar le assinaturas",
)

trocar(
    """            // A mesma extensão pode estar em mais de um repositório:
            // fica só a de maior versão (o código só desempata), com
            // o selo e o APK do repositório dela. Atualizar baixa
            // essa e resolve de uma vez.
            fun maiorVersao(versoes: List<ExtensaoAnime>): ExtensaoAnime {
                return versoes.maxWithOrNull { x, y ->
                    val porVersao = compararVersoes(x.versao, y.versao)
                    if (porVersao != 0) porVersao else x.codigo.compareTo(y.codigo)
                } ?: versoes.first()
            }
            extensoes = todas
                .groupBy { it.pacote }
                .values
                .map { maiorVersao(it) }""",
    """            // A mesma extensão pode estar em mais de um repositório.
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
                }""",
    "dedup por assinatura",
)

trocar(
    """            if (falhas.isNotEmpty()) {
                erro = "Não consegui ler: " + falhas.joinToString(", ") +
                    ". Confira a internet e toque em Atualizar."
            }""",
    """            if (falhas.isNotEmpty()) {
                erro = "Não consegui ler: " + falhas.joinToString("; ") +
                    ". Confira a internet e toque em Atualizar."
            }""",
    "erro de leitura com motivo",
)

# --- instalar: nao baixar atualizacao com assinatura diferente -----------
trocar(
    """    fun instalar(context: Context, escopo: CoroutineScope, extensao: ExtensaoAnime) {
        baixando = baixando + extensao.pacote""",
    """    fun instalar(context: Context, escopo: CoroutineScope, extensao: ExtensaoAnime) {
        if (extensao.conflitoAssinatura) {
            erro = extensao.nome + ": a versão nova está em outra loja, com " +
                "assinatura diferente da instalada. O Android não aceita " +
                "atualizar por cima; desinstale a extensão antes e instale " +
                "de novo pela loja."
            return
        }
        baixando = baixando + extensao.pacote""",
    "instalar avisa conflito",
)

# --- adicionar repositorio: leitura nova e mensagens ----------------------
trocar(
    """        if (!indiceUrl.startsWith("https://")) {
            mensagemRepositorio = "Endereço inválido. Use o endereço https do " +
                "índice do repositório, terminando em index.min.json. " +
                "Repositório sem https não é aceito por segurança."
            return
        }""",
    """        if (!indiceUrl.startsWith("https://")) {
            mensagemRepositorio = "Endereço inválido. Use o endereço https do " +
                "índice do repositório, terminando em index.pb ou " +
                "index.min.json. Repositório sem https não é aceito por " +
                "segurança."
            return
        }""",
    "mensagem endereco invalido",
)
trocar(
    """                    val meta = lerMetaRepositorio(candidato)
                    val lidas = lerIndice(candidato, meta)""",
    """                    val resultado = lerIndiceRepositorio(candidato)
                    val meta = resultado.meta ?: lerMetaRepositorio(candidato)
                    val lidas = resultado.extensoes""",
    "adicionar le index.pb",
)
trocar(
    """                } catch (e: Exception) {
                    Result.failure(
                        IllegalStateException(
                            "Não consegui ler esse endereço. Confira se ele termina " +
                                "em index.min.json e se a internet está funcionando.",
                        ),
                    )
                }""",
    """                } catch (e: Exception) {
                    Result.failure(
                        IllegalStateException(
                            "Não consegui ler esse endereço (" +
                                motivoErroLeitura(e) + "). Confira se ele " +
                                "termina em index.pb ou index.min.json e se " +
                                "a internet está funcionando.",
                        ),
                    )
                }""",
    "adicionar erro com motivo",
)

# --- Fontes: toda instalada aparece ---------------------------------------
trocar(
    """    val fontes = remember(
        estado.fontesCarregadas,
        estado.errosFontes,
        estado.extensoes,
    ) {""",
    """    val fontes = remember(
        estado.fontesCarregadas,
        estado.errosFontes,
        estado.extensoes,
        estado.instaladas,
        estado.carregandoFontes,
    ) {""",
    "fontes lembra instaladas",
)
trocar(
    """        (carregadas + comErro).sortedBy { it.nome.lowercase() }
    }""",
    """        // Nenhuma instalada some: se ela nao esta entre as
        // carregadas nem entre as com erro (loja que nao leu,
        // carregamento que falhou no meio), ela aparece com o
        // aviso em vez de sumir da lista, que era o erro do AniZen.
        val representados = (carregadas.map { it.pacote } +
            comErro.map { it.pacote }).toSet()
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
    }""",
    "instalada nao some de Fontes",
)

# Aviso de fonte oculta pelo filtro (escolha dele, mas visivel).
trocar(
    """        estado.erro?.let { erro ->
            Spacer(Modifier.height(8.dp))
            Text(text = erro, color = MaterialTheme.colorScheme.error)
        }
        Spacer(Modifier.height(8.dp))
        when {
            estado.carregando -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            fontes.isEmpty() -> {""",
    """        estado.erro?.let { erro ->
            Spacer(Modifier.height(8.dp))
            Text(text = erro, color = MaterialTheme.colorScheme.error)
        }
        val ocultasPeloFiltro = fontes.count {
            it.chaveFixada in estado.fontesDesativadas
        }
        if (ocultasPeloFiltro > 0) {
            Spacer(Modifier.height(8.dp))
            Text(
                text = ocultasPeloFiltro.toString() +
                    " fonte(s) oculta(s) pelo filtro de fontes. " +
                    "Toque no funil aqui em cima para mostrar.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Spacer(Modifier.height(8.dp))
        when {
            estado.carregando -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            fontes.isEmpty() -> {""",
    "aviso fonte oculta pelo filtro",
)

# --- Extensoes: instalada fora do catalogo aparece ------------------------
trocar(
    """    val instaladasVisiveis = estado.extensoes.filter { extensao ->
        extensao.pacote in estado.instaladas &&
            (estado.mostrarAdultas || !extensao.adulta) &&
            combinaBusca(extensao)
    }""",
    """    // Instalada cuja loja nao leu (ou que saiu do catalogo) nao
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
    val instaladasVisiveis = (estado.extensoes.filter { extensao ->
        extensao.pacote in estado.instaladas
    } + instaladasForaDoCatalogo).filter { extensao ->
        (estado.mostrarAdultas || !extensao.adulta) &&
            combinaBusca(extensao)
    }.sortedBy { it.nome.lowercase() }""",
    "instalada fora do catalogo aparece",
)

# --- item da extensao: aviso de conflito de assinatura --------------------
trocar(
    """    val versaoInstalada = estado.instaladas[extensao.pacote]
    val temAtualizacao = versaoInstalada != null &&
        compararVersoes(extensao.versao, versaoInstalada) > 0""",
    """    val versaoInstalada = estado.instaladas[extensao.pacote]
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
    }""",
    "dialogo conflito de assinatura",
)
trocar(
    """                    text = when {
                        temAtualizacao ->
                            "instalada " + versaoInstalada +
                                " \\u2022 nova " + extensao.versao""",
    """                    text = when {
                        temAtualizacao && extensao.conflitoAssinatura ->
                            "instalada " + versaoInstalada +
                                " \\u2022 nova " + extensao.versao +
                                " em outra loja"
                        temAtualizacao ->
                            "instalada " + versaoInstalada +
                                " \\u2022 nova " + extensao.versao""",
    "texto nova em outra loja",
)
trocar(
    """                    IconButton(onClick = { estado.instalar(context, escopo, extensao) }) {""",
    """                    IconButton(
                        onClick = {
                            if (temAtualizacao && extensao.conflitoAssinatura) {
                                mostrarConflito = true
                            } else {
                                estado.instalar(context, escopo, extensao)
                            }
                        },
                    ) {""",
    "botao atualizar avisa conflito",
)

# --- textos que citavam so index.min.json ---------------------------------
trocar(
    """                    text = "Nenhuma loja de extensões de anime cadastrada ainda. Toque em " +
                        "\\"Lojas de extensões\\" no menu e cole o endereço do índice " +
                        "(terminando em index.min.json), igual ao cadastro dos " +
                        "repositórios de mangá.",""",
    """                    text = "Nenhuma loja de extensões de anime cadastrada ainda. Toque em " +
                        "\\"Lojas de extensões\\" no menu e cole o endereço do índice " +
                        "(terminando em index.pb ou index.min.json), igual ao " +
                        "cadastro dos repositórios de mangá.",""",
    "texto nenhuma loja",
)
trocar(
    """                    text = "Cole o endereço do índice do repositório (terminando em " +
                        "index.min.json), igual ao cadastro dos repositórios de " +
                        "mangá. O app lê o índice antes de salvar, pra confirmar " +
                        "que é de anime.",""",
    """                    text = "Cole o endereço do índice do repositório (terminando em " +
                        "index.pb ou index.min.json), igual ao cadastro dos " +
                        "repositórios de mangá. O app lê o índice antes de " +
                        "salvar, pra confirmar que é de anime.",""",
    "texto colar endereco",
)
trocar(
    """                    placeholder = { Text("https://.../index.min.json") },""",
    """                    placeholder = { Text("https://.../index.pb") },""",
    "placeholder endereco",
)

# --- icone: url vazia nao vira imagem quebrada ----------------------------
trocar(
    """            iconeUrl != null -> {
                AsyncImage(""",
    """            !iconeUrl.isNullOrBlank() -> {
                AsyncImage(""",
    "icone url vazia",
)

if texto != original:
    ALVO.write_text(texto, encoding="utf-8")
    print("AnimeBrowseTab.kt atualizado")
else:
    print("nada mudou (ja aplicado)")
