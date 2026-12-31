# Adaptadores em app — pacote 223 (secao PROFILE)

Quarta secao dos adaptadores em `app` (fila do pacote
215: READ, DISCOVER, PROFILE, WATCH, uma de cada vez
no mesmo adaptador), sem mudar tela nem rota visivel.
Conta/sincronizacao segue por ultimo, por decisao do
Jefferson em 2026-12-31 ("deixa a conta por ultimo",
pacote 221): nada de login, tabelas ou sincronizacao
agora.

## O que ja existia

- HOME adaptada no pacote 215, READ no 221 e DISCOVER
  no 222: `InkverseDestination.toTopLevelRoute()`
  resolve HOME e READ/DISCOVER pela chave, devolvendo
  `null` pras secoes nao adaptadas e chave
  desconhecida.
- PROFILE mapeia uma rota atual so (More), mas a
  chave do destino continua dizendo qual: "more" pro
  Mais; qualquer outra chave, `null`, no mesmo padrao
  das secoes anteriores.

## O que o 223 fez (secao PROFILE)

- Adaptador: destino PROFILE com chave "more" resolve
  pra `TopLevelRoute.More`; qualquer outra chave,
  `null`. WATCH segue `null` ate a vez dela (sem aba
  dedicada, ver inventario do pacote 214).
- `TabEvent.More` no `HomeScreen` passou a resolver
  pelo adaptador, com reserva pra rota atual e o
  mesmo efeito de antes (abrir downloads quando
  pedido): comportamento visivel identico.
- Testes: destino PROFILE da chave "more", chave
  desconhecida devolvendo `null` e a secao ainda nao
  adaptada (WATCH) em `null`.

## Proxima secao (uma de cada vez)

WATCH (sem aba dedicada, ver inventario do pacote
214). Conta/sincronizacao por ultimo, por decisao do
proprietario; Etapas 3 e 4 bloqueadas atras dela.
