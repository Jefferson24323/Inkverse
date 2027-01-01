# Conta e sincronizacao — decisao de backend (Etapa 2)

Decisao registrada em 2026-12-31 pelo Jefferson, dono
do INKVERSE: **Supabase**. Este documento cumpre o
entregavel 1 da Etapa 2
(`docs/implementation/ETAPA-2-ORIENTACOES-PARA-IMPLEMENTACAO.md`).

## Comparacao resumida

Fontes oficiais consultadas na decisao (2026-12-31):
documentacao do Supabase (https://supabase.com/docs),
do Firebase (https://firebase.google.com/docs) e o
plano SuperApp do pacote 214.

- **Supabase (escolhido)**: Postgres de verdade,
  autenticacao pronta, regras de seguranca por linha
  (RLS) no servidor, plano gratuito generoso, regiao
  na America do Sul e codigo aberto — sair depois
  levando os dados e viavel. O gateway futuro da
  Etapa 3 (Inkverse AI) pode morar nas funcoes do
  proprio Supabase, guardando as chaves no servidor.
- **Firebase**: login e banco prontos e conhecidos,
  mas os dados ficam no formato do Google e o
  `google-services.json` atual ainda aponta pro
  projeto antigo `mihonapp`, que teria que ser
  trocado. Amarra mais a saida.
- **Backend proprio**: controle total, mas custo
  mensal de hospedagem e manutencao continua. Peso
  sem necessidade nesta fase.

## Regras que a decisao nao muda

- Local-first: o app funciona inteiro sem conta e
  sem rede; login nunca e obrigatorio pras funcoes
  locais.
- Nenhuma chave privada no aplicativo: a chave
  publica (anon) so entra colada pelo dono nas
  configuracoes, guardada so no aparelho; a chave de
  servico (service_role) nunca entra no APK nem no
  Git.
- Nenhum SDK nesta fundacao (pacote 220): contrato
  neutro primeiro, conexao de verdade so depois que
  o projeto Supabase do dono existir e as tabelas e
  regras RLS forem desenhadas e validadas.
- Sem sincronizar midia/arquivos; primeiras
  entidades candidatas sao preferencias,
  listas/favoritos e progresso, com IDs estaveis,
  updatedAt, tombstones e resolucao de conflitos
  (ver `ACCOUNT-SYNC-DESIGN.md`).

## Decisao nova (pacote 261, 2027-01-01)

O Jefferson decidiu comecar a conta agora pra
destravar a Comunidade, substituindo o "deixa a
conta por ultimo" de 2026-12-31. Login por e-mail
e senha no Supabase Auth entrou no pacote 261,
sobre esta fundacao; tabelas, RLS e sincronizacao
continuam dependendo do projeto dele criado e
validadas antes de ligar, e a Comunidade (Etapa 4)
vem atras da conta.
