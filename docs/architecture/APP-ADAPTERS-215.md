# Adaptadores em app — pacote 215 (secao HOME)

Fatia da fila da arquitetura: traduzir os destinos do
contrato de navegacao (`InkverseSection`/
`InkverseDestination`, em `:feature:home`) pras rotas
atuais do app (`TopLevelRoute`), uma secao de cada vez,
sem mudar tela nem rota visivel.

## O que ja existia

- Contrato `InkverseSection` (HOME/READ/WATCH/DISCOVER/
  PROFILE), `InkverseDestination` e reducer puro em
  `feature/home/.../navigation/InkverseNavigation.kt`.
- Mapeamento rota atual -> secao em
  `InkverseLegacySectionMapping.kt`
  (Inicio->HOME, Library/History->READ,
  Updates/Browse->DISCOVER, More->PROFILE), com teste,
  mas sem uso na UI e sem o caminho inverso.

## O que o 215 fez (primeira secao: HOME)

- `InkverseDestination.toTopLevelRoute()` no mesmo
  arquivo de adaptadores: destino da secao HOME resolve
  pra `TopLevelRoute.Inicio`; destino de secao ainda
  nao adaptada devolve `null` (quem chama mantem a rota
  atual), em vez de adivinhar rota.
- `TabEvent.Inicio` no `HomeScreen` passou a resolver
  pelo adaptador, com reserva pra rota atual: o
  comportamento visivel e o mesmo (abre o Inicio).
- Testes do caminho inverso e das secoes nao adaptadas.

## Proximas secoes (uma de cada vez)

READ (Library/History — destino precisa dizer qual das
duas), DISCOVER (Updates/Browse, idem), PROFILE (More)
e WATCH (sem aba dedicada, ver inventario do pacote
214). Cada uma entra no mesmo adaptador, com teste, sem
mover tela de lugar.
