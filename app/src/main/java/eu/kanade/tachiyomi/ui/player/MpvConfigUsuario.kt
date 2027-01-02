package eu.kanade.tachiyomi.ui.player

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
