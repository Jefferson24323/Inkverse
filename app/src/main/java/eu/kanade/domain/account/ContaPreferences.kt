package eu.kanade.domain.account

import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.SingleIn
import tachiyomi.core.common.preference.Preference
import tachiyomi.core.common.preference.PreferenceStore

// INKVERSE pacote 220 (Etapa 2, backend Supabase
// decidido pelo Jefferson em 2026-12-31): configuracao
// da conta guardada so neste aparelho. Nasce vazia:
// sem URL e sem chave publica, nada conecta e o app
// segue local, sem login obrigatorio. A chave de
// servico (service_role) nunca entra no aplicativo.
@Inject
@SingleIn(AppScope::class)
class ContaPreferences(
    preferenceStore: PreferenceStore,
) {

    val supabaseUrl: Preference<String> =
        preferenceStore.getString("pref_conta_supabase_url", "")

    val supabaseChavePublica: Preference<String> =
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

    // INKVERSE pacote 312 (Etapa 2): foto das
    // preferencias na ultima sincronizacao, so
    // neste aparelho. Comparar com ela diz o que
    // mudou aqui e o que veio mais novo da conta,
    // sem apagar escolha de ninguem.
    val syncPreferenciasFoto: Preference<String> =
        preferenceStore.getString(
            "pref_conta_sync_preferencias_foto",
            "",
        )
}
