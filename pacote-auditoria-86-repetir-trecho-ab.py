# Pacote 86 - repetir trecho A-B (item 10 do PDF de
# sugestoes que o Jefferson mandou em 2026-12-29).
# Em Mais opcoes do player, marcar o ponto A (comeco)
# e o ponto B (fim) e o episodio fica repetindo
# aquele trecho ate desligar, com o loop nativo do
# MPV (ab-loop-a/ab-loop-b), sem ficar conferindo a
# posicao. Selo discreto no canto mostra os tempos
# marcados mesmo com os controles escondidos, sem
# quebrar o visual Netflix nem os gestos. Trocar de
# episodio desliga (estado por uri e o motor limpo
# ao abrir o novo); sair do player tambem, o motor
# morre. Transmitindo pra TV nao repete, com aviso.
# Texto novo como recurso de idioma (ingles na base,
# portugues em pt-rBR e pt); layouts (74) e temas
# (72) valem. Idempotente: rodar de novo nao duplica.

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

ACT = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
editar(ACT, [
    (
        """    var atrasoAudioMs by remember(uri) {
        mutableStateOf(configPlayer.atrasoAudioMs)
    }""",
        """    var atrasoAudioMs by remember(uri) {
        mutableStateOf(configPlayer.atrasoAudioMs)
    }
    // INKVERSE (sugestoes 10): pontos do repetir
    // trecho A-B deste episodio, em milissegundos.
    // Por uri: trocar de episodio nasce desligado.
    var repeticaoAMs by remember(uri) {
        mutableStateOf<Long?>(null)
    }
    var repeticaoBMs by remember(uri) {
        mutableStateOf<Long?>(null)
    }""",
    ),
    (
        """    fun abrirMenuFaixas() {""",
        """    // INKVERSE (sugestoes 10): repetir trecho A-B
    // com o loop nativo do MPV (ab-loop-a/ab-loop-b):
    // chegou no B, volta pro A sozinho, sem ficar
    // conferindo a posicao. Ao abrir um episodio o
    // motor e limpo, entao trocar de episodio
    // desliga a repeticao do anterior; sair do
    // player tambem desliga, o motor morre junto.
    LaunchedEffect(uri) {
        runCatching {
            motor.setPropertyString("ab-loop-a", "no")
        }
        runCatching {
            motor.setPropertyString("ab-loop-b", "no")
        }
    }

    fun marcarRepeticaoA() {
        if (destruido) return
        if (castAtivo) {
            aviso = "Repetir trecho não funciona " +
                "transmitindo pra TV"
            mostrarControles()
            return
        }
        val ponto = posicaoMs
        val fim = repeticaoBMs
        if (fim != null && ponto > fim - 1000) {
            aviso = "O ponto A tem que ficar pelo " +
                "menos 1 segundo antes do B"
            mostrarControles()
            return
        }
        repeticaoAMs = ponto
        runCatching {
            motor.setPropertyDouble(
                "ab-loop-a",
                ponto / 1000.0,
            )
        }
        aviso = if (fim != null) {
            "Repetindo de " + formatarTempo(ponto) +
                " até " + formatarTempo(fim)
        } else {
            "Ponto A marcado em " + formatarTempo(ponto)
        }
        mostrarControles()
    }

    fun marcarRepeticaoB() {
        if (destruido) return
        if (castAtivo) {
            aviso = "Repetir trecho não funciona " +
                "transmitindo pra TV"
            mostrarControles()
            return
        }
        val inicio = repeticaoAMs
        if (inicio == null) {
            aviso = "Marque o ponto A primeiro"
            mostrarControles()
            return
        }
        val ponto = posicaoMs
        if (ponto < inicio + 1000) {
            aviso = "O ponto B tem que ficar pelo " +
                "menos 1 segundo depois do A"
            mostrarControles()
            return
        }
        repeticaoBMs = ponto
        runCatching {
            motor.setPropertyDouble(
                "ab-loop-b",
                ponto / 1000.0,
            )
        }
        aviso = "Repetindo de " + formatarTempo(inicio) +
            " até " + formatarTempo(ponto)
        mostrarControles()
    }

    fun desligarRepeticao() {
        if (destruido) return
        repeticaoAMs = null
        repeticaoBMs = null
        runCatching {
            motor.setPropertyString("ab-loop-a", "no")
        }
        runCatching {
            motor.setPropertyString("ab-loop-b", "no")
        }
        aviso = "Repetir trecho desligado"
        mostrarControles()
    }

    fun abrirMenuFaixas() {""",
    ),
    (
        """        aviso?.let { texto ->
            Box(
                modifier = Modifier
                    .align(Alignment.Center)
                    .background(Color(0xAA000000), RoundedCornerShape(12.dp))
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                Text(text = texto, color = Color.White, fontWeight = FontWeight.Bold)
            }
        }
""",
        """        aviso?.let { texto ->
            Box(
                modifier = Modifier
                    .align(Alignment.Center)
                    .background(Color(0xAA000000), RoundedCornerShape(12.dp))
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                Text(text = texto, color = Color.White, fontWeight = FontWeight.Bold)
            }
        }

        // INKVERSE (sugestoes 10): selo discreto do
        // repetir trecho A-B no canto, visivel mesmo
        // com os controles escondidos, sem cobrir o
        // centro nem brigar com os gestos.
        val pontoARepeticao = repeticaoAMs
        if (pontoARepeticao != null && !emPip &&
            erroPlayer == null
        ) {
            val pontoBRepeticao = repeticaoBMs
            Box(
                modifier = Modifier
                    .align(Alignment.TopStart)
                    .statusBarsPadding()
                    .padding(start = 20.dp, top = 56.dp)
                    .border(
                        1.dp,
                        Color(0x8006B6D4),
                        RoundedCornerShape(4.dp),
                    )
                    .background(
                        Color(0x66000000),
                        RoundedCornerShape(4.dp),
                    )
                    .padding(
                        horizontal = 10.dp,
                        vertical = 5.dp,
                    ),
            ) {
                Text(
                    text = if (pontoBRepeticao != null) {
                        stringResource(
                            MR.strings.ink_repetindo_trecho,
                        ) + " " +
                            formatarTempo(pontoARepeticao) +
                            "–" +
                            formatarTempo(pontoBRepeticao)
                    } else {
                        stringResource(
                            MR.strings.ink_ponto_a,
                        ) + " " +
                            formatarTempo(pontoARepeticao)
                    },
                    color = Color.White,
                    style = MaterialTheme.typography.labelMedium,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
""",
    ),
    (
        """                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(MR.strings.ink_tela_e_video),""",
        """                    Spacer(Modifier.height(16.dp))
                    // INKVERSE (sugestoes 10): repetir
                    // trecho A-B. A folha fica aberta ao
                    // marcar, pra ele esperar o momento
                    // do B com o video tocando atras.
                    Text(
                        text = stringResource(
                            MR.strings.ink_repetir_trecho_ab,
                        ),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_repetir_trecho_ab_sub,
                        ),
                        color = Color(0xFFB9BED6),
                        style = MaterialTheme.typography.bodySmall,
                    )
                    Spacer(Modifier.height(6.dp))
                    val pontoAMarcado = repeticaoAMs
                    LinhaFaixa(
                        rotulo = if (pontoAMarcado != null) {
                            stringResource(
                                MR.strings.ink_ponto_a,
                            ) + ": " +
                                formatarTempo(pontoAMarcado)
                        } else {
                            stringResource(
                                MR.strings.ink_marcar_ponto_a,
                            )
                        },
                        selecionada = pontoAMarcado != null,
                        onClick = { marcarRepeticaoA() },
                    )
                    val pontoBMarcado = repeticaoBMs
                    LinhaFaixa(
                        rotulo = if (pontoBMarcado != null) {
                            stringResource(
                                MR.strings.ink_ponto_b,
                            ) + ": " +
                                formatarTempo(pontoBMarcado)
                        } else {
                            stringResource(
                                MR.strings.ink_marcar_ponto_b,
                            )
                        },
                        selecionada = pontoBMarcado != null,
                        onClick = { marcarRepeticaoB() },
                    )
                    if (pontoAMarcado != null ||
                        pontoBMarcado != null
                    ) {
                        LinhaFaixa(
                            rotulo = stringResource(
                                MR.strings.ink_desligar_repeticao,
                            ),
                            selecionada = false,
                            onClick = { desligarRepeticao() },
                        )
                    }
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(MR.strings.ink_tela_e_video),""",
    ),
])

for caminho, textos in [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        [
            ("ink_repetir_trecho_ab", "Repeat A–B section"),
            (
                "ink_repetir_trecho_ab_sub",
                "Set the start (A) and the end (B); the episode keeps repeating that section until you turn it off",
            ),
            ("ink_marcar_ponto_a", "Set point A (start)"),
            ("ink_ponto_a", "Point A"),
            ("ink_marcar_ponto_b", "Set point B (end)"),
            ("ink_ponto_b", "Point B"),
            ("ink_desligar_repeticao", "Turn off repeat"),
            ("ink_repetindo_trecho", "Repeating"),
        ],
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        [
            ("ink_repetir_trecho_ab", "Repetir trecho A–B"),
            (
                "ink_repetir_trecho_ab_sub",
                "Marque o começo (A) e o fim (B); o episódio fica repetindo esse trecho até desligar",
            ),
            ("ink_marcar_ponto_a", "Marcar ponto A (começo)"),
            ("ink_ponto_a", "Ponto A"),
            ("ink_marcar_ponto_b", "Marcar ponto B (fim)"),
            ("ink_ponto_b", "Ponto B"),
            ("ink_desligar_repeticao", "Desligar repetição"),
            ("ink_repetindo_trecho", "Repetindo"),
        ],
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        [
            ("ink_repetir_trecho_ab", "Repetir trecho A–B"),
            (
                "ink_repetir_trecho_ab_sub",
                "Marque o começo (A) e o fim (B); o episódio fica repetindo esse trecho até desligar",
            ),
            ("ink_marcar_ponto_a", "Marcar ponto A (começo)"),
            ("ink_ponto_a", "Ponto A"),
            ("ink_marcar_ponto_b", "Marcar ponto B (fim)"),
            ("ink_ponto_b", "Ponto B"),
            ("ink_desligar_repeticao", "Desligar repetição"),
            ("ink_repetindo_trecho", "Repetindo"),
        ],
    ),
]:
    ancora = None
    for linha in ler(caminho).splitlines():
        if 'name="ink_atraso_do_audio">' in linha:
            ancora = linha
            break
    if ancora is None:
        sys.exit("ancora de strings nao achada em " + caminho)
    novo = ancora
    for nome, texto in textos:
        novo = novo + "\n" + \
            '    <string name="' + nome + '">' + texto + "</string>"
    editar(caminho, [(ancora, novo)])

print("Pacote 86 aplicado.")
