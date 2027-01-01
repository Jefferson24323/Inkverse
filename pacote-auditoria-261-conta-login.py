#!/usr/bin/env python3
# INKVERSE pacote 261: conta com login de verdade
# (Etapa 2), decisao dele de 2027-01-01 comecar a
# conta agora pra destravar a Comunidade. Sobre a
# fundacao do 220, sem desfazer pacote anterior.
# Idempotente e convergente de estado parcial.
import pathlib
import sys

AUTH = 'package eu.kanade.domain.account\n\nimport kotlinx.coroutines.CancellationException\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.withContext\nimport okhttp3.MediaType.Companion.toMediaType\nimport okhttp3.OkHttpClient\nimport okhttp3.Request\nimport okhttp3.RequestBody.Companion.toRequestBody\nimport org.json.JSONObject\nimport java.util.concurrent.TimeUnit\n\n// INKVERSE pacote 261 (Etapa 2): login de verdade no\n// Supabase Auth por REST, com o OkHttp que o app ja\n// tem e nenhum SDK novo. Usa so a URL e a chave\n// publica (anon) que o dono colou neste aparelho; a\n// sessao fica guardada so aqui e a senha nunca e\n// guardada. Cliente proprio, sem interceptor de log,\n// pra token nao ir parar em log nenhum. Sem conta o\n// app continua inteiro local (local-first).\n\ndata class SessaoConta(\n    val email: String,\n    val tokenAcesso: String,\n    val tokenRenovacao: String,\n    val expiraEmMillis: Long,\n)\n\nclass ContaSupabaseAuth(\n    private val preferencias: ContaPreferences,\n) {\n\n    private val cliente: OkHttpClient by lazy {\n        OkHttpClient.Builder()\n            .connectTimeout(20, TimeUnit.SECONDS)\n            .readTimeout(20, TimeUnit.SECONDS)\n            .build()\n    }\n\n    fun sessaoSalva(): SessaoConta? {\n        val token = preferencias.sessaoTokenAcesso.get().trim()\n        val email = preferencias.sessaoEmail.get().trim()\n        if (token.isEmpty() || email.isEmpty()) return null\n        return SessaoConta(\n            email = email,\n            tokenAcesso = token,\n            tokenRenovacao = preferencias.sessaoTokenRenovacao.get().trim(),\n            expiraEmMillis = preferencias.sessaoExpiraEm.get(),\n        )\n    }\n\n    suspend fun entrar(email: String, senha: String): Result<String> {\n        return autenticar(\n            caminho = "/auth/v1/token?grant_type=password",\n            corpo = JSONObject()\n                .put("email", email.trim())\n                .put("password", senha),\n        )\n    }\n\n    suspend fun criarConta(email: String, senha: String): Result<String> {\n        return autenticar(\n            caminho = "/auth/v1/signup",\n            corpo = JSONObject()\n                .put("email", email.trim())\n                .put("password", senha),\n        )\n    }\n\n    // Sessao valida pra usar agora: renova se venceu.\n    // Sem sessao ou renovacao recusada, limpa e devolve\n    // null; o app segue local do mesmo jeito.\n    suspend fun sessaoValida(): SessaoConta? {\n        val sessao = sessaoSalva() ?: return null\n        if (System.currentTimeMillis() < sessao.expiraEmMillis - MARGEM_MILLIS) {\n            return sessao\n        }\n        if (sessao.tokenRenovacao.isEmpty()) {\n            limparSessao()\n            return null\n        }\n        val resultado = autenticar(\n            caminho = "/auth/v1/token?grant_type=refresh_token",\n            corpo = JSONObject().put("refresh_token", sessao.tokenRenovacao),\n        )\n        return if (resultado.isSuccess) sessaoSalva() else null\n    }\n\n    suspend fun sair() {\n        val sessao = sessaoSalva()\n        val configuracao = configuracao()\n        if (sessao != null && configuracao != null) {\n            runCatching {\n                chamar(\n                    url = configuracao.first + "/auth/v1/logout",\n                    chavePublica = configuracao.second,\n                    corpo = JSONObject(),\n                    tokenAcesso = sessao.tokenAcesso,\n                )\n            }\n        }\n        limparSessao()\n    }\n\n    private fun limparSessao() {\n        preferencias.sessaoEmail.set("")\n        preferencias.sessaoTokenAcesso.set("")\n        preferencias.sessaoTokenRenovacao.set("")\n        preferencias.sessaoExpiraEm.set(0L)\n    }\n\n    private fun configuracao(): Pair<String, String>? {\n        val url = preferencias.supabaseUrl.get().trim().trimEnd(\'/\')\n        val chave = preferencias.supabaseChavePublica.get().trim()\n        if (!urlContaValida(url) || url.isEmpty() || chave.isEmpty()) {\n            return null\n        }\n        if (chavePareceServiceRole(chave)) return null\n        return url to chave\n    }\n\n    private suspend fun autenticar(\n        caminho: String,\n        corpo: JSONObject,\n    ): Result<String> {\n        val configuracao = configuracao()\n            ?: return Result.failure(IllegalStateException(ERRO_SEM_CONFIGURACAO))\n        return try {\n            val resposta = chamar(\n                url = configuracao.first + caminho,\n                chavePublica = configuracao.second,\n                corpo = corpo,\n                tokenAcesso = null,\n            )\n            val token = resposta.optString("access_token")\n            if (token.isEmpty()) {\n                // Cadastro com confirmacao de e-mail ligada\n                // no Supabase devolve usuario sem sessao.\n                return Result.failure(\n                    IllegalStateException(ERRO_CONFIRMAR_EMAIL),\n                )\n            }\n            val email = resposta.optJSONObject("user")\n                ?.optString("email")\n                .orEmpty()\n            val expiraEm = System.currentTimeMillis() +\n                resposta.optLong("expires_in", 3600L) * 1000L\n            preferencias.sessaoEmail.set(email)\n            preferencias.sessaoTokenAcesso.set(token)\n            preferencias.sessaoTokenRenovacao.set(\n                resposta.optString("refresh_token"),\n            )\n            preferencias.sessaoExpiraEm.set(expiraEm)\n            Result.success(email)\n        } catch (e: CancellationException) {\n            throw e\n        } catch (e: Exception) {\n            Result.failure(e)\n        }\n    }\n\n    private suspend fun chamar(\n        url: String,\n        chavePublica: String,\n        corpo: JSONObject,\n        tokenAcesso: String?,\n    ): JSONObject = withContext(Dispatchers.IO) {\n        val construtor = Request.Builder()\n            .url(url)\n            .header("apikey", chavePublica)\n            .header("Content-Type", "application/json")\n            .post(corpo.toString().toRequestBody(JSON))\n        if (!tokenAcesso.isNullOrEmpty()) {\n            construtor.header("Authorization", "Bearer $tokenAcesso")\n        }\n        cliente.newCall(construtor.build()).execute().use { resposta ->\n            val texto = resposta.body?.string().orEmpty()\n            val json = runCatching { JSONObject(texto) }\n                .getOrElse { JSONObject() }\n            if (!resposta.isSuccessful) {\n                val motivo = json.optString("error_description")\n                    .ifEmpty { json.optString("msg") }\n                    .ifEmpty { json.optString("message") }\n                    .ifEmpty { "HTTP ${resposta.code}" }\n                throw IllegalStateException(motivo)\n            }\n            json\n        }\n    }\n\n    companion object {\n        const val ERRO_SEM_CONFIGURACAO = "conta_sem_configuracao"\n        const val ERRO_CONFIRMAR_EMAIL = "conta_confirmar_email"\n        private const val MARGEM_MILLIS = 60_000L\n        private val JSON = "application/json".toMediaType()\n    }\n}\n'
TELA = 'package eu.kanade.presentation.more.settings.screen\n\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.material3.AlertDialog\nimport androidx.compose.material3.OutlinedTextField\nimport androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.ReadOnlyComposable\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.text.input.PasswordVisualTransformation\nimport eu.kanade.domain.account.ContaLocalRepositorio\nimport eu.kanade.domain.account.ContaSupabaseAuth\nimport eu.kanade.domain.account.EstadoConta\nimport eu.kanade.domain.account.chavePareceServiceRole\nimport eu.kanade.domain.account.urlContaValida\nimport eu.kanade.presentation.more.settings.Preference\nimport eu.kanade.tachiyomi.util.system.toast\nimport kotlinx.coroutines.launch\nimport kotlinx.serialization.Serializable\nimport mihon.app.di.appGraph\nimport tachiyomi.i18n.MR\nimport tachiyomi.presentation.core.i18n.stringResource\nimport tachiyomi.presentation.core.util.collectAsState\n\n// INKVERSE pacote 261 (Etapa 2): login de verdade na\n// conta, sobre a fundacao do pacote 220. Entrar e\n// criar conta por e-mail e senha no Supabase Auth,\n// sessao guardada so neste aparelho e sair da conta.\n// A conta continua opcional: sem login o app funciona\n// inteiro local, nada trava esperando conta.\n@Serializable\ndata object SettingsContaScreen : SearchableSettings {\n\n    @ReadOnlyComposable\n    @Composable\n    override fun getTitleRes() = MR.strings.ink_conta_titulo\n\n    @Composable\n    override fun getPreferences(): List<Preference> {\n        val context = LocalContext.current\n        val scope = rememberCoroutineScope()\n        val preferencias = remember { context.appGraph.contaPreferences }\n        val repositorio = remember { ContaLocalRepositorio(preferencias) }\n        val auth = remember { ContaSupabaseAuth(preferencias) }\n        val url by preferencias.supabaseUrl.collectAsState()\n        val chave by preferencias.supabaseChavePublica.collectAsState()\n        val emailSessao by preferencias.sessaoEmail.collectAsState()\n        val estado = remember(url, chave, emailSessao) { repositorio.estado() }\n        val textoEstado = when (estado) {\n            EstadoConta.NAO_CONFIGURADA ->\n                stringResource(MR.strings.ink_conta_estado_nao_configurada)\n            EstadoConta.DESCONECTADA ->\n                stringResource(MR.strings.ink_conta_estado_desconectada)\n            EstadoConta.CONECTADA ->\n                stringResource(MR.strings.ink_conta_estado_conectada) +\n                    " " + emailSessao\n        }\n        val textoEntrar = stringResource(MR.strings.ink_conta_entrar)\n        val textoCriar = stringResource(MR.strings.ink_conta_criar)\n        val textoSair = stringResource(MR.strings.ink_conta_sair)\n        val textoSucesso = stringResource(MR.strings.ink_conta_sucesso)\n        val textoErro = stringResource(MR.strings.ink_conta_erro)\n        val textoConfirmarEmail =\n            stringResource(MR.strings.ink_conta_confirmar_email)\n\n        var mostrarDialogo by remember { mutableStateOf(false) }\n        var criandoConta by remember { mutableStateOf(false) }\n        var email by remember { mutableStateOf("") }\n        var senha by remember { mutableStateOf("") }\n        var ocupado by remember { mutableStateOf(false) }\n\n        if (mostrarDialogo) {\n            AlertDialog(\n                onDismissRequest = { if (!ocupado) mostrarDialogo = false },\n                title = {\n                    Text(\n                        text = if (criandoConta) textoCriar else textoEntrar,\n                    )\n                },\n                text = {\n                    Column {\n                        OutlinedTextField(\n                            value = email,\n                            onValueChange = { email = it },\n                            label = {\n                                Text(\n                                    text = stringResource(\n                                        MR.strings.ink_conta_email,\n                                    ),\n                                )\n                            },\n                            singleLine = true,\n                        )\n                        OutlinedTextField(\n                            value = senha,\n                            onValueChange = { senha = it },\n                            label = {\n                                Text(\n                                    text = stringResource(\n                                        MR.strings.ink_conta_senha,\n                                    ),\n                                )\n                            },\n                            singleLine = true,\n                            visualTransformation =\n                                PasswordVisualTransformation(),\n                        )\n                    }\n                },\n                dismissButton = {\n                    TextButton(\n                        onClick = { mostrarDialogo = false },\n                        enabled = !ocupado,\n                    ) {\n                        Text(text = stringResource(MR.strings.action_cancel))\n                    }\n                },\n                confirmButton = {\n                    TextButton(\n                        onClick = {\n                            ocupado = true\n                            scope.launch {\n                                val resultado = if (criandoConta) {\n                                    auth.criarConta(email, senha)\n                                } else {\n                                    auth.entrar(email, senha)\n                                }\n                                ocupado = false\n                                resultado.fold(\n                                    onSuccess = {\n                                        mostrarDialogo = false\n                                        senha = ""\n                                        context.toast(textoSucesso)\n                                    },\n                                    onFailure = { erro ->\n                                        val motivo = erro.message.orEmpty()\n                                        context.toast(\n                                            if (\n                                                motivo ==\n                                                ContaSupabaseAuth\n                                                    .ERRO_CONFIRMAR_EMAIL\n                                            ) {\n                                                textoConfirmarEmail\n                                            } else {\n                                                textoErro + " " + motivo\n                                            },\n                                        )\n                                    },\n                                )\n                            }\n                        },\n                        enabled = !ocupado &&\n                            email.isNotBlank() && senha.isNotBlank(),\n                    ) {\n                        Text(\n                            text = if (criandoConta) textoCriar else textoEntrar,\n                        )\n                    }\n                },\n            )\n        }\n\n        val itensConta: List<Preference.PreferenceItem<out Any, out Any>> =\n            when (estado) {\n            EstadoConta.CONECTADA -> listOf(\n                Preference.PreferenceItem.TextPreference(\n                    title = textoSair,\n                    onClick = {\n                        scope.launch { auth.sair() }\n                    },\n                ),\n            )\n            EstadoConta.DESCONECTADA -> listOf(\n                Preference.PreferenceItem.TextPreference(\n                    title = textoEntrar,\n                    onClick = {\n                        criandoConta = false\n                        mostrarDialogo = true\n                    },\n                ),\n                Preference.PreferenceItem.TextPreference(\n                    title = textoCriar,\n                    onClick = {\n                        criandoConta = true\n                        mostrarDialogo = true\n                    },\n                ),\n            )\n            EstadoConta.NAO_CONFIGURADA -> emptyList()\n        }\n\n        return listOf(\n            Preference.PreferenceGroup(\n                title = stringResource(MR.strings.ink_conta_grupo),\n                preferenceItems = listOf(\n                    Preference.PreferenceItem.InfoPreference(textoEstado),\n                ) + itensConta + listOf(\n                    Preference.PreferenceItem.EditTextPreference(\n                        preference = preferencias.supabaseUrl,\n                        title = stringResource(MR.strings.ink_conta_url),\n                        subtitle = stringResource(\n                            MR.strings.ink_conta_url_resumo,\n                        ),\n                        onValueChanged = {\n                            if (!urlContaValida(it)) {\n                                context.toast(\n                                    MR.strings.ink_conta_valor_invalido,\n                                )\n                                return@EditTextPreference false\n                            }\n                            true\n                        },\n                    ),\n                    Preference.PreferenceItem.EditTextPreference(\n                        preference = preferencias.supabaseChavePublica,\n                        title = stringResource(\n                            MR.strings.ink_conta_chave_publica,\n                        ),\n                        subtitle = stringResource(\n                            MR.strings.ink_conta_chave_resumo,\n                        ),\n                        onValueChanged = {\n                            if (chavePareceServiceRole(it)) {\n                                context.toast(\n                                    MR.strings.ink_conta_valor_invalido,\n                                )\n                                return@EditTextPreference false\n                            }\n                            true\n                        },\n                    ),\n                    Preference.PreferenceItem.InfoPreference(\n                        stringResource(MR.strings.ink_conta_info),\n                    ),\n                ),\n            ),\n        )\n    }\n}\n'
DOC = '# INKVERSE conta: login de verdade (pacote 261)\n\nDecisao nova do Jefferson em 2027-01-01: comecar a\nconta agora pra destravar a Comunidade (Etapa 4),\nsubstituindo o "deixa a conta por ultimo" de\n2026-12-31. Backend continua o Supabase que ele\nescolheu; a Comunidade vem atras da conta.\n\n## O que esta fatia faz\n\n- Login e criar conta por e-mail e senha no Supabase\n  Auth por REST (`/auth/v1/token?grant_type=password`\n  e `/auth/v1/signup`), com o OkHttp que o app ja tem\n  e nenhum SDK novo.\n- Usa so a URL e a chave publica (anon) coladas pelo\n  dono em Configuracoes -> Conta INKVERSE, guardadas\n  so neste aparelho (fundacao do pacote 220, recusa\n  de service_role intacta). Nenhuma chave privada ou\n  token no codigo nem no repositorio.\n- Sessao (e-mail, token de acesso, token de\n  renovacao e validade) guardada so neste aparelho;\n  senha nunca guardada. Renovacao automatica quando\n  a sessao vence; recusada, limpa e o app segue\n  local. Sair da conta avisa o Supabase e limpa a\n  sessao local.\n- Estado conectado de verdade na tela, com o e-mail\n  da sessao. Cliente HTTP proprio, sem interceptor\n  de log, pra token nao ir parar em log.\n- Local-first intacto: sem conta o app funciona\n  inteiro; login nunca e obrigatorio. Cadastro com\n  confirmacao de e-mail ligada no Supabase mostra\n  aviso pra confirmar o e-mail antes de entrar.\n\n## O que falta (proximas fatias)\n\n- Ele criar o projeto no Supabase e colar URL +\n  chave anon public no app (passo a passo entregue\n  a ele; projeto ainda nao criado ate onde se sabe).\n- Tabelas e regras RLS desenhadas e validadas antes\n  de qualquer sincronizacao (preferencias, listas,\n  progresso), depois Inkverse AI (Etapa 3) e\n  Comunidade (Etapa 4), cada uma atras da conta.\n'
TEXTOS = {'base': [('ink_conta_estado_conectada', 'Connected as'), ('ink_conta_entrar', 'Sign in'), ('ink_conta_criar', 'Create account'), ('ink_conta_sair', 'Sign out'), ('ink_conta_email', 'Email'), ('ink_conta_senha', 'Password'), ('ink_conta_sucesso', 'Signed in to your INKVERSE account'), ('ink_conta_erro', 'Could not sign in.'), ('ink_conta_confirmar_email', 'Account created. Confirm your email, then sign in.')], 'pt': [('ink_conta_estado_conectada', 'Conectado como'), ('ink_conta_entrar', 'Entrar'), ('ink_conta_criar', 'Criar conta'), ('ink_conta_sair', 'Sair da conta'), ('ink_conta_email', 'E-mail'), ('ink_conta_senha', 'Senha'), ('ink_conta_sucesso', 'Você entrou na sua conta INKVERSE'), ('ink_conta_erro', 'Não deu pra entrar.'), ('ink_conta_confirmar_email', 'Conta criada. Confirme seu e-mail e depois entre.')], 'pt-rBR': [('ink_conta_estado_conectada', 'Conectado como'), ('ink_conta_entrar', 'Entrar'), ('ink_conta_criar', 'Criar conta'), ('ink_conta_sair', 'Sair da conta'), ('ink_conta_email', 'E-mail'), ('ink_conta_senha', 'Senha'), ('ink_conta_sucesso', 'Você entrou na sua conta INKVERSE'), ('ink_conta_erro', 'Não deu pra entrar.'), ('ink_conta_confirmar_email', 'Conta criada. Confirme seu e-mail e depois entre.')]}
TROCAS_TEXTO = [('i18n/src/commonMain/moko-resources/base/strings.xml', 'Account and sync (in preparation)', 'Account and sync'), ('i18n/src/commonMain/moko-resources/base/strings.xml', 'Setup saved on this device. Login and sync are not active yet.', 'Setup saved on this device. Sign in or create an account below.'), ('i18n/src/commonMain/moko-resources/pt/strings.xml', 'Conta e sincronização (em preparação)', 'Conta e sincronização'), ('i18n/src/commonMain/moko-resources/pt/strings.xml', 'Configuração salva neste aparelho. Login e sincronização ainda não estão ativos.', 'Configuração salva neste aparelho. Entre ou crie uma conta abaixo.'), ('i18n/src/commonMain/moko-resources/pt-rBR/strings.xml', 'Conta e sincronização (em preparação)', 'Conta e sincronização'), ('i18n/src/commonMain/moko-resources/pt-rBR/strings.xml', 'Configuração salva neste aparelho. Login e sincronização ainda não estão ativos.', 'Configuração salva neste aparelho. Entre ou crie uma conta abaixo.')]
CHANGELOG = '\n## INKVERSE pacote 261\n\nConta comecando agora por decisao dele de 2027-01-01\n("Comecar a conta agora, pra destravar a\nComunidade"), substituindo o "deixa a conta por\nultimo" de 2026-12-31. Primeira fatia sobre a\nfundacao do 220: login e criar conta por e-mail e\nsenha no Supabase Auth por REST com OkHttp, sem SDK\nnovo, so com a URL e a chave publica coladas no\naparelho, sessao so no aparelho com renovacao e\nsair da conta, estado conectado de verdade.\nLocal-first intacto, nenhuma chave privada no\ncodigo. Textos novos nos tres idiomas, doc novo\nINKVERSE-CONTA-LOGIN-261.md, NOVIDADES anotado\npt+en. Sem migracao. Falta ele criar o projeto no\nSupabase e colar URL e chave anon public; tabelas,\nRLS, sincronizacao e Comunidade vem atras.\n'
DECISAO = '\n## Decisao nova (pacote 261, 2027-01-01)\n\nO Jefferson decidiu comecar a conta agora pra\ndestravar a Comunidade, substituindo o "deixa a\nconta por ultimo" de 2026-12-31. Login por e-mail\ne senha no Supabase Auth entrou no pacote 261,\nsobre esta fundacao; tabelas, RLS e sincronizacao\ncontinuam dependendo do projeto dele criado e\nvalidadas antes de ligar, e a Comunidade (Etapa 4)\nvem atras da conta.\n'
NOV_PT = '- Conta INKVERSE opcional: agora dá pra entrar e\n  criar conta com e-mail e senha em Configurações,\n  sem tirar nada de quem usa o app sem conta.\n'
NOV_EN = '- Optional INKVERSE account: you can now sign in\n  and create an account with email and password in\n  Settings, without taking anything away from\n  using the app without an account.\n'

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-FOREGROUND-SEGUNDO-PLANO-260.md"
if not GATE.exists():
    print("Pacote 260 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo))


# 1. Preferencias da sessao, so neste aparelho.
trocar(
    "app/src/main/java/eu/kanade/domain/account/ContaPreferences.kt",
    """    val supabaseChavePublica: Preference<String> =
        preferenceStore.getString("pref_conta_supabase_chave_publica", "")
}""",
    """    val supabaseChavePublica: Preference<String> =
        preferenceStore.getString("pref_conta_supabase_chave_publica", "")

    // Sessao do pacote 261: so neste aparelho, senha
    // nunca guardada.
    val sessaoEmail: Preference<String> =
        preferenceStore.getString("pref_conta_sessao_email", "")

    val sessaoTokenAcesso: Preference<String> =
        preferenceStore.getString("pref_conta_sessao_token_acesso", "")

    val sessaoTokenRenovacao: Preference<String> =
        preferenceStore.getString("pref_conta_sessao_token_renovacao", "")

    val sessaoExpiraEm: Preference<Long> =
        preferenceStore.getLong("pref_conta_sessao_expira_em", 0L)
}""",
    "sessaoTokenAcesso",
)

# 2. Estado conectado de verdade.
trocar(
    "app/src/main/java/eu/kanade/domain/account/ContaInkverse.kt",
    """enum class EstadoConta {
    NAO_CONFIGURADA,
    DESCONECTADA,
}""",
    """enum class EstadoConta {
    NAO_CONFIGURADA,
    DESCONECTADA,
    CONECTADA,
}""",
    "CONECTADA",
)
trocar(
    "app/src/main/java/eu/kanade/domain/account/ContaInkverse.kt",
    """    override fun estado(): EstadoConta {
        return if (configuracao().configurada) {
            EstadoConta.DESCONECTADA
        } else {
            EstadoConta.NAO_CONFIGURADA
        }
    }""",
    """    override fun estado(): EstadoConta {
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
    }""",
    "EstadoConta.CONECTADA",
)

# 3. Auth REST e tela da conta (arquivos inteiros).
gravar(
    "app/src/main/java/eu/kanade/domain/account/ContaSupabaseAuth.kt",
    AUTH,
)
gravar(
    "app/src/main/java/eu/kanade/presentation/more/settings/screen/"
    "SettingsContaScreen.kt",
    TELA,
)

# 4. Textos nos tres idiomas, com guarda por nome.
for idioma, itens in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/" + idioma + "/strings.xml"
    )
    texto = ler(caminho)
    for nome, valor in itens:
        if 'name="' + nome + '"' in texto:
            continue
        linhas = texto.splitlines(keepends=True)
        for i, linha in enumerate(linhas):
            if 'name="ink_conta_info"' in linha:
                indent = linha[: len(linha) - len(linha.lstrip())]
                linhas.insert(
                    i + 1,
                    indent + '<string name="' + nome + '">' + valor
                    + "</string>\n",
                )
                break
        else:
            print("Ancora de textos ausente em " + caminho)
            sys.exit(1)
        texto = "".join(linhas)
    gravar(caminho, texto)

# 5. Textos antigos que diziam que login nao existia.
for caminho, antigo, novo in TROCAS_TEXTO:
    texto = ler(caminho)
    if antigo in texto:
        gravar(caminho, texto.replace(antigo, novo))

# 6. Doc da fatia e decisao nova registrada.
gravar("docs/architecture/INKVERSE-CONTA-LOGIN-261.md", DOC)
decisao_caminho = "docs/architecture/ACCOUNT-SYNC-DECISION.md"
if "Decisao nova (pacote 261" not in ler(decisao_caminho):
    gravar(decisao_caminho, ler(decisao_caminho).rstrip() + "\n" + DECISAO)

# 7. CHANGELOG e NOVIDADES com guarda, sem ancorar
# no topo mutavel (licao da correcao 253).
if "## INKVERSE pacote 261" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "Conta INKVERSE opcional" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "Optional INKVERSE account" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 261 aplicado.")
