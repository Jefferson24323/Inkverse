package eu.kanade.domain.ui.model

// INKVERSE pacote 351: estilo de container
// por aba, igual ao container do AniZen
// (Apache 2.0, adaptado com credito). La e
// um interruptor so pra todas as telas;
// aqui cada aba principal escolhe o seu.
// PADRAO e exatamente o visual de antes
// deste pacote: quem nao mexer nao ve
// mudanca nenhuma.
enum class EstiloContainer {
    PADRAO,
    CONTAINER,
    SIMPLES,
}

// As abas principais que escolhem estilo,
// na ordem da barra de baixo.
val ABAS_CONTAINER = listOf(
    "inicio",
    "biblioteca",
    "atualizacoes",
    "historico",
    "navegar",
    "mais",
)

// Le o guardado "aba=estilo,aba=estilo":
// aba ou estilo desconhecido sai, e aba
// sem escolha fica no padrao.
fun analisarEstilosContainer(
    guardado: String,
): Map<String, EstiloContainer> {
    if (guardado.isBlank()) return emptyMap()
    return guardado.split(",")
        .mapNotNull { parte ->
            val (aba, estilo) = parte.split("=", limit = 2)
                .takeIf { it.size == 2 } ?: return@mapNotNull null
            val valor = EstiloContainer.entries
                .firstOrNull { it.name == estilo.trim() }
                ?: return@mapNotNull null
            aba.trim().takeIf { it in ABAS_CONTAINER }
                ?.let { it to valor }
        }
        .toMap()
}

// Grava so quem saiu do padrao: voltar
// tudo pro padrao apaga a escolha.
fun codificarEstilosContainer(
    estilos: Map<String, EstiloContainer>,
): String {
    return ABAS_CONTAINER
        .mapNotNull { aba ->
            estilos[aba]
                ?.takeIf { it != EstiloContainer.PADRAO }
                ?.let { aba + "=" + it.name }
        }
        .joinToString(",")
}
