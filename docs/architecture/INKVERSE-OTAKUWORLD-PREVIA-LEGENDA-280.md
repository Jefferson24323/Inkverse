# INKVERSE — OtakuWorld, NHApp e AniHyou
# conferidos, previa da legenda (pacote 280)

Zips que o Jefferson mandou em 2027-01-01:
OtakuWorld-develop_11_9yli.zip,
NHApp-master.zip e
AniHyou-android-master_12_r628.zip, copias
datadas em repo-zip. Nenhum zip subiu inteiro
e nenhum codigo foi copiado.

## O que cada um e, e a licenca

- OtakuWorld: familia de apps (MangaWorld,
  AnimeWorld, NovelWorld e TV) pra ler manga,
  assistir anime e ler novel, com extensoes
  Mihon/Aniyomi/LNReader, sincronizacao pelo
  Supabase do proprio usuario e sem conteudo
  embutido. Licenca Apache 2.0: adaptar com
  credito; aqui a ideia entrou com codigo
  proprio.
- AniHyou: cliente nao oficial do AniList
  (listas, calendario de lancamentos,
  notificacoes, atividades, resenhas, forum,
  personagens, equipe e estudio). Licenca
  GPLv3: so comportamento de referencia,
  codigo proprio.
- NHApp: cliente Android (React Native) de
  um site adulto especifico, com favoritos,
  historico, downloads, tags e comentarios.
  Sem arquivo de licenca no zip: so
  comportamento de referencia, e a fonte
  embutida dele nao cabe no INKVERSE (fonte
  aqui e cadastrada pelo usuario).

## O que ja existia (nao refeito)

- Fontes/lojas cadastradas pelo usuario nos
  dois lados, busca global e busca unica,
  biblioteca com rolagem rapida por arrastar,
  historico, downloads, categorias, listas,
  notas por titulo, biometria, widget,
  calendario, estatisticas e atualizacao
  propria pelo GitHub Releases.
- Trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl e MangaBaka, elenco
  e personagens, trailer e temporada.
- Conta Supabase com login (261/268/273); a
  sincronizacao em si e a proxima etapa da
  conta, nao uma fatia de referencia.
- Legenda com tamanho, atraso, cor, borda,
  fundo, fonte, posicao e idioma (27/37),
  legenda da internet com chave dele (172) e
  palavras bloqueadas/permitidas.

## O que faltava e entrou

- Previa ao vivo da legenda (OtakuWorld):
  as opcoes de legenda nao mostravam o
  resultado; era trocar, abrir um episodio e
  conferir. Agora Configuracoes -> Player,
  no grupo Legendas e audio, mostra uma
  previa sobre fundo escuro que acompanha na
  hora tamanho, cor, borda, fundo, fonte e
  posicao, com as mesmas cores que o player
  manda pro MPV. As opcoes e a previa leem
  as mesmas instancias de preferencia, entao
  trocar uma opcao atualiza a previa sem
  sair da tela. Nada muda no player: e so a
  tela de configuracoes mostrando o que ja
  valia.

## Fila das tres referencias

1. Erros da atualizacao de biblioteca numa
   tela com tentar de novo e compartilhar, e
   escolher fontes que a atualizacao pula
   (OtakuWorld).
2. Resumo do dia: o que leu/assistiu ontem,
   com grafico por hora (OtakuWorld; a
   retrospectiva do ano ja existe).
3. Dicionario pessoal de termos, com atalho
   pra adicionar lendo (OtakuWorld).
4. Compartilhar titulo por QR code com
   cartao, e abrir link compartilhado no app
   (OtakuWorld).
5. Busca na biblioteca tambem na descricao
   e nas notas, e letra grande ao arrastar a
   rolagem rapida (OtakuWorld/NHApp).
6. Acoes rapidas num botao so: atualizar,
   busca global, listas, notificacoes
   (OtakuWorld).
7. Notificacoes e atividades do AniList
   dentro do app, pra quem ligou o tracker
   (AniHyou).
8. Linha do tempo de notificacoes com
   baralho de colocar em dia (OtakuWorld).
9. Protetor de tela com capas e entrar com
   as credenciais do sistema (OtakuWorld).
10. Novel com leitor de texto e plugins
    genericos estilo LNReader/CloudStream:
    fatia grande, junto das filas do Yugen
    (277) e do Zangetsu (278), sem duplicar.

## O que nao cabe ou esta adiado

- Fonte adulta embutida e comentarios do
  site (NHApp): fonte no INKVERSE e
  cadastrada pelo usuario, sem scraping
  especifico embutido.
- Android TV (OtakuWorld): item 53, adiado
  por ele em 2026-12-30.
- Cor dinamica seguindo a capa
  (OtakuWorld): briga com a identidade
  roxo/ciano e o preto absoluto; so como
  opcao se ele pedir.
- IA no aparelho pra resumo/notas e
  telemetria (OtakuWorld): Inkverse AI e a
  Etapa 3, atras da conta; telemetria do
  Mihon continua desligada.
- Forum e resenhas do AniList (AniHyou):
  comunidade e a Etapa 4, atras da conta;
  nao entra como tela solta agora.
