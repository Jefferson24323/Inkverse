# INKVERSE — Inkverse AI: modelo de ameacas (pacote 219)

Documento da Etapa 3, sem codigo de producao:
descreve as ameacas e mitigacoes que a
implementacao futura precisa cumprir e testar
antes de ligar qualquer chamada remota.

## Ativos

- Dados do usuario no aparelho: biblioteca,
  historico, progresso, preferencias e tokens de
  servicos que ele conectou.
- Chaves do provedor de modelo, que so podem
  existir no servidor do gateway aprovado.
- Integridade da biblioteca: listas, favoritos e
  progresso nao podem mudar sem confirmacao.
- Custo e disponibilidade do gateway.

## Ameacas e mitigacoes

- Prompt injection por metadado: sinopse,
  descricao, comentario, pagina de fonte e
  resultado de busca sao dados nao confiaveis,
  nunca instrucao de sistema. Mitigacao: delimitar
  e rotular o conteudo recuperado, instrucao de
  sistema fixa no gateway e testes com metadado
  malicioso tentando mandar revelar dados, executar
  ferramentas ou ignorar politicas.
- Extracao de dados: pergunta ou metadado tentando
  fazer o assistente vazar biblioteca, historico,
  tokens, prompts internos ou dados de outro
  usuario. Mitigacao: minimizacao (so metadado
  publico e o que o usuario digitar), nenhum acesso
  do modelo a ferramentas de leitura do aparelho e
  isolamento por conta no gateway.
- Acao nao autorizada: modelo propondo apagar,
  publicar, comprar ou alterar progresso.
  Mitigacao: o assistente so propoe; qualquer
  alteracao de lista exige confirmacao explicita na
  interface, e acoes destrutivas nem sao oferecidas.
- Vazamento de segredo: chave no APK ou no Git
  seria extraida. Mitigacao: chave somente no
  servidor, gateway autenticado, nenhum segredo em
  log, BuildConfig ou recurso.
- Abuso e custo: uso automatizado estourando quota
  e conta do provedor. Mitigacao: autenticacao,
  limite de taxa e de tamanho, timeout,
  cancelamento, teto por conta/dispositivo e
  desligamento rapido da capacidade no gateway e
  no aplicativo.
- Fato inventado: resposta afirmando sinopse,
  autor ou disponibilidade sem fonte. Mitigacao:
  citar a origem do metadado, separar fato de
  sugestao e sinalizar quando nao houver dados.
- Conteudo protegido: envio de capitulo/episodio
  integral ao modelo. Mitigacao: fora do escopo;
  so metadados publicos e texto do usuario.

## Testes exigidos ao implementar

- Metadado com instrucao maliciosa nao muda o
  comportamento nem vaza dado.
- Tentativa de extracao de historico/biblioteca e
  de prompt interno e recusada.
- Proposta de lista nao altera nada sem
  confirmacao; cancelar nao deixa rastro.
- Offline, timeout, limite atingido e erro do
  gateway mostram estado proprio sem travar o app.
- Desligar a IA e apagar a conversa removem o
  acesso e os dados locais da conversa.
