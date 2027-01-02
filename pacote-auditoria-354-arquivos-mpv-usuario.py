# Pacote 354 - Arquivos MPV do usuario na
# pasta mpv-config, com validacao.
#
# "Proximo" dele de 2027-01-02 08:03,
# continuando a fila registrada depois do
# 353. Ja existia e nao foi refeito: o
# editor mpv.conf (42) e o input.conf (49)
# dentro do app, os dois validados - o
# MpvConf bloqueia chave que carrega
# codigo/arquivo ou quebra o player, e o
# InputConf so aceita comando seguro
# (seek, cycle, add). Botoes Lua e editor
# de script continuam fora por seguranca.
#
# Entrou: a pasta mpv-config na pasta do
# app, onde ele pode deixar mpv.conf e
# input.conf proprios (ou importar pela
# tela, sem precisar cacar a pasta no
# gerenciador de arquivos). So esses dois
# nomes valem, arquivo comum dentro da
# pasta (atalho pra fora nao vale), com
# teto de tamanho e a MESMA validacao do
# editor. Arquivo invalido e ignorado
# inteiro: nao quebra o player, nao apaga
# a configuracao do editor e a tela diz o
# motivo. Importar invalido nao grava e
# mantem o arquivo que ja estava la.
# O mpv.conf do arquivo vale depois do
# editor na abertura; os botoes do
# input.conf do arquivo somam aos do
# editor, sem repetir.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 353\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 353 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def trocar(caminho, ancora, novo, vezes=1):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if ancora not in texto:
        print(f"Ancora nao achada em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    if texto.count(ancora) > vezes:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


def importar(caminho, ancora, linha, antes=False):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if linha in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Import ancora nao unica em {caminho}: {ancora!r}")
        sys.exit(1)
    if antes:
        texto = texto.replace(ancora, linha + "\n" + ancora)
    else:
        texto = texto.replace(ancora, ancora + "\n" + linha)
    p.write_text(texto, encoding="utf-8")


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/"

# 1) Leitor seguro da pasta mpv-config.
criar(
    PLAYER + "MpvConfigUsuario.kt",
    r'''package eu.kanade.tachiyomi.ui.player

import android.content.Context
import java.io.File

// INKVERSE pacote 354: arquivos MPV do usuario na pasta
// mpv-config, dentro da pasta do app. So dois nomes
// valem, mpv.conf e input.conf, e os dois passam pela
// MESMA validacao dos editores de dentro do app
// (MpvConf e InputConf): nada de script, comando
// externo ou chave que carrega arquivo. Arquivo fora
// da pasta (atalho apontando pra fora), grande demais,
// binario ou invalido e ignorado inteiro, sem quebrar
// o player e sem apagar a configuracao do editor; a
// tela de configuracoes mostra o motivo. Botoes Lua e
// editor de script continuam fora por seguranca.
object MpvConfigUsuario {

    const val NOME_MPV_CONF = "mpv.conf"
    const val NOME_INPUT_CONF = "input.conf"

    private const val MAX_BYTES_MPV = 64 * 1024
    private const val MAX_BYTES_INPUT = 16 * 1024

    data class Estado(
        val nome: String,
        val presente: Boolean,
        val valido: Boolean,
        val detalhe: String,
    )

    fun pasta(context: Context): File {
        val base = context.getExternalFilesDir(null)
            ?: context.filesDir
        val pasta = File(base, "mpv-config")
        runCatching { pasta.mkdirs() }
        return pasta
    }

    fun caminhoTexto(context: Context): String {
        return pasta(context).absolutePath
    }

    // Le um dos dois arquivos com as travas de seguranca.
    // Devolve o texto, ou null com o motivo em portugues.
    private fun ler(
        context: Context,
        nome: String,
        maxBytes: Int,
    ): Pair<String?, String?> {
        val pasta = pasta(context)
        val arquivo = File(pasta, nome)
        if (!arquivo.exists()) {
            return null to null
        }
        val dentro = runCatching {
            arquivo.canonicalFile.parentFile ==
                pasta.canonicalFile
        }.getOrDefault(false)
        if (!dentro || !arquivo.isFile) {
            return null to
                "arquivo fora da pasta mpv-config nao vale"
        }
        if (arquivo.length() > maxBytes) {
            return null to "arquivo grande demais"
        }
        val bytes = runCatching { arquivo.readBytes() }
            .getOrNull()
            ?: return null to "nao deu pra ler o arquivo"
        if (bytes.size > maxBytes) {
            return null to "arquivo grande demais"
        }
        val texto = String(bytes, Charsets.UTF_8)
        if (texto.contains('\u0000') ||
            texto.contains('\uFFFD')
        ) {
            return null to "arquivo nao e texto"
        }
        return texto to null
    }

    fun estadoMpvConf(context: Context): Estado {
        val (texto, motivo) = ler(
            context,
            NOME_MPV_CONF,
            MAX_BYTES_MPV,
        )
        if (texto == null && motivo == null) {
            return Estado(NOME_MPV_CONF, false, false, "")
        }
        if (texto == null) {
            return Estado(
                NOME_MPV_CONF,
                true,
                false,
                motivo ?: "",
            )
        }
        val resultado = MpvConf.analisar(texto)
        return if (resultado.erro != null) {
            Estado(NOME_MPV_CONF, true, false, resultado.erro)
        } else {
            Estado(
                NOME_MPV_CONF,
                true,
                true,
                resultado.opcoes.size.toString(),
            )
        }
    }

    fun estadoInputConf(context: Context): Estado {
        val (texto, motivo) = ler(
            context,
            NOME_INPUT_CONF,
            MAX_BYTES_INPUT,
        )
        if (texto == null && motivo == null) {
            return Estado(NOME_INPUT_CONF, false, false, "")
        }
        if (texto == null) {
            return Estado(
                NOME_INPUT_CONF,
                true,
                false,
                motivo ?: "",
            )
        }
        val erro = InputConf.validar(texto)
        return if (erro != null) {
            Estado(NOME_INPUT_CONF, true, false, erro)
        } else {
            Estado(
                NOME_INPUT_CONF,
                true,
                true,
                InputConf.analisar(texto).size.toString(),
            )
        }
    }

    // Opcoes do mpv.conf do arquivo, ou nada se ele nao
    // existir ou for invalido. Nunca lanca.
    fun opcoesMpvConf(
        context: Context,
    ): List<MpvConf.Opcao> {
        val (texto, _) = ler(
            context,
            NOME_MPV_CONF,
            MAX_BYTES_MPV,
        )
        if (texto == null) return emptyList()
        val resultado = MpvConf.analisar(texto)
        return if (resultado.erro == null) {
            resultado.opcoes
        } else {
            emptyList()
        }
    }

    // Botoes do input.conf do arquivo, ou nada se ele
    // nao existir ou for invalido. Nunca lanca.
    fun botoesInputConf(
        context: Context,
    ): List<BotaoInputConf> {
        val (texto, _) = ler(
            context,
            NOME_INPUT_CONF,
            MAX_BYTES_INPUT,
        )
        if (texto == null) return emptyList()
        return InputConf.analisar(texto)
    }

    // Importa um arquivo escolhido na tela: valida
    // antes de gravar e so troca o que ja estava la
    // quando o novo e valido. Devolve o erro ou null.
    fun importar(
        context: Context,
        nome: String,
        texto: String,
    ): String? {
        val erro = when (nome) {
            NOME_MPV_CONF -> MpvConf.validar(texto.trim())
            NOME_INPUT_CONF -> InputConf.validar(texto.trim())
            else -> "arquivo nao permitido"
        }
        if (erro != null) return erro
        val pasta = pasta(context)
        val destino = File(pasta, nome)
        val temporario = File(pasta, nome + ".tmp")
        val gravou = runCatching {
            temporario.writeText(
                texto.trim() + "\n",
                Charsets.UTF_8,
            )
            if (!temporario.renameTo(destino)) {
                destino.writeText(
                    texto.trim() + "\n",
                    Charsets.UTF_8,
                )
                temporario.delete()
            }
            true
        }.getOrDefault(false)
        runCatching { temporario.delete() }
        return if (gravou) {
            null
        } else {
            "nao deu pra gravar na pasta mpv-config"
        }
    }

    fun remover(context: Context) {
        val pasta = pasta(context)
        runCatching { File(pasta, NOME_MPV_CONF).delete() }
        runCatching { File(pasta, NOME_INPUT_CONF).delete() }
    }
}
''',
    "object MpvConfigUsuario",
)

# 2) Player: opcoes do arquivo depois do
#    editor, na abertura do episodio.
trocar(
    PLAYER + "PlayerEntrada.kt",
    "        for (itemConf in MpvConf.analisar(config.mpvConf).opcoes) {\n"
    "            opcao(itemConf.chave, itemConf.valor)\n"
    "        }\n",
    "        for (itemConf in MpvConf.analisar(config.mpvConf).opcoes) {\n"
    "            opcao(itemConf.chave, itemConf.valor)\n"
    "        }\n"
    "        // INKVERSE pacote 354: mpv.conf do arquivo na\n"
    "        // pasta mpv-config, depois do editor. Ja vem\n"
    "        // validado igual ao editor; invalido nao entra\n"
    "        // e nao apaga nada do editor.\n"
    "        for (itemArquivo in MpvConfigUsuario.opcoesMpvConf(context)) {\n"
    "            opcao(itemArquivo.chave, itemArquivo.valor)\n"
    "        }\n",
)

# 3) Player: botoes do input.conf do arquivo
#    somam aos do editor, sem repetir.
trocar(
    PLAYER + "PlayerActivity.kt",
    "                    val botoesInput = InputConf.analisar(\n"
    "                        configPlayer.inputConf,\n"
    "                    )\n",
    "                    // INKVERSE pacote 354: botoes do\n"
    "                    // input.conf do arquivo somam aos\n"
    "                    // do editor, sem repetir e no\n"
    "                    // mesmo teto de linhas.\n"
    "                    val botoesInput = (\n"
    "                        InputConf.analisar(\n"
    "                            configPlayer.inputConf,\n"
    "                        ) + MpvConfigUsuario.botoesInputConf(\n"
    "                            context,\n"
    "                        )\n"
    "                        ).distinctBy {\n"
    "                            it.tecla + \" \" + it.comando\n"
    "                        }.take(InputConf.MAX_LINHAS)\n",
)

# 4) Configuracoes: pasta, estado de cada
#    arquivo, importar e remover.
SETTINGS = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)
importar(
    SETTINGS,
    "import android.content.Context",
    "import android.net.Uri",
)
importar(
    SETTINGS,
    "import androidx.compose.foundation.background",
    "import androidx.activity.compose.rememberLauncherForActivityResult",
    antes=True,
)
importar(
    SETTINGS,
    "import androidx.compose.foundation.background",
    "import androidx.activity.result.contract.ActivityResultContracts",
    antes=True,
)
importar(
    SETTINGS,
    "import eu.kanade.tachiyomi.ui.player.MpvConf",
    "import eu.kanade.tachiyomi.ui.player.MpvConfigUsuario",
)
trocar(
    SETTINGS,
    "                    Preference.PreferenceItem.CustomPreference(\n"
    "                        title = stringResource(MR.strings.ink_editar_mpv_conf),\n"
    "                    ) {\n"
    "                        EditorMpvConf()\n"
    "                    },\n",
    "                    Preference.PreferenceItem.CustomPreference(\n"
    "                        title = stringResource(MR.strings.ink_editar_mpv_conf),\n"
    "                    ) {\n"
    "                        EditorMpvConf()\n"
    "                    },\n"
    "                    // INKVERSE pacote 354: arquivos do\n"
    "                    // usuario na pasta mpv-config.\n"
    "                    Preference.PreferenceItem.CustomPreference(\n"
    "                        title = stringResource(\n"
    "                            MR.strings.ink_arquivos_mpv_usuario,\n"
    "                        ),\n"
    "                    ) {\n"
    "                        ArquivosMpvUsuario()\n"
    "                    },\n",
)
trocar(
    SETTINGS,
    "// INKVERSE pacote 350: editor da ordem dos\n",
    r'''// INKVERSE pacote 354: arquivos MPV do usuario na
// pasta mpv-config. Mostra a pasta e o estado de cada
// arquivo, importa mpv.conf/input.conf validando antes
// de gravar (invalido nao grava e mantem o que ja
// estava la) e remove os dois. Arquivo invalido na
// pasta e ignorado pelo player, com o motivo aqui.
@Composable
private fun ArquivosMpvUsuario() {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var recarregar by remember { mutableStateOf(0) }
    var aviso by remember { mutableStateOf<String?>(null) }
    val estadoMpv = remember(recarregar) {
        MpvConfigUsuario.estadoMpvConf(context)
    }
    val estadoInput = remember(recarregar) {
        MpvConfigUsuario.estadoInputConf(context)
    }
    fun importar(nome: String, uri: Uri?) {
        if (uri == null) return
        escopo.launch {
            val resultado = withContext(Dispatchers.IO) {
                val texto = runCatching {
                    context.contentResolver
                        .openInputStream(uri)
                        ?.use { entrada ->
                            val bytes = entrada.readBytes()
                            if (bytes.size > 64 * 1024) {
                                null
                            } else {
                                String(bytes, Charsets.UTF_8)
                            }
                        }
                }.getOrNull()
                if (texto == null) {
                    "nao deu pra ler o arquivo escolhido"
                } else {
                    MpvConfigUsuario.importar(
                        context,
                        nome,
                        texto,
                    )
                }
            }
            aviso = resultado
            recarregar++
        }
    }
    val escolherMpv = rememberLauncherForActivityResult(
        ActivityResultContracts.OpenDocument(),
    ) { uri ->
        importar(MpvConfigUsuario.NOME_MPV_CONF, uri)
    }
    val escolherInput = rememberLauncherForActivityResult(
        ActivityResultContracts.OpenDocument(),
    ) { uri ->
        importar(MpvConfigUsuario.NOME_INPUT_CONF, uri)
    }
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
    ) {
        Text(
            text = stringResource(
                MR.strings.ink_arquivos_mpv_usuario,
            ),
            style = MaterialTheme.typography.bodyLarge,
        )
        Text(
            text = stringResource(
                MR.strings.ink_arquivos_mpv_usuario_ajuda,
            ) + "\n" + MpvConfigUsuario.caminhoTexto(context),
            style = MaterialTheme.typography.bodySmall,
        )
        Text(
            text = linhaEstadoArquivo(estadoMpv),
            style = MaterialTheme.typography.bodySmall,
        )
        Text(
            text = linhaEstadoArquivo(estadoInput),
            style = MaterialTheme.typography.bodySmall,
        )
        aviso?.let { mensagem ->
            Text(
                text = mensagem,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.error,
            )
        }
        Row {
            TextButton(
                onClick = {
                    escolherMpv.launch(arrayOf("*/*"))
                },
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_importar_mpv_conf,
                    ),
                )
            }
            TextButton(
                onClick = {
                    escolherInput.launch(arrayOf("*/*"))
                },
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_importar_input_conf,
                    ),
                )
            }
            TextButton(
                onClick = {
                    MpvConfigUsuario.remover(context)
                    aviso = null
                    recarregar++
                },
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_remover_arquivos_mpv,
                    ),
                )
            }
        }
    }
}

@Composable
private fun linhaEstadoArquivo(
    estado: MpvConfigUsuario.Estado,
): String {
    return when {
        !estado.presente -> estado.nome + ": " +
            stringResource(MR.strings.ink_arquivo_mpv_ausente)
        estado.valido -> estado.nome + ": " +
            stringResource(MR.strings.ink_arquivo_mpv_valendo) +
            " (" + estado.detalhe + ")"
        else -> estado.nome + ": " +
            stringResource(MR.strings.ink_arquivo_mpv_ignorado) +
            " - " + estado.detalhe
    }
}

'''
    + "// INKVERSE pacote 350: editor da ordem dos\n",
)

# 5) Textos novos nos tres idiomas.
TEXTOS = {
    "base": [
        ("ink_arquivos_mpv_usuario", "Your MPV files (mpv-config folder)"),
        (
            "ink_arquivos_mpv_usuario_ajuda",
            "Drop your own mpv.conf and input.conf in this "
            "folder, or import them here. Only these two "
            "files count, checked with the same rules as "
            "the editors above: no scripts or external "
            "commands. An invalid file is ignored and "
            "never erases the editor settings. The file "
            "mpv.conf applies after the editor.",
        ),
        ("ink_importar_mpv_conf", "Import mpv.conf"),
        ("ink_importar_input_conf", "Import input.conf"),
        ("ink_remover_arquivos_mpv", "Remove files"),
        ("ink_arquivo_mpv_ausente", "not in the folder"),
        ("ink_arquivo_mpv_valendo", "in use"),
        ("ink_arquivo_mpv_ignorado", "ignored"),
    ],
    "pt-rBR": [
        ("ink_arquivos_mpv_usuario", "Seus arquivos MPV (pasta mpv-config)"),
        (
            "ink_arquivos_mpv_usuario_ajuda",
            "Deixe seu mpv.conf e seu input.conf nesta "
            "pasta, ou importe por aqui. Só esses dois "
            "arquivos valem, conferidos com a mesma regra "
            "dos editores acima: sem script nem comando "
            "externo. Arquivo inválido é ignorado e nunca "
            "apaga a configuração do editor. O mpv.conf do "
            "arquivo vale depois do editor.",
        ),
        ("ink_importar_mpv_conf", "Importar mpv.conf"),
        ("ink_importar_input_conf", "Importar input.conf"),
        ("ink_remover_arquivos_mpv", "Remover arquivos"),
        ("ink_arquivo_mpv_ausente", "não está na pasta"),
        ("ink_arquivo_mpv_valendo", "valendo"),
        ("ink_arquivo_mpv_ignorado", "ignorado"),
    ],
    "pt": [
        ("ink_arquivos_mpv_usuario", "Os seus ficheiros MPV (pasta mpv-config)"),
        (
            "ink_arquivos_mpv_usuario_ajuda",
            "Deixe o seu mpv.conf e o seu input.conf nesta "
            "pasta, ou importe por aqui. Só esses dois "
            "ficheiros valem, conferidos com a mesma regra "
            "dos editores acima: sem script nem comando "
            "externo. Ficheiro inválido é ignorado e nunca "
            "apaga a configuração do editor. O mpv.conf do "
            "ficheiro vale depois do editor.",
        ),
        ("ink_importar_mpv_conf", "Importar mpv.conf"),
        ("ink_importar_input_conf", "Importar input.conf"),
        ("ink_remover_arquivos_mpv", "Remover ficheiros"),
        ("ink_arquivo_mpv_ausente", "não está na pasta"),
        ("ink_arquivo_mpv_valendo", "a valer"),
        ("ink_arquivo_mpv_ignorado", "ignorado"),
    ],
}
for idioma, itens in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    # Bloco inteiro em ordem fixa depois da ancora:
    # tirar os que ja estao e reinserir converge do
    # estado parcial sem mudar a posicao.
    nomes = [nome for nome, _ in itens]
    linhas = [
        linha
        for linha in texto.splitlines()
        if not any(
            'name="' + nome + '"' in linha for nome in nomes
        )
    ]
    texto = "\n".join(linhas) + "\n"
    ancora = None
    for linha in texto.splitlines():
        if 'name="ink_editar_mpv_conf"' in linha:
            ancora = linha
            break
    if ancora is None:
        print(f"Ancora de texto nao achada em {caminho}")
        sys.exit(1)
    bloco = "\n".join(
        '    <string name="' + nome + '">' + valor + "</string>"
        for nome, valor in itens
    )
    texto = texto.replace(ancora, ancora + "\n" + bloco, 1)
    p.write_text(texto, encoding="utf-8")

# 6) Documento da fatia.
criar(
    "docs/architecture/INKVERSE-ARQUIVOS-MPV-USUARIO-354.md",
    "# Arquivos MPV do usuario (354)\n"
    "\n"
    "Fatia registrada da fila depois do 353: arquivos\n"
    "MPV do usuario na pasta mpv-config, com validacao\n"
    "de seguranca. Botoes customizados Lua e editor de\n"
    "script continuam fora, so com decisao dele sabendo\n"
    "do risco.\n"
    "\n"
    "Ja existia e nao foi refeito: editor mpv.conf (42)\n"
    "e input.conf (49) dentro do app, validados pelo\n"
    "MpvConf (bloqueia chave que carrega codigo/arquivo\n"
    "ou quebra o player) e pelo InputConf (so comando\n"
    "seguro: seek, cycle, add).\n"
    "\n"
    "Entrou:\n"
    "\n"
    "- Pasta mpv-config na pasta do app\n"
    "  (getExternalFilesDir), criada ao abrir a tela.\n"
    "  So mpv.conf e input.conf valem; outro nome e\n"
    "  ignorado.\n"
    "- Travas: arquivo comum com pai canonico igual a\n"
    "  pasta (atalho pra fora nao vale), teto de\n"
    "  64 KB no mpv.conf e 16 KB no input.conf, texto\n"
    "  UTF-8 sem binario, e a mesma validacao dos\n"
    "  editores. Nada de script, comando externo ou\n"
    "  caminho fora da pasta do app.\n"
    "- Arquivo invalido e ignorado inteiro: nao quebra\n"
    "  o player, nao apaga a configuracao do editor e\n"
    "  o motivo aparece em Configuracoes -> Player ->\n"
    "  Avancado (mpv.conf), junto do estado de cada\n"
    "  arquivo e do caminho da pasta.\n"
    "- Importar pela tela (seletor de arquivo) valida\n"
    "  antes de gravar: invalido nao grava e mantem o\n"
    "  arquivo que ja estava la; a troca e por arquivo\n"
    "  temporario. Remover apaga os dois.\n"
    "- Na abertura do episodio, as opcoes do mpv.conf\n"
    "  do arquivo valem depois do editor (e antes do\n"
    "  Anime4K interno, como o editor ja era). Os\n"
    "  botoes do input.conf do arquivo somam aos do\n"
    "  editor, sem repetir, no teto de 30.\n"
    "\n"
    "Fila registrada que ainda falta: Relations no\n"
    "menu dos detalhes; resto da organizacao das\n"
    "configuracoes dos dois lados em fatias; itens do\n"
    "plano 2027 e filas das referencias/Hikari.\n",
    "Arquivos MPV do usuario (354)",
)

# 7) CHANGELOG e NOVIDADES.
texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 354\n" not in texto:
    changelog.write_text(
        texto.rstrip()
        + "\n\n## INKVERSE pacote 354\n"
        + "- Arquivos MPV do usuario na pasta mpv-config\n"
        + "  (mpv.conf e input.conf) com a mesma validacao\n"
        + "  dos editores: so os dois nomes, arquivo dentro\n"
        + "  da pasta, teto de tamanho e texto; invalido e\n"
        + "  ignorado com o motivo na tela, sem quebrar o\n"
        + "  player nem apagar o editor. Importar valida\n"
        + "  antes de gravar. O mpv.conf do arquivo vale\n"
        + "  depois do editor; botoes do input.conf somam.\n"
        + "  Lua/script continuam fora por seguranca.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Agora dá pra usar seu próprio mpv.conf"
if guarda not in texto:
    item = (
        "- " + guarda + " e input.conf: deixe os "
        "arquivos na pasta mpv-config do app ou importe "
        "em Configurações → Player → Avançado. Eles são "
        "conferidos com a mesma regra dos editores, e "
        "arquivo inválido é ignorado com o motivo na "
        "tela, sem quebrar o player.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "You can now use your own mpv.conf" not in texto:
    item = (
        "- You can now use your own mpv.conf and "
        "input.conf: drop the files in the app "
        "mpv-config folder or import them in Settings "
        "→ Player → Advanced. They are checked with the "
        "same rules as the editors, and an invalid file "
        "is ignored with the reason on screen, without "
        "breaking the player.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n", "## English\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 354 aplicado.")
