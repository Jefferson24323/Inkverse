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

// Colagem de URL/chave costuma vir com espaco ou
// quebra de linha junto; nenhum dos dois faz parte
// do valor, entao sai tudo antes de validar/guardar.
fun limparValorConta(valor: String): String {
    return valor.filterNot { it.isWhitespace() }
}

// A URL do projeto precisa ser https; vazio limpa.
fun urlContaValida(url: String): Boolean {
    val limpa = limparValorConta(url)
    if (limpa.isEmpty()) return true
    val host = limpa.removePrefix("https://")
    return limpa.startsWith("https://") &&
        host.contains(".") && !host.startsWith(".") &&
        !host.endsWith(".")
}

// A chave publica pode ficar no aparelho; a secreta
// nunca. Projeto novo do Supabase usa Publishable
// (sb_publishable_) e Secret (sb_secret_); projeto
// antigo usa anon e service_role, as duas JWT com o
// papel no meio do token. Da pra recusar a errada
// antes de guardar nos dois formatos.
fun chavePareceServiceRole(chave: String): Boolean {
    val limpa = limparValorConta(chave)
    if (limpa.startsWith("sb_secret_")) return true
    if (limpa.contains("service_role")) return true
    val partes = limpa.split(".")
    if (partes.size != 3) return false
    return runCatching {
        val payload = Base64.getUrlDecoder().decode(partes[1])
        String(payload, Charsets.UTF_8).contains("service_role")
    }.getOrDefault(false)
}

// Chave publica valida: vazio limpa, publishable
// nova ou anon antiga (JWT com papel anon). Secret
// e service_role nunca, e texto qualquer tambem
// nao, pra colagem errada nao virar erro so no
// entrar.
fun chavePublicaValida(chave: String): Boolean {
    val limpa = limparValorConta(chave)
    if (limpa.isEmpty()) return true
    if (chavePareceServiceRole(limpa)) return false
    if (limpa.startsWith("sb_publishable_")) {
        val resto = limpa.removePrefix("sb_publishable_")
        return resto.length >= 10 &&
            resto.all { it.isLetterOrDigit() || it == '_' || it == '-' }
    }
    val partes = limpa.split(".")
    if (partes.size != 3) return false
    return runCatching {
        val payload = Base64.getUrlDecoder().decode(partes[1])
        String(payload, Charsets.UTF_8).contains("\"anon\"")
    }.getOrDefault(false)
}
