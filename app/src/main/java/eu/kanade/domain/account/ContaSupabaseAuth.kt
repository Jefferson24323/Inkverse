package eu.kanade.domain.account

import eu.kanade.tachiyomi.network.dohCloudflare
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.IOException
import java.net.SocketTimeoutException
import java.net.UnknownHostException
import java.util.concurrent.TimeUnit

// INKVERSE pacote 261 (Etapa 2): login de verdade no
// Supabase Auth por REST, com o OkHttp que o app ja
// tem e nenhum SDK novo. Usa so a URL e a chave
// publica (anon) que o dono colou neste aparelho; a
// sessao fica guardada so aqui e a senha nunca e
// guardada. Cliente proprio, sem interceptor de log,
// pra token nao ir parar em log nenhum. Sem conta o
// app continua inteiro local (local-first).

data class SessaoConta(
    val email: String,
    val tokenAcesso: String,
    val tokenRenovacao: String,
    val expiraEmMillis: Long,
)

class ContaSupabaseAuth(
    private val preferencias: ContaPreferences,
) {

    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .build()
    }

    // INKVERSE pacote 273: reserva com o DNS seguro
    // do resto do app, so pra quando o DNS do
    // aparelho/operadora nao resolve o projeto.
    private val clienteDnsSeguro: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .dohCloudflare()
            .build()
    }

    fun sessaoSalva(): SessaoConta? {
        val token = preferencias.sessaoTokenAcesso.get().trim()
        val email = preferencias.sessaoEmail.get().trim()
        if (token.isEmpty() || email.isEmpty()) return null
        return SessaoConta(
            email = email,
            tokenAcesso = token,
            tokenRenovacao = preferencias.sessaoTokenRenovacao.get().trim(),
            expiraEmMillis = preferencias.sessaoExpiraEm.get(),
        )
    }

    suspend fun entrar(email: String, senha: String): Result<String> {
        return autenticar(
            caminho = "/auth/v1/token?grant_type=password",
            corpo = JSONObject()
                .put("email", email.trim())
                .put("password", senha),
        )
    }

    suspend fun criarConta(email: String, senha: String): Result<String> {
        return autenticar(
            caminho = "/auth/v1/signup",
            corpo = JSONObject()
                .put("email", email.trim())
                .put("password", senha),
        )
    }

    // Sessao valida pra usar agora: renova se venceu.
    // Sem sessao ou renovacao recusada, limpa e devolve
    // null; o app segue local do mesmo jeito.
    suspend fun sessaoValida(): SessaoConta? {
        val sessao = sessaoSalva() ?: return null
        if (System.currentTimeMillis() < sessao.expiraEmMillis - MARGEM_MILLIS) {
            return sessao
        }
        if (sessao.tokenRenovacao.isEmpty()) {
            limparSessao()
            return null
        }
        val resultado = autenticar(
            caminho = "/auth/v1/token?grant_type=refresh_token",
            corpo = JSONObject().put("refresh_token", sessao.tokenRenovacao),
        )
        return if (resultado.isSuccess) sessaoSalva() else null
    }

    suspend fun sair() {
        val sessao = sessaoSalva()
        val configuracao = configuracao()
        if (sessao != null && configuracao != null) {
            runCatching {
                chamar(
                    url = configuracao.first + "/auth/v1/logout",
                    chavePublica = configuracao.second,
                    corpo = JSONObject(),
                    tokenAcesso = sessao.tokenAcesso,
                )
            }
        }
        limparSessao()
    }

    private fun limparSessao() {
        preferencias.sessaoEmail.set("")
        preferencias.sessaoTokenAcesso.set("")
        preferencias.sessaoTokenRenovacao.set("")
        preferencias.sessaoExpiraEm.set(0L)
    }

    private fun configuracao(): Pair<String, String>? {
        val url = urlContaEfetiva(
            preferencias.supabaseUrl.get(),
        )
        val chave = chaveContaEfetiva(
            preferencias.supabaseChavePublica.get(),
        )
        if (!urlContaValida(url) || url.isEmpty() || chave.isEmpty()) {
            return null
        }
        if (!chavePublicaValida(chave)) return null
        return url to chave
    }

    private suspend fun autenticar(
        caminho: String,
        corpo: JSONObject,
    ): Result<String> {
        val configuracao = configuracao()
            ?: return Result.failure(IllegalStateException(ERRO_SEM_CONFIGURACAO))
        return try {
            val resposta = chamar(
                url = configuracao.first + caminho,
                chavePublica = configuracao.second,
                corpo = corpo,
                tokenAcesso = null,
            )
            val token = resposta.optString("access_token")
            if (token.isEmpty()) {
                // Cadastro com confirmacao de e-mail ligada
                // no Supabase devolve usuario sem sessao.
                return Result.failure(
                    IllegalStateException(ERRO_CONFIRMAR_EMAIL),
                )
            }
            val email = resposta.optJSONObject("user")
                ?.optString("email")
                .orEmpty()
            val expiraEm = System.currentTimeMillis() +
                resposta.optLong("expires_in", 3600L) * 1000L
            preferencias.sessaoEmail.set(email)
            preferencias.sessaoTokenAcesso.set(token)
            preferencias.sessaoTokenRenovacao.set(
                resposta.optString("refresh_token"),
            )
            preferencias.sessaoExpiraEm.set(expiraEm)
            Result.success(email)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    private suspend fun chamar(
        url: String,
        chavePublica: String,
        corpo: JSONObject,
        tokenAcesso: String?,
    ): JSONObject = withContext(Dispatchers.IO) {
        val construtor = Request.Builder()
            .url(url)
            .header("apikey", chavePublica)
            .header("Content-Type", "application/json")
            .post(corpo.toString().toRequestBody(JSON))
        if (!tokenAcesso.isNullOrEmpty()) {
            construtor.header("Authorization", "Bearer $tokenAcesso")
        }
        val pedido = construtor.build()
        try {
            executar(cliente, pedido)
        } catch (e: UnknownHostException) {
            // O DNS do aparelho nao resolveu: tenta o
            // DNS seguro antes de desistir.
            try {
                executar(clienteDnsSeguro, pedido)
            } catch (e2: UnknownHostException) {
                // INKVERSE pacote 307: nem o DNS do
                // aparelho nem o seguro acharam o
                // host. Antes de culpar a internet,
                // pergunta ao DNS publico se esse
                // endereco de projeto existe:
                // NXDOMAIN e URL diferente da do
                // painel, projeto pausado ou
                // apagado, e a tela diz isso.
                val host = hostDe(url)
                if (projetoInexistente(host)) {
                    throw IllegalStateException(
                        ERRO_PROJETO_INEXISTENTE + "|" + host,
                    )
                }
                throw IllegalStateException(
                    ERRO_REDE_HOST + "|" + host,
                )
            } catch (e2: SocketTimeoutException) {
                throw IllegalStateException(ERRO_REDE_TEMPO)
            } catch (e2: IOException) {
                throw IllegalStateException(ERRO_REDE)
            }
        } catch (e: SocketTimeoutException) {
            throw IllegalStateException(ERRO_REDE_TEMPO)
        } catch (e: IOException) {
            throw IllegalStateException(ERRO_REDE)
        }
    }

    private fun executar(
        clienteHttp: OkHttpClient,
        pedido: Request,
    ): JSONObject {
        clienteHttp.newCall(pedido).execute().use { resposta ->
            val texto = resposta.body?.string().orEmpty()
            val json = runCatching { JSONObject(texto) }
                .getOrElse { JSONObject() }
            if (!resposta.isSuccessful) {
                val motivo = json.optString("error_description")
                    .ifEmpty { json.optString("msg") }
                    .ifEmpty { json.optString("message") }
                    .ifEmpty { "HTTP ${resposta.code}" }
                throw IllegalStateException(codigoErroServidor(motivo))
            }
            return json
        }
    }

    // INKVERSE pacote 307: consulta publica de
    // DNS (Cloudflare, reserva Google) so com o
    // host do projeto, sem chave e sem dado
    // pessoal. Status 3 e NXDOMAIN: o endereco
    // nao existe. Qualquer falha da consulta
    // devolve false e o erro continua sendo o
    // de rede de antes.
    private fun projetoInexistente(host: String): Boolean {
        val consultas = listOf(
            "https://cloudflare-dns.com/dns-query" +
                "?name=" + host + "&type=A",
            "https://dns.google/resolve" +
                "?name=" + host + "&type=A",
        )
        for (consulta in consultas) {
            val status = runCatching {
                val pedido = Request.Builder()
                    .url(consulta)
                    .header("accept", "application/dns-json")
                    .get()
                    .build()
                clienteDnsSeguro.newBuilder()
                    .callTimeout(10, TimeUnit.SECONDS)
                    .build()
                    .newCall(pedido)
                    .execute()
                    .use { resposta ->
                        JSONObject(
                            resposta.body?.string().orEmpty(),
                        ).optInt("Status", -1)
                    }
            }.getOrDefault(-1)
            if (status == 3) return true
            if (status == 0) return false
        }
        return false
    }

    private fun hostDe(url: String): String {
        return url.substringAfter("://")
            .substringBefore("/")
            .substringBefore(":")
    }

    // Erro conhecido do servidor vira codigo que a
    // tela traduz; desconhecido continua mostrando
    // a mensagem dele.
    private fun codigoErroServidor(motivo: String): String {
        val texto = motivo.lowercase()
        return when {
            "invalid login credentials" in texto ->
                ERRO_CREDENCIAIS
            "already registered" in texto ||
                "already exists" in texto ->
                ERRO_EMAIL_CADASTRADO
            "password should be" in texto ||
                "weak password" in texto ->
                ERRO_SENHA_FRACA
            "rate limit" in texto || "too many" in texto ->
                ERRO_MUITAS_TENTATIVAS
            "email not confirmed" in texto ->
                ERRO_CONFIRMAR_EMAIL
            else -> motivo
        }
    }

    companion object {
        const val ERRO_SEM_CONFIGURACAO = "conta_sem_configuracao"
        const val ERRO_CONFIRMAR_EMAIL = "conta_confirmar_email"
        const val ERRO_REDE_HOST = "conta_erro_rede_host"
        const val ERRO_PROJETO_INEXISTENTE =
            "conta_erro_projeto_inexistente"
        const val ERRO_REDE = "conta_erro_rede"
        const val ERRO_REDE_TEMPO = "conta_erro_rede_tempo"
        const val ERRO_CREDENCIAIS = "conta_erro_credenciais"
        const val ERRO_EMAIL_CADASTRADO = "conta_erro_email_cadastrado"
        const val ERRO_SENHA_FRACA = "conta_erro_senha_fraca"
        const val ERRO_MUITAS_TENTATIVAS = "conta_erro_muitas_tentativas"
        private const val MARGEM_MILLIS = 60_000L
        private val JSON = "application/json".toMediaType()
    }
}
