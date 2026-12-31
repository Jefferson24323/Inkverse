# Adaptadores em app — pacote 221 (secao READ)

Segunda secao dos adaptadores em `app` (fila do pacote
215: READ, DISCOVER, PROFILE, WATCH, uma de cada vez
no mesmo adaptador), sem mudar tela nem rota visivel.

## Decisao do proprietario: conta por ultimo

Em 2026-12-31 o Jefferson disse "deixa a conta por
ultimo": conta/sincronizacao (Etapa 2, Supabase, cuja
fundacao entrou no pacote 220) fica por ultimo. Nao
montar login, tabelas nem sincronizacao agora e nao
cobrar a criacao do projeto no Supabase. A Etapa 3
(Inkverse AI) segue bloqueada atras dela. A fila segue
pelas secoes restantes do adaptador.

## O que ja existia

- HOME adaptada no pacote 215:
  `InkverseDestination.toTopLevelRoute()` resolve
  HOME para `TopLevelRoute.Inicio` e devolve `null`
  pras secoes nao adaptadas; `TabEvent.Inicio` ja
  resolve pelo adaptador.
- READ mapeia duas rotas atuais (Library e History),
  entao o destino precisa dizer qual das duas: a
  chave (`key`) do destino distingue "library" de
  "history". Chave desconhecida devolve `null`, pra
  quem chama manter a rota atual em vez de adivinhar.

## O que o 221 fez (secao READ)

- Adaptador: destino READ com chave "library"
  resolve pra `TopLevelRoute.Library`; com chave
  "history", pra `TopLevelRoute.History`; qualquer
  outra chave, `null`. WATCH, DISCOVER e PROFILE
  seguem `null` ate a vez delas.
- `TabEvent.Library` e `TabEvent.History` no
  `HomeScreen` passaram a resolver pelo adaptador,
  com reserva pras rotas atuais e os mesmos efeitos
  de antes (busca na biblioteca, mostrar animes):
  comportamento visivel identico.
- Testes: destinos READ das duas chaves, chave
  desconhecida devolvendo `null` e secoes ainda nao
  adaptadas (WATCH/DISCOVER/PROFILE) em `null`.

## Proximas secoes (uma de cada vez)

DISCOVER (Updates/Browse, chave distingue as duas),
PROFILE (More) e WATCH (sem aba dedicada, ver
inventario do pacote 214). Conta/sincronizacao por
ultimo, por decisao do proprietario.
