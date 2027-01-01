package eu.kanade.domain.account

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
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
        val url = limparValorConta(preferencias.supabaseUrl.get())
            .trimEnd('/')
        val chave = limparValorConta(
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
        cliente.newCall(construtor.build()).execute().use { resposta ->
            val texto = resposta.body?.string().orEmpty()
            val json = runCatching { JSONObject(texto) }
                .getOrElse { JSONObject() }
            if (!resposta.isSuccessful) {
                val motivo = json.optString("error_description")
                    .ifEmpty { json.optString("msg") }
                    .ifEmpty { json.optString("message") }
                    .ifEmpty { "HTTP ${resposta.code}" }
                throw IllegalStateException(motivo)
            }
            json
        }
    }

    companion object {
        const val ERRO_SEM_CONFIGURACAO = "conta_sem_configuracao"
        const val ERRO_CONFIRMAR_EMAIL = "conta_confirmar_email"
        private const val MARGEM_MILLIS = 60_000L
        private val JSON = "application/json".toMediaType()
    }
}
