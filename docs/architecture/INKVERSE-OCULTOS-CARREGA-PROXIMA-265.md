# INKVERSE — pagina oculta carrega a proxima (pacote 265)

Pedido do Jefferson em 2027-01-01, com print da
fonte MissAV aberta no Popular mostrando "Todos os
titulos daqui ja estao na sua biblioteca e estao
ocultos pela sua configuracao." com os botoes
Mostrar e Carregar mais: "Era pra mostra as que
nao coloquei na biblioteca".

## Causa

- Com "Ocultar titulos que ja estao na biblioteca"
  ligado (pacote 192), a tela da fonte de anime
  filtrava a pagina carregada e, se ela inteira
  estava salva, parava no aviso do pacote 258
  esperando toque em Carregar mais, em vez de
  buscar as paginas seguintes ate achar titulo
  fora da biblioteca.
- O mesmo beco existia onde a busca pega uma
  pagina por fonte: busca global, Feed e busca
  unica de anime mostravam a fileira vazia com o
  aviso, e a busca unica de manga idem.
- Na fonte de manga, o filtro rodava depois da
  pagina do Paging: pagina inteira favorita virava
  tela vazia de "nenhum resultado".

## Correcao

- Fonte de anime (Popular, Recentes e busca):
  pagina toda oculta carrega a proxima sozinha,
  mostrando "Procurando titulos fora da sua
  biblioteca...", com teto de 10 paginas seguidas
  por listagem e respeitando o fim da lista e erro
  de paginacao. O aviso com Mostrar/Carregar mais
  so aparece se nao achar nada ou bater no teto;
  Carregar mais na mao zera o teto e procura outro
  tanto. Mostrar continua valendo so na listagem.
- Busca global, Feed e busca unica de anime:
  ajudante unico `buscarAnimesAteVisivel` busca
  paginas seguintes enquanto tudo estiver salvo,
  mesmo teto de 10, e a fileira mostra primeiro
  os que nao estao na biblioteca. Com a opcao
  desligada, e uma pagina so, igual a antes.
- Busca unica de manga: mesmo laco, pelo
  favorito ja calculado de cada obra.
- Fonte de manga: o ocultar entrou no
  `BaseSourcePagingSource`, que busca paginas
  seguintes dentro do mesmo carregamento enquanto
  a pagina inteira for favorita, teto de 10
  paginas por carregamento; o filtro ao vivo da
  tela continua. Pagina vazia com a proxima ainda
  carregando mostra a tela de espera, nao a vazia.
- A opcao dele nao e desligada, o padrao nao muda
  e nenhuma protecao e afrouxada. Sem migracao,
  nada apagado. Texto novo nos tres idiomas.
