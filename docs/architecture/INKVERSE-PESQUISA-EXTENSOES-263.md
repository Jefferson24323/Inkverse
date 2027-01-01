# INKVERSE — pesquisar extensoes acha (pacote 263)

Relato do Jefferson em 2027-01-01: "quando pesquiso
extensoes, nao aparece" (sem dizer o lado).

## Causa conferida no codigo

- Manga: `GetExtensionsByType` removia do catalogo
  o que o filtro de idioma e o aviso de conteudo
  18+ escondiam ANTES da busca; o predicado da tela
  so comparava com o que sobrou. Extensao fora do
  idioma ligado nunca aparecia pesquisando, e a
  contagem de escondidas nao passava pela busca.
- Anime: a lista de Extensoes filtrava idioma
  ativo, 18+ e loja oculta (catalogo dela fora da
  lista, pacote 249) antes de combinar com a busca;
  na aba Fontes, fonte desativada sumia da busca.
- Os dois lados comparavam com acento e espaco
  exatos ("manga livre" nao achava "MangaLivre").

## Correcao

- Busca explicita atravessa idioma, 18+, loja
  oculta e fonte desativada, nos dois lados, pra
  instalada e pra catalogo. Sem busca, a lista
  segue exatamente como ele escolheu, com o aviso
  de escondidas e o Mostrar do pacote 250; durante
  a busca o aviso some porque o resultado aparece.
- Comparacao sem acento, caixa nem espaco, e a
  busca tambem casa pacote, idioma, loja e fonte.
- Manga: escondidas por idioma/18+ ficam guardadas
  a parte (`hiddenAvailable`) so pra busca achar.
  Anime: catalogo de loja oculta fica guardado no
  estado (`extensoesLojaOculta`) so pra busca.
- Nenhuma protecao afrouxada: instalar continua
  igual, loja oculta continua fora da lista sem
  busca e nada e cadastrado ou ligado sozinho.
