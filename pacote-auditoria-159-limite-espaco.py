# Pacote 159 - item 38 do PDF de sugestoes: limite de
# espaco dos downloads de anime com aviso.
#
# Sobre o main com 11-158, sem desfazer nada. Opcao nova
# "Limite de espaco dos downloads" em Mais -> Downloads
# de anime, SEM LIMITE por padrao (0 GB), com limite
# configuravel em GB (toque avanca: 1, 2, 5, 10, 20, 50,
# 100). Ao atingir ou passar do limite, avisa na tela de
# Downloads e ao enfileirar, e os novos downloads ficam
# "Aguardando espaco" sem baixar ate liberar espaco -
# nada e apagado sozinho; o caminho oferecido e o que ja
# existe (apagar ja assistidos, pacote 80, e espaco por
# anime, pacote 79). Download em andamento pausa no
# limite e retoma de onde parou. Wi-Fi, janela da
# madrugada (158) e demais limites continuam valendo.
# Textos novos como recurso de idioma (pacote 75). Nao
# altera .github/workflows/.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
MOTOR = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDownloads.kt"
)
TELA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDownloadsScreen.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDetailsScreen.kt"
)

STRINGS_EN = (
    '    <string name="ink_limite_espaco_downloads">'
    "Download storage limit</string>\n"
    '    <string name="ink_sem_limite_espaco_toque">'
    "No limit. Tap to set a limit in GB</string>\n"
    '    <string name="ink_limite_espaco_atingido_aviso">'
    "Storage limit reached: new downloads wait until "
    "you free up space. Nothing is deleted on its own; "
    "delete watched episodes below or by anime</string>\n"
)

STRINGS_PT = (
    '    <string name="ink_limite_espaco_downloads">'
    "Limite de espaço dos downloads</string>\n"
    '    <string name="ink_sem_limite_espaco_toque">'
    "Sem limite. Toque pra limitar em GB</string>\n"
    '    <string name="ink_limite_espaco_atingido_aviso">'
    "Limite de espaço atingido: os novos downloads "
    "aguardam até liberar espaço. Nada é apagado "
    "sozinho; apague os já assistidos abaixo ou por "
    "anime</string>\n"
)

EDICOES = [
    # ---- Motor: estado novo ----
    (
        MOTOR,
        """    AGUARDANDO_HORARIO,
    CONCLUIDO,
""",
        """    AGUARDANDO_HORARIO,

    // INKVERSE pacote 159 (item 38 do PDF): limite de
    // espaco dos downloads atingido; novos downloads
    // aguardam ate liberar espaco, sem apagar nada
    // sozinho.
    AGUARDANDO_ESPACO,
    CONCLUIDO,
""",
    ),
    # ---- Motor: cache da medicao do limite ----
    (
        MOTOR,
        """    private var ultimoSalvamentoMs = 0L
""",
        """    private var ultimoSalvamentoMs = 0L

    // INKVERSE pacote 159: medicao do limite de espaco
    // em cache curto, pra nao varrer a pasta de
    // downloads a cada pedaco baixado.
    @Volatile
    private var cacheLimiteEspacoMs = 0L

    @Volatile
    private var cacheLimiteEspacoAtingido = false
""",
    ),
    # ---- Motor: duplicado aguardando espaco ja esta na fila ----
    (
        MOTOR,
        """                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    -> return "Este episódio já está na fila de downloads."
""",
        """                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    -> return "Este episódio já está na fila de downloads."
""",
    ),
    # ---- Motor: aviso ao enfileirar com limite atingido ----
    (
        MOTOR,
        """        agendar(app)
        return null
    }

    fun pausar(context: Context, id: String) {
""",
        """        agendar(app)
        // INKVERSE pacote 159: entrou na fila, mas avisa
        // na hora que o limite de espaco foi atingido e
        // ele so baixa quando liberar espaco.
        if (estadoInicial ==
            EstadoDownloadAnime.AGUARDANDO_ESPACO
        ) {
            return "Entrou na fila, mas o limite de espaço " +
                "dos downloads foi atingido. Ele só baixa " +
                "quando liberar espaço em Mais, Downloads " +
                "de anime."
        }
        return null
    }

    fun pausar(context: Context, id: String) {
""",
    ),
    # ---- Motor: pausar aguardando espaco ----
    (
        MOTOR,
        """                EstadoDownloadAnime.AGUARDANDO_WIFI,
                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                -> atualizarLocked(app, id, salvar = true) {
                    it.copy(estado = EstadoDownloadAnime.PAUSADO)
                }
""",
        """                EstadoDownloadAnime.AGUARDANDO_WIFI,
                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                EstadoDownloadAnime.AGUARDANDO_ESPACO,
                -> atualizarLocked(app, id, salvar = true) {
                    it.copy(estado = EstadoDownloadAnime.PAUSADO)
                }
""",
    ),
    # ---- Motor: retomar aguardando espaco ----
    (
        MOTOR,
        """                EstadoDownloadAnime.AGUARDANDO_WIFI,
                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                -> atualizarLocked(app, id, salvar = true) {
                    it.copy(estado = estadoAoEnfileirar(app), erro = null)
                }
""",
        """                EstadoDownloadAnime.AGUARDANDO_WIFI,
                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                EstadoDownloadAnime.AGUARDANDO_ESPACO,
                -> atualizarLocked(app, id, salvar = true) {
                    it.copy(estado = estadoAoEnfileirar(app), erro = null)
                }
""",
    ),
    # ---- Motor: desligar Wi-Fi respeita o limite ----
    (
        MOTOR,
        """                    !valor &&
                        item.estado == EstadoDownloadAnime.AGUARDANDO_WIFI ->
                        EstadoDownloadAnime.NA_FILA
""",
        """                    !valor &&
                        item.estado == EstadoDownloadAnime.AGUARDANDO_WIFI ->
                        estadoAoEnfileirar(app)
""",
    ),
    # ---- Motor: automatico nao resolve servidor no limite ----
    (
        MOTOR,
        """    fun podeBaixarAutomaticoAgora(context: Context): Boolean {
        return !somenteWifi(context) || emWifiOuCabo(context)
    }
""",
        """    fun podeBaixarAutomaticoAgora(context: Context): Boolean {
        // INKVERSE pacote 159: com o limite de espaco
        // atingido, o automatico tambem nao resolve
        // servidor nem enfileira.
        return (!somenteWifi(context) ||
            emWifiOuCabo(context)) &&
            !limiteEspacoAtingido(context)
    }
""",
    ),
    # ---- Motor: limite de espaco (item 38) ----
    (
        MOTOR,
        """    // Chamado quando o episódio é marcado assistido: só apaga se a
""",
        """    // INKVERSE pacote 159 (item 38 do PDF): limite de
    // espaco dos downloads em GB. Nasce sem limite
    // (0); com limite, ao atingir ou passar dele os
    // novos downloads aguardam ate liberar espaco e
    // nada e apagado sozinho.
    fun limiteEspacoGb(context: Context): Int {
        return prefs(context).getInt("limite_espaco_gb", 0)
            .takeIf {
                it in setOf(0, 1, 2, 5, 10, 20, 50, 100)
            } ?: 0
    }

    fun definirLimiteEspacoGb(context: Context, valor: Int) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putInt("limite_espaco_gb", valor)
            .apply()
        invalidarCacheLimiteEspaco()
        // Fora da thread da tela: medir o espaco varre
        // a pasta de downloads.
        Thread { reaplicarLimiteEspaco(app) }.start()
    }

    fun limiteEspacoBytes(context: Context): Long {
        return limiteEspacoGb(context).toLong() *
            1024L * 1024L * 1024L
    }

    fun limiteEspacoAtingido(context: Context): Boolean {
        val limite = limiteEspacoBytes(context)
        if (limite <= 0L) return false
        val agora = System.currentTimeMillis()
        if (agora - cacheLimiteEspacoMs < 10_000L) {
            return cacheLimiteEspacoAtingido
        }
        val atingido = espacoUsadoBytes(context) >= limite
        cacheLimiteEspacoMs = agora
        cacheLimiteEspacoAtingido = atingido
        return atingido
    }

    private fun invalidarCacheLimiteEspaco() {
        cacheLimiteEspacoMs = 0L
    }

    // Mudou o limite, apagou download ou abriu a tela:
    // recoloca cada pendente no estado certo na hora,
    // sem perder fila nem parcial, e reagenda o worker.
    fun reaplicarLimiteEspaco(context: Context) {
        val app = context.applicationContext
        inicializar(app)
        val atingido = limiteEspacoAtingido(app)
        var interromperAtual = false
        synchronized(trava) {
            registros = registros.map { registro ->
                val item = registro.item
                val novoEstado = when {
                    atingido &&
                        item.estado ==
                        EstadoDownloadAnime.NA_FILA ->
                        EstadoDownloadAnime.AGUARDANDO_ESPACO
                    atingido &&
                        item.estado ==
                        EstadoDownloadAnime.BAIXANDO -> {
                        interromperAtual = item.id == idBaixando
                        EstadoDownloadAnime.AGUARDANDO_ESPACO
                    }
                    !atingido &&
                        item.estado ==
                        EstadoDownloadAnime.AGUARDANDO_ESPACO ->
                        estadoAoEnfileirar(app)
                    else -> item.estado
                }
                if (novoEstado == item.estado) {
                    registro
                } else {
                    registro.copy(
                        item = item.copy(estado = novoEstado),
                    )
                }
            }
            publicarLocked()
            salvarLocked(app)
        }
        if (interromperAtual) chamadaAtual?.cancel()
        agendar(app)
    }

    // Chamado quando o episódio é marcado assistido: só apaga se a
""",
    ),
    # ---- Motor: worker para no limite ----
    (
        MOTOR,
        """                    baixarUm(app, proximo)
""",
        """                    // INKVERSE pacote 159: limite de
                    // espaco atingido pausa a fila sem
                    // apagar nada; liberar espaco
                    // recoloca quem aguardava na fila.
                    reaplicarLimiteEspaco(app)
                    if (limiteEspacoAtingido(app)) {
                        break
                    }
                    baixarUm(app, proximo)
""",
    ),
    # ---- Motor: notificacao some so aguardando espaco ----
    (
        MOTOR,
        """            val baixandoOuNaFila = restantes.any {
                it.item.estado != EstadoDownloadAnime.AGUARDANDO_WIFI &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_HORARIO
            }
""",
        """            val baixandoOuNaFila = restantes.any {
                it.item.estado != EstadoDownloadAnime.AGUARDANDO_WIFI &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_HORARIO &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_ESPACO
            }
""",
    ),
    # ---- Motor: parar no meio ao atingir o limite ----
    (
        MOTOR,
        """        if (!dentroDaJanela(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    )
                }
            }
            throw ParadaDownloadException()
        }
    }
""",
        """        if (!dentroDaJanela(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    )
                }
            }
            throw ParadaDownloadException()
        }
        // INKVERSE pacote 159: limite de espaco atingido
        // no meio do download; aguarda liberar espaco
        // sem perder o parcial e sem apagar nada sozinho.
        if (limiteEspacoAtingido(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    )
                }
            }
            throw ParadaDownloadException()
        }
    }
""",
    ),
    # ---- Motor: aguardando espaco nao agenda sozinho ----
    (
        MOTOR,
        """        val temPendente = synchronized(trava) {
            registros.any { pendente(it.item) }
        }
        if (!temPendente) return
""",
        """        // INKVERSE pacote 159: quem so aguarda espaco
        // nao agenda o worker sozinho - nada muda ate
        // liberar espaco ou mudar o limite, e os dois
        // reagendam na hora.
        val temPendente = synchronized(trava) {
            registros.any {
                pendente(it.item) &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_ESPACO
            }
        }
        if (!temPendente) return
""",
    ),
    # ---- Motor: apagar libera a fila aguardando ----
    (
        MOTOR,
        """        } else {
            val pasta = pastaItem(app, id)
            Thread { pasta.deleteRecursively() }.start()
        }
""",
        """        } else {
            val pasta = pastaItem(app, id)
            Thread {
                pasta.deleteRecursively()
                // INKVERSE pacote 159: liberou espaco,
                // quem aguardava volta pra fila.
                invalidarCacheLimiteEspaco()
                reaplicarLimiteEspaco(app)
            }.start()
        }
""",
    ),
    # ---- Motor: estado ao enfileirar e pendente ----
    (
        MOTOR,
        """    private fun estadoAoEnfileirar(context: Context): EstadoDownloadAnime {
        return when {
            !dentroDaJanela(context) ->
                EstadoDownloadAnime.AGUARDANDO_HORARIO
""",
        """    private fun estadoAoEnfileirar(context: Context): EstadoDownloadAnime {
        return when {
            limiteEspacoAtingido(context) ->
                EstadoDownloadAnime.AGUARDANDO_ESPACO
            !dentroDaJanela(context) ->
                EstadoDownloadAnime.AGUARDANDO_HORARIO
""",
    ),
    (
        MOTOR,
        """            item.estado == EstadoDownloadAnime.AGUARDANDO_WIFI ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_HORARIO
""",
        """            item.estado == EstadoDownloadAnime.AGUARDANDO_WIFI ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_HORARIO ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_ESPACO
""",
    ),
    # ---- Tela: estado do limite ----
    (
        TELA,
        """    var limiteKbps by remember { mutableIntStateOf(0) }
""",
        """    var limiteKbps by remember { mutableIntStateOf(0) }
    var limiteEspacoGb by remember { mutableIntStateOf(0) }
""",
    ),
    (
        TELA,
        """        limiteKbps = runCatching {
            AnimeDownloads.limiteVelocidadeKbps(context)
        }.getOrDefault(0)
    }
""",
        """        limiteKbps = runCatching {
            AnimeDownloads.limiteVelocidadeKbps(context)
        }.getOrDefault(0)
        limiteEspacoGb = runCatching {
            AnimeDownloads.limiteEspacoGb(context)
        }.getOrDefault(0)
        // INKVERSE pacote 159: abrir a tela recoloca a
        // fila no estado certo do limite de espaco.
        runCatching {
            withContext(Dispatchers.IO) {
                AnimeDownloads.reaplicarLimiteEspaco(context)
            }
        }
    }
""",
    ),
    # ---- Tela: linha do limite e aviso ----
    (
        TELA,
        """            // INKVERSE pacote 80: apagar de uma vez os
""",
        """            // INKVERSE pacote 159 (item 38 do PDF):
            // limite de espaco dos downloads em GB,
            // toque avanca igual ao limite de velocidade.
            // Sem limite por padrao; atingido, avisa aqui
            // e os novos downloads aguardam espaco.
            val limiteEspacoBytes = limiteEspacoGb.toLong() *
                1024L * 1024L * 1024L
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        val opcoes = listOf(
                            0, 1, 2, 5, 10, 20, 50, 100,
                        )
                        val proximo = opcoes[
                            (opcoes.indexOf(limiteEspacoGb) + 1) %
                                opcoes.size,
                        ]
                        limiteEspacoGb = proximo
                        AnimeDownloads.definirLimiteEspacoGb(
                            context,
                            proximo,
                        )
                    }
                    .padding(vertical = 4.dp),
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = stringResource(
                            MR.strings
                                .ink_limite_espaco_downloads,
                        ),
                        style = MaterialTheme.typography.bodyLarge,
                    )
                    Text(
                        text = if (limiteEspacoGb == 0) {
                            stringResource(
                                MR.strings
                                    .ink_sem_limite_espaco_toque,
                            )
                        } else {
                            "Até " + limiteEspacoGb +
                                " GB. Toque pra mudar"
                        },
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
            }
            if (limiteEspacoGb > 0 &&
                espacoUsado >= limiteEspacoBytes
            ) {
                Text(
                    text = stringResource(
                        MR.strings
                            .ink_limite_espaco_atingido_aviso,
                    ) + " (" +
                        formatarBytesDownload(espacoUsado) +
                        " de " +
                        formatarBytesDownload(
                            limiteEspacoBytes,
                        ) + ")",
                    style = MaterialTheme.typography.bodySmall,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.error,
                    modifier = Modifier.padding(vertical = 4.dp),
                )
            }
            // INKVERSE pacote 80: apagar de uma vez os
""",
    ),
    # ---- Tela: acoes, grupo e rotulo do estado novo ----
    (
        TELA,
        """                    EstadoDownloadAnime.AGUARDANDO_WIFI,
                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    -> {
""",
        """                    EstadoDownloadAnime.AGUARDANDO_WIFI,
                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    -> {
""",
    ),
    (
        TELA,
        """        EstadoDownloadAnime.AGUARDANDO_HORARIO to "Aguardando o horário",
""",
        """        EstadoDownloadAnime.AGUARDANDO_HORARIO to "Aguardando o horário",
        EstadoDownloadAnime.AGUARDANDO_ESPACO to "Aguardando espaço",
""",
    ),
    (
        TELA,
        """        EstadoDownloadAnime.AGUARDANDO_HORARIO -> "Aguardando o horário"
""",
        """        EstadoDownloadAnime.AGUARDANDO_HORARIO -> "Aguardando o horário"
        EstadoDownloadAnime.AGUARDANDO_ESPACO -> "Aguardando espaço"
""",
    ),
    # ---- Detalhes: rotulo e icone do estado novo ----
    (
        DETALHES,
        """        EstadoDownloadAnime.AGUARDANDO_HORARIO -> "Aguardando o horário"
""",
        """        EstadoDownloadAnime.AGUARDANDO_HORARIO -> "Aguardando o horário"
        EstadoDownloadAnime.AGUARDANDO_ESPACO -> "Aguardando espaço"
""",
    ),
    (
        DETALHES,
        """            EstadoDownloadAnime.AGUARDANDO_HORARIO -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = "Aguardando o horário pra baixar",
                tint = MaterialTheme.colorScheme.tertiary,
            )
""",
        """            EstadoDownloadAnime.AGUARDANDO_HORARIO -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = "Aguardando o horário pra baixar",
                tint = MaterialTheme.colorScheme.tertiary,
            )
            EstadoDownloadAnime.AGUARDANDO_ESPACO -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = "Aguardando espaço pra baixar",
                tint = MaterialTheme.colorScheme.tertiary,
            )
""",
    ),
    # ---- Textos novos nos tres idiomas ----
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '    <string name="ink_janela_termina">'
        "Window ends at</string>\n",
        '    <string name="ink_janela_termina">'
        "Window ends at</string>\n" + STRINGS_EN,
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        '    <string name="ink_janela_termina">'
        "A janela termina às</string>\n",
        '    <string name="ink_janela_termina">'
        "A janela termina às</string>\n" + STRINGS_PT,
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '    <string name="ink_janela_termina">'
        "A janela termina às</string>\n",
        '    <string name="ink_janela_termina">'
        "A janela termina às</string>\n" + STRINGS_PT,
    ),
]

CHANGELOG = """
## INKVERSE pacote 159 — limite de espaço dos downloads (item 38 do PDF)

- Nova opção "Limite de espaço dos downloads" em Mais -> Downloads de anime, sem limite por padrão, com limite configurável em GB (toque pra mudar: 1, 2, 5, 10, 20, 50 ou 100 GB). Ao atingir ou passar do limite, a tela de Downloads avisa com o usado e o limite, enfileirar avisa na hora, e os novos downloads ficam "Aguardando espaço" sem baixar até liberar espaço — nada é apagado sozinho; o caminho é apagar os já assistidos ou por anime, que já existia. Download em andamento pausa no limite e continua de onde parou quando liberar. O "baixar só no Wi-Fi", a janela da madrugada e os demais limites continuam valendo.
"""


def main() -> int:
    # Confere tudo antes de escrever: ancora faltando ou
    # repetida e pacote anterior faltando abortam sem
    # tocar em nada.
    changelog = RAIZ / "CHANGELOG.md"
    if not changelog.exists():
        print("ERRO: CHANGELOG.md nao encontrado")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 159" not in texto_changelog and (
        "pacote 158" not in texto_changelog
    ):
        print(
            "ERRO: pacote 158 ainda nao aplicado; "
            "suba o 159 depois dele"
        )
        return 1

    finais = {}
    por_arquivo = {}
    for caminho, antigo, novo_texto in EDICOES:
        por_arquivo.setdefault(caminho, []).append(
            (antigo, novo_texto),
        )
    for caminho, lista in por_arquivo.items():
        arquivo = RAIZ / caminho
        if not arquivo.exists():
            print(f"ERRO: arquivo nao encontrado: {caminho}")
            return 1
        texto = arquivo.read_text(encoding="utf-8")
        mudou = False
        for antigo, novo_texto in lista:
            if novo_texto in texto:
                print(f"ja aplicado: {caminho}")
                continue
            if texto.count(antigo) != 1:
                print(
                    f"ERRO: ancora aparece "
                    f"{texto.count(antigo)}x em {caminho}: "
                    f"{antigo[:60]!r}"
                )
                return 1
            texto = texto.replace(antigo, novo_texto, 1)
            mudou = True
        if mudou:
            finais[arquivo] = texto

    if "pacote 159" in texto_changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        finais[changelog] = (
            texto_changelog.rstrip("\n") + "\n" + CHANGELOG
        )

    for arquivo, conteudo in finais.items():
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(conteudo, encoding="utf-8")
        print(f"aplicado: {arquivo.relative_to(RAIZ)}")

    print(
        "Pacote 159 pronto: limite de espaco dos "
        "downloads (item 38 do PDF)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
