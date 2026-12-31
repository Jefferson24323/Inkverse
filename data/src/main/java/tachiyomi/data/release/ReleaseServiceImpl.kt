package tachiyomi.data.release

import android.os.Build
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.ContributesBinding
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.SingleIn
import eu.kanade.tachiyomi.network.GET
import eu.kanade.tachiyomi.network.NetworkHelper
import eu.kanade.tachiyomi.network.awaitSuccess
import eu.kanade.tachiyomi.network.parseAs
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import tachiyomi.domain.release.interactor.GetApplicationRelease
import tachiyomi.domain.release.model.Release
import tachiyomi.domain.release.service.ReleaseService

@Inject
@SingleIn(AppScope::class)
@ContributesBinding(AppScope::class)
class ReleaseServiceImpl(
    private val networkService: NetworkHelper,
    private val json: Json,
) : ReleaseService {

    override suspend fun latest(arguments: GetApplicationRelease.Arguments): Release? {
        val release = withContext(Dispatchers.IO) {
            with(json) {
                networkService.client
                    .newCall(GET("https://api.github.com/repos/${arguments.repository}/releases/latest"))
                    .awaitSuccess()
                    .parseAs<GithubRelease>()
            }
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
