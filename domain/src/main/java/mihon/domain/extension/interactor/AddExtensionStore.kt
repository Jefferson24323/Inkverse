package mihon.domain.extension.interactor

import dev.zacsweers.metro.Inject
import mihon.domain.extension.repository.ExtensionStoreRepository

@Inject
class AddExtensionStore(
    private val repository: ExtensionStoreRepository,
) {
    suspend operator fun invoke(indexUrl: String): Result<Unit> {
        // INKVERSE pacote 243 (Etapa 11): loja de extensoes
        // so por https, igual ao lado anime. Indice http pode
        // ser trocado no caminho (MITM) junto da chave de
        // assinatura que o app passa a confiar.
        val url = indexUrl.trim()
        if (!url.startsWith("https://", ignoreCase = true)) {
            return Result.failure(
                IllegalArgumentException(
                    "Endereço sem https recusado por segurança. " +
                        "Use o endereço https da loja de extensões.",
                ),
            )
        }
        return repository.insert(url)
    }
}
