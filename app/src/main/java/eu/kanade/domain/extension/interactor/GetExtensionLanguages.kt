package eu.kanade.domain.extension.interactor

import dev.zacsweers.metro.Inject
import eu.kanade.domain.source.service.SourcePreferences
import eu.kanade.tachiyomi.extension.ExtensionManager
import eu.kanade.tachiyomi.util.system.LocaleHelper
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.combine

// INKVERSE pacote 296: idioma da folha Filtrar
// com as fontes dele, instaladas marcadas, pra
// expandir na propria folha.
data class IdiomaExtensoesFontes(
    val idioma: String,
    val fontes: List<FonteIdiomaExtensao>,
) {
    val total: Int get() = fontes.size
}

data class FonteIdiomaExtensao(
    val nome: String,
    val instalada: Boolean,
)

@Inject
class GetExtensionLanguages(
    private val preferences: SourcePreferences,
    private val extensionManager: ExtensionManager,
) {
    fun subscribe(): Flow<List<IdiomaExtensoesFontes>> {
        return combine(
            preferences.enabledLanguages.changes(),
            extensionManager.availableExtensionsFlow,
            extensionManager.loadedExtensionsFlow,
            extensionManager.notLoadedExtensionsFlow,
        ) { enabledLanguage, available, loaded, notLoaded ->
            // INKVERSE pacote 296: todo idioma das
            // lojas cadastradas, nao so o do
            // catalogo pra instalar: entra fonte ja
            // instalada e idioma de dentro de
            // extensao multi-idioma.
            val mapa = mutableMapOf<
                String,
                MutableMap<String, Boolean>,
                >()
            fun registrar(
                idioma: String,
                nome: String,
                instalada: Boolean,
            ) {
                val fontes = mapa.getOrPut(idioma) {
                    mutableMapOf()
                }
                fontes[nome] =
                    (fontes[nome] ?: false) || instalada
            }
            available.forEach { extensao ->
                registrar(extensao.lang, extensao.name, false)
                extensao.sources.forEach { fonte ->
                    registrar(fonte.lang, fonte.name, false)
                }
            }
            loaded.forEach { extensao ->
                registrar(extensao.lang, extensao.name, true)
                extensao.sources.forEach { fonte ->
                    registrar(fonte.lang, fonte.name, true)
                }
            }
            notLoaded.forEach { extensao ->
                registrar(
                    extensao.lang.orEmpty(),
                    extensao.name,
                    true,
                )
            }
            mapa.entries
                .sortedWith(
                    compareBy<Map.Entry<String, *>> {
                        it.key !in enabledLanguage
                    }.thenComparator { a, b ->
                        LocaleHelper.comparator(a.key, b.key)
                    },
                )
                .map { (idioma, fontes) ->
                    IdiomaExtensoesFontes(
                        idioma = idioma,
                        fontes = fontes.entries
                            .sortedBy { it.key.lowercase() }
                            .map { (nome, instalada) ->
                                FonteIdiomaExtensao(
                                    nome = nome,
                                    instalada = instalada,
                                )
                            },
                    )
                }
        }
    }
}
