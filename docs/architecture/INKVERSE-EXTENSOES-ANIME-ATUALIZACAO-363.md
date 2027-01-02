# Extensao de anime pra atualizar aparecendo (pacote 363)

Print dele de 2027-01-02 10:28: aba Extensoes de
animes so com a secao Instalada, selo 3 no Explorar
e nenhuma fonte mostrando que e pra atualizar.

## Causa

A secao de pendentes ja existia desde o pacote 199,
mas tres coisas escondiam a atualizacao:

1. O catalogo das lojas era lido uma vez por
   abertura do app. Versao nova publicada depois
   disso, ou leitura que falhava na primeira vez,
   nunca era relida ao abrir a aba. No manga a
   conferencia roda ao abrir o app e no AniZen
   (Apache 2.0, adaptar com credito) idem.
2. A comparacao era so pelo nome da versao e o
   codigo da versao instalada nem era lido. No
   AniZen atualizacao e codigo maior ou lib maior.
3. O selo do Explorar contava so manga: o 3 do
   print era do manga. Pendente 18+ tambem sumia
   da secao com o filtro desligado.

## Correcao

- Abrir a aba Extensoes relê o catalogo se a
  ultima leitura boa tem mais de 30 minutos ou
  falhou, sem apagar a lista enquanto relê.
- Comparacao por nome OU codigo da versao, com o
  codigo instalado lido do aparelho na mesma
  passada das instaladas e assinaturas.
- Pendente aparece na secao do topo com selo e
  botao de atualizar, sem o filtro 18+ esconder.
- Selo do Explorar soma manga + anime.

Conflito de assinatura continua fora da fila, com
o aviso na Instalada, igual ao manga so oferecer
o que atualiza por cima.
