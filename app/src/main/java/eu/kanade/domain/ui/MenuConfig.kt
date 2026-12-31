package eu.kanade.domain.ui

// INKVERSE pacote 236 (Etapa 7, documento do menu):
// personalizar o menu inferior do layout principal.
// Ordem e ocultos guardados so neste aparelho
// (conta por ultimo). Vazio = padrao dos prints:
// Inicio, Biblioteca, Historico, Navegar e Mais,
// com Atualizacoes fora da barra como sempre foi.
object MenuConfig {

    val destinosPadrao = listOf(
        "inicio",
        "biblioteca",
        "historico",
        "navegar",
        "atualizacoes",
        "mais",
    )

    // Nunca saem da barra: Inicio e a entrada do app,
    // Biblioteca e area essencial e Mais guarda as
    // configuracoes. Ocultar os outros nao quebra
    // rota: Historico tem atalho no Inicio, Navegar
    // e alcancado pela busca global e Atualizacoes
    // pela secao de novidades e notificacoes.
    val essenciais = setOf("inicio", "biblioteca", "mais")

    val ocultosPadrao = setOf("atualizacoes")

    // Limites do componente atual da barra: no maximo
    // 5 itens legiveis, no minimo os 3 essenciais.
    const val MAXIMO_VISIVEL = 5
    const val MINIMO_VISIVEL = 3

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
