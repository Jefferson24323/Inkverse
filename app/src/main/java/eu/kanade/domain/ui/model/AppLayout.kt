package eu.kanade.domain.ui.model

// Layout do app escolhido em Configuracoes -> Aparencia. So muda a cara
// das telas (barra de baixo, cantos dos cartoes e das capas); nenhuma
// funcao muda. Os nomes sao referencia visual generica, sem logo nem
// marca de outro app dentro do INKVERSE.
enum class AppLayout(val nome: String, val descricao: String) {
    INKVERSE("INKVERSE", "O visual atual, pilula flutuante roxo/ciano"),
    NETFLIX("Netflix", "Barra reta escura e cantos quase quadrados"),
    CRUNCHYROLL("Crunchyroll", "Barra reta e destaque na aba escolhida"),
    KOTOTORO("Kototoro", "Pilula flutuante e cantos bem redondos"),
    PRIME_VIDEO("Prime Video", "Barra reta com pilula solida na aba"),
    DISNEY("Disney+", "Pilula flutuante redonda e cartoes suaves"),
}
