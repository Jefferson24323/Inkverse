# INKVERSE pacote 308 - conta: tabelas e
# primeira sincronizacao (Etapa 2)

Jefferson confirmou em 2027-01-01 17:28 que
a conta pegou no app e aparece conectada, e
autorizou o proximo passo: tabelas e
sincronizacao, depois a Comunidade (Etapa
4), em fatias. Desenho em ACCOUNT-SYNC-
DESIGN.md: preferencias, listas/favoritos e
progresso nesta ordem, RLS por usuario,
login opcional, midia fora.

Esta fatia prova o caminho inteiro sem
tocar na biblioteca dele (~94 mil animes,
11.041 obras de manga): o SQL entregue ao
dono pra colar no painel do Supabase (SQL
Editor, uma vez, pode rodar de novo sem
apagar nada) cria ink_perfis,
ink_preferencias e ink_progresso com RLS -
so conectado entra e cada conta so le e
grava as linhas dela; anon nao le nada. O
app ganha Sincronizacao em Configuracoes >
Conta INKVERSE: grava o perfil dele e le
de volta, so o dele, com a sessao dele e a
Publishable key ja salva no aparelho.
Secret/service_role nunca no app nem no
SQL. Tabela ainda nao criada vira mensagem
em portugues dizendo pra rodar o SQL.
Sem conta, nada roda e o app segue local.

Proximas fatias: preferencias de verdade,
listas/favoritos, progresso em lotes do que
mudou (nunca a biblioteca inteira), perfil
editavel e so entao a Comunidade com
denuncia, bloqueio e moderacao.

SQL da fatia (o mesmo do passo a passo
entregue ao dono):

```sql
create table if not exists public.ink_perfis (
  user_id uuid primary key
    references auth.users (id) on delete cascade,
  nome_exibicao text
    check (nome_exibicao is null
      or char_length(nome_exibicao) <= 60),
  bio text
    check (bio is null or char_length(bio) <= 280),
  visibilidade text not null default 'privado'
    check (visibilidade in ('privado', 'publico')),
  criado_em timestamptz not null default now(),
  atualizado_em timestamptz not null default now()
);

create table if not exists public.ink_preferencias (
  user_id uuid not null
    references auth.users (id) on delete cascade,
  chave text not null
    check (char_length(chave) between 1 and 120),
  valor jsonb not null default '{}'::jsonb,
  atualizado_em timestamptz not null default now(),
  primary key (user_id, chave)
);

create table if not exists public.ink_progresso (
  user_id uuid not null
    references auth.users (id) on delete cascade,
  obra_chave text not null
    check (char_length(obra_chave) between 1 and 500),
  tipo text not null
    check (tipo in ('manga', 'anime')),
  capitulo_ou_episodio double precision,
  posicao_segundos double precision,
  concluido boolean not null default false,
  apagado boolean not null default false,
  atualizado_em timestamptz not null default now(),
  primary key (user_id, obra_chave)
);

alter table public.ink_perfis
  enable row level security;
alter table public.ink_preferencias
  enable row level security;
alter table public.ink_progresso
  enable row level security;

revoke all on public.ink_perfis from anon;
revoke all on public.ink_preferencias from anon;
revoke all on public.ink_progresso from anon;

grant select, insert, update, delete
  on public.ink_perfis to authenticated;
grant select, insert, update, delete
  on public.ink_preferencias to authenticated;
grant select, insert, update, delete
  on public.ink_progresso to authenticated;

drop policy if exists ink_perfis_proprio
  on public.ink_perfis;
create policy ink_perfis_proprio
  on public.ink_perfis
  for all to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

drop policy if exists ink_preferencias_proprio
  on public.ink_preferencias;
create policy ink_preferencias_proprio
  on public.ink_preferencias
  for all to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

drop policy if exists ink_progresso_proprio
  on public.ink_progresso;
create policy ink_progresso_proprio
  on public.ink_progresso
  for all to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);
```
