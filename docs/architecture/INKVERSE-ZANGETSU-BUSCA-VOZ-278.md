# INKVERSE — Zangetsu: busca por voz
# (pacote 278)

Zip do Jefferson em 2027-01-01
(Zangetsu-main_10_2zj6.zip, copia datada em
repo-zip/Zangetsu-main-2027-01-01.zip), logo
depois do Yugen (pacote 277).

## O que o Zangetsu e

App Flutter (Dart) de anime, filmes, series,
manga e light novels num app so, com tres
modos (Streaming, Manga e Novel), fontes por
extensao/plugin que a pessoa cadastra
(CloudStream, Aniyomi, Mihon, LNReader,
Stremio, Nuvio), trackers, downloads,
calendario, estatisticas, perfis com trava,
assistir junto, conta e sincronizacao por
Supabase, Android TV, iOS e Windows beta.
Sem conteudo embutido: ele se apresenta como
ferramenta de acompanhar e organizar.
Licenca GPL-3.0: codigo dele nao entra no
INKVERSE; so comportamento, com codigo
proprio, como Animiru, Project Nox e Yugen.

## O que ja existia (nao refeito)

- Manga e anime com fontes por repositorio
  cadastrado, busca global e unica com chips
  Fixado/Todas/Ha resultados, biblioteca,
  historico, downloads, calendario de
  lancamentos, estatisticas e retrospectiva,
  elenco/personagens, trailer, widgets,
  bloqueio biometrico, busca nas
  configuracoes, conta Supabase com login e
  atualizacao propria pelas releases.
- Player MPV com pular abertura, failover de
  servidor, miniatura ao arrastar e PiP.
- Progresso de tracker que nunca anda pra
  tras (277, fatia do Yugen).

## O que faltava e entrou

No Zangetsu a pesquisa tem busca por voz. No
INKVERSE nao existia. Entrou o microfone na
barra de pesquisa compartilhada
(SearchToolbar), entao vale na biblioteca,
historico, fonte aberta, busca global e
busca unica, manga e anime pela mesma barra
(regra dele: tudo que pega no manga pega no
anime). Usa o reconhecimento de fala do
proprio Android: sem permissao nova de
microfone, sem chave e sem servico nosso; o
texto falado entra no campo e busca igual ao
digitado. Aparelho sem reconhecimento de
fala: o toque nao faz nada, sem erro na tela.
Icone mic novo na colecao rounded dos
Material Symbols (Apache-2.0).

## Fila do Zangetsu (proximas fatias)

1. Assistir junto (sala sincronizada): so
   depois da conta validada e da Comunidade
   (Etapa 4), que e a pre-condicao dele.
2. Perfis de espectador com trava, sem
   misturar biblioteca/progresso entre eles.
3. Leitor de light novel com texto pra fala
   e exportar EPUB (casa com a fila do
   Yugen, itens 1 e 2).
4. Debrid (TorBox) com a chave da propria
   pessoa, guardada so no aparelho, igual
   OpenSubtitles e Supabase.
5. Formatos de plugin Stremio/Nuvio/
   CloudStream como fonte cadastrada, so
   compatibilidade generica.
6. Presenca no Discord (mostrar o que esta
   assistindo/lendo), com a conta dele.

Fora da fila: nome/marca do Zangetsu, fonte
embutida, scraping especifico, Android TV e
controle remoto companheiro (TV adiada pelo
Jefferson em 2026-12-30) e versoes iOS/
Windows.
