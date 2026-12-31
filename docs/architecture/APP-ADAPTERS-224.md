# Adaptadores em app — pacote 224 (secao WATCH)

Ultima secao dos adaptadores em `app` (fila do pacote
215: READ, DISCOVER, PROFILE, WATCH, uma de cada vez
no mesmo adaptador), sem mudar tela nem rota visivel e
sem criar aba WATCH dedicada. Conta/sincronizacao
segue por ultimo, por decisao do Jefferson em
2026-12-31 ("deixa a conta por ultimo", pacote 221):
nada de login, tabelas ou sincronizacao agora.

## O que ja existia

- HOME (215), READ (221), DISCOVER (222) e PROFILE
  (223) adaptadas: `InkverseDestination
  .toTopLevelRoute()` resolve essas secoes pela chave
  e devolvia `null` pra WATCH.
- Inventario do pacote 214: o anime ja entra por
  todas as telas principais com a divisao
  Mangas | Animes; aba WATCH dedicada duplicaria
  Biblioteca/Historico/Navegar de animes. Recomendacao
  registrada: nao criar a aba agora.
- Contrato `WatchRoute` (Discover/Library/Details/
  Player) em `:feature:watch`, sem UI propria.

## O que o 224 fez (secao WATCH)

- Adaptador: destino WATCH resolve pela chave pras
  rotas atuais que ja hospedam o anime:
  "discover" pro Navegar, "library" pra Biblioteca,
  "history" pro Historico e "updates" pras
  Atualizacoes. Qualquer outra chave, `null` — em
  especial detalhes e player, que nao sao aba e nao
  se adivinham a partir de uma rota de topo; quem
  chama mantem a rota atual, no mesmo padrao das
  secoes anteriores. Nenhuma aba nova foi criada e a
  divisao Mangas | Animes fica como esta: a rota de
  topo so diz a tela, o lado anime continua sendo
  escolhido pelo fluxo existente.
- `TabEvent.Library` com `anime = true` no
  `HomeScreen` passou a resolver pelo adaptador da
  secao WATCH (chave "library"), com reserva pra rota
  atual e os mesmos efeitos de antes (busca na
  biblioteca e mostrar animes): comportamento
  visivel identico. Sem `anime`, segue pela secao
  READ como antes.
- Testes: destinos WATCH das quatro chaves e chave
  desconhecida/detalhes devolvendo `null`. Nao resta
  secao sem adaptador: o teste das secoes nao
  adaptadas saiu, substituido pelo da WATCH.

## Fila encerrada

Com o 224 fecham as cinco secoes do adaptador
(HOME, READ, DISCOVER, PROFILE, WATCH). Conta/
sincronizacao por ultimo, por decisao do
proprietario; Etapas 3 e 4 bloqueadas atras dela.
Se um dia ele quiser a aba WATCH dedicada, o
adaptador ja resolve os destinos e as telas de anime
nao precisam mudar de lugar.
