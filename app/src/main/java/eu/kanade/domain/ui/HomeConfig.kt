package eu.kanade.domain.ui

// INKVERSE pacote 232 (Etapa 7): Home configuravel.
// Ordem e secoes/atalhos ocultos do Inicio principal,
// guardados so neste aparelho (conta por ultimo).
// Padrao identico ao visual aprovado nos prints.
object HomeConfig {

    val secoesPadrao = listOf(
        "banner",
        "atalhos",
        "descoberta",
        "continuar",
        "temporada",
        "depois",
        "sortear",
        "novidades",
        "universo",
        "descubra",
    )

    val atalhosPadrao = listOf(
        "mangas",
        "animes",
        "favoritos",
        "historico",
        "calendario",
    )

    // Ordem salva valida + itens novos do padrao no fim,
    // sem duplicar e sem perder secao futura.
    fun ordem(salvo: String, padrao: List<String>): List<String> {
        val salvos = salvo.split(",")
            .map { it.trim() }
            .filter { it in padrao }
            .distinct()
        return salvos + padrao.filter { it !in salvos }
    }

    fun ocultos(salvo: String, padrao: List<String>): Set<String> {
        return salvo.split(",")
            .map { it.trim() }
            .filter { it in padrao }
            .toSet()
    }

    fun mover(
        ordemAtual: List<String>,
        chave: String,
        delta: Int,
    ): List<String> {
        val indice = ordemAtual.indexOf(chave)
        val destino = indice + delta
        if (indice < 0 || destino !in ordemAtual.indices) {
            return ordemAtual
        }
        val nova = ordemAtual.toMutableList()
        nova[indice] = nova[destino]
        nova[destino] = chave
        return nova
    }
}
