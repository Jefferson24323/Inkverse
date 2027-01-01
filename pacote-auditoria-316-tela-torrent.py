# Pacote 316 - tela Torrent completa, primeira
# fatia da fila registrada no pacote 298 (prints
# de outro app de 2027-01-01 15:32; ele escolheu
# em 2027-01-01 20:16: "Continua com a fila
# registrada"). Entra no grupo Torrent que ja
# existe em Configuracoes -> Player: ligar/
# desligar o motor, porta e proxy, junto dos
# trackers extras que ja estavam la.
#
# Conferido antes o que o motor embutido aceita,
# na biblioteca real dele (torrentserver-aniyomi
# c18f58e51b, a mesma do app): a API tem
# startTorrentServer, stopTorrentServer e
# addTrackers, e os ajustes do motor tem os
# campos PeersListenPort e ProxyURL. Proxy
# separado pra tracker e pra peers o motor nao
# tem: e um endereco so, valendo pra tudo.
# Entao o modo de proxy entra como Nenhum ou
# Completo, sem botao morto fingindo separar;
# Tracker/Peers separados ficam registrados na
# fila, atras de suporte do motor.
#
# Padroes = comportamento de hoje: motor ligado,
# porta automatica (0), proxy nenhum. Campo que
# a versao do motor nao conhece nao e escrito.
# Porta/proxy novos valem quando o motor estiver
# sem torrent tocando, sem derrubar o episodio.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 315" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 315 ainda nao aplicado; abortando sem escrever.")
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


PREFS = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerPreferencias.kt"
TELA = "app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsPlayerScreen.kt"
MOTOR = "core/common/src/main/kotlin/eu/kanade/tachiyomi/torrentServer/TorrentServerApi.kt"
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"

# 1) Preferencias do torrent, no mesmo arquivo
#    que o motor ja le (trackers extras).
editar(
    PREFS,
    """    fun prefInputConf(context: Context): Preference<String> {
        return prefTexto(context, "input_conf", "")
    }
""",
    """    fun prefInputConf(context: Context): Preference<String> {
        return prefTexto(context, "input_conf", "")
    }

    // INKVERSE pacote 316: tela Torrent. Padroes
    // sao o comportamento de hoje: motor ligado,
    // porta automatica e nenhum proxy. O motor le
    // estas chaves direto, igual aos trackers.
    fun prefTorrentMotorLigado(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "torrent_motor_ligado",
            true,
        )
    }

    fun prefTorrentProxyModo(
        context: Context,
    ): Preference<String> {
        return prefTexto(context, "torrent_proxy_modo", "nenhum")
    }

    // Porta vazia = automatica. Numero fora da
    // faixa nao grava e a tela mostra o motivo.
    fun salvarTorrentPorta(
        context: Context,
        texto: String,
    ): String? {
        val limpo = texto.trim()
        if (limpo.isEmpty()) {
            prefs(context).edit()
                .putString("torrent_porta", "")
                .apply()
            return null
        }
        val porta = limpo.toIntOrNull()
        if (porta == null || porta !in 1024..65535) {
            return "Porta invalida: use um numero " +
                "entre 1024 e 65535, ou deixe vazio " +
                "pra automatica."
        }
        prefs(context).edit()
            .putString("torrent_porta", porta.toString())
            .apply()
        return null
    }

    // Endereco do proxy: socks5:// ou http(s)://
    // com servidor e porta. Vazio apaga. Usuario
    // e senha, se houver, ficam so no aparelho.
    fun salvarTorrentProxy(
        context: Context,
        texto: String,
    ): String? {
        val limpo = texto.trim()
        if (limpo.isEmpty()) {
            prefs(context).edit()
                .putString("torrent_proxy_endereco", "")
                .apply()
            return null
        }
        val valido = Regex(
            "^(socks5|https?)://[^\\\\s/:@]+(:[^\\\\s/@]+)?@" +
                "[^\\\\s/:]+:[0-9]{1,5}$|" +
                "^(socks5|https?)://[^\\\\s/:]+:[0-9]{1,5}$",
        ).matches(limpo)
        if (!valido) {
            return "Endereco de proxy invalido: use " +
                "socks5://servidor:porta ou " +
                "http://servidor:porta, ou deixe " +
                "vazio pra nenhum."
        }
        prefs(context).edit()
            .putString("torrent_proxy_endereco", limpo)
            .apply()
        return null
    }
""",
)

# 2) Grupo Torrent ganha motor, porta e proxy,
#    antes dos trackers extras que ja estavam.
editar(
    TELA,
    """            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_torrent),
                preferenceItems = listOf(
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(MR.strings.ink_trackers_extras_do_torrent),
                    ) {
""",
    """            Preference.PreferenceGroup(
                title = stringResource(MR.strings.ink_torrent),
                preferenceItems = listOf(
                    // INKVERSE pacote 316: tela Torrent
                    // completa no grupo que ja existia.
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefTorrentMotorLigado(context),
                        title = stringResource(
                            MR.strings.ink_torrent_motor,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_torrent_motor_resumo,
                        ),
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(
                            MR.strings.ink_torrent_porta,
                        ),
                    ) {
                        EditorTorrentTexto(
                            titulo = stringResource(
                                MR.strings.ink_torrent_porta,
                            ),
                            chave = "torrent_porta",
                            ajuda = stringResource(
                                MR.strings.ink_torrent_porta_ajuda,
                            ),
                            mostrarValor = true,
                            salvar = { ctx, texto ->
                                PlayerPreferencias
                                    .salvarTorrentPorta(ctx, texto)
                            },
                        )
                    },
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefTorrentProxyModo(context),
                        entries = mapOf(
                            "nenhum" to stringResource(
                                MR.strings.ink_torrent_proxy_nenhum,
                            ),
                            "completo" to stringResource(
                                MR.strings.ink_torrent_proxy_completo,
                            ),
                        ),
                        title = stringResource(
                            MR.strings.ink_torrent_proxy,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_torrent_proxy_resumo,
                        ),
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(
                            MR.strings.ink_torrent_proxy_endereco,
                        ),
                    ) {
                        EditorTorrentTexto(
                            titulo = stringResource(
                                MR.strings
                                    .ink_torrent_proxy_endereco,
                            ),
                            chave = "torrent_proxy_endereco",
                            ajuda = stringResource(
                                MR.strings
                                    .ink_torrent_proxy_endereco_ajuda,
                            ),
                            mostrarValor = false,
                            salvar = { ctx, texto ->
                                PlayerPreferencias
                                    .salvarTorrentProxy(ctx, texto)
                            },
                        )
                    },
                    Preference.PreferenceItem.CustomPreference(
                        title = stringResource(MR.strings.ink_trackers_extras_do_torrent),
                    ) {
""",
)

# 3) Editor curto de uma linha (porta e proxy),
#    com o mesmo dialogo do editor de texto.
editar(
    TELA,
    """// INKVERSE (auditoria 47): editor de texto livre das
// configuracoes do player (palavras da legenda, trackers,
// input.conf). Salvar grava no mesmo lugar que o player le.
@Composable
private fun EditorTextoPlayer(
""",
    """// INKVERSE pacote 316: editor de uma linha da
// tela Torrent (porta e endereco do proxy).
// mostrarValor falso nao expoe o endereco, que
// pode ter usuario e senha, no resumo da lista.
@Composable
private fun EditorTorrentTexto(
    titulo: String,
    chave: String,
    ajuda: String,
    mostrarValor: Boolean,
    salvar: (Context, String) -> String?,
) {
    val context = LocalContext.current
    var atual by remember {
        mutableStateOf(PlayerPreferencias.textoLivre(context, chave))
    }
    var aberto by remember { mutableStateOf(false) }
    var texto by remember { mutableStateOf("") }
    var erro by remember { mutableStateOf<String?>(null) }
    TextPreferenceWidget(
        title = titulo,
        subtitle = when {
            atual.isBlank() -> stringResource(MR.strings.ink_vazio)
            mostrarValor -> atual
            else -> stringResource(
                MR.strings.ink_torrent_proxy_guardado,
            )
        },
        onPreferenceClick = {
            texto = atual
            erro = null
            aberto = true
        },
    )
    if (aberto) {
        AlertDialog(
            onDismissRequest = { aberto = false },
            title = { Text(text = titulo) },
            text = {
                Column {
                    OutlinedTextField(
                        value = texto,
                        onValueChange = {
                            texto = it
                            erro = null
                        },
                        modifier = Modifier.fillMaxWidth(),
                        singleLine = true,
                        isError = erro != null,
                        supportingText = erro?.let { mensagem ->
                            { Text(text = mensagem) }
                        },
                    )
                    Text(
                        text = ajuda,
                        style = MaterialTheme.typography.bodySmall,
                    )
                }
            },
            confirmButton = {
                Row {
                    TextButton(
                        onClick = {
                            texto = ""
                            erro = null
                        },
                    ) {
                        Text(text = stringResource(MR.strings.ink_limpar))
                    }
                    TextButton(
                        onClick = {
                            val problema = salvar(context, texto)
                            if (problema == null) {
                                atual = texto.trim()
                                aberto = false
                            } else {
                                erro = problema
                            }
                        },
                    ) {
                        Text(text = stringResource(MR.strings.ink_salvar))
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = { aberto = false }) {
                    Text(text = stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
}

// INKVERSE (auditoria 47): editor de texto livre das
// configuracoes do player (palavras da legenda, trackers,
// input.conf). Salvar grava no mesmo lugar que o player le.
@Composable
private fun EditorTextoPlayer(
""",
)

# Context ja e usado na tela? Import se faltar.
tela_texto = (raiz / TELA).read_text(encoding="utf-8")
if "import android.content.Context\n" not in tela_texto:
    editar(
        TELA,
        "import androidx.compose.foundation.background\n",
        "import android.content.Context\n"
        "import androidx.compose.foundation.background\n",
    )

# 4) Motor: le as escolhas, desliga de verdade
#    e reaplica porta/proxy sem derrubar torrent.
editar(
    MOTOR,
    """    @Volatile
    private var envioAplicado = -1
""",
    """    @Volatile
    private var envioAplicado = -1

    // INKVERSE pacote 316: assinatura dos ajustes
    // que o usuario escolheu na tela Torrent
    // (envio, porta e proxy). Mudou a assinatura
    // e o motor esta sem torrent, reaplica.
    @Volatile
    private var assinaturaAplicada = ""

    private fun prefsTorrent() = contextoApp
        ?.getSharedPreferences("inkverse_player", 0)

    /** Motor ligado na tela Torrent (padrao: ligado). */
    fun motorLigado(): Boolean {
        return prefsTorrent()
            ?.getBoolean("torrent_motor_ligado", true)
            ?: true
    }

    private fun portaTorrent(): Int {
        val porta = prefsTorrent()
            ?.getString("torrent_porta", "")
            ?.trim()
            ?.toIntOrNull()
        return if (porta != null && porta in 1024..65535) {
            porta
        } else {
            0
        }
    }

    // Proxy efetivo: so no modo Completo e com
    // endereco valido. O motor tem um ProxyURL
    // so, valendo pra tudo; nao separa tracker
    // de peers.
    private fun proxyTorrent(): String {
        val prefs = prefsTorrent() ?: return ""
        if (prefs.getString("torrent_proxy_modo", "nenhum") !=
            "completo"
        ) {
            return ""
        }
        val endereco = prefs
            .getString("torrent_proxy_endereco", "")
            .orEmpty()
            .trim()
        val valido = Regex(
            "^(socks5|https?)://[^\\\\s/:@]+(:[^\\\\s/@]+)?@" +
                "[^\\\\s/:]+:[0-9]{1,5}$|" +
                "^(socks5|https?)://[^\\\\s/:]+:[0-9]{1,5}$",
        ).matches(endereco)
        return if (valido) endereco else ""
    }
""",
)

editar(
    MOTOR,
    """    private fun aplicarAjustesRapidos() {
        val envio = limiteEnvioKb()
        if (ajustesRapidosAplicados &&
            (envio == envioAplicado || !semTorrentAtivo())
        ) {
            return
        }
""",
    """    private fun aplicarAjustesRapidos() {
        val envio = limiteEnvioKb()
        // INKVERSE pacote 316: porta e proxy da
        // tela Torrent entram na assinatura; mudar
        // qualquer um reaplica quando nao ha
        // torrent tocando, sem derrubar episodio.
        val assinatura = "$envio|${portaTorrent()}|" +
            proxyTorrent()
        if (ajustesRapidosAplicados &&
            (assinatura == assinaturaAplicada ||
                !semTorrentAtivo())
        ) {
            return
        }
""",
)

editar(
    MOTOR,
    """            novos["RetrackersMode"] = JsonPrimitive(1)
""",
    """            novos["RetrackersMode"] = JsonPrimitive(1)
            // INKVERSE pacote 316: porta e proxy da
            // tela Torrent, so nos campos que esta
            // versao do motor conhece. Porta 0 =
            // automatica, como era antes.
            if (sets.containsKey("PeersListenPort")) {
                novos["PeersListenPort"] =
                    JsonPrimitive(portaTorrent())
            }
            if (sets.containsKey("ProxyURL")) {
                novos["ProxyURL"] =
                    JsonPrimitive(proxyTorrent())
            }
""",
)

editar(
    MOTOR,
    """        if (aplicou) {
            ajustesRapidosAplicados = true
            envioAplicado = envio
        }
""",
    """        if (aplicou) {
            ajustesRapidosAplicados = true
            envioAplicado = envio
            assinaturaAplicada = assinatura
        }
""",
)

editar(
    MOTOR,
    """    @Synchronized
    fun garantirMotor(): Boolean {
        if (echo().isNotBlank()) {
""",
    """    @Synchronized
    fun garantirMotor(): Boolean {
        // INKVERSE pacote 316: motor desligado na
        // tela Torrent nao sobe; se ja estava no
        // ar sem torrent, para de verdade. Com
        // torrent tocando, nao derruba o episodio:
        // o desligar vale na proxima abertura.
        if (!motorLigado()) {
            if (echo().isNotBlank() && semTorrentAtivo()) {
                runCatching {
                    torrServer.TorrServer.stopTorrentServer()
                }
                ajustesRapidosAplicados = false
                assinaturaAplicada = ""
            }
            return false
        }
        if (echo().isNotBlank()) {
""",
)

# 5) Player diz o motivo quando o motor esta
#    desligado, em vez de culpar as fontes.
editar(
    PLAYER,
    """            } catch (e: Throwable) {
                preparando = null
                erroPlayer = "Não consegui conectar neste torrent. " +
                    "Ele pode estar sem fontes (peers) agora. " +
                    "Tente de novo mais tarde ou escolha outro servidor."
                return@LaunchedEffect
            }
""",
    """            } catch (e: Throwable) {
                preparando = null
                // INKVERSE pacote 316: motor desligado
                // na tela Torrent diz isso, em vez de
                // parecer torrent sem fontes.
                erroPlayer = if (!TorrentServerApi.motorLigado()) {
                    "O motor de torrent esta desligado. " +
                        "Ligue em Configuracoes, Player, " +
                        "Torrent, ou escolha outro servidor."
                } else {
                    "Não consegui conectar neste torrent. " +
                        "Ele pode estar sem fontes (peers) agora. " +
                        "Tente de novo mais tarde ou escolha outro servidor."
                }
                return@LaunchedEffect
            }
""",
)

# 6) Textos novos nos tres idiomas.
TEXTOS = {
    "i18n/src/commonMain/moko-resources/base/strings.xml": [
        ("ink_torrent_motor", "Torrent engine"),
        (
            "ink_torrent_motor_resumo",
            "Off, torrent episodes do not play and the engine stops. Other servers keep working.",
        ),
        ("ink_torrent_porta", "Torrent port"),
        (
            "ink_torrent_porta_ajuda",
            "Empty means automatic. A fixed port (1024 to 65535) helps when you opened it on the router. It applies when no torrent is playing.",
        ),
        ("ink_torrent_proxy", "Torrent proxy"),
        ("ink_torrent_proxy_nenhum", "None"),
        ("ink_torrent_proxy_completo", "Full (everything through the proxy)"),
        (
            "ink_torrent_proxy_resumo",
            "The engine has a single proxy address for everything; it does not separate trackers from peers.",
        ),
        ("ink_torrent_proxy_endereco", "Proxy address"),
        (
            "ink_torrent_proxy_endereco_ajuda",
            "socks5://server:port or http://server:port. Empty means none. It applies when no torrent is playing.",
        ),
        ("ink_torrent_proxy_guardado", "Address saved"),
        ("ink_salvar", "Save"),
    ],
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": [
        ("ink_torrent_motor", "Motor de torrent"),
        (
            "ink_torrent_motor_resumo",
            "Desligado, episódio de torrent não toca e o motor para. Os outros servidores continuam.",
        ),
        ("ink_torrent_porta", "Porta do torrent"),
        (
            "ink_torrent_porta_ajuda",
            "Vazio é automática. Porta fixa (1024 a 65535) ajuda quando você abriu ela no roteador. Vale quando nenhum torrent estiver tocando.",
        ),
        ("ink_torrent_proxy", "Proxy do torrent"),
        ("ink_torrent_proxy_nenhum", "Nenhum"),
        ("ink_torrent_proxy_completo", "Completo (tudo pelo proxy)"),
        (
            "ink_torrent_proxy_resumo",
            "O motor tem um endereço de proxy só pra tudo; ele não separa tracker de peers.",
        ),
        ("ink_torrent_proxy_endereco", "Endereço do proxy"),
        (
            "ink_torrent_proxy_endereco_ajuda",
            "socks5://servidor:porta ou http://servidor:porta. Vazio é nenhum. Vale quando nenhum torrent estiver tocando.",
        ),
        ("ink_torrent_proxy_guardado", "Endereço guardado"),
        ("ink_salvar", "Salvar"),
    ],
    "i18n/src/commonMain/moko-resources/pt/strings.xml": [
        ("ink_torrent_motor", "Motor de torrent"),
        (
            "ink_torrent_motor_resumo",
            "Desligado, episódio de torrent não toca e o motor para. Os outros servidores continuam.",
        ),
        ("ink_torrent_porta", "Porta do torrent"),
        (
            "ink_torrent_porta_ajuda",
            "Vazio é automática. Porta fixa (1024 a 65535) ajuda quando abriu a porta no router. Vale quando nenhum torrent estiver a tocar.",
        ),
        ("ink_torrent_proxy", "Proxy do torrent"),
        ("ink_torrent_proxy_nenhum", "Nenhum"),
        ("ink_torrent_proxy_completo", "Completo (tudo pelo proxy)"),
        (
            "ink_torrent_proxy_resumo",
            "O motor tem um endereço de proxy só para tudo; não separa tracker de peers.",
        ),
        ("ink_torrent_proxy_endereco", "Endereço do proxy"),
        (
            "ink_torrent_proxy_endereco_ajuda",
            "socks5://servidor:porta ou http://servidor:porta. Vazio é nenhum. Vale quando nenhum torrent estiver a tocar.",
        ),
        ("ink_torrent_proxy_guardado", "Endereço guardado"),
        ("ink_salvar", "Guardar"),
    ],
}
for caminho, textos in TEXTOS.items():
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    for nome, valor in textos:
        if f'name="{nome}"' in texto:
            continue
        ancora = '    <string name="ink_torrent">Torrent</string>\n'
        if texto.count(ancora) != 1:
            print(f"Ancora de texto nao unica em {caminho}")
            sys.exit(1)
        texto = texto.replace(
            ancora,
            ancora + f'    <string name="{nome}">{valor}</string>\n',
            1,
        )
    p.write_text(texto, encoding="utf-8")

# 7) Documento da fatia.
doc = raiz / "docs/architecture/INKVERSE-TORRENT-TELA-316.md"
doc.parent.mkdir(parents=True, exist_ok=True)
if not doc.exists():
    doc.write_text(
        "# INKVERSE - tela Torrent (pacote 316)\n"
        "\n"
        "Primeira fatia da fila registrada no pacote\n"
        "298 (prints de outro app de 2027-01-01\n"
        "15:32). Ele escolheu em 2027-01-01 20:16:\n"
        "\"Continua com a fila registrada\".\n"
        "\n"
        "O grupo Torrent que ja existia em\n"
        "Configuracoes -> Player (trackers extras,\n"
        "pacote 298) ganhou:\n"
        "\n"
        "- Motor de torrent ligado/desligado\n"
        "  (padrao ligado, como hoje). Desligado,\n"
        "  o motor nao sobe, para se estiver no ar\n"
        "  sem torrent, e o player diz o motivo em\n"
        "  vez de culpar as fontes. Com torrent\n"
        "  tocando, nao derruba o episodio.\n"
        "- Porta do torrent: vazia = automatica\n"
        "  (padrao de hoje); fixa entre 1024 e\n"
        "  65535, validada na tela.\n"
        "- Proxy do torrent: Nenhum (padrao) ou\n"
        "  Completo, com endereco socks5:// ou\n"
        "  http(s):// servidor:porta, validado e\n"
        "  guardado so no aparelho.\n"
        "\n"
        "Conferido na biblioteca real do motor\n"
        "(torrentserver-aniyomi c18f58e51b): a API\n"
        "tem startTorrentServer, stopTorrentServer\n"
        "e addTrackers, e os ajustes tem\n"
        "PeersListenPort e ProxyURL. Proxy\n"
        "separado pra tracker e pra peers o motor\n"
        "nao tem: e um endereco so. Os modos\n"
        "Tracker/Peers dos prints ficam registrados\n"
        "na fila, atras de suporte do motor, sem\n"
        "botao morto. Campo que a versao do motor\n"
        "nao conhece nao e escrito.\n"
        "\n"
        "Porta e proxy novos reaplicam quando o\n"
        "motor estiver sem torrent tocando, pela\n"
        "assinatura dos ajustes (envio, porta,\n"
        "proxy), sem derrubar episodio.\n",
        encoding="utf-8",
    )

# 8) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O torrent ganhou tela própria nas configurações"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": dá pra ligar e desligar "
        "o motor, escolher a porta e usar proxy, "
        "junto dos trackers extras. Do jeito que "
        "estava continua igual: motor ligado, "
        "porta automática e nenhum proxy.\n",
        1,
    )
if "Torrent gained its own settings" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Torrent gained its own settings: you can "
        "turn the engine on or off, choose the port "
        "and use a proxy, next to the extra "
        "trackers. As it was stays the same: engine "
        "on, automatic port and no proxy.\n",
        1,
    )
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 316" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 316\n"
        "- Tela Torrent completa, primeira fatia da\n"
        "  fila do 298: o grupo Torrent em\n"
        "  Configuracoes -> Player ganhou motor\n"
        "  ligado/desligado (padrao ligado;\n"
        "  desligado para o motor e o player diz o\n"
        "  motivo), porta (vazia = automatica,\n"
        "  fixa 1024-65535 validada) e proxy\n"
        "  Nenhum/Completo com endereco socks5 ou\n"
        "  http validado, junto dos trackers\n"
        "  extras. Conferido na biblioteca real do\n"
        "  motor: API com start/stop e ajustes com\n"
        "  PeersListenPort e ProxyURL; proxy\n"
        "  separado tracker/peers o motor nao tem,\n"
        "  fica na fila sem botao morto. Porta e\n"
        "  proxy reaplicam sem torrent tocando.\n"
        "  Textos novos nos tres idiomas.\n",
        encoding="utf-8",
    )

print("Pacote 316 aplicado.")
