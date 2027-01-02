package eu.kanade.tachiyomi.extension.model

import eu.kanade.tachiyomi.source.Source
import mihon.domain.extension.model.ContentWarning
import mihon.domain.extension.model.ExtensionStore
import tachiyomi.domain.source.model.StubSource
import tachiyomi.domain.source.model.languageOf
import kotlin.math.round

sealed interface Extension {

    val name: String
    val pkgName: String
    val versionName: String
    val versionCode: Long
    val libVersion: Double?
    val lang: String?
    val contentWarning: ContentWarning

    /**
     * An extension whose apk is on the device, whether or not it ended up being loaded.
     */
    sealed interface Installed : Extension {
        val isShared: Boolean

        /** SHA-256 digests of the certificates its apk is signed with. */
        val signatures: List<String>

        val hasUpdate: Boolean

        val store: ExtensionStore?

        /**
         * The newest listing of this extension among the stores whose signing key it's signed with. An
         * apk from any other store can't replace it, so only these are where its updates come from.
         */
        fun findListing(available: Collection<Available>): Available? {
            return available
                .filter { it.pkgName == pkgName && it.store.signingKey in signatures }
                .maxWithOrNull(compareBy<Available> { it.versionCode }.thenBy { it.libVersion })
        }

        fun findUpdate(available: Collection<Available>): Available? {
            val installedLibVersion = libVersion
            return findListing(available)?.takeIf {
                it.versionCode > versionCode || (installedLibVersion != null && it.libVersion > installedLibVersion)
            }
        }
    }

    /**
     * An extension that isn't on the device yet, as listed by an [ExtensionStore].
     */
    data class Available(
        override val name: String,
        override val pkgName: String,
        override val versionName: String,
        override val versionCode: Long,
        override val libVersion: Double,
        override val lang: String,
        override val contentWarning: ContentWarning,
        val sources: List<Source>,
        val apkUrl: String,
        val iconUrl: String,
        val store: ExtensionStore,
    ) : Extension {

        data class Source(
            val id: Long,
            val lang: String,
            val name: String,
            val baseUrl: String,
        ) {
            fun toStubSource(): StubSource {
                return StubSource(
                    id = this.id,
                    language = languageOf(this.lang),
                    name = this.name,
                )
            }
        }
    }

    /**
     * An installed extension whose sources are registered and usable.
     */
    data class Loaded(
        override val name: String,
        override val pkgName: String,
        override val versionName: String,
        override val versionCode: Long,
        override val libVersion: Double,
        override val lang: String,
        override val contentWarning: ContentWarning,
        override val isShared: Boolean,
        override val signatures: List<String>,
        val pkgFactory: String?,
        val sources: List<Source>,
        override val hasUpdate: Boolean = false,
        val isObsolete: Boolean = false,
        override val store: ExtensionStore? = null,
    ) : Installed

    /**
     * An installed extension that was never loaded, so it provides no sources. [lang] is derived
     * from the sources and [libVersion] from metadata, so neither is always known here.
     */
    data class NotLoaded(
        override val name: String,
        override val pkgName: String,
        override val versionName: String,
        override val versionCode: Long,
        override val isShared: Boolean,
        override val contentWarning: ContentWarning,
        override val signatures: List<String>,
        override val libVersion: Double? = null,
        override val lang: String? = null,
        override val hasUpdate: Boolean = false,
        override val store: ExtensionStore? = null,
        val reason: Reason,
    ) : Installed {

        sealed interface Reason {
            /** Signature isn't trusted yet. Resolvable by the user accepting it. */
            data class Untrusted(val signatureHash: String) : Reason

            /** Its [contentWarning] isn't one the user chose to load. */
            data object Filtered : Reason

            /** No signature to check against at all. */
            data object Unsigned : Reason

            /** Built against an extension lib this app version can't run. */
            data object UnsupportedLibVersion : Reason

            /** Required package metadata is missing. */
            data object Malformed : Reason

            /** Threw while its classes or sources were being instantiated. */
            data class Failed(val message: String, val stackTrace: String) : Reason
        }
    }
}

// INKVERSE pacote 349: a lib da extensao de manga
// chega de varios jeitos ("1.6" no catalogo novo,
// 16 em loja que usa o formato inteiro, numero ou
// texto no metadata do APK, e extensao antiga da
// lib 1.4 as vezes sem metadata nenhum). Ler tudo
// do mesmo jeito, com a versao do APK de reserva,
// igual ao Mihon de antes e ao AniZen. Devolve
// null quando nao da pra saber, em vez de quebrar
// a leitura da loja inteira.
fun extensionLibVersion(raw: Any?, versionName: String? = null): Double? {
    fun parse(text: String?): Double? {
        val clean = text?.trim()?.removePrefix("v")?.removePrefix("V")
            ?.takeIf { it.isNotEmpty() } ?: return null
        val asInt = clean.toIntOrNull()
        if (asInt != null) {
            return if (asInt >= 10) asInt / 10.0 else asInt.toDouble()
        }
        val parts = clean.split('.', '-', '_', ' ')
            .mapNotNull { it.toIntOrNull() }
        if (parts.isEmpty()) return null
        val value = if (parts.size == 1) {
            parts[0].toDouble()
        } else {
            parts[0] + parts[1] / 10.0
        }
        return round(value * 10) / 10
    }
    return parse(raw?.toString())
        ?: parse(versionName?.substringBeforeLast('.', ""))
}
