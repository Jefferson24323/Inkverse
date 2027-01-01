# INKVERSE — editotsu conferido, forma da
# capa (pacote 288)

Link que o Jefferson mandou em 2027-01-01:
github.com/patrykjaki/editotsu. Clone raso
conferido e apagado; nada subiu inteiro e
nenhum codigo foi copiado.

## O que ele e, e a licenca

- Editotsu: fork do Dantotsu. Anime, manga
  e novels por extensoes, AniList e
  MyAnimeList atualizados enquanto le e
  assiste, downloads, calendario, widgets
  e temas, sem conteudo embutido.
- O que ele acrescenta ao Dantotsu:
  personalizacao (barra de navegacao,
  fileiras e banner do Inicio, forma das
  capas, botoes do player), telas em
  Material 3 Expressive, player proprio em
  mpv com legenda estilizada, upscaling e
  botao de pular abertura, musicas de
  abertura/encerramento pra tocar,
  favoritar e baixar, listas sincronizadas
  entre AniList e MyAnimeList com modo
  Rescue quando o AniList cai, e extensoes
  Cloudstream ao lado das Aniyomi.
- Licenca Unabandon Public License (UPL),
  baseada na GPLv3: codigo dele nao entra
  no INKVERSE. So comportamento de
  referencia, com codigo proprio, igual
  Animiru, Project Nox, Yugen e Zangetsu.

## O que ja existia (nao refeito)

- Seis layouts do app mudando a estrutura
  das telas (74/75/156/175), Inicio
  configuravel com fileiras e banner
  (232/248), menu inferior personalizavel
  (236), densidade e tamanho de texto com
  previa (234) e preto absoluto em
  qualquer layout (239).
- Player MPV com legenda estilizada e
  previa ao vivo (27/37/280), pular
  abertura/encerramento inteligente e
  offline (279), Anime4K (66) e botoes
  grandes do player.
- Trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl e MangaBaka, com
  progresso que nunca anda pra tras (277).
- Fontes/lojas cadastradas pelo usuario,
  buscas, biblioteca, historico, downloads,
  calendario, widgets e atualizacao
  propria pelo GitHub Releases.

## O que faltava e entrou

- Forma da capa escolhivel (editotsu): o
  canto da capa vinha fixo de cada layout,
  sem escolha. Agora Configuracoes ->
  Aparencia -> Layout do app tem Forma da
  capa: Do layout (padrao, como sempre
  foi), Reta, Suave ou Redonda. Vale na
  hora, sem reiniciar, em manga e anime,
  porque todas as capas leem o mesmo canto
  (biblioteca, Navegar, busca, historico,
  Inicio e detalhes dos dois lados). A
  previa de cada layout no seletor continua
  mostrando o canto proprio daquele layout.

## Fila do editotsu

1. Musicas de abertura/encerramento nos
   detalhes do anime (tocar, favoritar,
   baixar): a API publica conhecida esta
   marcada como depreciada, entao so com
   fonte de dados estavel conferida.
2. Modo Rescue: tracker fora do ar nao
   perde a sincronizacao, guarda e envia
   quando voltar (casa com a conta).
3. Sincronizar listas entre AniList e
   MyAnimeList pra quem usa os dois.
4. Botoes do player escolhiveis (mostrar/
   esconder), sem tirar funcao de ninguem.
5. Extensoes Cloudstream como
   compatibilidade generica, junto da fila
   de plugins do Zangetsu (278).

## O que nao cabe ou esta adiado

- Marca, nome e visual dele: identidade
  do INKVERSE fica.
- Fonte embutida ou scraping especifico:
  fonte aqui e cadastrada pelo usuario.
- Cor dinamica seguindo a capa: briga com
  a identidade roxo/ciano e o preto
  absoluto; so como opcao se ele pedir.
