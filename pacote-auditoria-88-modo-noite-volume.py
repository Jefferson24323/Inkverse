# Pacote 88 - modo noite de volume (item 12 do
# PDF de sugestoes que o Jefferson mandou em
# 2026-12-29). Iguala o som do episodio com o
# dynaudnorm do MPV: explosao nao acorda ninguem
# e a fala baixa continua ouvivel. Nasce
# desligado; interruptor em Configuracoes ->
# Player (Audio avancado) e em Mais opcoes do
# player, valendo na hora pelo filtro com rotulo
# proprio (af add/remove @inkverse-noite), sem
# mexer em outro filtro do mpv.conf. Nao briga
# com o boost (sobe o volume geral, o modo noite
# iguala os picos por cima) nem com a correcao
# de tom (e da velocidade). Texto novo como
# recurso de idioma (ingles na base, portugues
# em pt-rBR e pt); layouts (74) e temas (72)
# valem. Idempotente: rodar de novo nao duplica.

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
        """    val voltarAoRetomarSegundos: Int = 0,
)""",
        """    val voltarAoRetomarSegundos: Int = 0,
    // INKVERSE (sugestoes 12): modo noite de volume,
    // iguala o som (dynaudnorm do MPV). Desligado
    // por padrao; liga nas Configuracoes ou em
    // Mais opcoes do player, valendo na hora.
    val modoNoiteVolume: Boolean = false,
)""",
    ),
    (
        """            voltarAoRetomarSegundos = guardado.getInt(
                "voltar_ao_retomar",
                0,
            ).takeIf { it in VOLTAR_RETOMAR } ?: 0,""",
        """            voltarAoRetomarSegundos = guardado.getInt(
                "voltar_ao_retomar",
                0,
            ).takeIf { it in VOLTAR_RETOMAR } ?: 0,
            modoNoiteVolume = guardado.getBoolean(
                "modo_noite_volume",
                false,
            ),""",
    ),
    (
        """    fun prefVoltarAoRetomar(context: Context): Preference<Int> {
        return prefInteiro(context, "voltar_ao_retomar", 0)
    }""",
        """    fun prefVoltarAoRetomar(context: Context): Preference<Int> {
        return prefInteiro(context, "voltar_ao_retomar", 0)
    }

    fun prefModoNoiteVolume(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "modo_noite_volume",
            false,
        )
    }

    // INKVERSE (sugestoes 12): o atalho em Mais
    // opcoes do player grava direto, pra lembrar
    // na proxima abertura do episodio.
    fun salvarModoNoiteVolume(
        context: Context,
        valor: Boolean,
    ) {
        prefs(context).edit()
            .putBoolean("modo_noite_volume", valor)
            .apply()
    }""",
    ),
])

ENTRADA = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerEntrada.kt"
editar(ENTRADA, [
    (
        """        if (config.boostAudio > 0) {
            opcao("volume-max", "250")
            opcao("volume", (100 + config.boostAudio).toString())
        }""",
        """        if (config.boostAudio > 0) {
            opcao("volume-max", "250")
            opcao("volume", (100 + config.boostAudio).toString())
        }
        // INKVERSE (sugestoes 12): modo noite de
        // volume. O dynaudnorm do MPV iguala o som:
        // explosao nao acorda e a fala baixa
        // continua ouvivel. Filtro com rotulo
        // proprio (@inkverse-noite), pra ligar e
        // desligar na hora sem mexer em outro
        // filtro. Nao briga com o boost (volume
        // geral) nem com a correcao de tom
        // (velocidade): cada um cuida de uma coisa.
        if (config.modoNoiteVolume) {
            opcao(
                "af",
                "@inkverse-noite:dynaudnorm=" +
                    "f=200:g=15:p=0.95",
            )
        }""",
    ),
])

ACTIVITY = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
editar(ACTIVITY, [
    (
        """    var repeticaoBMs by remember(uri) {
        mutableStateOf<Long?>(null)
    }""",
        """    var repeticaoBMs by remember(uri) {
        mutableStateOf<Long?>(null)
    }
    // INKVERSE (sugestoes 12): modo noite de
    // volume; comeca no padrao das Configuracoes
    // e troca na hora em Mais opcoes.
    var modoNoiteVolume by remember {
        mutableStateOf(configPlayer.modoNoiteVolume)
    }""",
    ),
    (
        """    LaunchedEffect(uri) {
        runCatching {
            motor.setPropertyString("ab-loop-a", "no")
        }
        runCatching {
            motor.setPropertyString("ab-loop-b", "no")
        }
    }""",
        """    LaunchedEffect(uri) {
        runCatching {
            motor.setPropertyString("ab-loop-a", "no")
        }
        runCatching {
            motor.setPropertyString("ab-loop-b", "no")
        }
        // INKVERSE (sugestoes 12): o modo noite
        // continua valendo ao trocar de episodio,
        // mesmo se foi ligado neste player (a
        // opcao inicial veio da abertura anterior).
        runCatching {
            motor.command(
                "af",
                "remove",
                "@inkverse-noite",
            )
        }
        if (modoNoiteVolume) {
            runCatching {
                motor.command(
                    "af",
                    "add",
                    "@inkverse-noite:dynaudnorm=" +
                        "f=200:g=15:p=0.95",
                )
            }
        }
    }""",
    ),
    (
        """        aviso = "Repetir trecho desligado"
        mostrarControles()
    }

    fun abrirMenuFaixas() {""",
        """        aviso = "Repetir trecho desligado"
        mostrarControles()
    }

    // INKVERSE (sugestoes 12): ligar/desligar o
    // modo noite na hora, pelo filtro com rotulo
    // proprio. A escolha fica guardada pra
    // proxima abertura, igual ao Anime4K.
    fun alternarModoNoite() {
        if (destruido) return
        if (castAtivo) {
            aviso = "Modo noite não funciona " +
                "transmitindo pra TV"
            mostrarControles()
            return
        }
        val ligar = !modoNoiteVolume
        modoNoiteVolume = ligar
        PlayerPreferencias.salvarModoNoiteVolume(
            context,
            ligar,
        )
        runCatching {
            motor.command(
                "af",
                "remove",
                "@inkverse-noite",
            )
        }
        if (ligar) {
            runCatching {
                motor.command(
                    "af",
                    "add",
                    "@inkverse-noite:dynaudnorm=" +
                        "f=200:g=15:p=0.95",
                )
            }
        }
        aviso = if (ligar) {
            "Modo noite de volume ligado"
        } else {
            "Modo noite de volume desligado"
        }
        mostrarControles()
    }

    fun abrirMenuFaixas() {""",
    ),
    (
        """                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(MR.strings.ink_tela_e_video),""",
        """                    Spacer(Modifier.height(16.dp))
                    // INKVERSE (sugestoes 12): modo
                    // noite de volume, ligavel na
                    // hora sem reiniciar o episodio.
                    Text(
                        text = stringResource(
                            MR.strings.ink_modo_noite_volume,
                        ),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_modo_noite_volume_sub,
                        ),
                        color = Color(0xFFB9BED6),
                        style = MaterialTheme.typography.bodySmall,
                    )
                    Spacer(Modifier.height(6.dp))
                    LinhaFaixa(
                        rotulo = stringResource(
                            MR.strings.ink_modo_noite_volume,
                        ),
                        selecionada = modoNoiteVolume,
                        onClick = { alternarModoNoite() },
                    )
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(MR.strings.ink_tela_e_video),""",
    ),
])

SETTINGS = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)
editar(SETTINGS, [
    (
        """                        title = stringResource(MR.strings.ink_boost_de_volume),
                        subtitle = stringResource(MR.strings.ink_volume_inicial_acima_do_normal_pra_episodio),
                    ),""",
        """                        title = stringResource(MR.strings.ink_boost_de_volume),
                        subtitle = stringResource(MR.strings.ink_volume_inicial_acima_do_normal_pra_episodio),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefModoNoiteVolume(context),
                        title = stringResource(
                            MR.strings.ink_modo_noite_volume,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_modo_noite_volume_sub,
                        ),
                    ),""",
    ),
])

BASE = "i18n/src/commonMain/moko-resources/base/strings.xml"
editar(BASE, [
    (
        """    <string name="ink_voltar_ao_retomar_sub">Goes back a few seconds when resuming an episode</string>
</resources>""",
        """    <string name="ink_voltar_ao_retomar_sub">Goes back a few seconds when resuming an episode</string>
    <string name="ink_modo_noite_volume">Night volume mode</string>
    <string name="ink_modo_noite_volume_sub">Evens out the sound: explosions stay quiet and low dialogue stays audible</string>
</resources>""",
    ),
])

for pasta in ("pt-rBR", "pt"):
    editar(
        "i18n/src/commonMain/moko-resources/" + pasta + "/strings.xml",
        [
            (
                """    <string name="ink_voltar_ao_retomar_sub">Volta alguns segundos ao retomar o episódio de onde parou</string>
</resources>""",
                """    <string name="ink_voltar_ao_retomar_sub">Volta alguns segundos ao retomar o episódio de onde parou</string>
    <string name="ink_modo_noite_volume">Modo noite de volume</string>
    <string name="ink_modo_noite_volume_sub">Iguala o som: explosão não acorda ninguém e a fala baixa continua ouvível</string>
</resources>""",
            ),
        ],
    )

print("Pacote 88 aplicado: modo noite de volume (item 12).")
