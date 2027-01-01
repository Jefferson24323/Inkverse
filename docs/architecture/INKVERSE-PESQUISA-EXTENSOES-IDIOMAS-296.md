# INKVERSE — Pesquisa de extensoes e
# idiomas da folha Filtrar (pacote 296)

Relatos do Jefferson em 2027-01-01: as
14:05, pesquisando fonte pra instalar que
ele sabe que existe, so aparecia a que ele
ja tinha; as 14:07, com print da folha
Filtrar, pediu mostrar quais fontes tem em
cada idioma e disse sentir falta de outros
idiomas.

## Causas conferidas no codigo

- Anime: ao montar o catalogo, extensoes
  de mesmo nome e idioma vindas de pacotes
  ou lojas diferentes eram juntadas numa
  so. Se uma ja estava instalada, as
  outras copias eram descartadas ali,
  antes da busca; sem instalada, ficava
  so a de maior versao. A copia da outra
  loja sumia sem aviso, e pesquisar o
  nome achava so a instalada.
- Manga: a copia de outra loja ja ficava
  (pacote 263 atravessa idioma, 18+ e
  loja oculta na busca). O buraco era o
  catalogo nao carregar: a lista ficava
  so com as instaladas e o aviso era um
  toast passageiro, entao a pesquisa
  parecia nao achar fonte pra instalar.
- Folha Filtrar do anime: os idiomas e as
  contagens vinham so do catalogo visivel
  ja deduplicado. Idioma presente so em
  loja oculta, so dentro de extensao
  multi-idioma, so em fonte instalada
  fora do catalogo, ou com codigo vazio,
  nao aparecia; codigo vazio aparecia sem
  nome nenhum.
- Folha Filtrar do manga: os idiomas
  vinham so do catalogo pra instalar, sem
  contagem e sem as fontes de cada um;
  idioma so de fonte instalada nao
  aparecia, e catalogo vazio virava tela
  vazia sem motivo.

## O que entrou

- Anime: o catalogo inteiro por pacote
  fica guardado a parte pra busca
  explicita. Pesquisar mostra tambem a
  copia nao instalada de mesmo nome de
  outra loja, com o selo da loja; sem
  busca, a lista continua como antes, uma
  vez so por nome e idioma.
- Anime: o filtro de idiomas passa a
  valer tambem pelo idioma das fontes de
  dentro da extensao multi-idioma, nao
  so pelo idioma geral dela.
- Anime: o aviso de loja que nao leu
  ganha botao Tentar de novo ao lado.
- Manga: catalogo das lojas vazio (nao
  carregou ou nenhuma loja cadastrada)
  ganha aviso fixo no topo da lista
  dizendo o motivo provavel, com Tentar
  de novo, em vez de so mostrar as
  instaladas em silencio.
- Folha Filtrar dos dois lados: todo
  idioma presente nas lojas cadastradas
  aparece, com contagem de extensoes,
  incluindo loja oculta, fonte instalada
  e idioma de dentro de extensao
  multi-idioma; codigo sem traducao
  mostra nome legivel, e codigo vazio
  vira "Idioma da fonte". Tocar em
  Mostrar num idioma expande a lista das
  fontes daquele idioma, instaladas
  marcadas, sem sair da folha. O
  interruptor de cada idioma continua o
  mesmo.

Nada esconde por padrao: o que ficar fora
da lista sem busca continua avisado com
Mostrar (pacote 250), e a busca explicita
continua atravessando idioma, 18+ e loja
oculta (pacote 263).
