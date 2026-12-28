#!/usr/bin/env python3
# INKVERSE pacote 42 - editor mpv.conf simples:
# Configuracoes -> Player ganha o grupo "Avancado
# (mpv.conf)" no fim, com aviso em portugues simples e
# editor multilinha (Salvar/Cancelar/Limpar). O texto fica
# no SharedPreferences inkverse_player, chave mpv_conf, via
# PlayerPreferencias (ConfigPlayer.mpvConf, padrao vazio =
# comportamento atual). Na abertura do episodio as opcoes
# do usuario sao aplicadas com setOptionString no FIM de
# InkverseMPVView.iniciar, depois dos padroes do app, cada
# uma em runCatching pra opcao invalida nao derrubar o
# player. Parser/validador puro e compartilhado entre
# salvar (tela) e aplicar (player) em MpvConf.kt novo:
# uma opcao por linha "chave=valor" ou flag "chave" (=yes),
# linhas vazias e comentarios com # ignorados, so secao
# global (linha [perfil] e erro de validacao), maximo de
# 200 linhas / 20000 caracteres, chave normalizada
# (minusculas, sublinhado vira hifen) e chaves que carregam
# codigo/arquivo ou quebram o player embutido bloqueadas
# com erro claro em portugues ao salvar. Comportamento de
# referencia: editor mpv.conf do AniZen/Aniyomi (Apache
# 2.0, credito no README pelo pacote 43). Idempotente e de
# estado parcialmente aplicado: edicao ja aplicada e
# reconhecida e pulada; ancora faltando sem a edicao
# aplicada aborta sem escrever nada. Construido sobre o
# main com os pacotes 11-40 (e nao conflita com o 41:
# campo novo no fim da data class, grupo novo no fim da
# tela, aplicacao no fim de iniciar).
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
PREFS = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerPreferencias.kt"
SETTINGS = (
    "app/src/main/java/eu/kanade/presentation/more/settings/"
    "screen/SettingsPlayerScreen.kt"
)
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
MPVCONF = "app/src/main/java/eu/kanade/tachiyomi/ui/player/MpvConf.kt"

EDICOES = []
NOVOS = []


def edicao(arquivo, marcador, antigo, novo):
    EDICOES.append((arquivo, marcador, antigo, novo))


def arquivo_novo(arquivo, marcador, conteudo):
    NOVOS.append((arquivo, marcador, conteudo))


# --- MpvConf.kt: parser/validador puro compartilhado ---
arquivo_novo(
    MPVCONF,
    "object MpvConf",
    """package eu.kanade.tachiyomi.ui.player

// INKVERSE (auditoria 42) - parser e validador do editor
// mpv.conf (Configuracoes -> Player -> Avancado). Puro, sem
// Android: a tela usa pra validar ao salvar e o player usa
// pra aplicar na abertura do episodio, entao a regra e a
// mesma dos dois lados. Formato simples, igual ao arquivo
// mpv.conf do MPV: uma opcao por linha, "chave=valor" ou
// flag "chave" (vale yes), linhas vazias e comentarios
// comecando com # sao ignorados. So a secao global: linha
// de perfil [nome] e erro de validacao, porque perfil
// poderia religar opcao bloqueada por baixo dos panos.
// Limites: 200 linhas e 20000 caracteres. A chave e
// normalizada (minusculas e sublinhado vira hifen, o MPV
// aceita os dois jeitos) e precisa ser letras minusculas,
// numeros e hifen. Chave que carrega codigo ou arquivo, ou
// que quebra o player embutido (a superficie de video e do
// app), e bloqueada com erro em portugues. Opcao que o MPV
// nao conhece nao e erro aqui: o player aplica cada uma em
// runCatching e a invalida simplesmente nao vale.
object MpvConf {

    const val MAX_LINHAS = 200
    const val MAX_CARACTERES = 20000

    data class Opcao(val chave: String, val valor: String)

    data class Resultado(val opcoes: List<Opcao>, val erro: String?)

    // Chaves bloqueadas, por criterio:
    // - codigo/script: script(s), script-opts, load-scripts,
    //   lua, js, input-conf, input-ipc-server, include,
    //   config, config-dir (o app cria o MPV com config=no);
    // - arquivo carregado ou gravado: sub-file, audio-file,
    //   external-file, playlist, glsl-shader(s), icc-profile,
    //   fonts-dir, sub-fonts-dir, cache-dir e os cache-dir
    //   de shader/icc, stream-record, log-file,
    //   screenshot-dir/template, watch-later(-directory),
    //   tls-ca-file;
    // - quebra o player embutido: vo, gpu-context, wid,
    //   force-window, player-operation-mode, idle,
    //   keep-open, profile (pode religar o resto),
    //   file-local-options, reset-on-next-file e
    //   watch-later-options (atalhos pra religar bloqueada);
    // - rede/seguranca do app: tls-verify (o app liga com o
    //   certificado dele) e ytdl (sem yt-dlp no aparelho).
    private val BLOQUEADAS = setOf(
        "script",
        "scripts",
        "script-opts",
        "load-scripts",
        "lua",
        "js",
        "input-conf",
        "input-ipc-server",
        "include",
        "config",
        "config-dir",
        "sub-file",
        "audio-file",
        "external-file",
        "playlist",
        "glsl-shader",
        "glsl-shaders",
        "icc-profile",
        "fonts-dir",
        "sub-fonts-dir",
        "cache-dir",
        "gpu-shader-cache-dir",
        "icc-cache-dir",
        "stream-record",
        "log-file",
        "screenshot-dir",
        "screenshot-template",
        "watch-later",
        "watch-later-directory",
        "tls-ca-file",
        "tls-verify",
        "vo",
        "gpu-context",
        "wid",
        "force-window",
        "player-operation-mode",
        "idle",
        "keep-open",
        "profile",
        "file-local-options",
        "reset-on-next-file",
        "watch-later-options",
        "ytdl",
    )

    // Prefixos bloqueados: script-* e ytdl-* carregam codigo
    // ou opcao de programa externo do mesmo jeito.
    private val PREFIXOS_BLOQUEADOS = listOf("script-", "ytdl-")

    private val CHAVE_VALIDA = Regex("^[a-z]([a-z0-9-]*[a-z0-9])?$")

    fun validar(texto: String): String? {
        return analisar(texto).erro
    }

    fun analisar(texto: String): Resultado {
        if (texto.length > MAX_CARACTERES) {
            return Resultado(
                emptyList(),
                "Texto grande demais: o limite e $MAX_CARACTERES " +
                    "caracteres. Apague o que nao usa.",
            )
        }
        val linhas = texto.lines().dropLastWhile { it.isEmpty() }
        if (linhas.size > MAX_LINHAS) {
            return Resultado(
                emptyList(),
                "Linhas demais: o limite e $MAX_LINHAS linhas. " +
                    "Apague o que nao usa.",
            )
        }
        val opcoes = mutableListOf<Opcao>()
        for ((indice, linhaBruta) in linhas.withIndex()) {
            val numero = indice + 1
            val linha = linhaBruta.trim()
            if (linha.isEmpty() || linha.startsWith("#")) {
                continue
            }
            if (linha.startsWith("[")) {
                return Resultado(
                    emptyList(),
                    "Linha $numero: perfil [nome] nao e aceito " +
                        "aqui. Use so opcoes soltas, uma por linha.",
                )
            }
            val igual = linha.indexOf('=')
            val chaveBruta = if (igual >= 0) {
                linha.substring(0, igual)
            } else {
                linha
            }
            var valor = if (igual >= 0) {
                linha.substring(igual + 1).trim()
            } else {
                "yes"
            }
            // Valor entre aspas vale sem as aspas, igual ao
            // mpv.conf. Cor com # (ex.: sub-color=#FF0000)
            // nao e comentario: so linha comecando com # e.
            if (valor.length >= 2 &&
                ((valor.first() == '"' && valor.last() == '"') ||
                    (valor.first() == '\\'' && valor.last() == '\\''))
            ) {
                valor = valor.substring(1, valor.length - 1)
            }
            val chave = chaveBruta.trim()
                .removePrefix("--")
                .lowercase()
                .replace('_', '-')
            if (!CHAVE_VALIDA.matches(chave)) {
                return Resultado(
                    emptyList(),
                    "Linha $numero: opcao \\"$chaveBruta\\" invalida. " +
                        "Use o nome da opcao do MPV, tipo cache=yes, " +
                        "uma por linha.",
                )
            }
            if (valor.isEmpty()) {
                return Resultado(
                    emptyList(),
                    "Linha $numero: a opcao \\"$chave\\" esta sem " +
                        "valor. Escreva $chave=valor ou apague a linha.",
                )
            }
            val base = chave.removePrefix("no-")
            val bloqueada = chave in BLOQUEADAS ||
                base in BLOQUEADAS ||
                PREFIXOS_BLOQUEADOS.any { prefixo ->
                    chave.startsWith(prefixo) || base.startsWith(prefixo)
                }
            if (bloqueada) {
                return Resultado(
                    emptyList(),
                    "Linha $numero: a opcao \\"$chave\\" nao e " +
                        "permitida no INKVERSE, porque carrega " +
                        "codigo/arquivo ou quebra o player. " +
                        "Apague essa linha.",
                )
            }
            opcoes.add(Opcao(chave = chave, valor = valor))
        }
        return Resultado(opcoes, null)
    }
}
""",
)

# --- PlayerPreferencias: campo novo no fim da data class ---
edicao(
    PREFS,
    "val mpvConf: String,",
    """    val gamaImagem: Int,
)""",
    """    val gamaImagem: Int,
    // INKVERSE (auditoria 42): texto do editor mpv.conf.
    // Vazio = nenhuma opcao do usuario, comportamento atual.
    val mpvConf: String,
)""",
)
edicao(
    PREFS,
    'guardado.getString("mpv_conf"',
    """            gamaImagem = guardado.getInt("gama_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
        )""",
    """            gamaImagem = guardado.getInt("gama_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            // Texto guardado que nao valida mais (ex.: veio de
            // backup antigo) volta pra vazio, nunca quebra a
            // abertura do player.
            mpvConf = (guardado.getString("mpv_conf", "") ?: "")
                .takeIf { MpvConf.validar(it) == null } ?: "",
        )""",
)
edicao(
    PREFS,
    "fun prefMpvConf",
    """    fun prefGamaImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "gama_imagem", 0)
    }
""",
    """    fun prefGamaImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "gama_imagem", 0)
    }

    fun prefMpvConf(context: Context): Preference<String> {
        return prefTexto(context, "mpv_conf", "")
    }

    // Salva o texto do editor mpv.conf validando antes:
    // devolve o erro em portugues pra tela mostrar sem
    // fechar o dialogo, ou null quando gravou. Texto vazio
    // apaga as opcoes do usuario e volta ao padrao do app.
    fun salvarMpvConf(context: Context, texto: String): String? {
        val limpo = texto.trim()
        val erro = MpvConf.validar(limpo)
        if (erro != null) {
            return erro
        }
        prefs(context).edit().putString("mpv_conf", limpo).apply()
        return null
    }
""",
)

# --- SettingsPlayerScreen: imports do editor ---
edicao(
    SETTINGS,
    "widget.TextPreferenceWidget",
    """import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.ui.platform.LocalContext
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.tachiyomi.ui.player.PlayerPreferencias""",
    """import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.presentation.more.settings.widget.TextPreferenceWidget
import eu.kanade.tachiyomi.ui.player.MpvConf
import eu.kanade.tachiyomi.ui.player.PlayerPreferencias""",
)

# --- SettingsPlayerScreen: grupo novo no fim + editor ---
edicao(
    SETTINGS,
    "private fun EditorMpvConf",
    """                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefGamaImagem(context),
                        entries = mapOf(
                            -50 to "-50 (sombras bem mais escuras)",
                            -25 to "-25 (sombras mais escuras)",
                            0 to "Normal (padrão)",
                            25 to "+25 (sombras mais claras)",
                            50 to "+50 (sombras bem mais claras)",
                        ),
                        title = "Gama da imagem",
                        subtitle = "Clareia ou escurece as sombras: %s",
                    ),
                ),
            ),
        )
    }
}""",
    """                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefGamaImagem(context),
                        entries = mapOf(
                            -50 to "-50 (sombras bem mais escuras)",
                            -25 to "-25 (sombras mais escuras)",
                            0 to "Normal (padrão)",
                            25 to "+25 (sombras mais claras)",
                            50 to "+50 (sombras bem mais claras)",
                        ),
                        title = "Gama da imagem",
                        subtitle = "Clareia ou escurece as sombras: %s",
                    ),
                ),
            ),
            // INKVERSE (auditoria 42): editor mpv.conf no fim,
            // igual ao AniZen/Aniyomi. So opcao com acao real:
            // salvar grava e o player aplica na abertura.
            Preference.PreferenceGroup(
                title = "Avançado (mpv.conf)",
                preferenceItems = listOf(
                    Preference.PreferenceItem.InfoPreference(
                        "Pra quem sabe o que está fazendo: opções " +
                            "do motor MPV, uma por linha, tipo " +
                            "cache=yes. Opção errada pode deixar o " +
                            "vídeo preto ou sem som. Vale na próxima " +
                            "abertura do episódio, e apagar tudo e " +
                            "salvar volta ao padrão do app. Perfis " +
                            "[nome] e opções que carregam código ou " +
                            "arquivo não são aceitos.",
                    ),
                    Preference.PreferenceItem.CustomPreference(
                        title = "Editar mpv.conf",
                    ) {
                        EditorMpvConf()
                    },
                ),
            ),
        )
    }
}

// INKVERSE (auditoria 42): editor multilinha do mpv.conf.
// Salvar valida com a mesma regra do player (MpvConf) e
// mostra o erro sem fechar o dialogo; Limpar esvazia o
// campo e salvar vazio volta ao padrao do app.
@Composable
private fun EditorMpvConf() {
    val context = LocalContext.current
    var atual by remember {
        mutableStateOf(PlayerPreferencias.ler(context).mpvConf)
    }
    var aberto by remember { mutableStateOf(false) }
    var texto by remember { mutableStateOf("") }
    var erro by remember { mutableStateOf<String?>(null) }
    val quantidade = MpvConf.analisar(atual).opcoes.size
    TextPreferenceWidget(
        title = "Editar mpv.conf",
        subtitle = when (quantidade) {
            0 -> "Vazio: vale o padrão do app"
            1 -> "1 opção sua valendo na abertura do episódio"
            else -> "$quantidade opções suas valendo na abertura"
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
            title = { Text(text = "mpv.conf") },
            text = {
                Column {
                    OutlinedTextField(
                        value = texto,
                        onValueChange = {
                            texto = it
                            erro = null
                        },
                        modifier = Modifier
                            .fillMaxWidth()
                            .heightIn(min = 180.dp, max = 320.dp),
                        placeholder = {
                            Text(text = "cache=yes\\nvolume=80")
                        },
                        isError = erro != null,
                        supportingText = erro?.let { mensagem ->
                            { Text(text = mensagem) }
                        },
                    )
                    Text(
                        text = "Uma opção por linha. Linha com # " +
                            "é comentário. Máximo de " +
                            "${MpvConf.MAX_LINHAS} linhas.",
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
                        Text(text = "Limpar")
                    }
                    TextButton(
                        onClick = {
                            val problema =
                                PlayerPreferencias.salvarMpvConf(
                                    context,
                                    texto,
                                )
                            if (problema == null) {
                                atual = texto.trim()
                                aberto = false
                            } else {
                                erro = problema
                            }
                        },
                    ) {
                        Text(text = "Salvar")
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = { aberto = false }) {
                    Text(text = "Cancelar")
                }
            },
        )
    }
}""",
)

# --- PlayerActivity: aplicar no fim de iniciar ---
edicao(
    PLAYER,
    "MpvConf.analisar(config.mpvConf)",
    """        if (certificado.exists()) {
            motor.setOptionString("tls-verify", "yes")
            motor.setOptionString("tls-ca-file", certificado.path)
        }
    }
}""",
    """        if (certificado.exists()) {
            motor.setOptionString("tls-verify", "yes")
            motor.setOptionString("tls-ca-file", certificado.path)
        }
        // INKVERSE (auditoria 42): opcoes do editor mpv.conf
        // por ultimo, depois dos padroes do app, pra poder
        // sobrescrever. Cada uma em runCatching: opcao que o
        // MPV nao conhece ou com valor invalido nao derruba
        // o player, so nao vale. O texto ja vem validado de
        // PlayerPreferencias.ler (invalido vira vazio).
        for (opcao in MpvConf.analisar(config.mpvConf).opcoes) {
            runCatching {
                motor.setOptionString(opcao.chave, opcao.valor)
            }
        }
    }
}""",
)


def main():
    textos = {}
    erros = []
    aplicadas = 0
    ja = 0
    for arquivo, marcador, antigo, novo in EDICOES:
        if arquivo not in textos:
            caminho = RAIZ / arquivo
            if not caminho.exists():
                erros.append("arquivo nao encontrado: " + arquivo)
                textos[arquivo] = None
                continue
            textos[arquivo] = caminho.read_text(encoding="utf-8")
        texto = textos[arquivo]
        if texto is None:
            continue
        if marcador in texto:
            ja += 1
            continue
        if antigo not in texto:
            erros.append(
                "ancora nao encontrada em " + arquivo + ": " + marcador
            )
            continue
        textos[arquivo] = texto.replace(antigo, novo, 1)
        aplicadas += 1
    for arquivo, marcador, conteudo in NOVOS:
        caminho = RAIZ / arquivo
        if caminho.exists():
            if marcador in caminho.read_text(encoding="utf-8"):
                ja += 1
            else:
                erros.append(
                    "arquivo novo ja existe sem o marcador: " + arquivo
                )
            continue
        textos[arquivo] = conteudo
        aplicadas += 1
    if erros:
        print("Pacote 42 NAO aplicado, nada foi escrito:")
        for erro in erros:
            print(" - " + erro)
        return 1
    for arquivo, texto in textos.items():
        if texto is not None:
            destino = RAIZ / arquivo
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto, encoding="utf-8")
    print(
        "Pacote 42 aplicado: %d edicoes novas, %d ja estavam."
        % (aplicadas, ja)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
