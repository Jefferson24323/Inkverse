package tachiyomi.data.release

import android.os.Build
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.ContributesBinding
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.SingleIn
import eu.kanade.tachiyomi.network.GET
import eu.kanade.tachiyomi.network.HttpException
import eu.kanade.tachiyomi.network.NetworkHelper
import eu.kanade.tachiyomi.network.await
import eu.kanade.tachiyomi.network.parseAs
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import okhttp3.CacheControl
import okhttp3.Headers
import tachiyomi.domain.release.interactor.GetApplicationRelease
import tachiyomi.domain.release.model.Release
import tachiyomi.domain.release.service.ReleaseService
import java.io.IOException

@Inject
@SingleIn(AppScope::class)
@ContributesBinding(AppScope::class)
class ReleaseServiceImpl(
    private val networkService: NetworkHelper,
    private val json: Json,
) : ReleaseService {

    override suspend fun latest(arguments: GetApplicationRelease.Arguments): Release? {
        val release = withContext(Dispatchers.IO) {
            buscarRelease(arguments)
        }

        val asset = getAsset(release = release, isFoss = arguments.isFoss) ?: return null
        // INKVERSE (Etapa 10): so aceita links oficiais do repositorio.
        val base = "https://github.com/${arguments.repository}/releases/"
        if (!release.releaseLink.startsWith(base) ||
            !asset.downloadLink.startsWith(base + "download/")
        ) {
            return null
        }

        return Release(
            version = release.version,
            info = formatarNotasVersao(
                release.info.substringBeforeLast("<!-->").replace(gitHubUsernameMentionRegex) { mention ->
                    "[${mention.value}](https://github.com/${mention.value.substring(1)})"
                },
            ),
            releaseLink = release.releaseLink,
            downloadLink = asset.downloadLink,
            publishedAt = release.publishedAt,
            channel = if (release.prerelease) "beta" else "stable",
            downloadSize = asset.size,
            sha256 = asset.digest?.removePrefix("sha256:")?.lowercase().orEmpty(),
        )
    }

    // INKVERSE pacote 338: a API do GitHub sem conta aceita
    // 60 consultas por hora por endereco de rede. Na rede
    // movel o endereco e compartilhado com muita gente, o
    // limite estoura e a consulta volta 403 (print dele de
    // 2027-01-02, "HTTP error 403" ao procurar a versao
    // nova). Nesse caso a procura cai pra rota sem API: o
    // redirecionamento de releases/latest diz a versao, a
    // lista de arquivos da release traz nome, tamanho,
    // data e o SHA-256, e as notas vem do NOVIDADES.md da
    // propria versao. Origem, canal, data, tamanho e
    // SHA-256 continuam mostrados antes de baixar, e o
    // download continua so depois que ele aceita.
    private suspend fun buscarRelease(
        arguments: GetApplicationRelease.Arguments,
    ): GithubRelease {
        val cabecalhos = Headers.Builder()
            .add("Accept", "application/vnd.github+json")
            .add("X-GitHub-Api-Version", "2022-11-28")
            .add("User-Agent", "INKVERSE-Android")
            .build()
        val resposta = networkService.client
            .newCall(
                GET(
                    "https://api.github.com/repos/${arguments.repository}/releases/latest",
                    cabecalhos,
                ),
            )
            .await()
        if (resposta.isSuccessful) {
            return with(json) { resposta.parseAs<GithubRelease>() }
        }
        val codigo = resposta.code
        val liberaEm = resposta.header("X-RateLimit-Reset")?.toLongOrNull()
        resposta.close()
        if (codigo != 403 && codigo != 429) {
            throw HttpException(codigo)
        }
        buscarSemApi(arguments)?.let { return it }
        val minutos = liberaEm?.let {
            ((it * 1000 - System.currentTimeMillis()) / 60_000).coerceAtLeast(1)
        }
        throw IOException(
            "O GitHub limitou as consultas sem conta nesta rede" +
                (minutos?.let { "; tente de novo em cerca de $it min" } ?: "") +
                ", troque de rede ou baixe a versao nova pelo navegador em " +
                "github.com/${arguments.repository}/releases/latest.",
        )
    }

    private suspend fun buscarSemApi(
        arguments: GetApplicationRelease.Arguments,
    ): GithubRelease? {
        val repositorio = arguments.repository
        val semRedirect = networkService.client.newBuilder()
            .followRedirects(false)
            .followSslRedirects(false)
            .build()
        val resposta = semRedirect
            .newCall(
                GET(
                    "https://github.com/$repositorio/releases/latest",
                    cache = CacheControl.FORCE_NETWORK,
                ),
            )
            .await()
        val destino = resposta.header("Location")
        val codigo = resposta.code
        resposta.close()
        val prefixo = "https://github.com/$repositorio/releases/tag/"
        if (codigo !in 300..399 || destino == null || !destino.startsWith(prefixo)) {
            return null
        }
        val tag = destino.removePrefix(prefixo)
            .substringBefore('/')
            .substringBefore('?')
        if (tag.isBlank()) {
            return null
        }
        val html = baixarTexto(
            "https://github.com/$repositorio/releases/expanded_assets/$tag",
        ) ?: return null
        val assets = analisarAssets(html, repositorio, tag)
        if (assets.isEmpty()) {
            return null
        }
        val notas = baixarTexto(
            "https://raw.githubusercontent.com/$repositorio/$tag/NOVIDADES.md",
        )?.replace(Regex("<!--.*?-->", RegexOption.DOT_MATCHES_ALL), "")
            ?.trim()
            .orEmpty()
        val publicadoEm = Regex("""datetime="([^"]+)""")
            .find(html)
            ?.groupValues
            ?.get(1)
            .orEmpty()
        return GithubRelease(
            version = tag,
            info = notas,
            releaseLink = "https://github.com/$repositorio/releases/tag/$tag",
            assets = assets,
            publishedAt = publicadoEm,
            prerelease = false,
        )
    }

    private suspend fun baixarTexto(url: String): String? {
        val resposta = networkService.client
            .newCall(GET(url, cache = CacheControl.FORCE_NETWORK))
            .await()
        if (!resposta.isSuccessful) {
            resposta.close()
            return null
        }
        return resposta.body.string()
    }

    private fun analisarAssets(
        html: String,
        repositorio: String,
        tag: String,
    ): List<GitHubAsset> {
        val padrao = Regex(
            """href="((?:https://github\.com)?/[^\"]+/releases/download/[^\"]+\.apk)""",
        )
        val links = padrao.findAll(html).toList()
        return links.mapIndexedNotNull { indice, achado ->
            val caminho = achado.groupValues[1].removePrefix("https://github.com")
            val download = "https://github.com$caminho"
            if (!download.startsWith(
                    "https://github.com/$repositorio/releases/download/$tag/",
                )
            ) {
                return@mapIndexedNotNull null
            }
            val fim = links.getOrNull(indice + 1)?.range?.first ?: html.length
            val trecho = html.substring(achado.range.first, fim)
            val sha = Regex("sha256:([0-9a-f]{64})").find(trecho)?.groupValues?.get(1)
            GitHubAsset(
                name = caminho.substringAfterLast('/'),
                downloadLink = download,
                size = analisarTamanho(trecho),
                digest = sha?.let { "sha256:$it" },
            )
        }
    }

    private fun analisarTamanho(trecho: String): Long {
        val achado = Regex("""([0-9]+(?:[.,][0-9]+)?)\s*(GB|MB|KB|Bytes)""")
            .find(trecho) ?: return 0
        val valor = achado.groupValues[1].replace(',', '.').toDoubleOrNull() ?: return 0
        val fator = when (achado.groupValues[2]) {
            "GB" -> 1_000_000_000.0
            "MB" -> 1_000_000.0
            "KB" -> 1_000.0
            else -> 1.0
        }
        return (valor * fator).toLong()
    }

    private fun getAsset(release: GithubRelease, isFoss: Boolean): GitHubAsset? {
        val map = release.assets.associate { asset ->
            BUILD_TYPES.find { "-$it" in asset.name } to asset
        }

        return if (!isFoss) {
            map[Build.SUPPORTED_ABIS[0]] ?: map[null]
        } else {
            map[FOSS]
        }
    }

    companion object {
        private const val FOSS = "foss"
        private val BUILD_TYPES = listOf(FOSS, "arm64-v8a", "armeabi-v7a", "x86_64", "x86")

        /**
         * Regular expression that matches a mention to a valid GitHub username, like it's
         * done in GitHub Flavored Markdown. It follows these constraints:
         *
         * - Alphanumeric with single hyphens (no consecutive hyphens)
         * - Cannot begin or end with a hyphen
         * - Max length of 39 characters
         *
         * Reference: https://stackoverflow.com/a/30281147
         */
        private val gitHubUsernameMentionRegex = """\B@([a-z0-9](?:-(?=[a-z0-9])|[a-z0-9]){0,38}(?<=[a-z0-9]))"""
            .toRegex(RegexOption.IGNORE_CASE)
    }
}

/**
 * INKVERSE: as notas coladas no campo de uma linha do workflow de
 * release chegam achatadas (sem quebras de linha, itens separados
 * por "•"). Reconstrói a formatação para a tela de atualização
 * mostrar títulos, itens e respiro entre seções. Notas que já vêm
 * em markdown (títulos com #, listas com -) passam intactas.
 */
private fun formatarNotasVersao(texto: String): String {
    var notas = texto.replace("\r\n", "\n").trim()
    if (!notas.contains('\n')) {
        // Linhas em branco viraram espaço duplo ao achatar.
        notas = notas.replace(Regex(" {2,}"), "\n\n")
    }
    notas = notas
        .replace(Regex("(?m)^\\s*•\\s+"), "- ")
        .replace(" • ", "\n- ")

    val linhas = notas.lines().map { it.trim() }
    val resultado = StringBuilder()
    var anterior = ""
    for (linha in linhas) {
        if (linha.isEmpty()) {
            if (anterior.isNotEmpty()) resultado.append("\n")
            anterior = ""
            continue
        }
        val ehTituloSecao = !linha.startsWith("-") && !linha.startsWith("#") &&
            linha.length <= 80 &&
            (linha.first().isHighSurrogate() || linha.first().code > 0x2500)
        val formatada = if (ehTituloSecao) "## $linha" else linha
        val precisaRespiro = anterior.isNotEmpty() &&
            (ehTituloSecao || (formatada.startsWith("- ") && !anterior.startsWith("- ")))
        if (resultado.isNotEmpty()) {
            resultado.append(if (precisaRespiro) "\n\n" else "\n")
        }
        resultado.append(formatada)
        anterior = formatada
    }
    return resultado.toString()
}
