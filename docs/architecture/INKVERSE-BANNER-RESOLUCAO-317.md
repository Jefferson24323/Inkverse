# INKVERSE - banner em resolucao alta (pacote 317)

Ele mandou o print do Inicio com o banner
grande circulado em 2027-01-01 20:21 e
perguntou se da pra deixar Full HD ou
mais alta resolucao.

De onde vem a imagem: o heroi grande dos
layouts de streaming usa os animes da
temporada do AniList (pacote 98), e a
consulta pedia so coverImage { large },
a capa media, esticada em tela cheia.

O que mudou:

- A consulta pede coverImage
  { extraLarge large } e bannerImage.
  A capa guardada e a maior, com a media
  de reserva; a imagem larga fica
  guardada junto.
- Cache de antes, sem a capa maior, nao
  vale mais: busca de novo na abertura,
  com o cache antigo de reserva se a
  rede falhar.
- O heroi pede a imagem ao Coil com
  tamanho 1080x1920 e precisao exata,
  pra decodificar na maior resolucao
  que a fonte tem. Cartao paisagem usa
  a imagem larga em 1280x720; retrato,
  a capa maior em 720x1080. So o banner
  pede grande, com o cache do Coil;
  o resto da tela nao pesa mais.

Limite honesto: resolucao nao se inventa.
A maior capa do AniList ainda e menor
que a tela cheia do aparelho, entao o
heroi melhora muito mas nao vira Full HD
de verdade; fonte que so tem imagem
pequena continua pequena, com o mesmo
corte e enquadramento de antes. No
layout INKVERSE, o banner Em alta mostra
a capa do manga em tamanho de cartao e
o Coil ja decodifica no tamanho da
tela; a capa vem da fonte, sem variante
maior conhecida, entao nao muda.
