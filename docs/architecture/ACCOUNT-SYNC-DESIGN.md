# Conta e sincronizacao — desenho (Etapa 2)

Entregavel 2 da Etapa 2. Fundacao minima entregue no
pacote 220; sincronizacao real ainda nao existe.

## Contrato neutro (ja no codigo)

- `eu.kanade.domain.account.ContaRepositorio`:
  interface independente de fornecedor com
  `configuracao()` e `estado()`.
- `EstadoConta`: `NAO_CONFIGURADA` (sem URL/chave,
  estado de fabrica) ou `DESCONECTADA` (configuracao
  salva no aparelho, sem sessao). Nao existe estado
  "conectada" enquanto o login nao existir de
  verdade — nada de tela falsa.
- `ContaLocalRepositorio`: le a configuracao das
  preferencias locais; nao faz rede.
- `ContaPreferences`: URL do projeto e chave publica
  (anon), vazias por padrao, guardadas so no
  aparelho. A tela Configuracoes > Conta INKVERSE
  recusa URL sem https e recusa chave com papel
  service_role antes de guardar.

## Desenho da sincronizacao (proxima fatia)

- Entidades candidatas, nesta ordem: preferencias,
  listas/favoritos e progresso (capitulo/episodio,
  posicao, assistido/lido). Midia e arquivos fora.
- Cada registro sincronizavel ganha ID estavel,
  `updatedAt` e versao; exclusao vira tombstone, nao
  some sem rastro.
- Fila local de mudancas com retry e backoff;
  offline continua funcionando e a fila anda quando
  a rede voltar.
- Conflito: vence o `updatedAt` maior por registro;
  progresso nunca regride (vale o maior avancado).
  Idempotencia por ID + versao, pra reenviar sem
  duplicar.
- Autorizacao no servidor: tabelas com RLS por
  usuario no Supabase; o cliente nunca e a unica
  barreira. A chave anon so identifica o projeto;
  quem manda e a sessao do usuario + RLS.
- Backup local continua como esta; sincronizacao
  nao substitui backup nem mexe em schema SQLDelight
  nesta etapa.
