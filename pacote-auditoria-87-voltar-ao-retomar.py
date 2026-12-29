# Pacote 87 - voltar segundos ao retomar (item 11
# do PDF de sugestoes que o Jefferson mandou em
# 2026-12-29). Ao retomar um episodio de onde parou
# (Historico, Continuar assistindo, detalhes e troca
# de episodio, que passam pelo mesmo ponto), o player
# volta alguns segundos pra lembrar a cena. Opcao em
# Configuracoes -> Player: desligado (padrao), 5, 10,
# 15 ou 30 segundos. Nunca passa do comeco e posicao
# no inicio nao volta nada. Texto novo como recurso
# de idioma (ingles na base, portugues em pt-rBR e
# pt); layouts (74) e temas (72) valem. Idempotente:
# rodar de novo nao duplica.

import os
import sys

RAIZ = os.getcwd()

def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()

def gravar(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(conteudo)

def editar(caminho, edicoes):
    t = ler(caminho)
    for ancora, novo in edicoes:
        if novo in t:
            print("ja aplicado:", caminho)
            continue
        if t.count(ancora) != 1:
            sys.exit("ancora nao unica em " + caminho + ": " + ancora[:70])
        t = t.replace(ancora, novo, 1)
        print("editado:", caminho)
    gravar(caminho, t)

PREF = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerPreferencias.kt"
editar(PREF, [
    (
        """    val atrasoAudioMs: Int = 0,
)""",
        """    val atrasoAudioMs: Int = 0,
    // INKVERSE (sugestoes 11): voltar alguns segundos
    // ao retomar um episodio de onde parou, pra
    // lembrar a cena. 0 = desligado (padrao).
    val voltarAoRetomarSegundos: Int = 0,
)""",
    ),
    (
        """            atrasoAudioMs = guardado.getInt("atraso_audio", 0)
                .takeIf { it in ATRASOS_AUDIO } ?: 0,""",
        """            atrasoAudioMs = guardado.getInt("atraso_audio", 0)
                .takeIf { it in ATRASOS_AUDIO } ?: 0,
            voltarAoRetomarSegundos = guardado.getInt(
                "voltar_ao_retomar",
                0,
            ).takeIf { it in VOLTAR_RETOMAR } ?: 0,""",
    ),
    (
        """    fun prefAtrasoAudio(context: Context): Preference<Int> {
        return prefInteiro(context, "atraso_audio", 0)
    }""",
        """    fun prefAtrasoAudio(context: Context): Preference<Int> {
        return prefInteiro(context, "atraso_audio", 0)
    }

    fun prefVoltarAoRetomar(context: Context): Preference<Int> {
        return prefInteiro(context, "voltar_ao_retomar", 0)
    }""",
    ),
    (
        """    private val PERGUNTAR_APOS = setOf(0, 2, 3, 4, 5)""",
        """    private val PERGUNTAR_APOS = setOf(0, 2, 3, 4, 5)
    private val VOLTAR_RETOMAR = setOf(0, 5, 10, 15, 30)""",
    ),
])

ACT = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
editar(ACT, [
    (
        """            if (posicaoSalva > 0) {
                opcoes += "start" to (posicaoSalva / 1000.0).toString()
            }""",
        """            // INKVERSE (sugestoes 11): voltar alguns
            // segundos ao retomar, pra lembrar a cena.
            // Nunca passa do comeco; posicao no inicio
            // nao volta nada. Vale pra Historico,
            // Continuar assistindo, detalhes e troca de
            // episodio, que passam por aqui.
            val posicaoRetomada = if (posicaoSalva > 0) {
                (posicaoSalva -
                    configPlayer.voltarAoRetomarSegundos * 1000L)
                    .coerceAtLeast(0L)
            } else {
                0L
            }
            if (posicaoRetomada > 0) {
                opcoes += "start" to
                    (posicaoRetomada / 1000.0).toString()
            }""",
    ),
])

TELA = "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsPlayerScreen.kt"
editar(TELA, [
    (
        """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLembrarFaixasAnime(context),
                        title = stringResource(
                            MR.strings.ink_lembrar_faixas_anime,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_lembrar_faixas_anime_sub,
                        ),
                    ),""",
        """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefLembrarFaixasAnime(context),
                        title = stringResource(
                            MR.strings.ink_lembrar_faixas_anime,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_lembrar_faixas_anime_sub,
                        ),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefVoltarAoRetomar(context),
                        entries = mapOf(
                            0 to stringResource(
                                MR.strings.ink_desligado,
                            ),
                            5 to stringResource(
                                MR.strings.ink_5_segundos,
                            ),
                            10 to stringResource(
                                MR.strings.ink_10_segundos,
                            ),
                            15 to stringResource(
                                MR.strings.ink_15_segundos,
                            ),
                            30 to stringResource(
                                MR.strings.ink_30_segundos,
                            ),
                        ),
                        title = stringResource(
                            MR.strings.ink_voltar_ao_retomar,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_voltar_ao_retomar_sub,
                        ),
                    ),""",
    ),
])

BASE = "i18n/src/commonMain/moko-resources/base/strings.xml"
editar(BASE, [
    (
        """    <string name="ink_parar_por_aqui">Stop here</string>
</resources>""",
        """    <string name="ink_parar_por_aqui">Stop here</string>
    <string name="ink_voltar_ao_retomar">Rewind when resuming</string>
    <string name="ink_voltar_ao_retomar_sub">Goes back a few seconds when resuming an episode</string>
</resources>""",
    ),
])

for loc in ("pt-rBR", "pt"):
    caminho = "i18n/src/commonMain/moko-resources/" + loc + "/strings.xml"
    editar(caminho, [
        (
            """    <string name="ink_parar_por_aqui">Parar por aqui</string>
</resources>""",
            """    <string name="ink_parar_por_aqui">Parar por aqui</string>
    <string name="ink_voltar_ao_retomar">Voltar ao retomar</string>
    <string name="ink_voltar_ao_retomar_sub">Volta alguns segundos ao retomar o episódio de onde parou</string>
</resources>""",
        ),
    ])

print("pacote 87 aplicado")
