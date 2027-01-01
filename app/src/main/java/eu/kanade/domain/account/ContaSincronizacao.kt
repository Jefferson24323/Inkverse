package eu.kanade.domain.account

import eu.kanade.domain.ui.UiPreferences
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.domain.ui.model.AppTheme
import eu.kanade.domain.ui.model.FormaCapa
import eu.kanade.domain.ui.model.ThemeMode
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
    private val uiPreferences: UiPreferences,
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

    // INKVERSE pacote 312 (Etapa 2): preferencias
    // de aparencia e personalizacao na conta, uma
    // linha por chave em ink_preferencias (tabela
    // do pacote 308, RLS por usuario). Lista
    // fechada: URL, chave, sessao, login de
    // tracker e segredo nunca sobem, e nada da
    // biblioteca sobe nesta fatia. Conflito pelo
    // instante maior por chave, como no desenho:
    // mudou aqui desde a ultima sincronizacao,
    // este aparelho manda; nao mudou aqui e a
    // conta tem mais novo, a conta manda. Na
    // primeira sincronizacao deste aparelho, o
    // que ja esta na conta vence o padrao daqui,
    // pra aparelho novo nao apagar a escolha.
    suspend fun sincronizarPreferencias(): Result<Unit> {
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
            val lido = chamar(
                pedido = pedido(
                    url = configuracao.first +
                        "/rest/v1/ink_preferencias" +
                        "?select=chave,valor" +
                        "&user_id=eq." + usuarioId,
                    chavePublica = configuracao.second,
                    tokenAcesso = sessao.tokenAcesso,
                    corpo = null,
                ),
            )
            val remotas = mutableMapOf<String, Pair<String, Long>>()
            val linhas = runCatching { JSONArray(lido) }
                .getOrNull() ?: JSONArray()
            for (i in 0 until linhas.length()) {
                val linha = linhas.optJSONObject(i) ?: continue
                val valor = linha.optJSONObject("valor")
                    ?: continue
                remotas[linha.optString("chave")] =
                    valor.optString("v") to valor.optLong("em")
            }
            val foto = lerFoto()
            val primeiraVez = foto.isEmpty()
            val agora = System.currentTimeMillis()
            val enviar = JSONArray()
            val novaFoto = JSONObject()
            for (item in itensSincronizaveis()) {
                val local = item.ler()
                val remota = remotas[item.chave]
                val fotoItem = foto[item.chave]
                val mudouAqui = fotoItem != null &&
                    fotoItem.first != local
                when {
                    remota == null -> {
                        enviar.put(
                            linhaPreferencia(
                                usuarioId,
                                item.chave,
                                local,
                                agora,
                            ),
                        )
                        novaFoto.put(
                            item.chave,
                            fotoJson(local, agora),
                        )
                    }
                    remota.first == local -> {
                        novaFoto.put(
                            item.chave,
                            fotoJson(local, remota.second),
                        )
                    }
                    mudouAqui -> {
                        enviar.put(
                            linhaPreferencia(
                                usuarioId,
                                item.chave,
                                local,
                                agora,
                            ),
                        )
                        novaFoto.put(
                            item.chave,
                            fotoJson(local, agora),
                        )
                    }
                    primeiraVez ||
                        remota.second > (fotoItem?.second ?: 0L) -> {
                        item.gravar(remota.first)
                        novaFoto.put(
                            item.chave,
                            fotoJson(remota.first, remota.second),
                        )
                    }
                    else -> {
                        novaFoto.put(
                            item.chave,
                            fotoJson(local, fotoItem?.second ?: agora),
                        )
                    }
                }
            }
            if (enviar.length() > 0) {
                chamar(
                    pedido = pedidoTexto(
                        url = configuracao.first +
                            "/rest/v1/ink_preferencias" +
                            "?on_conflict=user_id,chave",
                        chavePublica = configuracao.second,
                        tokenAcesso = sessao.tokenAcesso,
                        corpoTexto = enviar.toString(),
                    ),
                )
            }
            preferencias.syncPreferenciasFoto.set(
                novaFoto.toString(),
            )
            Result.success(Unit)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    private class ItemSincronizavel(
        val chave: String,
        val ler: () -> String,
        val gravar: (String) -> Unit,
    )

    // So aparencia e personalizacao. Valor que
    // nao existe mais nesta versao e ignorado na
    // leitura, nunca quebra a sincronizacao.
    private fun itensSincronizaveis(): List<ItemSincronizavel> {
        val ui = uiPreferences
        return listOf(
            ItemSincronizavel(
                "tema_modo",
                { ui.themeMode.get().name },
                { valor ->
                    runCatching {
                        ui.themeMode.set(
                            ThemeMode.valueOf(valor),
                        )
                    }
                },
            ),
            ItemSincronizavel(
                "tema_cor",
                { ui.appTheme.get().name },
                { valor ->
                    runCatching {
                        ui.appTheme.set(
                            AppTheme.valueOf(valor),
                        )
                    }
                },
            ),
            ItemSincronizavel(
                "tema_preto_absoluto",
                { ui.themeDarkAmoled.get().toString() },
                { ui.themeDarkAmoled.set(it.toBoolean()) },
            ),
            ItemSincronizavel(
                "layout_app",
                { ui.appLayout.get().name },
                { valor ->
                    runCatching {
                        ui.appLayout.set(
                            AppLayout.valueOf(valor),
                        )
                    }
                },
            ),
            ItemSincronizavel(
                "forma_capa",
                { ui.formaCapa.get().name },
                { valor ->
                    runCatching {
                        ui.formaCapa.set(
                            FormaCapa.valueOf(valor),
                        )
                    }
                },
            ),
            ItemSincronizavel(
                "reduzir_animacoes",
                { ui.reduceAnimations.get().toString() },
                { ui.reduceAnimations.set(it.toBoolean()) },
            ),
            ItemSincronizavel(
                "densidade_visual",
                { ui.visualDensityPercent.get().toString() },
                { valor ->
                    valor.toIntOrNull()?.let {
                        ui.visualDensityPercent.set(it)
                    }
                },
            ),
            ItemSincronizavel(
                "tamanho_texto",
                { ui.textSizePercent.get().toString() },
                { valor ->
                    valor.toIntOrNull()?.let {
                        ui.textSizePercent.set(it)
                    }
                },
            ),
            ItemSincronizavel(
                "home_ordem",
                { ui.homeSectionsOrder.get() },
                { ui.homeSectionsOrder.set(it) },
            ),
            ItemSincronizavel(
                "home_ocultas",
                { ui.homeSectionsHidden.get() },
                { ui.homeSectionsHidden.set(it) },
            ),
            ItemSincronizavel(
                "home_atalhos_ordem",
                { ui.homeShortcutsOrder.get() },
                { ui.homeShortcutsOrder.set(it) },
            ),
            ItemSincronizavel(
                "home_atalhos_ocultos",
                { ui.homeShortcutsHidden.get() },
                { ui.homeShortcutsHidden.set(it) },
            ),
            ItemSincronizavel(
                "menu_inferior_ordem",
                { ui.bottomMenuOrder.get() },
                { ui.bottomMenuOrder.set(it) },
            ),
            ItemSincronizavel(
                "menu_inferior_ocultos",
                { ui.bottomMenuHidden.get() },
                { ui.bottomMenuHidden.set(it) },
            ),
            ItemSincronizavel(
                "conteudo_generos",
                { ui.contentGenres.get() },
                { ui.contentGenres.set(it) },
            ),
            ItemSincronizavel(
                "conteudo_categorias",
                { ui.contentCategories.get() },
                { ui.contentCategories.set(it) },
            ),
            ItemSincronizavel(
                "conteudo_tipos",
                { ui.contentTypes.get() },
                { ui.contentTypes.set(it) },
            ),
            ItemSincronizavel(
                "recomendacoes_personalizadas",
                {
                    ui.recommendationsPersonalization
                        .get().toString()
                },
                {
                    ui.recommendationsPersonalization
                        .set(it.toBoolean())
                },
            ),
        )
    }

    private fun lerFoto(): Map<String, Pair<String, Long>> {
        val texto = preferencias.syncPreferenciasFoto.get()
        if (texto.isEmpty()) return emptyMap()
        val json = runCatching { JSONObject(texto) }
            .getOrNull() ?: return emptyMap()
        val foto = mutableMapOf<String, Pair<String, Long>>()
        val chaves = json.keys()
        while (chaves.hasNext()) {
            val chave = chaves.next()
            val item = json.optJSONObject(chave) ?: continue
            foto[chave] = item.optString("v") to
                item.optLong("em")
        }
        return foto
    }

    private fun fotoJson(valor: String, em: Long): JSONObject =
        JSONObject().put("v", valor).put("em", em)

    private fun linhaPreferencia(
        usuarioId: String,
        chave: String,
        valor: String,
        em: Long,
    ): JSONObject = JSONObject()
        .put("user_id", usuarioId)
        .put("chave", chave)
        .put("valor", fotoJson(valor, em))
        .put(
            "atualizado_em",
            Instant.ofEpochMilli(em).toString(),
        )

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

    private fun pedidoTexto(
        url: String,
        chavePublica: String,
        tokenAcesso: String,
        corpoTexto: String,
    ): Request = Request.Builder()
        .url(url)
        .header("apikey", chavePublica)
        .header("Authorization", "Bearer $tokenAcesso")
        .header("Content-Type", "application/json")
        .header(
            "Prefer",
            "resolution=merge-duplicates,return=minimal",
        )
        .post(corpoTexto.toRequestBody(JSON))
        .build()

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
