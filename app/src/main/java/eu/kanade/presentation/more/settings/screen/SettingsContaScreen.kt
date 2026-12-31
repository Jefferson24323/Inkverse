package eu.kanade.presentation.more.settings.screen

import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext
import eu.kanade.domain.account.ContaLocalRepositorio
import eu.kanade.domain.account.EstadoConta
import eu.kanade.domain.account.chavePareceServiceRole
import eu.kanade.domain.account.urlContaValida
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.serialization.Serializable
import mihon.app.di.appGraph
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.util.collectAsState

// INKVERSE pacote 220 (Etapa 2): secao da conta.
// Mostra o estado real (nao configurada ou
// desconectada) e guarda a URL e a chave publica que
// o dono colar, so neste aparelho. Sem tela falsa de
// login: entrar e sincronizar ainda nao existem.
@Serializable
data object SettingsContaScreen : SearchableSettings {

    @ReadOnlyComposable
    @Composable
    override fun getTitleRes() = MR.strings.ink_conta_titulo

    @Composable
    override fun getPreferences(): List<Preference> {
        val context = LocalContext.current
        val preferencias = remember { context.appGraph.contaPreferences }
        val repositorio = remember { ContaLocalRepositorio(preferencias) }
        val url by preferencias.supabaseUrl.collectAsState()
        val chave by preferencias.supabaseChavePublica.collectAsState()
        val estado = remember(url, chave) { repositorio.estado() }
        val textoEstado = when (estado) {
            EstadoConta.NAO_CONFIGURADA ->
                stringResource(MR.strings.ink_conta_estado_nao_configurada)
            EstadoConta.DESCONECTADA ->
                stringResource(MR.strings.ink_conta_estado_desconectada)
        }

        return listOf(
            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_conta_grupo),
                preferenceItems = listOf(
                    Preference.PreferenceItem.InfoPreference(textoEstado),
                    Preference.PreferenceItem.EditTextPreference(
                        preference = preferencias.supabaseUrl,
                        title = stringResource(MR.strings.ink_conta_url),
                        subtitle = stringResource(
                            MR.strings.ink_conta_url_resumo,
                        ),
                        onValueChanged = {
                            if (!urlContaValida(it)) {
                                context.toast(
                                    MR.strings.ink_conta_valor_invalido,
                                )
                                return@EditTextPreference false
                            }
                            true
                        },
                    ),
                    Preference.PreferenceItem.EditTextPreference(
                        preference = preferencias.supabaseChavePublica,
                        title = stringResource(
                            MR.strings.ink_conta_chave_publica,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_conta_chave_resumo,
                        ),
                        onValueChanged = {
                            if (chavePareceServiceRole(it)) {
                                context.toast(
                                    MR.strings.ink_conta_valor_invalido,
                                )
                                return@EditTextPreference false
                            }
                            true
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
