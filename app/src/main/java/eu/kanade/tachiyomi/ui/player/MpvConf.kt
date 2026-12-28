package eu.kanade.tachiyomi.ui.player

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
                (
                    (valor.first() == '"' && valor.last() == '"') ||
                        (valor.first() == '\'' && valor.last() == '\'')
                    )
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
                    "Linha $numero: opcao \"$chaveBruta\" invalida. " +
                        "Use o nome da opcao do MPV, tipo cache=yes, " +
                        "uma por linha.",
                )
            }
            if (valor.isEmpty()) {
                return Resultado(
                    emptyList(),
                    "Linha $numero: a opcao \"$chave\" esta sem " +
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
                    "Linha $numero: a opcao \"$chave\" nao e " +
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
