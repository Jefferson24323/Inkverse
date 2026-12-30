package eu.kanade.domain.ui.model

// Layout do app escolhido em Configuracoes -> Aparencia. Muda a cara
// do app inteiro (fundo, cartoes, destaque, tipografia, espacamento,
// capas e barra de baixo); nenhuma funcao muda. Os nomes sao
// referencia visual generica, sem logo nem marca de outro app dentro
// do INKVERSE. As descricoes do seletor ficam nos recursos de idioma.
enum class AppLayout(val nome: String) {
    INKVERSE("INKVERSE"),
    NETFLIX("Netflix"),
    CRUNCHYROLL("Crunchyroll"),
    KOTOTORO("Kototoro"),
    PRIME_VIDEO("Prime Video"),
    DISNEY("Disney+"),
}
