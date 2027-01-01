package eu.kanade.domain.account

import eu.kanade.tachiyomi.network.dohCloudflare
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.net.SocketTimeoutException
import java.net.UnknownHostException
import java.time.Instant
import java.util.Base64
import java.util.concurrent.TimeUnit

// INKVERSE pacote 308 (Etapa 2): primeira fatia
// de sincronizacao depois do login (261). Grava
// o perfil da conta e le de volta, so a linha
// dele: a tabela ink_perfis tem RLS por usuario
// no Supabase (SQL entregue ao dono pra colar
// no painel) e quem manda e a sessao dele com
// a chave publica ja salva neste aparelho.
// Nada da biblioteca sobe nesta fatia e sem
// conta nada aqui roda: o app segue local.
// Cliente proprio, sem interceptor de log, pra
// token nao ir parar em log nenhum.
class ContaSincronizacao(
    private val preferencias: ContaPreferences,
    private val auth: ContaSupabaseAuth,
) {

    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .build()
    }

    private val clienteDnsSeguro: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .dohCloudflare()
            .build()
    }

    // Grava o perfil (cria na primeira vez, sem
    // apagar nome/bio ja salvos) e le de volta.
    // Sucesso = tabelas e RLS certos no painel.
    suspend fun sincronizarPerfil(): Result<Unit> {
        val sessao = auth.sessaoValida()
            ?: return Result.failure(
                IllegalStateException(ERRO_SEM_SESSAO),
            )
        val configuracao = configuracao()
            ?: return Result.failure(
                IllegalStateException(ERRO_SEM_SESSAO),
            )
        val usuarioId = usuarioIdDaSessao(sessao)
            ?: return Result.failure(
                IllegalStateException(ERRO_SEM_SESSAO),
            )
        return try {
            val corpo = JSONObject()
                .put("user_id", usuarioId)
                .put("atualizado_em", Instant.now().toString())
            chamar(
                pedido = pedido(
                    url = configuracao.first +
                        "/rest/v1/ink_perfis" +
                        "?on_conflict=user_id",
                    chavePublica = configuracao.second,
                    tokenAcesso = sessao.tokenAcesso,
                    corpo = corpo,
                ),
            )
            val lido = chamar(
                pedido = pedido(
                    url = configuracao.first +
                        "/rest/v1/ink_perfis" +
                        "?select=user_id,visibilidade" +
                        "&user_id=eq." + usuarioId,
                    chavePublica = configuracao.second,
                    tokenAcesso = sessao.tokenAcesso,
                    corpo = null,
                ),
            )
            val linhas = runCatching { JSONArray(lido) }
                .getOrNull()
            if (linhas == null || linhas.length() == 0) {
                Result.failure(
                    IllegalStateException(ERRO_SEM_LINHA),
                )
            } else {
                Result.success(Unit)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    private fun configuracao(): Pair<String, String>? {
        val url = normalizarUrlConta(preferencias.supabaseUrl.get())
        val chave = limparValorConta(
            preferencias.supabaseChavePublica.get(),
        )
        if (!urlContaValida(url) || url.isEmpty() || chave.isEmpty()) {
            return null
        }
        if (!chavePublicaValida(chave)) return null
        return url to chave
    }

    // O id do usuario vem da propria sessao (sub
    // do token); quem confere de verdade e a RLS
    // no servidor, nunca so este filtro.
    private fun usuarioIdDaSessao(sessao: SessaoConta): String? {
        val partes = sessao.tokenAcesso.split(".")
        if (partes.size != 3) return null
        return runCatching {
            val payload = Base64.getUrlDecoder().decode(partes[1])
            JSONObject(String(payload, Charsets.UTF_8))
                .optString("sub")
                .ifEmpty { null }
        }.getOrNull()
    }

    private fun pedido(
        url: String,
        chavePublica: String,
        tokenAcesso: String,
        corpo: JSONObject?,
    ): Request {
        val construtor = Request.Builder()
            .url(url)
            .header("apikey", chavePublica)
            .header("Authorization", "Bearer $tokenAcesso")
        if (corpo == null) {
            construtor.get()
        } else {
            construtor
                .header("Content-Type", "application/json")
                .header(
                    "Prefer",
                    "resolution=merge-duplicates," +
                        "return=representation",
                )
                .post(corpo.toString().toRequestBody(JSON))
        }
        return construtor.build()
    }

    private suspend fun chamar(pedido: Request): String =
        withContext(Dispatchers.IO) {
            try {
                executar(cliente, pedido)
            } catch (e: UnknownHostException) {
                try {
                    executar(clienteDnsSeguro, pedido)
                } catch (e2: UnknownHostException) {
                    throw IllegalStateException(ERRO_REDE)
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
    ): String {
        clienteHttp.newCall(pedido).execute().use { resposta ->
            val texto = resposta.body?.string().orEmpty()
            if (!resposta.isSuccessful) {
                throw IllegalStateException(
                    codigoErroServidor(resposta.code, texto),
                )
            }
            return texto
        }
    }

    // Tabela ainda nao criada no painel e o erro
    // esperado antes do SQL rodar: vira codigo
    // que a tela traduz dizendo o passo que falta.
    private fun codigoErroServidor(
        codigoHttp: Int,
        texto: String,
    ): String {
        val corpo = texto.lowercase()
        return when {
            codigoHttp == 404 ||
                "pgrst205" in corpo ||
                "42p01" in corpo ||
                "could not find the table" in corpo ->
                ERRO_TABELAS_AUSENTES
            codigoHttp == 401 || codigoHttp == 403 ->
                ERRO_SEM_SESSAO
            else -> {
                val json = runCatching { JSONObject(texto) }
                    .getOrElse { JSONObject() }
                json.optString("message")
                    .ifEmpty { "HTTP $codigoHttp" }
            }
        }
    }

    companion object {
        const val ERRO_SEM_SESSAO = "conta_sync_sem_sessao"
        const val ERRO_TABELAS_AUSENTES =
            "conta_sync_tabelas_ausentes"
        const val ERRO_SEM_LINHA = "conta_sync_sem_linha"
        const val ERRO_REDE = "conta_sync_erro_rede"
        const val ERRO_REDE_TEMPO = "conta_sync_erro_tempo"
        private val JSON = "application/json".toMediaType()
    }
}
