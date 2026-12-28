#!/usr/bin/env python3
# INKVERSE - auditoria 44: crash ao dar play (relato dele
# 2026-12-28 19:34: abre o player, fica "Carregando..." em
# 00:00 e o app reinicia; o download do mesmo episodio
# funcionava). Causa confirmada pelo crash log dele
# (v4.5, 19:26): PatternSyntaxException no padrao
# \{[^}]*} do AniSkip.limparTitulo (pacote 41) - o ICU do
# Android exige escapar o fecha-chaves tambem. A busca do
# AniSkip roda no LaunchedEffect quando a duracao chega,
# por isso fechava logo depois de comecar a tocar. Alem
# da correcao do padrao, AniSkip.buscar passa a nunca
# lancar. O caminho de abertura tambem tinha chamadas MPV
# sem protecao (opcoes do iniciar, loadfile, pause, gestos
# de velocidade, botao de velocidade) e a checagem de
# biblioteca nativa nao incluia a libplayer (ponte JNI do
# MPV): se ela faltar ou uma chamada lancar, o app fecha
# sem mensagem. Se o fechamento for crash nativo do
# decoder de hardware (mediacodec), nao ha excecao pra
# pegar: por isso a marca de queda - antes do loadfile o
# player grava "caiu_carregando" com commit; a marca sai
# quando a duracao chega, no erro de 30s e ao sair normal.
# Se o processo morrer carregando, a proxima abertura usa
# decodificacao por software (hwdec=no) uma vez e avisa na
# tela, em vez de repetir o fechamento em loop.
# Idempotente e de estado parcialmente aplicado: trecho ja
# corrigido e reconhecido e pulado.
import pathlib
import re
import sys

RAIZ = pathlib.Path.cwd()
ARQUIVO = RAIZ / (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "PlayerActivity.kt"
)
ANISKIP = RAIZ / (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "AniSkip.kt"
)

EDICOES_ANISKIP = [
    (
        "padrao de chaves escapado dos dois lados",
        '        texto = texto.replace(Regex("""\\{[^}]*}"""), " ")\n',
        '        texto = texto.replace(Regex("""\\{[^}]*\\}"""), " ")\n',
    ),
    (
        "buscar nunca lanca",
        "    ): List<IntervaloAniSkip> {\n"
        "        if (numeroEpisodio !in 1..1500 || duracaoSeg <= 0) {\n"
        "            return emptyList()\n"
        "        }\n"
        "        val tituloLimpo = limparTitulo(tituloAnime) "
        "?: return emptyList()\n"
        "        val malId = resolverMalId(context, tituloLimpo) "
        "?: return emptyList()\n"
        "        return buscarIntervalos(malId, numeroEpisodio, "
        "duracaoSeg)\n"
        "    }\n",
        "    ): List<IntervaloAniSkip> {\n"
        "        // INKVERSE (auditoria 44): padrao invalido ou\n"
        "        // qualquer falha vira lista vazia, nunca fecha\n"
        "        // o app (crash real: regex de chaves no ICU).\n"
        "        return runCatching {\n"
        "            if (numeroEpisodio !in 1..1500 || "
        "duracaoSeg <= 0) {\n"
        "                return@runCatching emptyList()\n"
        "            }\n"
        "            val tituloLimpo = limparTitulo(tituloAnime)\n"
        "                ?: return@runCatching emptyList()\n"
        "            val malId = resolverMalId(context, tituloLimpo)\n"
        "                ?: return@runCatching emptyList()\n"
        "            buscarIntervalos(malId, numeroEpisodio, "
        "duracaoSeg)\n"
        "        }.getOrDefault(emptyList())\n"
        "    }\n",
    ),
]

EDICOES = [
    (
        "checagem de biblioteca inclui a libplayer",
        '            System.loadLibrary("avcodec")\n'
        '            System.loadLibrary("mpv")\n'
        "            true\n",
        '            System.loadLibrary("avcodec")\n'
        '            System.loadLibrary("mpv")\n'
        '            System.loadLibrary("player")\n'
        "            true\n",
    ),
    (
        "ajudante da marca de queda",
        "/** Superficie do MPV com as opcoes que o AniZen usa. */\n",
        "// INKVERSE (auditoria 44): marca de queda carregando.\n"
        "// Gravada com commit antes do loadfile; se o processo\n"
        "// morrer no carregamento (crash nativo do decoder),\n"
        "// a proxima abertura le a marca e usa software.\n"
        "private fun limparMarcaQueda(context: Context) {\n"
        "    runCatching {\n"
        '        context.getSharedPreferences("inkverse_player", 0)\n'
        '            .edit().putBoolean("caiu_carregando", false)\n'
        "            .commit()\n"
        "    }\n"
        "}\n"
        "\n"
        "/** Superficie do MPV com as opcoes que o AniZen usa. */\n",
    ),
    (
        "iniciar com opcao protegida",
        "    fun iniciar(motor: MPV) {\n"
        "        mpv = motor\n"
        '        setVo("gpu")\n'
        "        val config = PlayerPreferencias.ler(context)\n"
        '        motor.setOptionString("profile", "fast")\n',
        "    fun iniciar(motor: MPV) {\n"
        "        mpv = motor\n"
        "        // INKVERSE (auditoria 44): nenhuma opcao derruba\n"
        "        // a abertura do player; opcao invalida so nao\n"
        "        // vale, igual as do mpv.conf ja faziam.\n"
        "        fun opcao(chave: String, valor: String) {\n"
        "            runCatching { motor.setOptionString(chave, valor) }\n"
        "        }\n"
        '        runCatching { setVo("gpu") }\n'
        "        val config = PlayerPreferencias.ler(context)\n"
        '        opcao("profile", "fast")\n',
    ),
    (
        "mpv.conf pelo ajudante protegido",
        "        for (opcao in MpvConf.analisar(config.mpvConf).opcoes) {\n"
        "            runCatching {\n"
        "                motor.setOptionString(opcao.chave, opcao.valor)\n"
        "            }\n"
        "        }\n",
        "        for (itemConf in MpvConf.analisar(config.mpvConf).opcoes) {\n"
        "            opcao(itemConf.chave, itemConf.valor)\n"
        "        }\n",
    ),
    (
        "aviso de software apos queda",
        "    var aviso by remember { mutableStateOf<String?>(null) }\n",
        "    // INKVERSE (auditoria 44): se a abertura anterior\n"
        "    // fechou o app carregando, avisa que esta vai de\n"
        "    // software pra nao repetir o fechamento.\n"
        "    var aviso by remember {\n"
        "        mutableStateOf<String?>(\n"
        "            if (runCatching {\n"
        "                    context.getSharedPreferences(\n"
        '                        "inkverse_player",\n'
        "                        0,\n"
        "                    ).getBoolean(\"caiu_carregando\", false)\n"
        "                }.getOrDefault(false)\n"
        "            ) {\n"
        '                "O vídeo anterior fechou o app; tocando "\n'
        '                    + "com decodificação por software"\n'
        "            } else {\n"
        "                null\n"
        "            },\n"
        "        )\n"
        "    }\n",
    ),
    (
        "AniSkip sem derrubar o player",
        "        intervalosAniSkip = emptyList()\n"
        "        intervalosAniSkip = withContext(Dispatchers.IO) {\n"
        "            AniSkip.buscar(\n"
        "                context = context,\n"
        "                tituloAnime = animeTitulo,\n"
        "                numeroEpisodio = numero,\n"
        "                duracaoSeg = duracaoAniSkipSeg,\n"
        "            )\n"
        "        }\n",
        "        intervalosAniSkip = emptyList()\n"
        "        // INKVERSE (auditoria 44): falha da busca vira\n"
        "        // lista vazia, nunca fecha o app.\n"
        "        intervalosAniSkip = try {\n"
        "            withContext(Dispatchers.IO) {\n"
        "                AniSkip.buscar(\n"
        "                    context = context,\n"
        "                    tituloAnime = animeTitulo,\n"
        "                    numeroEpisodio = numero,\n"
        "                    duracaoSeg = duracaoAniSkipSeg,\n"
        "                )\n"
        "            }\n"
        "        } catch (e: kotlinx.coroutines.CancellationException) {\n"
        "            throw e\n"
        "        } catch (e: Throwable) {\n"
        "            emptyList()\n"
        "        }\n",
    ),
    (
        "loadfile protegido com marca de queda",
        '        motor.command("loadfile", caminho, "replace", "0", '
        "formatarOpcoes(opcoes))\n"
        "        runCatching {\n"
        '            motor.setPropertyDouble("speed", '
        "velocidade.toDouble())\n"
        "        }\n"
        '        motor.setPropertyBoolean("pause", false)\n',
        "        // INKVERSE (auditoria 44): marca a abertura antes\n"
        "        // de tocar, gravando na hora (commit). Se o\n"
        "        // processo morrer carregando, a proxima abertura\n"
        "        // usa software. A marca sai quando a duracao\n"
        "        // chega, no erro de 30s e ao sair normal.\n"
        "        runCatching {\n"
        '            context.getSharedPreferences("inkverse_player", 0)\n'
        '                .edit().putBoolean("caiu_carregando", true)\n'
        "                .commit()\n"
        "        }\n"
        "        val abriu = runCatching {\n"
        "            motor.command(\n"
        '                "loadfile",\n'
        "                caminho,\n"
        '                "replace",\n'
        '                "0",\n'
        "                formatarOpcoes(opcoes),\n"
        "            )\n"
        '            motor.setPropertyBoolean("pause", false)\n'
        "        }.isSuccess\n"
        "        if (!abriu) {\n"
        "            limparMarcaQueda(context)\n"
        '            erroPlayer = "Não consegui tocar este vídeo. " +\n'
        '                "Volte e tente outro servidor ou qualidade."\n'
        "            return@LaunchedEffect\n"
        "        }\n"
        "        runCatching {\n"
        '            motor.setPropertyDouble("speed", '
        "velocidade.toDouble())\n"
        "        }\n",
    ),
    (
        "sair normal limpa a marca",
        "    DisposableEffect(motor) {\n"
        "        onDispose {\n"
        "            salvar()\n",
        "    DisposableEffect(motor) {\n"
        "        onDispose {\n"
        "            salvar()\n"
        "            limparMarcaQueda(context)\n",
    ),
    (
        "guarda da limpeza da marca no polling",
        "        var ciclosCapitulos = 10\n",
        "        var ciclosCapitulos = 10\n"
        "        var marcaQuedaLimpa = false\n",
    ),
    (
        "duracao chegada limpa a marca",
        "                if (duracaoMs > 0) {\n"
        "                    ciclosSemDuracao = 0\n",
        "                if (duracaoMs > 0) {\n"
        "                    ciclosSemDuracao = 0\n"
        "                    if (!marcaQuedaLimpa) {\n"
        "                        marcaQuedaLimpa = true\n"
        "                        limparMarcaQueda(context)\n"
        "                    }\n",
    ),
    (
        "erro de 30s limpa a marca",
        '                    erroPlayer = "Não consegui tocar este vídeo. " +\n'
        '                        "Volte e tente outro servidor ou '
        'qualidade."\n'
        "                }\n",
        '                    erroPlayer = "Não consegui tocar este vídeo. " +\n'
        '                        "Volte e tente outro servidor ou '
        'qualidade."\n'
        "                    limparMarcaQueda(context)\n"
        "                }\n",
    ),
    (
        "gestos de velocidade protegidos",
        "                        onLongPress = {\n"
        "                            if (!controlesTravados && "
        "configPlayer.segurarAcelera) {\n"
        "                                motor.setPropertyDouble(\n"
        '                                    "speed",\n'
        "                                    configPlayer."
        "velocidadeSegurar.toDouble(),\n"
        "                                )\n"
        "                                aviso = textoSegurar\n"
        "                            }\n"
        "                        },\n"
        "                        onPress = {\n"
        "                            tryAwaitRelease()\n"
        "                            motor.setPropertyDouble("
        '"speed", velocidade.toDouble())\n'
        "                        },\n",
        "                        onLongPress = {\n"
        "                            if (!controlesTravados && "
        "configPlayer.segurarAcelera && !destruido) {\n"
        "                                runCatching {\n"
        "                                    motor.setPropertyDouble(\n"
        '                                        "speed",\n'
        "                                        configPlayer."
        "velocidadeSegurar.toDouble(),\n"
        "                                    )\n"
        "                                }\n"
        "                                aviso = textoSegurar\n"
        "                            }\n"
        "                        },\n"
        "                        onPress = {\n"
        "                            tryAwaitRelease()\n"
        "                            if (!destruido) {\n"
        "                                runCatching {\n"
        "                                    motor.setPropertyDouble(\n"
        '                                        "speed",\n'
        "                                        velocidade.toDouble(),\n"
        "                                    )\n"
        "                                }\n"
        "                            }\n"
        "                        },\n",
    ),
    (
        "botao de velocidade protegido",
        '                            motor.setPropertyDouble("speed", '
        "velocidade.toDouble())\n"
        "                            mostrarControles()\n",
        "                            if (!destruido) {\n"
        "                                runCatching {\n"
        "                                    motor.setPropertyDouble(\n"
        '                                        "speed",\n'
        "                                        velocidade.toDouble(),\n"
        "                                    )\n"
        "                                }\n"
        "                            }\n"
        "                            mostrarControles()\n",
    ),
]

HWDEC_ANTES = (
    "        opcao(\n"
    '            "hwdec",\n'
    "            when (config.decodificador) {\n"
    '                "hardware" -> "mediacodec-copy"\n'
    '                "hardware_direto" -> "mediacodec"\n'
    '                "software" -> "no"\n'
    '                else -> "auto-copy"\n'
    "            },\n"
    "        )\n"
)
HWDEC_DEPOIS = (
    "        // INKVERSE (auditoria 44): se a abertura anterior\n"
    "        // fechou o app carregando (crash nativo do\n"
    "        // decoder), esta abertura vai de software pra nao\n"
    "        // repetir o fechamento em loop.\n"
    "        val caiuCarregando = runCatching {\n"
    '            context.getSharedPreferences("inkverse_player", 0)\n'
    '                .getBoolean("caiu_carregando", false)\n'
    "        }.getOrDefault(false)\n"
    "        opcao(\n"
    '            "hwdec",\n'
    "            if (caiuCarregando) {\n"
    '                "no"\n'
    "            } else {\n"
    "                when (config.decodificador) {\n"
    '                    "hardware" -> "mediacodec-copy"\n'
    '                    "hardware_direto" -> "mediacodec"\n'
    '                    "software" -> "no"\n'
    '                    else -> "auto-copy"\n'
    "                }\n"
    "            },\n"
    "        )\n"
)


def main() -> int:
    if not ARQUIVO.exists():
        print("erro: PlayerActivity.kt nao encontrado", file=sys.stderr)
        return 1
    texto = ARQUIVO.read_text(encoding="utf-8")
    erros = []

    if not ANISKIP.exists():
        print("erro: AniSkip.kt nao encontrado", file=sys.stderr)
        return 1
    texto_aniskip = ANISKIP.read_text(encoding="utf-8")
    for nome, antes, depois in EDICOES_ANISKIP:
        if depois in texto_aniskip:
            print("ja aplicado:", nome)
        elif antes in texto_aniskip:
            texto_aniskip = texto_aniskip.replace(antes, depois, 1)
            print("aplicado:", nome)
        else:
            erros.append(nome)

    for nome, antes, depois in EDICOES:
        if depois in texto:
            print("ja aplicado:", nome)
        elif antes in texto:
            texto = texto.replace(antes, depois, 1)
            print("aplicado:", nome)
        else:
            erros.append(nome)

    # Opcoes restantes do iniciar pelo ajudante protegido:
    # so dentro do bloco da classe InkverseMPVView, e so
    # linhas que comecam com motor.setOptionString( (a linha
    # do ajudante comeca com runCatching e nao entra).
    inicio = texto.find("private class InkverseMPVView")
    fim = texto.find("@OptIn(ExperimentalMaterial3Api::class)", inicio)
    if inicio < 0 or fim < 0:
        erros.append("bloco InkverseMPVView nao encontrado")
    else:
        bloco = texto[inicio:fim]
        novo_bloco, trocas = re.subn(
            r"(?m)^(\s+)motor\.setOptionString\(",
            r"\1opcao(",
            bloco,
        )
        novo_bloco, trocas_seta = re.subn(
            r"-> motor\.setOptionString\(",
            "-> opcao(",
            novo_bloco,
        )
        trocas += trocas_seta
        if trocas:
            texto = texto[:inicio] + novo_bloco + texto[fim:]
            print("aplicado: opcoes do iniciar protegidas", trocas)
        else:
            print("ja aplicado: opcoes do iniciar protegidas")

    if HWDEC_DEPOIS in texto:
        print("ja aplicado: hwdec software apos queda")
    elif HWDEC_ANTES in texto:
        texto = texto.replace(HWDEC_ANTES, HWDEC_DEPOIS, 1)
        print("aplicado: hwdec software apos queda")
    else:
        erros.append("hwdec software apos queda")

    if erros:
        for erro in erros:
            print("erro: trecho nao encontrado:", erro, file=sys.stderr)
        return 1
    ARQUIVO.write_text(texto, encoding="utf-8")
    ANISKIP.write_text(texto_aniskip, encoding="utf-8")
    print("pacote 44 aplicado")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
