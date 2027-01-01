package eu.kanade.domain.extension.interactor

import dev.zacsweers.metro.Inject
import eu.kanade.domain.extension.model.Extensions
import eu.kanade.domain.source.service.SourcePreferences
import eu.kanade.tachiyomi.extension.ExtensionManager
import eu.kanade.tachiyomi.extension.model.Extension
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.combine

@Inject
class GetExtensionsByType(
    private val preferences: SourcePreferences,
    private val extensionManager: ExtensionManager,
) {

    fun subscribe(): Flow<Extensions> {
        return combine(
            preferences.enabledLanguages.changes(),
            preferences.enabledContentWarnings.changes(),
            extensionManager.loadedExtensionsFlow,
            extensionManager.notLoadedExtensionsFlow,
            extensionManager.availableExtensionsFlow,
        ) { enabledLanguages, enabledContentWarnings, _loaded, _notLoaded, _available ->
            val byName = compareBy<Extension, String>(String.CASE_INSENSITIVE_ORDER) { it.name }

            val (loadedUpdates, loaded) = _loaded.partition { it.hasUpdate }
            val (notLoadedUpdates, notLoaded) = _notLoaded.partition { it.hasUpdate }

            val updates = (loadedUpdates + notLoadedUpdates).sortedWith(byName)

            val installedSignatures = (_loaded + _notLoaded).groupBy({ it.pkgName }, { it.signatures })
            val notInstalled = _available.filter { extension ->
                installedSignatures[extension.pkgName].orEmpty().none { extension.store.signingKey in it }
            }
            // INKVERSE pacote 250: contar o que esta
            // escondido por escolha dele, por motivo.
            val hiddenByContentWarning = notInstalled.count {
                it.contentWarning !in enabledContentWarnings
            }
            val allowed = notInstalled.filter {
                it.contentWarning in enabledContentWarnings
            }
            val hiddenLanguages = allowed
                .flatMap { it.sources }
                .map { it.lang }
                .filter { it !in enabledLanguages }
                .toSet()
            val hiddenByLanguage = allowed.sumOf { ext ->
                ext.sources.count { it.lang !in enabledLanguages }
            }
            val available = allowed
                .flatMap { ext ->
                    ext.sources.filter { it.lang in enabledLanguages }
                        .map {
                            ext.copy(
                                name = it.name,
                                lang = it.lang,
                                pkgName = "${ext.pkgName}-${it.id}",
                                sources = listOf(it),
                            )
                        }
                }
                .sortedWith(
                    compareBy<Extension.Available, String>(String.CASE_INSENSITIVE_ORDER) { it.name }
                        .thenBy { it.store.signingKey },
                )

            // INKVERSE pacote 263: o que idioma/18+
            // escondem, no mesmo formato da lista, so
            // pra busca explicita atravessar o filtro.
            val hiddenAvailable = notInstalled
                .flatMap { ext ->
                    ext.sources.filter { fonte ->
                        ext.contentWarning !in enabledContentWarnings ||
                            fonte.lang !in enabledLanguages
                    }.map { fonte ->
                        ext.copy(
                            name = fonte.name,
                            lang = fonte.lang,
                            pkgName = "${ext.pkgName}-${fonte.id}",
                            sources = listOf(fonte),
                        )
                    }
                }

            Extensions(
                updates = updates,
                loaded = loaded.sortedWith(compareBy<Extension.Loaded> { !it.isObsolete }.then(byName)),
                available = available,
                notLoaded = notLoaded.sortedWith(byName),
                hiddenByLanguage = hiddenByLanguage,
                hiddenLanguages = hiddenLanguages,
                hiddenByContentWarning = hiddenByContentWarning,
                hiddenAvailable = hiddenAvailable,
                catalogoTotal = _available.size,
            )
        }
    }
}
