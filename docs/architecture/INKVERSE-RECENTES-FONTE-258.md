# INKVERSE pacote 258 — Recentes da fonte vazio

Print do Jefferson (2027-01-01 02:45): AniBunker
aberta, aba Recentes mostrando "A fonte nao devolveu
nenhum anime."; ele confirmou "So Recentes vem
vazio" — Popular e busca funcionam.

## Conferencia

- O chip Recentes so aparece quando
  `fonte.supportsLatest` e verdadeiro (lido na carga
  em `FonteAnimeCarregada.suportaRecentes`, com rede
  de seguranca).
- A tela chama `fonte.getLatestUpdates(pagina)` com
  pagina 1, o mesmo desenho do Popular com
  `getPopularAnime` — metodo e pagina certos da API
  da fonte (lib 12-17, `AnimeCatalogueSource` /
  `AnimeHttpSource.latestUpdatesRequest/Parse`).
- "Ocultar titulos que ja estao na biblioteca" nao
  era a causa deste print: pagina toda oculta ja cai
  no aviso do pacote 192; o vazio generico so aparece
  quando a fonte devolve lista vazia mesmo (depois da
  sanitizacao de url/titulo).
- Conclusao: quem devolveu vazio foi a extensao/site
  da fonte no caminho de recentes dela. Isso nao tem
  conserto generico no app sem inventar resultado; o
  que faltava era a tela dizer isso com caminho.

## O que muda

- Recentes vazio: mensagem propria (site da fonte ou
  extensao desatualizada) com **Tentar de novo** e
  **Ver Popular**; Popular vazio ganha Tentar de
  novo; busca vazia continua igual.
- Fonte sem suporte a recentes: mensagem propria em
  vez do vazio generico, se a tela cair nesse modo.
- Pagina toda oculta pela biblioteca: botao
  **Mostrar** ao lado do Carregar mais do pacote 192;
  mostrar vale so nesta listagem e listagem nova
  volta a ocultar, sem desligar a opcao.
- Textos novos `ink_fonte_sem_recentes` e
  `ink_recentes_vazio_fonte` nos tres idiomas;
  Mostrar, Tentar de novo e Popular reusam os que ja
  existem. Sem migracao, nada apagado.

## Limite honesto

Se a extensao continua devolvendo recentes vazio
depois de atualizar, o conserto e na extensao/site
dela; o app mostra o que a fonte devolve, sem
inventar titulo.
