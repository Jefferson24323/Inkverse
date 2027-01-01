# INKVERSE — AniZen conferido, interpolacao
# de movimento (pacote 282)

Link que o Jefferson mandou em 2027-01-01:
github.com/salmanbappi/AniZen. AniZen ja e
a referencia principal de anime dele desde
2026-12-27 e o repositorio de extensoes
dele ja e um dos cadastrados no app. Nada
subiu inteiro.

## O que o repositorio e, e a licenca

- AniZen: cliente pessoal de anime e filme
  pra Android, nascido do Aniyomi/Anikku,
  player MPV com Anime4K, interpolacao de
  movimento, downloader proprio resiliente,
  Feed por categorias, estatisticas de
  habito e monitoramento das extensoes.
  Fontes vem de repositorios cadastrados,
  igual ao INKVERSE; sem conteudo embutido.
- Licenca Apache 2.0, conferida no LICENSE
  do repositorio: adaptar com credito, como
  ja registrado. O comportamento entrou com
  codigo proprio, no padrao da casa.

## O que ja existia (nao refeito)

- Player MPV completo: Anime4K com modos
  (66), filtros de imagem, mpv.conf e
  input.conf, PiP, pinch-to-zoom (46),
  temporizador pra dormir (37), pular
  filler, pular abertura inteligente com
  tempos guardados (279), play direto na
  maior qualidade com folha HQ (259),
  torrent rapido e conforme a memoria
  (251, 272), Cast, legendas da internet
  com chave dele (172).
- Fontes e lojas cadastradas, Navegar de
  anime igual ao manga (275), busca global
  igual ao manga (276) e por voz (278),
  Feed de buscas salvas, diagnostico e
  testar fontes, estatisticas, historico,
  downloads com limite de espaco e
  madrugada, trackers sem andar pra tras
  (277) e filtro por tracker (281).
- Velocidade pra biblioteca grande:
  carimbo da Biblioteca de animes e lojas
  em paralelo (271).

## O que nao cabe ou esta adiado

- Cor do tema e do player seguindo a capa
  do titulo: briga com a identidade
  roxo/ciano e o preto absoluto; so como
  opcao se ele pedir.
- Assistente de diagnostico com IA: Etapa
  3, atras da conta; nao entra agora.
- Marca dele, fonte embutida e scraping
  especifico: fora, como sempre.

## O que entrou

Interpolacao de movimento no player, ideia
do AniZen: em Configuracoes -> Player ->
Imagem e decodificador, depois do Anime4K,
a opcao "Interpolacao de movimento
(fluidez)" com Desligado (padrao),
Oversample (leve), Mitchell (equilibrado)
e Catmull-Rom (mais liso). Ligado, a
abertura do episodio manda pro MPV
video-sync display-resample, interpolation
yes, o tscale do modo escolhido e
interpolation-threshold -1, gerando
quadros entre os originais pra acompanhar
a taxa da tela. Desligado nao manda nada e
a abertura fica a de antes. Vale na
proxima abertura do episodio, igual ao
decodificador; o mpv.conf e as opcoes da
fonte continuam valendo depois, entao quem
ja configurou na mao nao perde o ajuste.
Usa mais bateria e pode esquentar, e o
texto da opcao diz isso e como desligar.

## Fila do AniZen pras proximas fatias

1. Anime4K adaptativo: baixar a qualidade
   sozinho quando o aparelho comeca a
   perder quadros, pra nao travar.
2. Pre-carregar o proximo episodio:
   resolver os links em segundo plano perto
   do fim, sem gastar dados a toa.
3. Legenda baixada junto do episodio
   (arquivo de legenda ao lado do video).
4. Entregar download pra gerenciador
   externo (1DM/ADM) com cabecalhos.
5. Conferir espaco livre antes de baixar,
   com margem de seguranca.
6. Feed por categorias com arrastar pra
   ordenar e estatisticas de habito
   (mapa de calor da semana, horarios).
