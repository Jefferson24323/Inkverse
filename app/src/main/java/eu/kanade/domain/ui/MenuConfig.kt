package eu.kanade.domain.ui

// INKVERSE pacote 236 (Etapa 7, documento do menu):
// personalizar o menu inferior do layout principal.
// Ordem e ocultos guardados so neste aparelho.
// Vazio = padrao dos prints dele (pacote 335):
// Inicio, Biblioteca, Atualizacoes, Historico,
// Navegar e Mais, cada uma com sua tela.
object MenuConfig {

    val destinosPadrao = listOf(
        "inicio",
        "biblioteca",
        "atualizacoes",
        "historico",
        "navegar",
        "mais",
    )

    // Nunca saem da barra: Inicio e a entrada do app,
    // Biblioteca e area essencial, Atualizacoes e
    // Historico sao abas separadas a pedido dele
    // (pacote 335, junto fica apertado) e Mais guarda
    // as configuracoes. So Navegar pode sair, e ele
    // continua alcancavel pela busca global.
    val essenciais = setOf(
        "inicio",
        "biblioteca",
        "atualizacoes",
        "historico",
        "mais",
    )

    val ocultosPadrao = emptySet<String>()

    // Limites da barra: no maximo as 6 abas, no
    // minimo as 5 essenciais.
    const val MAXIMO_VISIVEL = 6
    const val MINIMO_VISIVEL = 5

    fun ordem(salvo: String): List<String> {
        return HomeConfig.ordem(salvo, destinosPadrao)
    }

    // Valor ausente ou corrompido volta ao padrao com
    // seguranca; essencial nunca fica oculto.
    fun ocultos(salvo: String): Set<String> {
        if (salvo.isBlank()) return ocultosPadrao
        return HomeConfig.ocultos(salvo, destinosPadrao) -
            essenciais
    }

    fun visiveis(
        ordemSalva: String,
        ocultosSalvos: String,
    ): List<String> {
        val ocultos = ocultos(ocultosSalvos)
        val visiveis = ordem(ordemSalva)
            .filter { it !in ocultos }
            .toMutableList()
        // Teto do componente: se um valor antigo ou
        // corrompido mostrar demais, sai o nao
        // essencial do fim, nunca um essencial.
        while (visiveis.size > MAXIMO_VISIVEL) {
            val removivel = visiveis.lastOrNull {
                it !in essenciais
            } ?: break
            visiveis.remove(removivel)
        }
        return visiveis
    }
}
