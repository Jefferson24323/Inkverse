# INKVERSE conta: login de verdade (pacote 261)

Decisao nova do Jefferson em 2027-01-01: comecar a
conta agora pra destravar a Comunidade (Etapa 4),
substituindo o "deixa a conta por ultimo" de
2026-12-31. Backend continua o Supabase que ele
escolheu; a Comunidade vem atras da conta.

## O que esta fatia faz

- Login e criar conta por e-mail e senha no Supabase
  Auth por REST (`/auth/v1/token?grant_type=password`
  e `/auth/v1/signup`), com o OkHttp que o app ja tem
  e nenhum SDK novo.
- Usa so a URL e a chave publica (anon) coladas pelo
  dono em Configuracoes -> Conta INKVERSE, guardadas
  so neste aparelho (fundacao do pacote 220, recusa
  de service_role intacta). Nenhuma chave privada ou
  token no codigo nem no repositorio.
- Sessao (e-mail, token de acesso, token de
  renovacao e validade) guardada so neste aparelho;
  senha nunca guardada. Renovacao automatica quando
  a sessao vence; recusada, limpa e o app segue
  local. Sair da conta avisa o Supabase e limpa a
  sessao local.
- Estado conectado de verdade na tela, com o e-mail
  da sessao. Cliente HTTP proprio, sem interceptor
  de log, pra token nao ir parar em log.
- Local-first intacto: sem conta o app funciona
  inteiro; login nunca e obrigatorio. Cadastro com
  confirmacao de e-mail ligada no Supabase mostra
  aviso pra confirmar o e-mail antes de entrar.

## O que falta (proximas fatias)

- Ele criar o projeto no Supabase e colar URL +
  chave anon public no app (passo a passo entregue
  a ele; projeto ainda nao criado ate onde se sabe).
- Tabelas e regras RLS desenhadas e validadas antes
  de qualquer sincronizacao (preferencias, listas,
  progresso), depois Inkverse AI (Etapa 3) e
  Comunidade (Etapa 4), cada uma atras da conta.
