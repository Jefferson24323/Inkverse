# Pacote 83 - ainda esta assistindo (item 7 do PDF de
# sugestoes que o Jefferson mandou em 2026-12-29).
# Depois de varios episodios seguidos avancando sozinho,
# o player pergunta "Ainda esta assistindo?" antes de
# abrir o proximo, igual a Netflix: continuar abre o
# proximo e zera a contagem; parar fica neste episodio.
# Nasce desligado (nada automatico ligado sem ele pedir):
# liga em Configuracoes -> Player -> "Perguntar se ainda
# esta assistindo", escolhendo apos 2, 3, 4 ou 5
# episodios seguidos. Cancelar a contagem do proximo
# tambem zera, porque ele esta presente. Texto novo como
# recurso de idioma (ingles na base, portugues em
# pt-rBR e pt); layouts (74) e temas (72) valem.
# Idempotente: rodar de novo nao duplica nem quebra.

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
        """    val audioTelaApagada: Boolean = true,
)""",
        """    val audioTelaApagada: Boolean = true,
    // INKVERSE (sugestoes 7): perguntar "ainda esta
    // assistindo?" depois de N episodios seguidos
    // avancando sozinho. 0 = nunca (padrao, desligado).
    val perguntarAposEpisodios: Int = 0,
)""",
    ),
    (
        """            audioTelaApagada = guardado.getBoolean(
                "audio_tela_apagada",
                true,
            ),
        )""",
        """            audioTelaApagada = guardado.getBoolean(
                "audio_tela_apagada",
                true,
            ),
            perguntarAposEpisodios = guardado.getInt(
                "perguntar_apos_episodios",
                0,
            ).takeIf { it in PERGUNTAR_APOS } ?: 0,
        )""",
    ),
    (
        """    fun prefAudioTelaApagada(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "audio_tela_apagada", true)
    }
""",
        """    fun prefAudioTelaApagada(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "audio_tela_apagada", true)
    }

    fun prefPerguntarAposEpisodios(context: Context): Preference<Int> {
        return prefInteiro(context, "perguntar_apos_episodios", 0)
    }
""",
    ),
    (
        """    private val CONTAGENS = setOf(3, 5, 10, 15)""",
        """    private val CONTAGENS = setOf(3, 5, 10, 15)
    private val PERGUNTAR_APOS = setOf(0, 2, 3, 4, 5)""",
    ),
])

PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
editar(PLAYER, [
    (
        """    var contagemProximo by remember { mutableStateOf<Int?>(null) }""",
        """    var contagemProximo by remember { mutableStateOf<Int?>(null) }
    // INKVERSE (sugestoes 7): episodios terminados em
    // sequencia avancando sozinho, nesta sessao do
    // player; ao atingir o limite configurado, pergunta
    // se ainda esta assistindo antes do proximo.
    var episodiosSeguidos by remember { mutableStateOf(0) }
    var perguntarAssistindo by remember { mutableStateOf(false) }""",
    ),
    (
        """                if (terminouAgora && configPlayer.avancoAutomatico &&
                    !avancoCancelado && !dormirFimEpisodio &&
                    contagemProximo == null && !trocandoEpisodio &&
                    erroTroca == null
                ) {
                    val indice = episodiosLista.indexOfFirst {
                        it.id == episodioId
                    }
                    if (indice >= 0 && indice < episodiosLista.lastIndex) {
                        salvar()
                        contagemProximo = configPlayer.contagemProximoSegundos
                        mostrarControles()
                    }
                }""",
        """                if (terminouAgora && configPlayer.avancoAutomatico &&
                    !avancoCancelado && !dormirFimEpisodio &&
                    contagemProximo == null && !trocandoEpisodio &&
                    !perguntarAssistindo && erroTroca == null
                ) {
                    val indice = episodiosLista.indexOfFirst {
                        it.id == episodioId
                    }
                    if (indice >= 0 && indice < episodiosLista.lastIndex) {
                        salvar()
                        episodiosSeguidos += 1
                        if (configPlayer.perguntarAposEpisodios > 0 &&
                            episodiosSeguidos >=
                            configPlayer.perguntarAposEpisodios
                        ) {
                            perguntarAssistindo = true
                        } else {
                            contagemProximo =
                                configPlayer.contagemProximoSegundos
                        }
                        mostrarControles()
                    }
                }""",
    ),
    (
        """                    AcaoPlayer(texto = stringResource(MR.strings.ink_cancelar), icone = MaterialSymbols.Rounded.Block) {
                        contagemProximo = null
                        avancoCancelado = true
                        mostrarControles()
                    }""",
        """                    AcaoPlayer(texto = stringResource(MR.strings.ink_cancelar), icone = MaterialSymbols.Rounded.Block) {
                        contagemProximo = null
                        avancoCancelado = true
                        // Ele esta presente: a sequencia zera.
                        episodiosSeguidos = 0
                        mostrarControles()
                    }""",
    ),
    (
        """        if (erroTroca != null) {""",
        """        if (perguntarAssistindo) {
            AlertDialog(
                onDismissRequest = {
                    perguntarAssistindo = false
                    episodiosSeguidos = 0
                    avancoCancelado = true
                    mostrarControles()
                },
                title = {
                    Text(
                        text = stringResource(
                            MR.strings.ink_ainda_esta_assistindo,
                        ),
                    )
                },
                text = {
                    Text(
                        text = stringResource(
                            MR.strings.ink_ainda_assistindo_antes,
                        ) + episodiosSeguidos + stringResource(
                            MR.strings.ink_ainda_assistindo_depois,
                        ),
                    )
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            perguntarAssistindo = false
                            episodiosSeguidos = 0
                            trocarEpisodio(1)
                        },
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_continuar_assistindo,
                            ),
                        )
                    }
                },
                dismissButton = {
                    TextButton(
                        onClick = {
                            perguntarAssistindo = false
                            episodiosSeguidos = 0
                            avancoCancelado = true
                            mostrarControles()
                        },
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_parar_por_aqui,
                            ),
                        )
                    }
                },
            )
        }
        if (erroTroca != null) {""",
    ),
])

SETTINGS = (
    "app/src/main/java/eu/kanade/presentation/more/settings/" +
    "screen/SettingsPlayerScreen.kt"
)
editar(SETTINGS, [
    (
        """                        title = stringResource(MR.strings.ink_tempo_da_contagem),
                        subtitle = stringResource(MR.strings.ink_espera_antes_do_proximo_episodio),
                    ),""",
        """                        title = stringResource(MR.strings.ink_tempo_da_contagem),
                        subtitle = stringResource(MR.strings.ink_espera_antes_do_proximo_episodio),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefPerguntarAposEpisodios(context),
                        entries = mapOf(
                            0 to stringResource(MR.strings.ink_nunca),
                            2 to stringResource(
                                MR.strings.ink_apos_2_episodios,
                            ),
                            3 to stringResource(
                                MR.strings.ink_apos_3_episodios,
                            ),
                            4 to stringResource(
                                MR.strings.ink_apos_4_episodios,
                            ),
                            5 to stringResource(
                                MR.strings.ink_apos_5_episodios,
                            ),
                        ),
                        title = stringResource(
                            MR.strings.ink_perguntar_ainda_assistindo,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_perguntar_ainda_assistindo_sub,
                        ),
                    ),""",
    ),
])

TEXTOS = {
    "base": [
        ("ink_perguntar_ainda_assistindo", "Ask if you are still watching"),
        (
            "ink_perguntar_ainda_assistindo_sub",
            "After several episodes in a row, asks before opening the next one",
        ),
        ("ink_nunca", "Never"),
        ("ink_apos_2_episodios", "After 2 episodes in a row"),
        ("ink_apos_3_episodios", "After 3 episodes in a row"),
        ("ink_apos_4_episodios", "After 4 episodes in a row"),
        ("ink_apos_5_episodios", "After 5 episodes in a row"),
        ("ink_ainda_esta_assistindo", "Are you still watching?"),
        ("ink_ainda_assistindo_antes", "You watched "),
        (
            "ink_ainda_assistindo_depois",
            " episodes in a row. Keep going to the next one?",
        ),
        ("ink_parar_por_aqui", "Stop here"),
    ],
    "pt-rBR": [
        ("ink_perguntar_ainda_assistindo", "Perguntar se ainda está assistindo"),
        (
            "ink_perguntar_ainda_assistindo_sub",
            "Depois de vários episódios seguidos, pergunta antes de abrir o próximo",
        ),
        ("ink_nunca", "Nunca"),
        ("ink_apos_2_episodios", "Após 2 episódios seguidos"),
        ("ink_apos_3_episodios", "Após 3 episódios seguidos"),
        ("ink_apos_4_episodios", "Após 4 episódios seguidos"),
        ("ink_apos_5_episodios", "Após 5 episódios seguidos"),
        ("ink_ainda_esta_assistindo", "Ainda está assistindo?"),
        ("ink_ainda_assistindo_antes", "Você assistiu "),
        (
            "ink_ainda_assistindo_depois",
            " episódios seguidos. Quer continuar pro próximo?",
        ),
        ("ink_parar_por_aqui", "Parar por aqui"),
    ],
}
TEXTOS["pt"] = TEXTOS["pt-rBR"]

for idioma, textos in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/" + idioma + "/strings.xml"
    )
    t = ler(caminho)
    for nome, valor in textos:
        if 'name="' + nome + '"' in t:
            print("ja aplicado:", caminho, nome)
            continue
        if t.count("</resources>") != 1:
            sys.exit("ancora nao unica em " + caminho)
        linha = '    <string name="' + nome + '">' + valor + "</string>\n"
        t = t.replace("</resources>", linha + "</resources>", 1)
        print("editado:", caminho, nome)
    gravar(caminho, t)

print("Pacote 83 aplicado.")
