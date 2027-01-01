package eu.kanade.presentation.more.settings.screen

import androidx.compose.foundation.layout.Column
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.PasswordVisualTransformation
import eu.kanade.domain.account.ContaLocalRepositorio
import eu.kanade.domain.account.ContaSincronizacao
import eu.kanade.domain.account.ContaSupabaseAuth
import eu.kanade.domain.account.EstadoConta
import eu.kanade.domain.account.chaveContaEfetiva
import eu.kanade.domain.account.chavePareceServiceRole
import eu.kanade.domain.account.chavePublicaValida
import eu.kanade.domain.account.limparValorConta
import eu.kanade.domain.account.normalizarUrlConta
import eu.kanade.domain.account.urlContaEfetiva
import eu.kanade.domain.account.urlContaValida
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.launch
import kotlinx.serialization.Serializable
import mihon.app.di.appGraph
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.util.collectAsState

// INKVERSE pacote 261 (Etapa 2): login de verdade na
// conta, sobre a fundacao do pacote 220. Entrar e
// criar conta por e-mail e senha no Supabase Auth,
// sessao guardada so neste aparelho e sair da conta.
// A conta continua opcional: sem login o app funciona
// inteiro local, nada trava esperando conta.
@Serializable
data object SettingsContaScreen : SearchableSettings {

    @ReadOnlyComposable
    @Composable
    override fun getTitleRes() = MR.strings.ink_conta_titulo

    @Composable
    override fun getPreferences(): List<Preference> {
        val context = LocalContext.current
        val scope = rememberCoroutineScope()
        val preferencias = remember { context.appGraph.contaPreferences }
        val repositorio = remember { ContaLocalRepositorio(preferencias) }
        val auth = remember { ContaSupabaseAuth(preferencias) }
        val uiPreferences = remember {
            context.appGraph.uiPreferences
        }
        val sincronizacao = remember {
            ContaSincronizacao(
                preferencias,
                auth,
                uiPreferences,
            )
        }
        val url by preferencias.supabaseUrl.collectAsState()
        val chave by preferencias.supabaseChavePublica.collectAsState()
        val emailSessao by preferencias.sessaoEmail.collectAsState()
        val estado = remember(url, chave, emailSessao) { repositorio.estado() }
        val textoEstado = when (estado) {
            EstadoConta.NAO_CONFIGURADA ->
                stringResource(MR.strings.ink_conta_estado_nao_configurada)
            EstadoConta.DESCONECTADA ->
                stringResource(MR.strings.ink_conta_estado_desconectada)
            EstadoConta.CONECTADA ->
                stringResource(MR.strings.ink_conta_estado_conectada) +
                    " " + emailSessao
        }
        val textoEntrar = stringResource(MR.strings.ink_conta_entrar)
        val textoCriar = stringResource(MR.strings.ink_conta_criar)
        val textoSair = stringResource(MR.strings.ink_conta_sair)
        val textoSincronizar =
            stringResource(MR.strings.ink_conta_sincronizar)
        val textoSincronizarResumo = stringResource(
            MR.strings.ink_conta_sincronizar_resumo,
        )
        val textoSincronizado =
            stringResource(MR.strings.ink_conta_sincronizado)
        val textoTabelasAusentes = stringResource(
            MR.strings.ink_conta_tabelas_ausentes,
        )
        val textoSucesso = stringResource(MR.strings.ink_conta_sucesso)
        val textoErro = stringResource(MR.strings.ink_conta_erro)
        val textoConfirmarEmail =
            stringResource(MR.strings.ink_conta_confirmar_email)
        val textoErroRedeHost =
            stringResource(MR.strings.ink_conta_erro_rede_host)
        val textoErroProjetoInexistente = stringResource(
            MR.strings.ink_conta_erro_projeto_inexistente,
        )
        val textoErroRede =
            stringResource(MR.strings.ink_conta_erro_rede)
        val textoErroTempo =
            stringResource(MR.strings.ink_conta_erro_tempo)
        val textoErroCredenciais =
            stringResource(MR.strings.ink_conta_erro_credenciais)
        val textoErroEmailCadastrado = stringResource(
            MR.strings.ink_conta_erro_email_cadastrado,
        )
        val textoErroSenhaFraca =
            stringResource(MR.strings.ink_conta_erro_senha_fraca)
        val textoErroMuitasTentativas = stringResource(
            MR.strings.ink_conta_erro_muitas_tentativas,
        )

        var mostrarDialogo by remember { mutableStateOf(false) }
        var criandoConta by remember { mutableStateOf(false) }
        // 0 = fechado, 1 = URL, 2 = chave publica.
        var editandoCampo by remember { mutableStateOf(0) }
        var textoCampo by remember { mutableStateOf("") }
        var email by remember { mutableStateOf("") }
        var senha by remember { mutableStateOf("") }
        var ocupado by remember { mutableStateOf(false) }
        // INKVERSE pacote 307: erro fica escrito
        // no dialogo, inteiro, em vez de so no
        // aviso que cortava o endereco.
        var erroDialogo by remember { mutableStateOf("") }

        if (mostrarDialogo) {
            AlertDialog(
                onDismissRequest = { if (!ocupado) mostrarDialogo = false },
                title = {
                    Text(
                        text = if (criandoConta) textoCriar else textoEntrar,
                    )
                },
                text = {
                    Column {
                        OutlinedTextField(
                            value = email,
                            onValueChange = { email = it },
                            label = {
                                Text(
                                    text = stringResource(
                                        MR.strings.ink_conta_email,
                                    ),
                                )
                            },
                            singleLine = true,
                        )
                        OutlinedTextField(
                            value = senha,
                            onValueChange = { senha = it },
                            label = {
                                Text(
                                    text = stringResource(
                                        MR.strings.ink_conta_senha,
                                    ),
                                )
                            },
                            singleLine = true,
                            visualTransformation =
                            PasswordVisualTransformation(),
                        )
                        if (erroDialogo.isNotEmpty()) {
                            Text(
                                text = erroDialogo,
                                color = MaterialTheme
                                    .colorScheme.error,
                            )
                        }
                    }
                },
                dismissButton = {
                    TextButton(
                        onClick = { mostrarDialogo = false },
                        enabled = !ocupado,
                    ) {
                        Text(text = stringResource(MR.strings.action_cancel))
                    }
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            ocupado = true
                            scope.launch {
                                val resultado = if (criandoConta) {
                                    auth.criarConta(email, senha)
                                } else {
                                    auth.entrar(email, senha)
                                }
                                ocupado = false
                                resultado.fold(
                                    onSuccess = {
                                        mostrarDialogo = false
                                        senha = ""
                                        context.toast(textoSucesso)
                                    },
                                    onFailure = { erro ->
                                        val motivo = erro.message.orEmpty()
                                        val mensagemErro =
                                            when {
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_CONFIRMAR_EMAIL ->
                                                    textoConfirmarEmail
                                                motivo.startsWith(
                                                    ContaSupabaseAuth
                                                        .ERRO_PROJETO_INEXISTENTE,
                                                ) ->
                                                    textoErroProjetoInexistente +
                                                        " " +
                                                        motivo
                                                            .substringAfter(
                                                                "|",
                                                                "",
                                                            )
                                                motivo.startsWith(
                                                    ContaSupabaseAuth
                                                        .ERRO_REDE_HOST,
                                                ) ->
                                                    textoErroRedeHost +
                                                        " " +
                                                        motivo
                                                            .substringAfter(
                                                                "|",
                                                                "",
                                                            )
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_REDE ->
                                                    textoErroRede
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_REDE_TEMPO ->
                                                    textoErroTempo
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_CREDENCIAIS ->
                                                    textoErroCredenciais
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_EMAIL_CADASTRADO ->
                                                    textoErroEmailCadastrado
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_SENHA_FRACA ->
                                                    textoErroSenhaFraca
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_MUITAS_TENTATIVAS ->
                                                    textoErroMuitasTentativas
                                                else ->
                                                    textoErro + " " + motivo
                                            }
                                        erroDialogo = mensagemErro
                                        context.toast(mensagemErro)
                                    },
                                )
                            }
                        },
                        enabled = !ocupado &&
                            email.isNotBlank() && senha.isNotBlank(),
                    ) {
                        Text(
                            text = if (criandoConta) textoCriar else textoEntrar,
                        )
                    }
                },
            )
        }

        if (editandoCampo != 0) {
            val editandoUrl = editandoCampo == 1
            val valorAtual = if (editandoUrl) url else chave
            val limpo = if (editandoUrl) {
                normalizarUrlConta(textoCampo)
            } else {
                limparValorConta(textoCampo)
            }
            val segredo = !editandoUrl &&
                chavePareceServiceRole(limpo)
            val valido = if (editandoUrl) {
                urlContaValida(limpo)
            } else {
                chavePublicaValida(limpo)
            }
            val motivo = when {
                limpo == valorAtual -> stringResource(
                    MR.strings.ink_conta_campo_ja_salvo,
                )
                segredo -> stringResource(
                    MR.strings.ink_conta_chave_secreta_recusada,
                )
                !valido && editandoUrl -> stringResource(
                    MR.strings.ink_conta_url_invalida,
                )
                !valido -> stringResource(
                    MR.strings.ink_conta_chave_formato_invalido,
                )
                !editandoUrl -> stringResource(
                    MR.strings.ink_conta_chave_dica,
                )
                limpo.isEmpty() -> null
                else -> stringResource(
                    MR.strings.ink_conta_url_sera_salva,
                ) + " " + limpo
            }
            AlertDialog(
                onDismissRequest = { editandoCampo = 0 },
                title = {
                    Text(
                        text = stringResource(
                            if (editandoUrl) {
                                MR.strings.ink_conta_url
                            } else {
                                MR.strings.ink_conta_chave_publica
                            },
                        ),
                    )
                },
                text = {
                    OutlinedTextField(
                        value = textoCampo,
                        onValueChange = {
                            textoCampo = limparValorConta(it)
                        },
                        label = {
                            Text(
                                text = stringResource(
                                    if (editandoUrl) {
                                        MR.strings.ink_conta_url
                                    } else {
                                        MR.strings
                                            .ink_conta_chave_publica
                                    },
                                ),
                            )
                        },
                        supportingText = motivo?.let { texto ->
                            { Text(text = texto) }
                        },
                        isError = limpo.isNotEmpty() && !valido,
                        singleLine = true,
                    )
                },
                dismissButton = {
                    TextButton(onClick = { editandoCampo = 0 }) {
                        Text(
                            text = stringResource(
                                MR.strings.action_cancel,
                            ),
                        )
                    }
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            if (editandoUrl) {
                                preferencias.supabaseUrl.set(limpo)
                            } else {
                                preferencias.supabaseChavePublica
                                    .set(limpo)
                            }
                            editandoCampo = 0
                        },
                        enabled = valido && limpo != valorAtual,
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.action_ok,
                            ),
                        )
                    }
                },
            )
        }

        val itensConta: List<Preference.PreferenceItem<out Any, out Any>> =
            when (estado) {
                EstadoConta.CONECTADA -> listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = textoSincronizar,
                        subtitle = textoSincronizarResumo,
                        onClick = {
                            scope.launch {
                                val perfil =
                                    sincronizacao
                                        .sincronizarPerfil()
                                val resultado = if (
                                    perfil.isSuccess
                                ) {
                                    sincronizacao
                                        .sincronizarPreferencias()
                                } else {
                                    perfil
                                }
                                resultado.fold(
                                    onSuccess = {
                                        context.toast(
                                            textoSincronizado,
                                        )
                                    },
                                    onFailure = { erro ->
                                        val motivo =
                                            erro.message.orEmpty()
                                        context.toast(
                                            if (motivo ==
                                                ContaSincronizacao
                                                    .ERRO_TABELAS_AUSENTES
                                            ) {
                                                textoTabelasAusentes
                                            } else {
                                                textoErro +
                                                    " " + motivo
                                            },
                                        )
                                    },
                                )
                            }
                        },
                    ),
                    Preference.PreferenceItem.TextPreference(
                        title = textoSair,
                        onClick = {
                            scope.launch { auth.sair() }
                        },
                    ),
                )
                EstadoConta.DESCONECTADA -> listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = textoEntrar,
                        onClick = {
                            criandoConta = false
                            erroDialogo = ""
                            mostrarDialogo = true
                        },
                    ),
                    Preference.PreferenceItem.TextPreference(
                        title = textoCriar,
                        onClick = {
                            criandoConta = true
                            erroDialogo = ""
                            mostrarDialogo = true
                        },
                    ),
                )
                EstadoConta.NAO_CONFIGURADA -> emptyList()
            }

        return listOf(
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_conta_grupo),
                preferenceItems = listOf(
                    Preference.PreferenceItem.InfoPreference(textoEstado),
                ) + itensConta + listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(MR.strings.ink_conta_url),
                        subtitle = urlContaEfetiva(url) +
                            if (url.isBlank()) {
                                " — " + stringResource(
                                    MR.strings
                                        .ink_conta_projeto_padrao,
                                )
                            } else {
                                ""
                            },
                        onClick = {
                            textoCampo = url
                            editandoCampo = 1
                        },
                    ),
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_conta_chave_publica,
                        ),
                        subtitle = chaveContaEfetiva(chave)
                            .let { efetiva ->
                                if (efetiva.length > 24) {
                                    efetiva.take(15) + "…" +
                                        efetiva.takeLast(4) +
                                        if (chave.isBlank()) {
                                            " — " + stringResource(
                                                MR.strings
                                                    .ink_conta_projeto_padrao,
                                            )
                                        } else {
                                            ""
                                        }
                                } else {
                                    stringResource(
                                        MR.strings
                                            .ink_conta_chave_resumo,
                                    )
                                }
                            },
                        onClick = {
                            textoCampo = chave
                            editandoCampo = 2
                        },
                    ),
                    Preference.PreferenceItem.InfoPreference(
                        stringResource(MR.strings.ink_conta_info),
                    ),
                ),
            ),
        )
    }
}
