# Adaptadores em app — pacote 222 (secao DISCOVER)

Terceira secao dos adaptadores em `app` (fila do pacote
215: READ, DISCOVER, PROFILE, WATCH, uma de cada vez
no mesmo adaptador), sem mudar tela nem rota visivel.
Conta/sincronizacao segue por ultimo, por decisao do
Jefferson em 2026-12-31 ("deixa a conta por ultimo",
pacote 221): nada de login, tabelas ou sincronizacao
agora.

## O que ja existia

- HOME adaptada no pacote 215 e READ no 221:
  `InkverseDestination.toTopLevelRoute()` resolve HOME
  e READ pela chave ("library"/"history"), devolvendo
  `null` pras secoes nao adaptadas e chave
  desconhecida.
- DISCOVER mapeia duas rotas atuais (Updates e
  Browse), entao a chave do destino distingue
  "updates" de "browse", como na READ.

## O que o 222 fez (secao DISCOVER)

- Adaptador: destino DISCOVER com chave "updates"
  resolve pra `TopLevelRoute.Updates`; com chave
  "browse", pra `TopLevelRoute.Browse`; qualquer
  outra chave, `null`. WATCH e PROFILE seguem `null`
  ate a vez delas.
- `TabEvent.Updates` e `TabEvent.Browse` no
  `HomeScreen` passaram a resolver pelo adaptador,
  com reserva pras rotas atuais e o mesmo efeito de
  antes (abrir extensoes no Navegar): comportamento
  visivel identico.
- Testes: destinos DISCOVER das duas chaves, chave
  desconhecida devolvendo `null` e secoes ainda nao
  adaptadas (WATCH/PROFILE) em `null`.
- Etapa 4 (Comunidade) registrada com o bloqueio:
  ver `docs/implementation/ETAPA-4-ORIENTACOES-PARA-IMPLEMENTACAO.md`.

## Proximas secoes (uma de cada vez)

PROFILE (More) e WATCH (sem aba dedicada, ver
inventario do pacote 214). Conta/sincronizacao por
ultimo, por decisao do proprietario; Etapas 3 e 4
bloqueadas atras dela.
