# Pacote 350 - Reordenar os botoes do
# player por regiao, igual ao editor do
# AniZen.
#
# "Proximo" dele de 2027-01-02 07:15,
# continuando a fila registrada do
# AniZen (339): a fatia que faltava do
# player depois do pacote 347.
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen,
# LICENSE Apache 2.0, adaptar com
# credito): editor de layout com regioes
# (topo direito, baixo esquerdo, baixo
# direito e retrato), ordem guardada em
# lista separada por virgula por regiao
# (parseButtons ignora nome desconhecido),
# grade arrastando pra reordenar, tocar
# no menos tira, paleta de disponiveis
# adiciona, botao que esta em outra
# regiao fica apagado e restaurar volta
# ao padrao apagando a preferencia.
#
# Aqui ja existia: botoes extras
# ligaveis em Mais opcoes e HQ e
# Transmitir do topo ligaveis (347).
# Faltava reordenar. As regioes aqui sao
# as duas fileiras reais do player: cima
# (Transmitir e HQ, do lado do titulo) e
# baixo (Velocidade, Bloquear, Episodios,
# Audio e legendas, Proximo e Mais
# opcoes). O padrao e exatamente a ordem
# e o lugar de antes: quem nao mexer nao
# ve mudanca nenhuma. Botao pode mudar de
# fileira tirando de uma e adicionando na
# outra; Episodios/Proximo sem o que
# mostrar e HQ/Transmitir com o
# interruptor deles desligado continuam
# sem aparecer, como hoje.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 349\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 349 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


PREFS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerPreferencias.kt"
)
CONTROLES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerControles.kt"
)
ACTIVITY = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerActivity.kt"
)
CONFIG = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)

TOPO_ANTIGO = '                    if (configPlayer.mostrarBotaoTransmitir) {\n                        BotaoTransmitirTv(controladorCast)\n                    }\n                    // INKVERSE pacote 259: botao HQ de\n                    // servidores/qualidades, igual ao\n                    // print dele.\n                    if (configPlayer.mostrarBotaoHq &&\n                        (alternativas.isNotEmpty() || fonteId >= 0)\n                    ) {\n                        Box(\n                            modifier = Modifier\n                                .size(48.dp)\n                                .clickable { abrirFolhaQualidade() },\n                            contentAlignment = Alignment.Center,\n                        ) {\n                            Text(\n                                text = "HQ",\n                                color = Color.White,\n                                fontWeight = FontWeight.Bold,\n                                style = MaterialTheme\n                                    .typography.titleMedium,\n                            )\n                        }\n                    }\n                    // INKVERSE (auditoria 68): topo\n                    // enxuto igual a Netflix; PiP e\n                    // girar tela em Mais opcoes.\n'
TOPO_NOVO = '                    // INKVERSE pacote 350: fileira de\n                    // cima na ordem que ele arrastou\n                    // nas Configuracoes, igual ao\n                    // editor do AniZen. Padrao igual\n                    // ao de antes: Transmitir, HQ.\n                    configPlayer.botoesTopo.forEach { botao ->\n                        BotaoRegiaoPlayer(\n                            botao = botao,\n                            velocidade = velocidade,\n                            mostrarHq = configPlayer.mostrarBotaoHq &&\n                                (alternativas.isNotEmpty() || fonteId >= 0),\n                            mostrarTransmitir =\n                                configPlayer.mostrarBotaoTransmitir,\n                            controladorCast = controladorCast,\n                            episodiosDisponivel =\n                                episodiosLista.isNotEmpty(),\n                            proximoDisponivel = proximoEpisodio != null,\n                            onHq = { abrirFolhaQualidade() },\n                            onVelocidade = aoBotaoVelocidade,\n                            onBloquear = aoBotaoBloquear,\n                            onEpisodios = aoBotaoEpisodios,\n                            onAudioLegendas = { abrirMenuFaixas() },\n                            onProximo = { trocarEpisodio(1) },\n                            onMaisOpcoes = aoBotaoMaisOpcoes,\n                        )\n                    }\n'
BAIXO_ANTIGO = '                        AcaoPlayer(\n                            texto = "Velocidade " +\n                                (if (velocidade == 1f) "1x" else "${velocidade}x"),\n                            icone = MaterialSymbols.Rounded.Schedule,\n                        ) {\n                            velocidade = when (velocidade) {\n                                1f -> 1.25f\n                                1.25f -> 1.5f\n                                1.5f -> 2f\n                                2f -> 0.5f\n                                else -> 1f\n                            }\n                            if (!destruido && castAtivo) {\n                                controladorCast.velocidade(\n                                    velocidade.toDouble(),\n                                )\n                            } else if (!destruido) {\n                                runCatching {\n                                    motor.setPropertyDouble(\n                                        "speed",\n                                        velocidade.toDouble(),\n                                    )\n                                }\n                            }\n                            mostrarControles()\n                        }\n                        AcaoPlayer(\n                            texto = stringResource(MR.strings.ink_bloquear),\n                            icone = MaterialSymbols.Rounded.Block,\n                        ) {\n                            controlesTravados = true\n                            mostrarDesbloquear = false\n                            controlesVisiveis = false\n                        }\n                        if (episodiosLista.isNotEmpty()) {\n                            AcaoPlayer(\n                                texto = stringResource(MR.strings.ink_episodios),\n                                icone = MaterialSymbols.AutoMirroredRounded.FormatListBulleted,\n                            ) {\n                                menuEpisodiosAberto = true\n                                mostrarControles()\n                            }\n                        }\n                        AcaoPlayer(\n                            texto = stringResource(MR.strings.ink_audio_e_legendas),\n                            icone = MaterialSymbols.Rounded.Schedule,\n                        ) { abrirMenuFaixas() }\n                        if (proximoEpisodio != null) {\n                            AcaoPlayer(\n                                texto = stringResource(MR.strings.ink_proximo_ep),\n                                icone = MaterialSymbols.Rounded.SkipNext,\n                            ) {\n                                trocarEpisodio(1)\n                            }\n                        }\n                        AcaoPlayer(\n                            texto = stringResource(MR.strings.ink_mais_opcoes),\n                            icone = MaterialSymbols.Rounded.MoreVert,\n                        ) {\n                            // Capitulos frescos ao abrir Mais opcoes\n                            // (auditoria 38), pra linha de capitulos\n                            // so aparecer se o episodio tiver.\n                            if (!destruido) {\n                                capitulos = lerCapitulos(motor)\n                            }\n                            menuMaisAberto = true\n                            mostrarControles()\n                        }\n                        // INKVERSE (auditoria 68): video\n                        // desligado em Mais opcoes.\n'
BAIXO_NOVO = '                        // INKVERSE pacote 350: fileira\n                        // de baixo na ordem que ele\n                        // arrastou nas Configuracoes.\n                        // Padrao igual ao de antes.\n                        configPlayer.botoesBaixo.forEach { botao ->\n                            BotaoRegiaoPlayer(\n                                botao = botao,\n                                velocidade = velocidade,\n                                mostrarHq = configPlayer.mostrarBotaoHq &&\n                                    (alternativas.isNotEmpty() || fonteId >= 0),\n                                mostrarTransmitir =\n                                    configPlayer.mostrarBotaoTransmitir,\n                                controladorCast = controladorCast,\n                                episodiosDisponivel =\n                                    episodiosLista.isNotEmpty(),\n                                proximoDisponivel = proximoEpisodio != null,\n                                onHq = { abrirFolhaQualidade() },\n                                onVelocidade = aoBotaoVelocidade,\n                                onBloquear = aoBotaoBloquear,\n                                onEpisodios = aoBotaoEpisodios,\n                                onAudioLegendas = { abrirMenuFaixas() },\n                                onProximo = { trocarEpisodio(1) },\n                                onMaisOpcoes = aoBotaoMaisOpcoes,\n                            )\n                        }\n'
ACOES = '        // INKVERSE pacote 350: acoes dos botoes\n        // das duas fileiras, uma vez so, pra ordem\n        // arrastada nas Configuracoes valer no\n        // topo e embaixo sem duplicar o que cada\n        // botao faz.\n        val aoBotaoVelocidade: () -> Unit = {\n            velocidade = when (velocidade) {\n                1f -> 1.25f\n                1.25f -> 1.5f\n                1.5f -> 2f\n                2f -> 0.5f\n                else -> 1f\n            }\n            if (!destruido && castAtivo) {\n                controladorCast.velocidade(\n                    velocidade.toDouble(),\n                )\n            } else if (!destruido) {\n                runCatching {\n                    motor.setPropertyDouble(\n                        "speed",\n                        velocidade.toDouble(),\n                    )\n                }\n            }\n            mostrarControles()\n        }\n        val aoBotaoBloquear: () -> Unit = {\n            controlesTravados = true\n            mostrarDesbloquear = false\n            controlesVisiveis = false\n        }\n        val aoBotaoEpisodios: () -> Unit = {\n            menuEpisodiosAberto = true\n            mostrarControles()\n        }\n        val aoBotaoMaisOpcoes: () -> Unit = {\n            // Capitulos frescos ao abrir Mais opcoes\n            // (auditoria 38), pra linha de capitulos\n            // so aparecer se o episodio tiver.\n            if (!destruido) {\n                capitulos = lerCapitulos(motor)\n            }\n            menuMaisAberto = true\n            mostrarControles()\n        }\n\n'
CONSTANTES = '// INKVERSE pacote 350: botoes do player por\n// regiao, igual ao editor do AniZen (Apache\n// 2.0, adaptado com credito). La as regioes\n// sao topo direito, baixo esquerdo, baixo\n// direito e retrato; aqui sao as duas\n// fileiras reais do player: cima (Transmitir\n// e HQ, do lado do titulo) e baixo (a fileira\n// de acoes). O padrao e exatamente a ordem e\n// o lugar de antes deste pacote.\ninternal val BOTOES_PLAYER_TODOS = listOf(\n    "transmitir",\n    "hq",\n    "velocidade",\n    "bloquear",\n    "episodios",\n    "audio_legendas",\n    "proximo",\n    "mais_opcoes",\n)\ninternal val BOTOES_TOPO_PADRAO = listOf(\n    "transmitir",\n    "hq",\n)\ninternal val BOTOES_BAIXO_PADRAO = listOf(\n    "velocidade",\n    "bloquear",\n    "episodios",\n    "audio_legendas",\n    "proximo",\n    "mais_opcoes",\n)\n\n// Le a ordem guardada separada por virgula,\n// igual ao parseButtons do AniZen: nome\n// desconhecido e repetido sai, e fileira\n// vazia de proposito continua vazia. Sem\n// nada guardado, vale o padrao.\ninternal fun analisarBotoesPlayer(\n    guardado: String?,\n    padrao: List<String>,\n): List<String> {\n    if (guardado == null) return padrao\n    return guardado.split(",")\n        .map { it.trim() }\n        .filter { it in BOTOES_PLAYER_TODOS }\n        .distinct()\n}\n\n'
FUNCOES_PREFS = '\n    // INKVERSE pacote 350: ordem dos botoes\n    // das duas fileiras do player, pro editor\n    // das Configuracoes ler, gravar e voltar\n    // ao padrao. Apagar as chaves restaura a\n    // ordem de sempre.\n    fun botoesTopoPlayer(context: Context): List<String> {\n        return analisarBotoesPlayer(\n            prefs(context).getString(\n                "botoes_topo_player",\n                null,\n            ),\n            BOTOES_TOPO_PADRAO,\n        )\n    }\n\n    fun botoesBaixoPlayer(context: Context): List<String> {\n        return analisarBotoesPlayer(\n            prefs(context).getString(\n                "botoes_baixo_player",\n                null,\n            ),\n            BOTOES_BAIXO_PADRAO,\n        )\n    }\n\n    fun salvarBotoesPlayer(\n        context: Context,\n        topo: List<String>,\n        baixo: List<String>,\n    ) {\n        prefs(context).edit()\n            .putString(\n                "botoes_topo_player",\n                topo.filter { it in BOTOES_PLAYER_TODOS }\n                    .distinct()\n                    .joinToString(","),\n            )\n            .putString(\n                "botoes_baixo_player",\n                baixo.filter { it in BOTOES_PLAYER_TODOS }\n                    .distinct()\n                    .joinToString(","),\n            )\n            .apply()\n    }\n\n    fun botoesDisponiveisPlayer(\n        naFileira: List<String>,\n    ): List<String> {\n        return BOTOES_PLAYER_TODOS.filter {\n            it !in naFileira\n        }\n    }\n\n    fun restaurarBotoesPlayer(context: Context) {\n        prefs(context).edit()\n            .remove("botoes_topo_player")\n            .remove("botoes_baixo_player")\n            .apply()\n    }\n'
BOTAO_REGIAO = '\n// INKVERSE pacote 350: um botao das fileiras\n// do player, desenhado igual em cima ou\n// embaixo, pra ordem arrastada nas\n// Configuracoes (editor igual ao do AniZen)\n// valer nas duas fileiras. Botao sem o que\n// mostrar neste episodio nao aparece:\n// Episodios sem lista, Proximo sem proximo,\n// HQ sem servidor e Transmitir/HQ com o\n// interruptor deles desligado.\n@Composable\ninternal fun BotaoRegiaoPlayer(\n    botao: String,\n    velocidade: Float,\n    mostrarHq: Boolean,\n    mostrarTransmitir: Boolean,\n    controladorCast: ControladorChromecast,\n    episodiosDisponivel: Boolean,\n    proximoDisponivel: Boolean,\n    onHq: () -> Unit,\n    onVelocidade: () -> Unit,\n    onBloquear: () -> Unit,\n    onEpisodios: () -> Unit,\n    onAudioLegendas: () -> Unit,\n    onProximo: () -> Unit,\n    onMaisOpcoes: () -> Unit,\n) {\n    when (botao) {\n        "transmitir" -> {\n            if (mostrarTransmitir) {\n                BotaoTransmitirTv(controladorCast)\n            }\n        }\n        "hq" -> {\n            if (mostrarHq) {\n                Box(\n                    modifier = Modifier\n                        .size(48.dp)\n                        .clickable { onHq() },\n                    contentAlignment = Alignment.Center,\n                ) {\n                    Text(\n                        text = "HQ",\n                        color = Color.White,\n                        fontWeight = FontWeight.Bold,\n                        style = MaterialTheme\n                            .typography.titleMedium,\n                    )\n                }\n            }\n        }\n        "velocidade" -> {\n            AcaoPlayer(\n                texto = "Velocidade " +\n                    if (velocidade == 1f) {\n                        "1x"\n                    } else {\n                        velocidade.toString() + "x"\n                    },\n                icone = MaterialSymbols.Rounded.Schedule,\n                onClick = onVelocidade,\n            )\n        }\n        "bloquear" -> {\n            AcaoPlayer(\n                texto = stringResource(MR.strings.ink_bloquear),\n                icone = MaterialSymbols.Rounded.Block,\n                onClick = onBloquear,\n            )\n        }\n        "episodios" -> {\n            if (episodiosDisponivel) {\n                AcaoPlayer(\n                    texto = stringResource(\n                        MR.strings.ink_episodios,\n                    ),\n                    icone = MaterialSymbols\n                        .AutoMirroredRounded\n                        .FormatListBulleted,\n                    onClick = onEpisodios,\n                )\n            }\n        }\n        "audio_legendas" -> {\n            AcaoPlayer(\n                texto = stringResource(\n                    MR.strings.ink_audio_e_legendas,\n                ),\n                icone = MaterialSymbols.Rounded.Schedule,\n                onClick = onAudioLegendas,\n            )\n        }\n        "proximo" -> {\n            if (proximoDisponivel) {\n                AcaoPlayer(\n                    texto = stringResource(\n                        MR.strings.ink_proximo_ep,\n                    ),\n                    icone = MaterialSymbols.Rounded.SkipNext,\n                    onClick = onProximo,\n                )\n            }\n        }\n        "mais_opcoes" -> {\n            AcaoPlayer(\n                texto = stringResource(\n                    MR.strings.ink_mais_opcoes,\n                ),\n                icone = MaterialSymbols.Rounded.MoreVert,\n                onClick = onMaisOpcoes,\n            )\n        }\n    }\n}\n'
EDITOR = '\n\n// INKVERSE pacote 350: editor da ordem dos\n// botoes do player por regiao, igual ao\n// editor do AniZen (Apache 2.0, adaptado com\n// credito): arrastar pela alca reordena,\n// tocar no menos tira da fileira, a paleta\n// de disponiveis adiciona e botao que esta\n// na outra fileira fica apagado. Aqui as\n// regioes sao as duas fileiras reais do\n// player: cima e baixo.\n@Composable\nprivate fun EditorBotoesPlayer() {\n    val context = LocalContext.current\n    var topo by remember {\n        mutableStateOf(\n            PlayerPreferencias.botoesTopoPlayer(context),\n        )\n    }\n    var baixo by remember {\n        mutableStateOf(\n            PlayerPreferencias.botoesBaixoPlayer(context),\n        )\n    }\n    fun salvar(\n        novoTopo: List<String>,\n        novoBaixo: List<String>,\n    ) {\n        topo = novoTopo\n        baixo = novoBaixo\n        PlayerPreferencias.salvarBotoesPlayer(\n            context,\n            novoTopo,\n            novoBaixo,\n        )\n    }\n    Column(\n        modifier = Modifier\n            .fillMaxWidth()\n            .padding(horizontal = 16.dp, vertical = 8.dp),\n    ) {\n        Text(\n            text = stringResource(\n                MR.strings.ink_ordem_botoes_player_ajuda,\n            ),\n            style = MaterialTheme.typography.bodySmall,\n            color = MaterialTheme.colorScheme.onSurfaceVariant,\n        )\n        Spacer(Modifier.height(12.dp))\n        RegiaoBotoesPlayer(\n            titulo = stringResource(\n                MR.strings.ink_botoes_topo_player,\n            ),\n            botoes = topo,\n            outraFileira = baixo,\n            onMudar = { salvar(it, baixo) },\n        )\n        Spacer(Modifier.height(16.dp))\n        RegiaoBotoesPlayer(\n            titulo = stringResource(\n                MR.strings.ink_botoes_baixo_player,\n            ),\n            botoes = baixo,\n            outraFileira = topo,\n            onMudar = { salvar(topo, it) },\n        )\n        Spacer(Modifier.height(8.dp))\n        TextButton(\n            onClick = {\n                PlayerPreferencias\n                    .restaurarBotoesPlayer(context)\n                topo = PlayerPreferencias\n                    .botoesTopoPlayer(context)\n                baixo = PlayerPreferencias\n                    .botoesBaixoPlayer(context)\n            },\n        ) {\n            Icon(\n                imageVector = MaterialSymbols.Rounded.Refresh,\n                contentDescription = null,\n                modifier = Modifier.size(18.dp),\n            )\n            Spacer(Modifier.width(8.dp))\n            Text(\n                text = stringResource(\n                    MR.strings.ink_restaurar_padrao_botoes,\n                ),\n            )\n        }\n    }\n}\n\n@Composable\nprivate fun RegiaoBotoesPlayer(\n    titulo: String,\n    botoes: List<String>,\n    outraFileira: List<String>,\n    onMudar: (List<String>) -> Unit,\n) {\n    Text(\n        text = titulo,\n        style = MaterialTheme.typography.labelLarge,\n        color = MaterialTheme.colorScheme.primary,\n    )\n    Spacer(Modifier.height(6.dp))\n    if (botoes.isEmpty()) {\n        Text(\n            text = stringResource(\n                MR.strings.ink_nenhum_botao_fileira,\n            ),\n            style = MaterialTheme.typography.bodySmall,\n            color = MaterialTheme.colorScheme.onSurfaceVariant,\n        )\n    }\n    ReorderableColumn(\n        list = botoes,\n        onSettle = { de, para ->\n            onMudar(\n                botoes.toMutableList().apply {\n                    add(para, removeAt(de))\n                },\n            )\n        },\n    ) { _, botao, _ ->\n        key(botao) {\n            ReorderableItem {\n                Row(\n                    modifier = Modifier\n                        .fillMaxWidth()\n                        .clip(RoundedCornerShape(12.dp))\n                        .background(\n                            MaterialTheme.colorScheme\n                                .surfaceVariant,\n                        )\n                        .padding(\n                            horizontal = 8.dp,\n                            vertical = 4.dp,\n                        ),\n                    verticalAlignment = Alignment.CenterVertically,\n                ) {\n                    Icon(\n                        imageVector = MaterialSymbols\n                            .Rounded.DragHandle,\n                        contentDescription = null,\n                        modifier = Modifier.draggableHandle(),\n                    )\n                    Spacer(Modifier.width(8.dp))\n                    Text(\n                        text = nomeBotaoPlayer(botao),\n                        modifier = Modifier.weight(1f),\n                        style = MaterialTheme\n                            .typography.bodyMedium,\n                    )\n                    IconButton(\n                        onClick = { onMudar(botoes - botao) },\n                    ) {\n                        Icon(\n                            imageVector = MaterialSymbols\n                                .Rounded.Remove,\n                            contentDescription = null,\n                        )\n                    }\n                }\n            }\n            Spacer(Modifier.height(6.dp))\n        }\n    }\n    val disponiveis =\n        PlayerPreferencias.botoesDisponiveisPlayer(botoes)\n    if (disponiveis.isNotEmpty()) {\n        Spacer(Modifier.height(4.dp))\n        Text(\n            text = stringResource(\n                MR.strings.ink_botoes_disponiveis,\n            ),\n            style = MaterialTheme.typography.labelMedium,\n            color = MaterialTheme.colorScheme.onSurfaceVariant,\n        )\n        disponiveis.forEach { botao ->\n            val naOutra = botao in outraFileira\n            Row(\n                modifier = Modifier\n                    .fillMaxWidth()\n                    .alpha(if (naOutra) 0.38f else 1f)\n                    .clickable(enabled = !naOutra) {\n                        onMudar(botoes + botao)\n                    }\n                    .padding(horizontal = 8.dp, vertical = 8.dp),\n                verticalAlignment = Alignment.CenterVertically,\n            ) {\n                Icon(\n                    imageVector = MaterialSymbols.Rounded.Add,\n                    contentDescription = null,\n                )\n                Spacer(Modifier.width(8.dp))\n                Text(\n                    text = nomeBotaoPlayer(botao),\n                    style = MaterialTheme.typography.bodyMedium,\n                )\n            }\n        }\n    }\n}\n\n@Composable\nprivate fun nomeBotaoPlayer(botao: String): String {\n    return when (botao) {\n        "transmitir" -> stringResource(\n            MR.strings.ink_botao_transmitir,\n        )\n        "hq" -> stringResource(MR.strings.ink_botao_hq)\n        "velocidade" -> stringResource(\n            MR.strings.ink_botao_velocidade,\n        )\n        "bloquear" -> stringResource(MR.strings.ink_bloquear)\n        "episodios" -> stringResource(MR.strings.ink_episodios)\n        "audio_legendas" -> stringResource(\n            MR.strings.ink_audio_e_legendas,\n        )\n        "proximo" -> stringResource(MR.strings.ink_proximo_ep)\n        else -> stringResource(MR.strings.ink_mais_opcoes)\n    }\n}\n'

# 1) Preferencias: botoes por fileira com
#    padrao igual ao de hoje, leitura que
#    ignora nome desconhecido/repetido e
#    fileira vazia de proposito vazia.
editar(
    PREFS,
    "data class ConfigPlayer(\n",
    CONSTANTES + "data class ConfigPlayer(\n",
)
editar(
    PREFS,
    "    val preCarregarProximoModo: Int = 0,\n)\n",
    "    val preCarregarProximoModo: Int = 0,\n"
    "    // INKVERSE pacote 350: ordem dos botoes\n"
    "    // das duas fileiras, igual ao editor do\n"
    "    // AniZen. Padrao igual ao de antes.\n"
    "    val botoesTopo: List<String> = BOTOES_TOPO_PADRAO,\n"
    "    val botoesBaixo: List<String> = BOTOES_BAIXO_PADRAO,\n"
    ")\n",
)
editar(
    PREFS,
    """            preCarregarProximoModo = guardado.getInt(
                "pre_carregar_proximo_modo",
                0,
            ).takeIf { it in MODOS_PRE_CARREGAR_PROXIMO }
                ?: 0,
""",
    """            preCarregarProximoModo = guardado.getInt(
                "pre_carregar_proximo_modo",
                0,
            ).takeIf { it in MODOS_PRE_CARREGAR_PROXIMO }
                ?: 0,
            botoesTopo = analisarBotoesPlayer(
                guardado.getString("botoes_topo_player", null),
                BOTOES_TOPO_PADRAO,
            ),
            botoesBaixo = analisarBotoesPlayer(
                guardado.getString("botoes_baixo_player", null),
                BOTOES_BAIXO_PADRAO,
            ),
""",
)
editar(
    PREFS,
    "    fun prefMpvConf(context: Context): Preference<String> {\n",
    FUNCOES_PREFS.lstrip("\n")
    + "\n    fun prefMpvConf(context: Context): Preference<String> {\n",
)

# 2) Um botao desenhado igual nas duas
#    fileiras, em PlayerControles.
for ancora, novo in [
    (
        "import mihon.icons.materialsymbols.MaterialSymbols\n",
        "import mihon.icons.materialsymbols.MaterialSymbols\n"
        "import mihon.icons.materialsymbols.automirroredrounded.FormatListBulleted\n",
    ),
    (
        "import mihon.icons.materialsymbols.automirroredrounded.FormatListBulleted\n",
        "import mihon.icons.materialsymbols.automirroredrounded.FormatListBulleted\n"
        "import mihon.icons.materialsymbols.rounded.Block\n",
    ),
    (
        "import mihon.icons.materialsymbols.rounded.Check\n",
        "import mihon.icons.materialsymbols.rounded.Check\n"
        "import mihon.icons.materialsymbols.rounded.MoreVert\n",
    ),
    (
        "import mihon.icons.materialsymbols.rounded.MoreVert\n",
        "import mihon.icons.materialsymbols.rounded.MoreVert\n"
        "import mihon.icons.materialsymbols.rounded.Schedule\n",
    ),
    (
        "import mihon.icons.materialsymbols.rounded.Schedule\n",
        "import mihon.icons.materialsymbols.rounded.Schedule\n"
        "import mihon.icons.materialsymbols.rounded.SkipNext\n",
    ),
]:
    editar(CONTROLES, ancora, novo)
editar(
    CONTROLES,
    "// Botao de voltar/avancar: seta circular desenhada com os\n",
    BOTAO_REGIAO.lstrip("\n")
    + "\n// Botao de voltar/avancar: seta circular desenhada com os\n",
)

# 3) Player: acoes uma vez so e as duas
#    fileiras na ordem guardada.
editar(
    ACTIVITY,
    "        // INKVERSE streaming (auditoria 11): controles grandes\n",
    ACOES
    + "        // INKVERSE streaming (auditoria 11): controles grandes\n",
)
editar(ACTIVITY, TOPO_ANTIGO, TOPO_NOVO)
editar(ACTIVITY, BAIXO_ANTIGO, BAIXO_NOVO)

# 4) Configuracoes: editor no grupo de
#    botoes customizados e layout, depois
#    dos interruptores HQ/Transmitir.
for ancora, novo in [
    (
        "import androidx.compose.foundation.background\n",
        "import androidx.compose.foundation.background\n"
        "import androidx.compose.foundation.clickable\n",
    ),
    (
        "import androidx.compose.foundation.layout.Row\n",
        "import androidx.compose.foundation.layout.Row\n"
        "import androidx.compose.foundation.layout.Spacer\n",
    ),
    (
        "import androidx.compose.foundation.layout.fillMaxWidth\n",
        "import androidx.compose.foundation.layout.fillMaxWidth\n"
        "import androidx.compose.foundation.layout.height\n",
    ),
    (
        "import androidx.compose.foundation.layout.padding\n",
        "import androidx.compose.foundation.layout.padding\n"
        "import androidx.compose.foundation.layout.size\n",
    ),
    (
        "import androidx.compose.foundation.layout.size\n",
        "import androidx.compose.foundation.layout.size\n"
        "import androidx.compose.foundation.layout.width\n",
    ),
    (
        "import androidx.compose.material3.AlertDialog\n",
        "import androidx.compose.material3.AlertDialog\n"
        "import androidx.compose.material3.Icon\n",
    ),
    (
        "import androidx.compose.material3.Icon\n",
        "import androidx.compose.material3.Icon\n"
        "import androidx.compose.material3.IconButton\n",
    ),
    (
        "import androidx.compose.runtime.getValue\n",
        "import androidx.compose.runtime.getValue\n"
        "import androidx.compose.runtime.key\n",
    ),
    (
        "import androidx.compose.ui.draw.clip\n",
        "import androidx.compose.ui.draw.alpha\n"
        "import androidx.compose.ui.draw.clip\n",
    ),
    (
        "import kotlinx.serialization.Serializable\n",
        "import kotlinx.serialization.Serializable\n"
        "import mihon.icons.materialsymbols.MaterialSymbols\n",
    ),
    (
        "import mihon.icons.materialsymbols.MaterialSymbols\n",
        "import mihon.icons.materialsymbols.MaterialSymbols\n"
        "import mihon.icons.materialsymbols.rounded.Add\n",
    ),
    (
        "import mihon.icons.materialsymbols.rounded.Add\n",
        "import mihon.icons.materialsymbols.rounded.Add\n"
        "import mihon.icons.materialsymbols.rounded.DragHandle\n",
    ),
    (
        "import mihon.icons.materialsymbols.rounded.DragHandle\n",
        "import mihon.icons.materialsymbols.rounded.DragHandle\n"
        "import mihon.icons.materialsymbols.rounded.Refresh\n",
    ),
    (
        "import mihon.icons.materialsymbols.rounded.Refresh\n",
        "import mihon.icons.materialsymbols.rounded.Refresh\n"
        "import mihon.icons.materialsymbols.rounded.Remove\n",
    ),
    (
        "import mihon.icons.materialsymbols.rounded.Remove\n",
        "import mihon.icons.materialsymbols.rounded.Remove\n"
        "import sh.calvin.reorderable.ReorderableColumn\n",
    ),
]:
    editar(CONFIG, ancora, novo)

editar(
    CONFIG,
    """                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(MR.strings.ink_editar_input_conf),
""",
    """                    // INKVERSE pacote 350: editor da
                    // ordem dos botoes por fileira,
                    // igual ao editor do AniZen.
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(
                            MR.strings.ink_ordem_botoes_player,
                        ),
                    ) {
                        EditorBotoesPlayer()
                    },
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(MR.strings.ink_editar_input_conf),
""",
)

config = raiz / CONFIG
texto = config.read_text(encoding="utf-8")
if "private fun EditorBotoesPlayer" not in texto:
    config.write_text(
        texto.rstrip() + "\n" + EDITOR,
        encoding="utf-8",
    )

# 5) Textos novos nos tres idiomas.
TEXTOS = {
    "base": [
        ("ink_ordem_botoes_player", "Player button order"),
        (
            "ink_ordem_botoes_player_ajuda",
            "Drag by the handle to reorder. Tap minus to remove from the row and plus to add. "
            "A button that is in the other row stays faded: remove it there first. "
            "HQ and Cast also depend on their switches above.",
        ),
        ("ink_botoes_topo_player", "Top row"),
        ("ink_botoes_baixo_player", "Bottom row"),
        ("ink_botoes_disponiveis", "Available buttons"),
        ("ink_nenhum_botao_fileira", "No button in this row"),
        ("ink_restaurar_padrao_botoes", "Restore default order"),
        ("ink_botao_velocidade", "Speed"),
        ("ink_botao_hq", "HQ (server and quality)"),
        ("ink_botao_transmitir", "Cast"),
    ],
    "pt-rBR": [
        ("ink_ordem_botoes_player", "Ordem dos botões do player"),
        (
            "ink_ordem_botoes_player_ajuda",
            "Arraste pela alça pra reordenar. Toque no menos pra tirar da fileira e no mais pra adicionar. "
            "Botão que está na outra fileira fica apagado: tire de lá primeiro. "
            "HQ e Transmitir também dependem dos interruptores acima.",
        ),
        ("ink_botoes_topo_player", "Fileira de cima"),
        ("ink_botoes_baixo_player", "Fileira de baixo"),
        ("ink_botoes_disponiveis", "Botões disponíveis"),
        ("ink_nenhum_botao_fileira", "Nenhum botão nesta fileira"),
        ("ink_restaurar_padrao_botoes", "Restaurar ordem padrão"),
        ("ink_botao_velocidade", "Velocidade"),
        ("ink_botao_hq", "HQ (servidor e qualidade)"),
        ("ink_botao_transmitir", "Transmitir"),
    ],
    "pt": [
        ("ink_ordem_botoes_player", "Ordem dos botões do player"),
        (
            "ink_ordem_botoes_player_ajuda",
            "Arraste pela alça para reordenar. Toque no menos para tirar da fileira e no mais para adicionar. "
            "Botão que está na outra fileira fica apagado: tire de lá primeiro. "
            "HQ e Transmitir também dependem dos interruptores acima.",
        ),
        ("ink_botoes_topo_player", "Fileira de cima"),
        ("ink_botoes_baixo_player", "Fileira de baixo"),
        ("ink_botoes_disponiveis", "Botões disponíveis"),
        ("ink_nenhum_botao_fileira", "Nenhum botão nesta fileira"),
        ("ink_restaurar_padrao_botoes", "Restaurar ordem padrão"),
        ("ink_botao_velocidade", "Velocidade"),
        ("ink_botao_hq", "HQ (servidor e qualidade)"),
        ("ink_botao_transmitir", "Transmitir"),
    ],
}
ANCORAS_TEXTO = {
    "base": '    <string name="ink_botao_transmitir_sub">Shows the cast to TV button at the top</string>\n',
    "pt-rBR": '    <string name="ink_botao_transmitir_sub">Mostra o botão de transmitir pra TV no topo</string>\n',
    "pt": '    <string name="ink_botao_transmitir_sub">Mostra o botão de transmitir para a TV no topo</string>\n',
}
for idioma, textos in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    ancora = ANCORAS_TEXTO[idioma]
    for nome, valor in textos:
        linha = (
            '    <string name="' + nome + '">' + valor + "</string>\n"
        )
        editar(caminho, ancora, ancora + linha)
        ancora = linha

# 6) Documento da fatia.
doc = raiz / "docs/architecture/INKVERSE-BOTOES-PLAYER-REGIAO-350.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 350 - Botoes do player por regiao\n"
        "\n"
        "Proximo dele de 2027-01-02, continuando a fila\n"
        "registrada do AniZen (339): reordenar os\n"
        "botoes do player por regiao, igual ao editor\n"
        "dele. AniZen conferido no repositorio\n"
        "(Apache 2.0, credito): regioes topo direito,\n"
        "baixo esquerdo, baixo direito e retrato,\n"
        "ordem guardada por regiao em lista separada\n"
        "por virgula, arrastar pra reordenar, tocar no\n"
        "menos tira, paleta de disponiveis adiciona,\n"
        "botao em outra regiao apagado e restaurar\n"
        "apagando a preferencia.\n"
        "\n"
        "Aqui ja existia e nao foi refeito: botoes\n"
        "extras ligaveis em Mais opcoes e HQ e\n"
        "Transmitir do topo ligaveis (347).\n"
        "\n"
        "Entrou: editor em Configuracoes do Player,\n"
        "no grupo de botoes customizados e layout,\n"
        "com as duas fileiras reais do player (cima:\n"
        "Transmitir e HQ; baixo: Velocidade,\n"
        "Bloquear, Episodios, Audio e legendas,\n"
        "Proximo e Mais opcoes). Arrastar pela alca\n"
        "reordena, menos tira da fileira, paleta\n"
        "adiciona, botao na outra fileira fica\n"
        "apagado e restaurar volta ao padrao. O\n"
        "padrao e exatamente a ordem e o lugar de\n"
        "antes: quem nao mexer nao ve mudanca.\n"
        "Episodios/Proximo sem o que mostrar e HQ e\n"
        "Transmitir com o interruptor desligado\n"
        "continuam sem aparecer. Textos novos nos\n"
        "tres idiomas.\n"
        "\n"
        "Fila do AniZen que ainda falta: estilos de\n"
        "container por aba e vidro fosco;\n"
        "estatisticas de habito, exportar\n"
        "diagnostico e distribuicao de notas. Fora:\n"
        "cor pela capa, IA, sync retirado e Discord\n"
        "sem conta no app.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 350" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 350\n"
        "- Player: reordenar os botoes por regiao,\n"
        "  igual ao editor do AniZen, proximo dele\n"
        "  de 2027-01-02 continuando a fila\n"
        "  registrada do AniZen (339). AniZen\n"
        "  conferido (Apache 2.0, credito): regioes\n"
        "  com ordem guardada por regiao, arrastar\n"
        "  pra reordenar, menos tira, paleta\n"
        "  adiciona, botao em outra regiao apagado\n"
        "  e restaurar ao padrao. Aqui as regioes\n"
        "  sao as duas fileiras reais do player,\n"
        "  cima e baixo, com padrao exatamente\n"
        "  igual ao de antes. Editor nas\n"
        "  Configuracoes do Player, no grupo de\n"
        "  botoes customizados e layout. Textos\n"
        "  novos nos tres idiomas.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Agora dá pra arrastar os botões do player"
if guarda not in texto:
    item = (
        "- " + guarda + " pra ordem que você quiser, em "
        "Configurações do Player, na ordem dos botões: "
        "arraste pela alça, tire da fileira de cima ou "
        "de baixo, adicione de volta pela lista de "
        "disponíveis ou restaure a ordem padrão. Quem "
        "não mexer continua com os botões do mesmo "
        "jeito de antes.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "You can now drag the player buttons" not in texto:
    item = (
        "- You can now drag the player buttons into the "
        "order you want, in Player Settings, under "
        "player button order: drag by the handle, "
        "remove from the top or bottom row, add back "
        "from the available list, or restore the "
        "default order. If you change nothing, the "
        "buttons stay exactly as before.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 350 aplicado.")
