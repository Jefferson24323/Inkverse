# INKVERSE — chave Publishable nova (pacote 268)

Relato do Jefferson em 2027-01-01, colando a
chave do projeto novo dele no Supabase:
"quando copio ela na vai o ok fica cinza como
si proibisse de usar".

## Causa conferida no codigo

- A validacao da fundacao (pacotes 220/261) nao
  barrava a chave nova: `chavePareceServiceRole`
  so recusava texto com `service_role` ou JWT
  com esse papel no payload. A publishable
  (`sb_publishable_...`) passava.
- Quem deixava o OK cinza sem explicar era o
  dialogo generico de texto das configuracoes:
  OK so habilita com texto diferente do ja
  salvo e nao vazio. Valor igual ao salvo, ou
  colagem que nao entrou, virava OK cinza sem
  motivo nenhum na tela.
- A tela so falava da chave anon antiga e da
  `service_role`; projeto novo do Supabase usa
  Publishable (`sb_publishable_`) e Secret
  (`sb_secret_`), sem anon/service_role na tela
  de API Keys.

## Correcao

- Dialogo proprio pra URL e chave na tela Conta
  INKVERSE: espacos e quebras de linha da
  colagem sao removidos na hora, e o campo diz
  o motivo quando o OK esta cinza — valor ja
  salvo, URL invalida, formato de chave
  invalido ou chave secreta recusada.
- Aceitas: publishable nova (`sb_publishable_`)
  e anon antiga (JWT com papel anon). Recusadas
  com mensagem clara: Secret (`sb_secret_`) e
  service_role (texto ou papel no JWT). Vazio
  continua limpando o campo.
- Cliente de auth com a mesma validacao e a
  mesma limpeza, pra valor guardado torto nao
  virar chamada quebrada.
- Cabecalhos conferidos na documentacao do
  Supabase: a publishable vai so no cabecalho
  `apikey`; `Authorization: Bearer` e so o
  token do usuario logado. O app ja fazia assim
  (sem Authorization no entrar/criar/renovar, e
  com o token da sessao no sair), entao nenhum
  cabecalho muda.

Sem migracao, nada apagado, nenhuma chave no
codigo nem no repositorio: URL e chave publica
continuam so neste aparelho, coladas pelo dono.
