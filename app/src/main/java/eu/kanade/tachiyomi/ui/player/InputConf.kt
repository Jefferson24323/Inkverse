// INKVERSE (auditoria 49) - input.conf seguro do player,
// no padrao AniZen/Aniyomi: cada linha "tecla comando"
// vira um botao na folha Mais opcoes. So comandos seguros
// entram (seek, cycle pause/sub/audio, add volume/speed);
// qualquer outro e recusado ao salvar. Nada de script
// livre rodando no app.
package eu.kanade.tachiyomi.ui.player

data class BotaoInputConf(
    val tecla: String,
    val comando: String,
)

object InputConf {

    const val MAX_LINHAS = 30

    private val padraoSeek =
        Regex("seek [+-]?[0-9]{1,4}( relative| absolute)?")
    private val padraoAdd =
        Regex("add (volume|speed) [+-]?[0-9]{1,3}")

    fun comandoSeguro(comando: String): Boolean {
        val limpo = comando.trim().lowercase()
        return limpo == "cycle pause" ||
            limpo == "cycle sub" ||
            limpo == "cycle audio" ||
            limpo.matches(padraoSeek) ||
            limpo.matches(padraoAdd)
    }

    // Devolve o erro em portugues ou null se estiver tudo
    // certo. Linha vazia e comentario com # sao ignorados.
    fun validar(texto: String): String? {
        val linhas = texto.lines()
        if (linhas.size > MAX_LINHAS) {
            return "Maximo de $MAX_LINHAS linhas no input.conf."
        }
        for ((indice, linhaBruta) in linhas.withIndex()) {
            val linha = linhaBruta.trim()
            if (linha.isEmpty() || linha.startsWith("#")) continue
            val partes = linha.split(Regex("\\s+"), limit = 2)
            if (partes.size < 2) {
                return "Linha ${indice + 1}: use o formato " +
                    "tecla comando, tipo: x seek 85"
            }
            if (!comandoSeguro(partes[1])) {
                return "Linha ${indice + 1}: comando nao " +
                    "permitido. Vale seek, cycle pause, " +
                    "cycle sub, cycle audio, add volume " +
                    "e add speed."
            }
        }
        return null
    }

    fun analisar(texto: String): List<BotaoInputConf> {
        if (validar(texto) != null) return emptyList()
        return texto.lines().mapNotNull { linhaBruta ->
            val linha = linhaBruta.trim()
            if (linha.isEmpty() || linha.startsWith("#")) {
                null
            } else {
                val partes = linha.split(Regex("\\s+"), limit = 2)
                if (partes.size < 2) {
                    null
                } else {
                    BotaoInputConf(
                        tecla = partes[0],
                        comando = partes[1].trim().lowercase(),
                    )
                }
            }
        }
    }
}
