# INKVERSE — Inkverse AI: privacidade e custos (pacote 219)

Documento da Etapa 3, sem codigo de producao: hoje
nenhum dado e enviado para provedor de IA, porque
nenhuma chamada de IA existe no aplicativo.

## Estado atual

- Dados enviados para IA: nenhum. Biblioteca,
  historico, progresso, identificadores de conta e
  preferencias nao saem do aparelho para modelo
  nenhum; as recomendacoes atuais sao locais
  (pacotes 187 e 212).
- Personalizacao com historico privado: nao existe
  e nao nasce ligada. Se um dia existir, exige
  consentimento explicito, minimizacao e interruptor
  visivel para desligar e apagar.
- Conversas: nao existem; quando existirem, o
  usuario podera apagar a conversa e desativar a
  IA, e prompts/respostas nao serao registrados em
  analytics por padrao.

## Decisoes pendentes (com a Etapa 2)

Estas respostas dependem do backend/gateway que o
Jefferson aprovar; nada foi presumido aqui:

- Quais dados seriam enviados ao gateway (pergunta
  do usuario e, no maximo, metadados publicos da
  obra selecionada), finalidade de cada um e base
  de consentimento aplicavel (LGPD).
- Retencao e exclusao de prompts/respostas no
  gateway, regiao e processador, e como o usuario
  exporta, apaga e revoga o acesso aos dados.
- Limites por conta/dispositivo, quotas, protecao
  contra abuso e estimativa de custo por uso, com
  teto que proteja o bolso de quem mantem o
  servico.
- Comportamento sem login: se a IA exigir conta da
  Etapa 2, o restante do app continua local e sem
  login obrigatorio, como o plano SuperApp manda.
- Politica de privacidade propria do INKVERSE
  cobrindo a IA antes de ligar qualquer chamada
  (hoje vale a do Mihon, registrada como pendente).

## Regras que ja valem

- Nenhuma chave privada no APK, BuildConfig,
  recursos, logs ou Git; chave de provedor so no
  servidor do gateway aprovado.
- Nenhum conteudo protegido integral (capitulos ou
  episodios) enviado ao modelo.
- Nenhum dado pessoal sem necessidade e
  consentimento explicito; metadado publico sempre
  preferido a dado do usuario.
