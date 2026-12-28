# INKVERSE - pacote-auditoria-27-configuracoes-player
#
# Configuracoes -> Player no padrao AniZen/Aniyomi (Apache 2.0,
# comportamento adaptado com codigo proprio), so preferencia
# com acao real no player atual:
# - Reproducao: velocidade padrao, duracao do "Pular abertura"
#   (antes 85s fixo), proximo episodio automatico liga/desliga
#   e tempo da contagem (antes 5s fixo).
# - Legendas e audio: tamanho (sub-scale do MPV), atraso padrao
#   (sub-delay), idioma preferido de legenda (slang) e de audio
#   (alang), conferidos no AniyomiMPVView do Aniyomi.
# - Gestos: dois toques 5/10/15/30s (botoes do centro acompanham),
#   segurar pra acelerar liga/desliga e velocidade, arrastar nas
#   laterais pra brilho/volume liga/desliga.
# - Tela: manter tela ligada liga/desliga, orientacao preferida
#   (paisagem/livre/retrato) e PiP automatico ao sair do app
#   com o episodio tocando (onUserLeaveHint, como no Aniyomi).
# Cada preferencia e lida de verdade na abertura do player e o
# padrao e o comportamento de antes: quem nao mexer em nada nao
# ve diferenca. Mudanca vale na proxima abertura do episodio.
# Fora, por nao existirem no player atual: capitulos, qualidade
# HLS e fonte/cor/borda da legenda (sem botao morto).
#
# Construido sobre os pacotes 11 a 24; aplicar depois do 26, um
# de cada vez (o workflow roda os pacote*.py da raiz em ordem
# alfabetica). Nao toca em AnimeBiblioteca/AnimeBanco (pacotes
# 25 e 26). Idempotente: rodar de novo nao duplica nem quebra,
# inclusive de estado parcialmente aplicado. Nao compila aqui;
# a compilacao real e no Montar INKVERSE.

import pathlib
import sys

RAIZ = pathlib.Path.cwd()

ARQUIVOS = {
    "player": "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt",
    "config_principal": "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsMainScreen.kt",
    "config_busca": "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsSearchScreen.kt",
    "navegacao": "app/src/main/java/mihon/core/navigation/AppNavGraph.kt",
    "strings_base": "i18n/src/commonMain/moko-resources/base/strings.xml",
    "strings_pt": "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
}

textos = {}
for chave, caminho in ARQUIVOS.items():
    alvo = RAIZ / caminho
    if not alvo.exists():
        print(caminho, "nao encontrado; rode na raiz do repositorio.")
        sys.exit(1)
    textos[chave] = alvo.read_text(encoding="utf-8")

originais = dict(textos)


def trocar(chave, antigo, novo, rotulo, vezes=1):
    if novo in textos[chave]:
        print("ja aplicado:", rotulo)
        return
    if antigo not in textos[chave]:
        print("AVISO: trecho nao encontrado:", rotulo)
        return
    textos[chave] = textos[chave].replace(antigo, novo, vezes)
    print("aplicado:", rotulo)

CONTEUDO_PREFERENCIAS = r"""
package eu.kanade.tachiyomi.ui.player

import android.content.Context
import android.content.SharedPreferences
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import tachiyomi.core.common.preference.Preference

// INKVERSE (auditoria 27) - configuracoes do player de anime,
// no padrao AniZen/Aniyomi: so entra preferencia com acao real
// no player atual (MPV, gestos, tela e PiP). Os padroes sao
// exatamente o comportamento de antes deste pacote: velocidade
// 1x, pular abertura 85s, proximo episodio automatico com
// contagem de 5s, legenda no tamanho normal sem atraso,
// portugues primeiro no audio e na legenda, dois toques de
// 10s, segurar acelera pra 2x, arrastar nas laterais ajusta
// brilho/volume, tela sempre ligada, paisagem e PiP so manual.
data class ConfigPlayer(
    val velocidadePadrao: Float,
    val pularAberturaSegundos: Int,
    val avancoAutomatico: Boolean,
    val contagemProximoSegundos: Int,
    val tamanhoLegendaPercento: Int,
    val atrasoLegendaMs: Int,
    val idiomaLegenda: String,
    val idiomaAudio: String,
    val doisToquesSegundos: Int,
    val segurarAcelera: Boolean,
    val velocidadeSegurar: Float,
    val arrastarBrilhoVolume: Boolean,
    val manterTelaLigada: Boolean,
    val orientacao: String,
    val pipAutomatico: Boolean,
)

object PlayerPreferencias {

    private const val PREFS = "inkverse_player"
    private const val IDIOMAS_PADRAO = "pt,por,pob,en"

    private fun prefs(context: Context): SharedPreferences {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
    }

    // Le tudo de uma vez, ja validando: valor fora das opcoes
    // da tela de configuracoes volta pro padrao, nunca quebra
    // a abertura do player.
    fun ler(context: Context): ConfigPlayer {
        val guardado = prefs(context)
        return ConfigPlayer(
            velocidadePadrao = guardado.getString("velocidade_padrao", "1")
                ?.toFloatOrNull()?.takeIf { it in VELOCIDADES } ?: 1f,
            pularAberturaSegundos = guardado.getInt("pular_abertura", 85)
                .takeIf { it in PULOS_ABERTURA } ?: 85,
            avancoAutomatico = guardado.getBoolean("avanco_automatico", true),
            contagemProximoSegundos = guardado.getInt("contagem_proximo", 5)
                .takeIf { it in CONTAGENS } ?: 5,
            tamanhoLegendaPercento = guardado.getInt("tamanho_legenda", 100)
                .takeIf { it in TAMANHOS_LEGENDA } ?: 100,
            atrasoLegendaMs = guardado.getInt("atraso_legenda", 0)
                .takeIf { it in ATRASOS_LEGENDA } ?: 0,
            idiomaLegenda = guardado.getString("idioma_legenda", IDIOMAS_PADRAO)
                ?.takeIf { it.isNotBlank() } ?: IDIOMAS_PADRAO,
            idiomaAudio = guardado.getString("idioma_audio", IDIOMAS_PADRAO)
                ?.takeIf { it.isNotBlank() } ?: IDIOMAS_PADRAO,
            doisToquesSegundos = guardado.getInt("dois_toques", 10)
                .takeIf { it in DOIS_TOQUES } ?: 10,
            segurarAcelera = guardado.getBoolean("segurar_acelera", true),
            velocidadeSegurar = guardado.getString("velocidade_segurar", "2")
                ?.toFloatOrNull()?.takeIf { it in VELOCIDADES_SEGURAR } ?: 2f,
            arrastarBrilhoVolume = guardado.getBoolean("arrastar_brilho_volume", true),
            manterTelaLigada = guardado.getBoolean("manter_tela_ligada", true),
            orientacao = guardado.getString("orientacao", "paisagem")
                ?.takeIf { it in ORIENTACOES } ?: "paisagem",
            pipAutomatico = guardado.getBoolean("pip_automatico", false),
        )
    }

    fun manterTelaLigada(context: Context): Boolean {
        return prefs(context).getBoolean("manter_tela_ligada", true)
    }

    fun pipAutomatico(context: Context): Boolean {
        return prefs(context).getBoolean("pip_automatico", false)
    }

    fun prefVelocidadePadrao(context: Context): Preference<String> {
        return prefTexto(context, "velocidade_padrao", "1")
    }

    fun prefPularAbertura(context: Context): Preference<Int> {
        return prefInteiro(context, "pular_abertura", 85)
    }

    fun prefAvancoAutomatico(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "avanco_automatico", true)
    }

    fun prefContagemProximo(context: Context): Preference<Int> {
        return prefInteiro(context, "contagem_proximo", 5)
    }

    fun prefTamanhoLegenda(context: Context): Preference<Int> {
        return prefInteiro(context, "tamanho_legenda", 100)
    }

    fun prefAtrasoLegenda(context: Context): Preference<Int> {
        return prefInteiro(context, "atraso_legenda", 0)
    }

    fun prefIdiomaLegenda(context: Context): Preference<String> {
        return prefTexto(context, "idioma_legenda", IDIOMAS_PADRAO)
    }

    fun prefIdiomaAudio(context: Context): Preference<String> {
        return prefTexto(context, "idioma_audio", IDIOMAS_PADRAO)
    }

    fun prefDoisToques(context: Context): Preference<Int> {
        return prefInteiro(context, "dois_toques", 10)
    }

    fun prefSegurarAcelera(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "segurar_acelera", true)
    }

    fun prefVelocidadeSegurar(context: Context): Preference<String> {
        return prefTexto(context, "velocidade_segurar", "2")
    }

    fun prefArrastarBrilhoVolume(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "arrastar_brilho_volume", true)
    }

    fun prefManterTelaLigada(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "manter_tela_ligada", true)
    }

    fun prefOrientacao(context: Context): Preference<String> {
        return prefTexto(context, "orientacao", "paisagem")
    }

    fun prefPipAutomatico(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "pip_automatico", false)
    }

    private val VELOCIDADES = setOf(0.5f, 0.75f, 1f, 1.25f, 1.5f, 2f)
    private val VELOCIDADES_SEGURAR = setOf(1.5f, 2f, 2.5f, 3f)
    private val PULOS_ABERTURA = setOf(30, 60, 85, 90, 120)
    private val CONTAGENS = setOf(3, 5, 10, 15)
    private val TAMANHOS_LEGENDA = setOf(70, 85, 100, 115, 130, 150)
    private val ATRASOS_LEGENDA = setOf(-2000, -1000, -500, 0, 500, 1000, 2000)
    private val DOIS_TOQUES = setOf(5, 10, 15, 30)
    private val ORIENTACOES = setOf("paisagem", "livre", "retrato")

    private fun prefTexto(
        context: Context,
        chave: String,
        padrao: String,
    ): Preference<String> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = chave,
            padrao = padrao,
            ler = { p, k, d -> p.getString(k, d) ?: d },
            gravar = { editor, k, valor -> editor.putString(k, valor) },
        )
    }

    private fun prefInteiro(
        context: Context,
        chave: String,
        padrao: Int,
    ): Preference<Int> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = chave,
            padrao = padrao,
            ler = { p, k, d -> p.getInt(k, d) },
            gravar = { editor, k, valor -> editor.putInt(k, valor) },
        )
    }

    private fun prefInterruptor(
        context: Context,
        chave: String,
        padrao: Boolean,
    ): Preference<Boolean> {
        return PreferenciaLocal(
            prefs = prefs(context),
            chave = chave,
            padrao = padrao,
            ler = { p, k, d -> p.getBoolean(k, d) },
            gravar = { editor, k, valor -> editor.putBoolean(k, valor) },
        )
    }

    // Preferencia simples sobre o SharedPreferences proprio, no
    // formato que a tela de configuracoes do app espera (mesmo
    // padrao da traducao automatica, pacote 24).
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
"""

CONTEUDO_TELA = r"""
package eu.kanade.presentation.more.settings.screen

import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.ui.platform.LocalContext
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.tachiyomi.ui.player.PlayerPreferencias
import kotlinx.serialization.Serializable
import tachiyomi.i18n.MR

// INKVERSE (auditoria 27) - Configuracoes -> Player, no padrao
// AniZen/Aniyomi. So preferencia com acao real no player atual;
// o que o player ainda nao tem (capitulos, qualidade HLS,
// fonte/cor da legenda) fica de fora em vez de virar botao
// morto. Os padroes sao o comportamento de antes do pacote.
@Serializable
data object SettingsPlayerScreen : SearchableSettings {

    @ReadOnlyComposable
    @Composable
    override fun getTitleRes() = MR.strings.pref_category_player

    @Composable
    override fun getPreferences(): List<Preference> {
        val context = LocalContext.current
        val idiomas = mapOf(
            "pt,por,pob,en" to "Português primeiro (padrão)",
            "en,eng,pt,por,pob" to "Inglês primeiro",
            "ja,jpn,pt,por,pob,en" to "Japonês primeiro",
            "es,spa,pt,por,pob,en" to "Espanhol primeiro",
        )
        return listOf(
            Preference.PreferenceItem.InfoPreference(
                "As mudanças valem na próxima vez que abrir um episódio.",
            ),
            Preference.PreferenceGroup(
                title = "Reprodução",
                preferenceItems = listOf(
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefVelocidadePadrao(context),
                        entries = mapOf(
                            "0.5" to "0,5x",
                            "0.75" to "0,75x",
                            "1" to "1x (padrão)",
                            "1.25" to "1,25x",
                            "1.5" to "1,5x",
                            "2" to "2x",
                        ),
                        title = "Velocidade padrão",
                        subtitle = "Velocidade ao abrir o episódio: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefPularAbertura(context),
                        entries = mapOf(
                            30 to "30 segundos",
                            60 to "60 segundos",
                            85 to "85 segundos (padrão)",
                            90 to "90 segundos",
                            120 to "120 segundos",
                        ),
                        title = "Pular abertura",
                        subtitle = "Quanto o botão \"Pular abertura\" avança: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefAvancoAutomatico(context),
                        title = "Próximo episódio automático",
                        subtitle = "Ao terminar, conta e abre o próximo episódio sozinho",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefContagemProximo(context),
                        entries = mapOf(
                            3 to "3 segundos",
                            5 to "5 segundos (padrão)",
                            10 to "10 segundos",
                            15 to "15 segundos",
                        ),
                        title = "Tempo da contagem",
                        subtitle = "Espera antes do próximo episódio: %s",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Legendas e áudio",
                preferenceItems = listOf(
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefTamanhoLegenda(context),
                        entries = mapOf(
                            70 to "Menor (70%)",
                            85 to "85%",
                            100 to "Normal (padrão)",
                            115 to "115%",
                            130 to "130%",
                            150 to "Maior (150%)",
                        ),
                        title = "Tamanho da legenda",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefAtrasoLegenda(context),
                        entries = mapOf(
                            -2000 to "2 segundos antes",
                            -1000 to "1 segundo antes",
                            -500 to "Meio segundo antes",
                            0 to "Sem atraso (padrão)",
                            500 to "Meio segundo depois",
                            1000 to "1 segundo depois",
                            2000 to "2 segundos depois",
                        ),
                        title = "Atraso padrão da legenda",
                        subtitle = "Pra legenda fora de sincronia: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefIdiomaLegenda(context),
                        entries = idiomas,
                        title = "Idioma preferido da legenda",
                        subtitle = "Quando o episódio tem várias legendas: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefIdiomaAudio(context),
                        entries = idiomas,
                        title = "Idioma preferido do áudio",
                        subtitle = "Quando o episódio tem vários áudios: %s",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Gestos",
                preferenceItems = listOf(
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefDoisToques(context),
                        entries = mapOf(
                            5 to "5 segundos",
                            10 to "10 segundos (padrão)",
                            15 to "15 segundos",
                            30 to "30 segundos",
                        ),
                        title = "Dois toques pra pular",
                        subtitle = "Também muda os botões do centro: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefSegurarAcelera(context),
                        title = "Segurar pra acelerar",
                        subtitle = "Segurar o dedo na tela acelera enquanto segura",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefVelocidadeSegurar(context),
                        entries = mapOf(
                            "1.5" to "1,5x",
                            "2" to "2x (padrão)",
                            "2.5" to "2,5x",
                            "3" to "3x",
                        ),
                        title = "Velocidade ao segurar",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefArrastarBrilhoVolume(context),
                        title = "Arrastar pra brilho e volume",
                        subtitle = "Lado esquerdo ajusta o brilho, direito o volume",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Tela",
                preferenceItems = listOf(
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefManterTelaLigada(context),
                        title = "Manter a tela ligada",
                        subtitle = "A tela não apaga enquanto o episódio toca",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefOrientacao(context),
                        entries = mapOf(
                            "paisagem" to "Paisagem (padrão)",
                            "livre" to "Livre, gira com o aparelho",
                            "retrato" to "Retrato",
                        ),
                        title = "Orientação preferida",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefPipAutomatico(context),
                        title = "PiP automático ao sair",
                        subtitle = "Sair do app com o episódio tocando abre a " +
                            "janelinha flutuante (PiP)",
                    ),
                ),
            ),
        )
    }
}
"""

NOVOS = {
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerPreferencias.kt": CONTEUDO_PREFERENCIAS,
    "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsPlayerScreen.kt": CONTEUDO_TELA,
}

# --- arquivos novos ---------------------------------------------------
for caminho, conteudo in NOVOS.items():
    alvo = RAIZ / caminho
    if alvo.exists() and alvo.read_text(encoding="utf-8") == conteudo:
        print("ja aplicado:", caminho)
    else:
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(conteudo, encoding="utf-8")
        print("gravado:", caminho)

# --- strings do titulo da tela ---------------------------------------
trocar(
    "strings_base",
    '    <string name="pref_category_reader">Reader</string>\n',
    '    <string name="pref_category_reader">Reader</string>\n'
    '    <string name="pref_category_player">Player</string>\n',
    "strings: categoria player (base)",
)
trocar(
    "strings_base",
    '    <string name="pref_reader_summary">Reading mode, display, navigation</string>\n',
    '    <string name="pref_reader_summary">Reading mode, display, navigation</string>\n'
    '    <string name="pref_player_summary">Speed, subtitles, gestures, screen</string>\n',
    "strings: resumo player (base)",
)
trocar(
    "strings_pt",
    '    <string name="pref_category_reader">Leitor</string>\n',
    '    <string name="pref_category_reader">Leitor</string>\n'
    '    <string name="pref_category_player">Player</string>\n',
    "strings: categoria player (pt)",
)
trocar(
    "strings_pt",
    '    <string name="pref_reader_summary">Modo de leitura, exibição, navegação</string>\n',
    '    <string name="pref_reader_summary">Modo de leitura, exibição, navegação</string>\n'
    '    <string name="pref_player_summary">Velocidade, legendas, gestos e tela</string>\n',
    "strings: resumo player (pt)",
)

# --- entrada em Configuracoes -----------------------------------------
trocar(
    "config_principal",
    "import mihon.icons.materialsymbols.rounded.Info\n",
    "import mihon.icons.materialsymbols.rounded.Info\n"
    "import mihon.icons.materialsymbols.rounded.MobileLandscape\n",
    "configuracoes: import do icone do player",
)
trocar(
    "config_principal",
    """        Item(
            titleRes = MR.strings.pref_category_downloads,
""",
    """        Item(
            titleRes = MR.strings.pref_category_player,
            subtitleRes = MR.strings.pref_player_summary,
            icon = MaterialSymbols.Rounded.MobileLandscape,
            screen = SettingsPlayerScreen,
        ),
        Item(
            titleRes = MR.strings.pref_category_downloads,
""",
    "configuracoes: item Player depois do Leitor",
)
trocar(
    "config_busca",
    "    SettingsReaderScreen,\n",
    "    SettingsReaderScreen,\n    SettingsPlayerScreen,\n",
    "configuracoes: player na busca de configuracoes",
)
trocar(
    "navegacao",
    "import eu.kanade.presentation.more.settings.screen.SettingsMainScreen\n",
    "import eu.kanade.presentation.more.settings.screen.SettingsMainScreen\n"
    "import eu.kanade.presentation.more.settings.screen.SettingsPlayerScreen\n",
    "navegacao: import da tela do player",
)
trocar(
    "navegacao",
    """    entry<SettingsReaderScreen> {
        SettingsReaderScreen.Content()
    }
""",
    """    entry<SettingsReaderScreen> {
        SettingsReaderScreen.Content()
    }
    entry<SettingsPlayerScreen> {
        SettingsPlayerScreen.Content()
    }
""",
    "navegacao: rota da tela do player",
)

# --- player: tela ligada e PiP automatico -----------------------------
trocar(
    "player",
    "        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)\n",
    """        if (PlayerPreferencias.manterTelaLigada(this)) {
            window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        } else {
            window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        }
""",
    "player: manter tela ligada configuravel",
)
trocar(
    "player",
    "    companion object {\n        const val EXTRA_URI = \"inkverse_player_uri\"\n",
    """    // INKVERSE (auditoria 27): PiP automatico ao sair do app
    // com o episodio tocando, igual ao Aniyomi. Pausado ou com
    // a preferencia desligada, sair do app nao abre janelinha.
    override fun onUserLeaveHint() {
        super.onUserLeaveHint()
        if (!PlayerPreferencias.pipAutomatico(this) || !tocandoAgora ||
            isInPictureInPictureMode
        ) {
            return
        }
        val suporta = runCatching {
            packageManager.hasSystemFeature(
                PackageManager.FEATURE_PICTURE_IN_PICTURE,
            )
        }.getOrDefault(false)
        if (!suporta) return
        runCatching {
            enterPictureInPictureMode(
                PictureInPictureParams.Builder()
                    .setAspectRatio(Rational(16, 9))
                    .build(),
            )
        }
    }

    companion object {
        // Atualizado pelo player a cada meio segundo; o PiP
        // automatico so entra com o episodio tocando.
        @Volatile
        var tocandoAgora: Boolean = false

        const val EXTRA_URI = "inkverse_player_uri"
""",
    "player: PiP automatico ao sair",
)

# --- player: opcoes do MPV vindas das preferencias --------------------
trocar(
    "player",
    """        motor.setOptionString("alang", "pt,por,pob,en")
        motor.setOptionString("slang", "pt,por,pob,en")
""",
    """        val config = PlayerPreferencias.ler(context)
        motor.setOptionString("alang", config.idiomaAudio)
        motor.setOptionString("slang", config.idiomaLegenda)
        motor.setOptionString("speed", config.velocidadePadrao.toString())
        motor.setOptionString(
            "sub-scale",
            (config.tamanhoLegendaPercento / 100.0).toString(),
        )
        motor.setOptionString(
            "sub-delay",
            (config.atrasoLegendaMs / 1000.0).toString(),
        )
""",
    "player: idioma, velocidade e legenda no MPV",
)

# --- player: configuracao lida na abertura ----------------------------
trocar(
    "player",
    "    val activity = remember(context) { context.encontrarActivity() }\n",
    """    val activity = remember(context) { context.encontrarActivity() }
    val configPlayer = remember { PlayerPreferencias.ler(context) }
    val textoSegurar = remember(configPlayer) {
        val valor = configPlayer.velocidadeSegurar
        if (valor % 1f == 0f) {
            valor.toInt().toString() + "x"
        } else {
            valor.toString().replace(".", ",") + "x"
        }
    }
""",
    "player: le as preferencias na abertura",
)
trocar(
    "player",
    "    var velocidade by remember { mutableFloatStateOf(1f) }\n",
    "    var velocidade by remember {\n"
    "        mutableFloatStateOf(configPlayer.velocidadePadrao)\n"
    "    }\n",
    "player: velocidade inicial configurada",
)
trocar(
    "player",
    "    var rotacaoLivre by remember { mutableStateOf(false) }\n",
    "    var rotacaoLivre by remember {\n"
    "        mutableStateOf(configPlayer.orientacao == \"livre\")\n"
    "    }\n",
    "player: rotacao livre inicial configurada",
)
trocar(
    "player",
    "        activity?.requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE\n",
    """        activity?.requestedOrientation = when (configPlayer.orientacao) {
            "livre" -> ActivityInfo.SCREEN_ORIENTATION_SENSOR
            "retrato" -> ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT
            else -> ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
        }
""",
    "player: orientacao preferida",
)
trocar(
    "player",
    """        motor.command("loadfile", caminho, "replace", "0", formatarOpcoes(opcoes))
        motor.setPropertyBoolean("pause", false)
""",
    """        motor.command("loadfile", caminho, "replace", "0", formatarOpcoes(opcoes))
        runCatching {
            motor.setPropertyDouble("speed", velocidade.toDouble())
        }
        motor.setPropertyBoolean("pause", false)
""",
    "player: velocidade padrao aplicada ao tocar",
)

# --- player: estado tocando, avanco automatico e contagem -------------
trocar(
    "player",
    "            salvar()\n            // Depois daqui ninguem le o MPV:",
    "            salvar()\n            PlayerActivity.tocandoAgora = false\n"
    "            // Depois daqui ninguem le o MPV:",
    "player: limpa estado tocando ao sair",
)
trocar(
    "player",
    "                pausado = motor.getPropertyBoolean(\"pause\") ?: true\n",
    "                pausado = motor.getPropertyBoolean(\"pause\") ?: true\n"
    "                PlayerActivity.tocandoAgora = !pausado\n",
    "player: acompanha se esta tocando",
)
trocar(
    "player",
    """                if (terminouAgora && !avancoCancelado &&
                    contagemProximo == null && !trocandoEpisodio &&
                    erroTroca == null
                ) {
""",
    """                if (terminouAgora && configPlayer.avancoAutomatico &&
                    !avancoCancelado &&
                    contagemProximo == null && !trocandoEpisodio &&
                    erroTroca == null
                ) {
""",
    "player: avanco automatico liga/desliga",
)
trocar(
    "player",
    "                        contagemProximo = 5\n",
    "                        contagemProximo = configPlayer.contagemProximoSegundos\n",
    "player: tempo da contagem configurado",
)
trocar(
    "player",
    "        pausado = novo\n        mostrarControles()\n",
    "        pausado = novo\n"
    "        PlayerActivity.tocandoAgora = !novo\n"
    "        mostrarControles()\n",
    "player: estado tocando no play/pausa",
)

# --- player: gestos configuraveis --------------------------------------
trocar(
    "player",
    """        // Gestos: toque mostra/esconde, dois toques pulam 10s,
        // segurar acelera pra 2x, arrastar nas laterais ajusta
        // brilho (esquerda) e volume (direita).
""",
    """        // Gestos: toque mostra/esconde, dois toques pulam o
        // tempo configurado, segurar acelera (se ligado) e
        // arrastar nas laterais ajusta brilho/volume (se ligado).
""",
    "player: comentario dos gestos",
)
trocar(
    "player",
    """                                if (toque.x < size.width / 2) {
                                    pular(-10)
                                } else {
                                    pular(10)
                                }
""",
    """                                if (toque.x < size.width / 2) {
                                    pular(-configPlayer.doisToquesSegundos)
                                } else {
                                    pular(configPlayer.doisToquesSegundos)
                                }
""",
    "player: dois toques configuravel",
)
trocar(
    "player",
    """                        onLongPress = {
                            if (!controlesTravados) {
                                motor.setPropertyDouble("speed", 2.0)
                                aviso = "2x"
                            }
                        },
""",
    """                        onLongPress = {
                            if (!controlesTravados && configPlayer.segurarAcelera) {
                                motor.setPropertyDouble(
                                    "speed",
                                    configPlayer.velocidadeSegurar.toDouble(),
                                )
                                aviso = textoSegurar
                            }
                        },
""",
    "player: segurar pra acelerar configuravel",
)
trocar(
    "player",
    """                        detectVerticalDragGestures { _, arrasto ->
                            val janela = activity?.window ?: return@detectVerticalDragGestures
""",
    """                        detectVerticalDragGestures { _, arrasto ->
                            if (!configPlayer.arrastarBrilhoVolume) {
                                return@detectVerticalDragGestures
                            }
                            val janela = activity?.window ?: return@detectVerticalDragGestures
""",
    "player: arrastar brilho liga/desliga",
)
trocar(
    "player",
    """                        detectVerticalDragGestures { _, arrasto ->
                            val audio = context.getSystemService(Context.AUDIO_SERVICE)
""",
    """                        detectVerticalDragGestures { _, arrasto ->
                            if (!configPlayer.arrastarBrilhoVolume) {
                                return@detectVerticalDragGestures
                            }
                            val audio = context.getSystemService(Context.AUDIO_SERVICE)
""",
    "player: arrastar volume liga/desliga",
)

# --- player: botoes do centro e pular abertura -------------------------
trocar(
    "player",
    "                    BotaoPularDez(segundos = -10) { pular(-10) }\n",
    "                    BotaoPularDez(segundos = -configPlayer.doisToquesSegundos) {\n"
    "                        pular(-configPlayer.doisToquesSegundos)\n"
    "                    }\n",
    "player: botao voltar configuravel",
)
trocar(
    "player",
    "                    BotaoPularDez(segundos = 10) { pular(10) }\n",
    "                    BotaoPularDez(segundos = configPlayer.doisToquesSegundos) {\n"
    "                        pular(configPlayer.doisToquesSegundos)\n"
    "                    }\n",
    "player: botao avancar configuravel",
)
trocar(
    "player",
    "                                .clickable { pular(85) }\n",
    "                                .clickable {\n"
    "                                    pular(configPlayer.pularAberturaSegundos)\n"
    "                                }\n",
    "player: pular abertura configuravel",
)
trocar(
    "player",
    "// Botao de voltar/avancar 10s: seta circular desenhada com o\n"
    "// \"10\" dentro, sem circulo de fundo, igual a Netflix. A colecao\n",
    "// Botao de voltar/avancar: seta circular desenhada com os\n"
    "// segundos dentro, sem circulo de fundo, igual a Netflix. A colecao\n",
    "player: comentario do botao de pular",
)
trocar(
    "player",
    "            text = \"10\",\n",
    "            text = (if (segundos < 0) -segundos else segundos).toString(),\n",
    "player: numero do botao de pular configuravel",
)

for chave, caminho in ARQUIVOS.items():
    if textos[chave] != originais[chave]:
        (RAIZ / caminho).write_text(textos[chave], encoding="utf-8")
        print("gravado:", caminho)

print("Pronto. Rode o Montar INKVERSE e confira Configuracoes -> Player.")
