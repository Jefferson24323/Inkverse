# INKVERSE pacote 252 - video vertical em pe automatico

Pedido dele (2026-12-31): video em formato vertical
(9:16) tocando em pe automaticamente; entre tela
cheia e sem cortar as laterais, "pode ser os 2 tipos".

## O que ja existia

Orientacao fixa pela configuracao do Player (paisagem
por padrao, livre ou retrato), botao girar em Mais
opcoes e proporcao ajustar/preencher/esticar lembrada.
Nada olhava o formato do video: vertical tocava
deitado, pequeno no meio da tela.

## O que muda

- O ciclo de estado do player le dwidth/dheight do
  MPV fora da thread principal, junto da duracao.
- Video mais alto que largo gira pra retrato sozinho
  (sensor, aceita retrato invertido), no tipo das
  Configuracoes do Player, grupo Tela:
  - "sem_cortar" (padrao): proporcao ajustar, video
    inteiro, tarjas laterais pequenas num 9:16.
  - "tela_cheia": proporcao preencher, enche a tela
    cortando um pouco em cima/embaixo.
  - "desligado": nunca gira sozinho.
- Video deitado continua como esta. Voltando pra um
  deitado depois de um vertical, orientacao volta a
  da configuracao e a proporcao a de antes, sem
  gravar a proporcao temporaria por cima da lembrada.
- Botao girar continua mandando por cima: girando na
  mao, o automatico nao briga neste episodio; no
  proximo episodio ele volta a valer.
- PiP usa a proporcao real do video em vez de 16:9
  fixo.
- Textos novos nos tres idiomas. Sem migracao, sem
  apagar dado.

## Validacao

Verde do Aplicar pacote + Montar + aparelho: video
vertical tocando em pe sozinho nos dois tipos, video
deitado igual ao de antes, girar na mao ganhando do
automatico e PiP em pe.
