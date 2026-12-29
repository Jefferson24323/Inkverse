# Pacote 85 - atraso do audio (item 9 do PDF de
# sugestoes que o Jefferson mandou em 2026-12-29).
# No menu Audio e legendas do player, adiantar ou
# atrasar o som em relacao ao video de -2s a +2s em
# passos de 0,1s, valendo na hora sem reiniciar o
# episodio (propriedade audio-delay do MPV), com
# botao de zerar. Padrao zero nao muda nada; da pra
# deixar um atraso padrao em Configuracoes -> Player,
# igual ao da legenda. O ajuste fica lembrado por
# anime, como as faixas do pacote 84: outro episodio
# do mesmo anime ja entra no mesmo atraso. Modo
# anonimo nao grava nem le essa memoria. Texto novo
# como recurso de idioma (ingles na base, portugues
# em pt-rBR e pt); layouts (74) e temas (72) valem.
# Idempotente: rodar de novo nao duplica.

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
        """    val lembrarFaixasAnime: Boolean = true,
)""",
        """    val lembrarFaixasAnime: Boolean = true,
    // INKVERSE (sugestoes 9): atraso padrao do audio
    // em milissegundos, de -2000 a 2000. Zero (padrao)
    // nao muda nada; o ajuste no player fica lembrado
    // por anime e ganha deste padrao.
    val atrasoAudioMs: Int = 0,
)""",
    ),
    (
        """            lembrarFaixasAnime = guardado.getBoolean(
                "lembrar_faixas_anime",
                true,
            ),
        )""",
        """            lembrarFaixasAnime = guardado.getBoolean(
                "lembrar_faixas_anime",
                true,
            ),
            atrasoAudioMs = guardado.getInt("atraso_audio", 0)
                .takeIf { it in ATRASOS_AUDIO } ?: 0,
        )""",
    ),
    (
        """    fun prefLembrarFaixasAnime(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "lembrar_faixas_anime", true)
    }
""",
        """    fun prefLembrarFaixasAnime(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "lembrar_faixas_anime", true)
    }

    fun prefAtrasoAudio(context: Context): Preference<Int> {
        return prefInteiro(context, "atraso_audio", 0)
    }
""",
    ),
    (
        """    fun lerFaixasAnime(
        context: Context,
        chave: String,
    ): Pair<String?, String?> {
        val guardado = prefs(context)
        return guardado.getString(chave + ":aid", null) to
            guardado.getString(chave + ":sid", null)
    }
""",
        """    fun lerFaixasAnime(
        context: Context,
        chave: String,
    ): Pair<String?, String?> {
        val guardado = prefs(context)
        return guardado.getString(chave + ":aid", null) to
            guardado.getString(chave + ":sid", null)
    }

    // INKVERSE (sugestoes 9): atraso do audio lembrado
    // por anime, na mesma chave das faixas (84). Null =
    // nenhum ajuste guardado, vale o padrao das
    // Configuracoes.
    fun salvarAtrasoAudioAnime(
        context: Context,
        chave: String,
        atrasoMs: Int,
    ) {
        prefs(context).edit()
            .putInt(
                chave + ":audio-delay",
                atrasoMs.coerceIn(-2000, 2000),
            )
            .apply()
    }

    fun lerAtrasoAudioAnime(
        context: Context,
        chave: String,
    ): Int? {
        val guardado = prefs(context)
        if (!guardado.contains(chave + ":audio-delay")) {
            return null
        }
        return guardado.getInt(chave + ":audio-delay", 0)
            .takeIf { it in ATRASOS_AUDIO }
    }
""",
    ),
    (
        """    private val ATRASOS_LEGENDA = setOf(-2000, -1000, -500, 0, 500, 1000, 2000)""",
        """    private val ATRASOS_LEGENDA = setOf(-2000, -1000, -500, 0, 500, 1000, 2000)
    private val ATRASOS_AUDIO = (-2000..2000 step 100).toSet()""",
    ),
])

ENTRADA = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerEntrada.kt"
editar(ENTRADA, [
    (
        """        opcao(
            "sub-delay",
            (config.atrasoLegendaMs / 1000.0).toString(),
        )""",
        """        opcao(
            "sub-delay",
            (config.atrasoLegendaMs / 1000.0).toString(),
        )
        // INKVERSE (sugestoes 9): atraso padrao do
        // audio; o ajuste lembrado por anime entra
        // por cima assim que o episodio abre.
        opcao(
            "audio-delay",
            (config.atrasoAudioMs / 1000.0).toString(),
        )""",
    ),
])

ACT = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
editar(ACT, [
    (
        """    var faixaManual by remember(uri) { mutableStateOf(false) }""",
        """    var faixaManual by remember(uri) { mutableStateOf(false) }
    // INKVERSE (sugestoes 9): atraso do audio deste
    // episodio, em milissegundos; comeca no padrao
    // das Configuracoes e o lembrado do anime entra
    // por cima ao abrir.
    var atrasoAudioMs by remember(uri) {
        mutableStateOf(configPlayer.atrasoAudioMs)
    }""",
    ),
    (
        """    fun abrirMenuFaixas() {""",
        """    // INKVERSE (sugestoes 9): ao abrir o episodio,
    // reaplica o atraso do audio guardado deste
    // anime; sem ajuste guardado, volta pro padrao
    // das Configuracoes (o motor e o mesmo ao trocar
    // de episodio, entao o atraso do anterior nao
    // pode vazar). Modo anonimo nao le a memoria.
    LaunchedEffect(uri) {
        val guardado = if (modoAnonimoAtivo(context)) {
            null
        } else {
            chaveFaixasAnime?.let { chave ->
                PlayerPreferencias.lerAtrasoAudioAnime(
                    context,
                    chave,
                )
            }
        }
        val valor = guardado ?: configPlayer.atrasoAudioMs
        atrasoAudioMs = valor
        if (!castAtivo) {
            runCatching {
                motor.setPropertyDouble(
                    "audio-delay",
                    valor / 1000.0,
                )
            }
        }
    }

    fun abrirMenuFaixas() {""",
    ),
    (
        """    fun entrarPip() {""",
        """    // INKVERSE (sugestoes 9): adianta/atrasa o som
    // em relacao ao video, valendo na hora, e guarda
    // o ajuste pra este anime (modo anonimo nao
    // grava). Link/arquivo avulso nao tem chave e o
    // ajuste vale so neste episodio.
    fun ajustarAtrasoAudio(novoMs: Int) {
        if (destruido) return
        val valor = novoMs.coerceIn(-2000, 2000)
        atrasoAudioMs = valor
        runCatching {
            motor.setPropertyDouble(
                "audio-delay",
                valor / 1000.0,
            )
        }
        if (!modoAnonimoAtivo(context)) {
            val chave = chaveFaixasAnime
            if (chave != null) {
                PlayerPreferencias.salvarAtrasoAudioAnime(
                    context,
                    chave,
                    valor,
                )
            }
        }
        mostrarControles()
    }

    fun entrarPip() {""",
    ),
    (
        """                    faixasAudio.forEach { faixa ->
                        LinhaFaixa(
                            rotulo = faixa.rotulo,
                            selecionada = faixa.selecionada,
                            onClick = { escolherFaixa("aid", faixa.id) },
                        )
                    }
                    Spacer(Modifier.height(16.dp))""",
        """                    faixasAudio.forEach { faixa ->
                        LinhaFaixa(
                            rotulo = faixa.rotulo,
                            selecionada = faixa.selecionada,
                            onClick = { escolherFaixa("aid", faixa.id) },
                        )
                    }
                    Spacer(Modifier.height(16.dp))
                    // INKVERSE (sugestoes 9): atraso do
                    // audio em passos de 0,1s, de -2s a
                    // +2s, valendo na hora.
                    Text(
                        text = stringResource(
                            MR.strings.ink_atraso_do_audio,
                        ),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_atraso_do_audio_sub,
                        ),
                        color = Color(0xFFB9BED6),
                        style = MaterialTheme.typography.bodySmall,
                    )
                    Spacer(Modifier.height(6.dp))
                    val atrasoAbsMs = if (atrasoAudioMs >= 0) {
                        atrasoAudioMs
                    } else {
                        -atrasoAudioMs
                    }
                    val atrasoTexto = when {
                        atrasoAudioMs > 0 -> "+"
                        atrasoAudioMs < 0 -> "-"
                        else -> ""
                    } + (atrasoAbsMs / 1000) + "," +
                        ((atrasoAbsMs % 1000) / 100) + "s"
                    Row(
                        verticalAlignment =
                        Alignment.CenterVertically,
                    ) {
                        TextButton(
                            onClick = {
                                ajustarAtrasoAudio(
                                    atrasoAudioMs - 100,
                                )
                            },
                            enabled = atrasoAudioMs > -2000,
                        ) {
                            Text(text = "-0,1s")
                        }
                        Text(
                            text = atrasoTexto,
                            fontWeight = FontWeight.Bold,
                            color = Color.White,
                        )
                        TextButton(
                            onClick = {
                                ajustarAtrasoAudio(
                                    atrasoAudioMs + 100,
                                )
                            },
                            enabled = atrasoAudioMs < 2000,
                        ) {
                            Text(text = "+0,1s")
                        }
                        TextButton(
                            onClick = { ajustarAtrasoAudio(0) },
                            enabled = atrasoAudioMs != 0,
                        ) {
                            Text(
                                text = stringResource(
                                    MR.strings.ink_zerar_atraso,
                                ),
                            )
                        }
                    }
                    Spacer(Modifier.height(16.dp))""",
    ),
])

SET = "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsPlayerScreen.kt"
editar(SET, [
    (
        """                        title = stringResource(MR.strings.ink_atraso_padrao_da_legenda),
                        subtitle = stringResource(MR.strings.ink_pra_legenda_fora_de_sincronia),
                    ),""",
        """                        title = stringResource(MR.strings.ink_atraso_padrao_da_legenda),
                        subtitle = stringResource(MR.strings.ink_pra_legenda_fora_de_sincronia),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefAtrasoAudio(context),
                        entries = mapOf(
                            -2000 to stringResource(MR.strings.ink_2_segundos_antes),
                            -1000 to stringResource(MR.strings.ink_1_segundo_antes),
                            -500 to stringResource(MR.strings.ink_meio_segundo_antes),
                            0 to stringResource(MR.strings.ink_sem_atraso_padrao),
                            500 to stringResource(MR.strings.ink_meio_segundo_depois),
                            1000 to stringResource(MR.strings.ink_1_segundo_depois),
                            2000 to stringResource(MR.strings.ink_2_segundos_depois),
                        ),
                        title = stringResource(
                            MR.strings.ink_atraso_padrao_do_audio,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_pra_audio_fora_de_sincronia,
                        ),
                    ),""",
    ),
])

for caminho, textos in [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        [
            ("ink_atraso_do_audio", "Audio delay"),
            (
                "ink_atraso_do_audio_sub",
                "Earlier or later than the video; remembered for this anime",
            ),
            ("ink_zerar_atraso", "Reset"),
            ("ink_atraso_padrao_do_audio", "Default audio delay"),
            (
                "ink_pra_audio_fora_de_sincronia",
                "For sound out of sync with the video",
            ),
        ],
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        [
            ("ink_atraso_do_audio", "Atraso do áudio"),
            (
                "ink_atraso_do_audio_sub",
                "Adianta ou atrasa o som; fica lembrado pra este anime",
            ),
            ("ink_zerar_atraso", "Zerar"),
            ("ink_atraso_padrao_do_audio", "Atraso padrão do áudio"),
            (
                "ink_pra_audio_fora_de_sincronia",
                "Pra som fora de sincronia com o vídeo",
            ),
        ],
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        [
            ("ink_atraso_do_audio", "Atraso do áudio"),
            (
                "ink_atraso_do_audio_sub",
                "Adianta ou atrasa o som; fica lembrado pra este anime",
            ),
            ("ink_zerar_atraso", "Zerar"),
            ("ink_atraso_padrao_do_audio", "Atraso padrão do áudio"),
            (
                "ink_pra_audio_fora_de_sincronia",
                "Pra som fora de sincronia com o vídeo",
            ),
        ],
    ),
]:
    ancora = None
    for linha in ler(caminho).splitlines():
        if 'name="ink_lembrar_faixas_anime_sub"' in linha:
            ancora = linha
            break
    if ancora is None:
        sys.exit("ancora de strings nao achada em " + caminho)
    novo = ancora
    for nome, texto in textos:
        novo = novo + "\n" + \
            '    <string name="' + nome + '">' + texto + "</string>"
    editar(caminho, [(ancora, novo)])

print("Pacote 85 aplicado.")
