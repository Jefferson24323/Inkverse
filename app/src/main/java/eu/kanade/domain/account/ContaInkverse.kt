package eu.kanade.domain.account

import java.util.Base64

// INKVERSE pacote 220 (Etapa 2): contrato de conta e
// sincronizacao independente de fornecedor. O backend
// decidido e o Supabase, mas nenhum SDK entra nesta
// fundacao e nenhuma chamada de rede e feita: sem
// configuracao colada pelo dono, o estado e
// NAO_CONFIGURADA e o app continua local.

// INKVERSE pacote 313: conta pronta pra todo
// mundo, sem colar nada (escolha dele em
// 2027-01-01). O endereco do projeto INKVERSE
// vem dentro do app e a chave publica
// (Publishable) dele entra na constante abaixo:
// quem instala so cria a conta com e-mail e
// senha. A Publishable pode ir dentro do app -
// ela so deixa cada conta ver o que e dela, com
// as regras de acesso no servidor. A Secret e a
// service_role nunca entram, em lugar nenhum.
// FALTA: ele mandar a Publishable uma vez pra
// preencher esta constante; ate la ela fica
// vazia e aparelho novo sem nada salvo segue
// nao configurado, sem quebrar.
const val CONTA_URL_PADRAO =
    "https://ckrqrdqxcyzjjebcjqo.supabase.co"
const val CONTA_CHAVE_PUBLICA_PADRAO = ""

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
            url = urlContaEfetiva(
                preferencias.supabaseUrl.get(),
            ),
            chavePublica = chaveContaEfetiva(
                preferencias.supabaseChavePublica.get(),
            ),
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

// INKVERSE pacote 273: arruma a URL colada antes
// de validar, guardar e usar. Aspas da colagem
// saem, endereco sem esquema ganha https://,
// maiusculas do host viram minusculas e caminho,
// consulta e fragmento saem (fica so esquema e
// host). Link do painel do Supabase colado por
// engano vira o endereco do projeto.
fun normalizarUrlConta(valor: String): String {
    val limpa = limparValorConta(valor)
        .trim('"', '\'', '`', '<', '>', '(', ')', '[', ']')
    if (limpa.isEmpty()) return ""
    val painel = "supabase.com/dashboard/project/"
    val posicaoPainel = limpa.lowercase().indexOf(painel)
    if (posicaoPainel >= 0) {
        val referencia = limpa
            .substring(posicaoPainel + painel.length)
            .takeWhile { it.isLetterOrDigit() }
        if (referencia.isNotEmpty()) {
            return "https://" + referencia.lowercase() +
                ".supabase.co"
        }
    }
    val comEsquema = if (limpa.contains("://")) {
        limpa
    } else {
        "https://" + limpa
    }
    val esquema = comEsquema.substringBefore("://").lowercase()
    val host = comEsquema.substringAfter("://")
        .substringBefore("/")
        .substringBefore("?")
        .substringBefore("#")
        .substringBefore(":")
        .lowercase()
        .removePrefix("www.")
        .trimEnd('.')
    if (host.isEmpty()) return comEsquema
    return esquema + "://" + host
}

// A URL do projeto precisa ser https com host de
// verdade; vazio limpa. Rotulo so com letra,
// numero e hifen, sem comecar ou terminar com
// hifen, e final com pelo menos duas letras:
// colagem errada e recusada aqui, nao vira erro
// de DNS no entrar.
fun urlContaValida(url: String): Boolean {
    val limpa = normalizarUrlConta(url)
    if (limpa.isEmpty()) return true
    if (!limpa.startsWith("https://")) return false
    val rotulos = limpa.removePrefix("https://").split(".")
    if (rotulos.size < 2) return false
    val rotuloRuim = rotulos.any { rotulo ->
        rotulo.isEmpty() || rotulo.startsWith("-") ||
            rotulo.endsWith("-") ||
            !rotulo.all { it.isLetterOrDigit() || it == '-' }
    }
    if (rotuloRuim) return false
    val fim = rotulos.last()
    return fim.length >= 2 && fim.all { it.isLetter() }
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

// INKVERSE pacote 313: valor salvo no aparelho
// manda por cima do padrao (trocar o projeto
// continua possivel); sem valor salvo valido,
// vale o projeto INKVERSE que vem no app.
// Apagar o valor salvo volta pro padrao.
fun urlContaEfetiva(salva: String): String {
    val limpa = normalizarUrlConta(salva)
    return if (limpa.isNotEmpty() && urlContaValida(limpa)) {
        limpa
    } else {
        CONTA_URL_PADRAO
    }
}

fun chaveContaEfetiva(salva: String): String {
    val limpa = limparValorConta(salva)
    return if (limpa.isNotEmpty() &&
        chavePublicaValida(limpa)
    ) {
        limpa
    } else {
        limparValorConta(CONTA_CHAVE_PUBLICA_PADRAO)
    }
}
