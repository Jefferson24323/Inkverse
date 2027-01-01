package eu.kanade.domain.account

import java.util.Base64

// INKVERSE pacote 220 (Etapa 2): contrato de conta e
// sincronizacao independente de fornecedor. O backend
// decidido e o Supabase, mas nenhum SDK entra nesta
// fundacao e nenhuma chamada de rede e feita: sem
// configuracao colada pelo dono, o estado e
// NAO_CONFIGURADA e o app continua local.

enum class EstadoConta {
    NAO_CONFIGURADA,
    DESCONECTADA,
    CONECTADA,
}

data class ConfiguracaoConta(
    val url: String,
    val chavePublica: String,
) {
    val configurada: Boolean
        get() = url.isNotBlank() && chavePublica.isNotBlank()
}

interface ContaRepositorio {
    fun configuracao(): ConfiguracaoConta

    fun estado(): EstadoConta
}

class ContaLocalRepositorio(
    private val preferencias: ContaPreferences,
) : ContaRepositorio {

    override fun configuracao(): ConfiguracaoConta {
        return ConfiguracaoConta(
            url = preferencias.supabaseUrl.get().trim(),
            chavePublica = preferencias.supabaseChavePublica.get().trim(),
        )
    }

    override fun estado(): EstadoConta {
        if (preferencias.sessaoTokenAcesso.get().isNotBlank() &&
            preferencias.sessaoEmail.get().isNotBlank()
        ) {
            return EstadoConta.CONECTADA
        }
        return if (configuracao().configurada) {
            EstadoConta.DESCONECTADA
        } else {
            EstadoConta.NAO_CONFIGURADA
        }
    }
}

// A URL do projeto precisa ser https; vazio limpa.
fun urlContaValida(url: String): Boolean {
    val limpa = url.trim()
    return limpa.isEmpty() ||
        (limpa.startsWith("https://") && limpa.contains("."))
}

// A chave publica (anon) pode ficar no aparelho; a de
// servico (service_role) nunca. As duas sao JWT: o
// papel vai no meio do token, entao da pra recusar a
// errada antes de guardar.
fun chavePareceServiceRole(chave: String): Boolean {
    val limpa = chave.trim()
    if (limpa.contains("service_role")) return true
    val partes = limpa.split(".")
    if (partes.size != 3) return false
    return runCatching {
        val payload = Base64.getUrlDecoder().decode(partes[1])
        String(payload, Charsets.UTF_8).contains("service_role")
    }.getOrDefault(false)
}
