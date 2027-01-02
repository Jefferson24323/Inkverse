package eu.kanade.tachiyomi.util

import android.content.Context
import android.content.SharedPreferences
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import tachiyomi.core.common.preference.Preference

// INKVERSE pacote 163: "Incluir fontes 18+" da busca global de
// anime saiu da tela de busca e foi pra Configuracoes -> Navegar,
// ja ativado (pedido do Jefferson nos prints de 2026-12-30).
// Antes a escolha vivia so na tela e nascia desligada a cada
// abertura; agora e preferencia guardada, ligada por padrao, e
// quem desligar nas configuracoes fica desligado.
object BuscaAnimePreferencias {

    private const val PREFS = "inkverse_busca_anime"
    private const val CHAVE_INCLUIR_18 = "incluir_fontes_18"
    private const val CHAVE_SOMENTE_FIXADAS = "somente_fixadas"
    private const val CHAVE_FEED_PANORAMA = "feed_capa_panorama"

    fun incluirFontes18(context: Context): Boolean {
        return prefs(context).getBoolean(CHAVE_INCLUIR_18, true)
    }

    // INKVERSE pacote 176: a lista de extensoes de anime
    // le e grava a mesma escolha das configuracoes.
    fun definirIncluirFontes18(context: Context, incluir: Boolean) {
        prefs(context).edit().putBoolean(CHAVE_INCLUIR_18, incluir).apply()
    }

    // INKVERSE pacote 201: "Fixadas" da busca global de
    // anime e da busca unica, igual ao filtro de fontes
    // fixadas da busca global de manga. A escolha fica
    // guardada; nasce em Todas pra nao esconder fonte de
    // quem nunca fixou nenhuma.
    fun somenteFixadas(context: Context): Boolean {
        return prefs(context).getBoolean(CHAVE_SOMENTE_FIXADAS, false)
    }

    fun definirSomenteFixadas(context: Context, somente: Boolean) {
        prefs(context).edit().putBoolean(CHAVE_SOMENTE_FIXADAS, somente).apply()
    }

    // INKVERSE pacote 346: capa larga panorama no Feed,
    // igual ao botao de panorama do AniZen. Nasce
    // desligada; a escolha fica guardada.
    fun capaPanoramaFeed(context: Context): Boolean {
        return prefs(context).getBoolean(CHAVE_FEED_PANORAMA, false)
    }

    fun definirCapaPanoramaFeed(context: Context, panorama: Boolean) {
        prefs(context).edit().putBoolean(CHAVE_FEED_PANORAMA, panorama).apply()
    }

    fun preferenciaIncluirFontes18(context: Context): Preference<Boolean> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = CHAVE_INCLUIR_18,
            padrao = true,
            ler = { p, chave, padrao -> p.getBoolean(chave, padrao) },
            gravar = { editor, chave, valor -> editor.putBoolean(chave, valor) },
        )
    }

    private fun prefs(context: Context): SharedPreferences {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
    }

    // Preferencia simples sobre o SharedPreferences proprio, no
    // formato que a tela de configuracoes do app espera (mesmo
    // padrao da traducao automatica).
    private class PreferenciaLocal<T>(
        private val prefs: SharedPreferences,
        private val chave: String,
        private val padrao: T,
        private val ler: (SharedPreferences, String, T) -> T,
        private val gravar: (SharedPreferences.Editor, String, T) -> Unit,
    ) : Preference<T> {
        private val fluxo = MutableStateFlow(get())

        override fun key(): String = chave

        override fun get(): T = ler(prefs, chave, padrao)

        override fun set(value: T) {
            val editor = prefs.edit()
            gravar(editor, chave, value)
            editor.apply()
            fluxo.value = value
        }

        override fun isSet(): Boolean = prefs.contains(chave)

        override fun delete() {
            prefs.edit().remove(chave).apply()
            fluxo.value = padrao
        }

        override fun defaultValue(): T = padrao

        override fun changes(): Flow<T> = fluxo

        override fun stateIn(scope: CoroutineScope): StateFlow<T> = fluxo
    }
}
