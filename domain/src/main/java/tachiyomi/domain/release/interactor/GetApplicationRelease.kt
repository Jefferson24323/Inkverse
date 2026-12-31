package tachiyomi.domain.release.interactor

import dev.zacsweers.metro.Inject
import tachiyomi.domain.release.model.Release
import tachiyomi.domain.release.service.ReleaseService

@Inject
class GetApplicationRelease(
    private val service: ReleaseService,
) {
    suspend fun await(arguments: Arguments): Result {
        val release = service.latest(arguments) ?: return Result.NoNewUpdate

        // Check if latest version is different from current version
        val isNewVersion = isNewVersion(
            arguments.isNightly,
            arguments.commitCount,
            arguments.versionName,
            release.version,
        )
        return when {
            isNewVersion -> Result.NewUpdate(release)
            else -> Result.NoNewUpdate
        }
    }

    private fun isNewVersion(
        isNightly: Boolean,
        commitCount: Int,
        versionName: String,
        versionTag: String,
    ): Boolean {
        // Removes prefixes like "r" or "v"
        val newVersion = versionTag.replace("[^\\d.]".toRegex(), "")
        return if (isNightly) {
            // Nightly builds: based on releases in "mihonapp/mihon-preview" repo
            // tagged as something like "r1234"
            newVersion.toInt() > commitCount
        } else {
            // Release builds: based on releases in "mihonapp/mihon" repo
            // tagged as something like "v0.1.2"
            val oldVersion = versionName.replace("[^\\d.]".toRegex(), "")
            val nova = normalizarVersao(newVersion)
            val atual = normalizarVersao(oldVersion)
            if (nova.isEmpty() || atual.isEmpty()) return false
            val tamanho = maxOf(nova.size, atual.size)
            for (index in 0 until tamanho) {
                val n = nova.getOrElse(index) { 0 }
                val a = atual.getOrElse(index) { 0 }
                if (n != a) return n > a
            }
            false
        }
    }

    // INKVERSE: numeracao antiga (6.1.4, 5.4) e mapeada para a
    // sequencia atual (0.6.4, 0.5.4) antes de comparar.
    private fun normalizarVersao(versao: String): List<Int> {
        val partes = versao.split(".").mapNotNull { it.toIntOrNull() }
        if (partes.isEmpty()) return emptyList()
        return if (partes[0] == 0) {
            partes
        } else if (partes.size >= 3) {
            listOf(0, partes[0], partes[2])
        } else {
            listOf(0) + partes
        }
    }

    data class Arguments(
        val isFoss: Boolean,
        val isNightly: Boolean,
        val commitCount: Int,
        val versionName: String,
        val repository: String,
        val forceCheck: Boolean = false,
    )

    sealed interface Result {
        data class NewUpdate(val release: Release) : Result
        data object NoNewUpdate : Result
        data object OsTooOld : Result
    }
}
