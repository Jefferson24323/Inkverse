package eu.kanade.domain.extension.model

import eu.kanade.tachiyomi.extension.model.Extension

data class Extensions(
    val updates: List<Extension.Installed>,
    val loaded: List<Extension.Loaded>,
    val available: List<Extension.Available>,
    val notLoaded: List<Extension.NotLoaded>,
    // INKVERSE pacote 250: quantas extensoes o filtro
    // de idioma e o aviso de conteudo estao escondendo,
    // pra tela avisar com botao Mostrar.
    val hiddenByLanguage: Int = 0,
    val hiddenLanguages: Set<String> = emptySet(),
    val hiddenByContentWarning: Int = 0,
    // INKVERSE pacote 263: escondidas por idioma ou
    // 18+ guardadas a parte, so pra busca explicita
    // achar. Sem busca, fora da lista como antes.
    val hiddenAvailable: List<Extension.Available> = emptyList(),
    // INKVERSE pacote 296: tamanho bruto do
    // catalogo das lojas, antes de tirar as ja
    // instaladas. Zero e catalogo que nao
    // carregou, nao "tudo ja instalado".
    val catalogoTotal: Int = 0,
)
