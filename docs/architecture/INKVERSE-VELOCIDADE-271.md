# INKVERSE — velocidade, primeira fatia (pacote 271)

Pedido do Jefferson em 2027-01-01: "Pode melhorar
a velocidade de tudo relacionado ao aplicativo".
Item da fila do plano 2027 (medicoes antes/depois
antes de otimizar), calibrado pelo volume real
dele: ~94 mil animes na biblioteca, 11.041 obras
de manga, 12.707 capitulos lidos.

## O que foi medido/conferido antes

Caminhos quentes conferidos no codigo atual:
abertura/Início (banner, Para voce, Descobrir,
Continuar), Biblioteca manga e anime, Historico,
Navegar/Extensoes, fonte aberta, detalhes, busca
global/unica, player, downloads e atualizacao.

Ja estava rapido e nao se refaz:

- Biblioteca de anime: consulta agregada, indices
  e filtro/busca/ordenacao fora da thread da tela
  (pacotes 202 e 207); grades com chave por item.
- Anime inteiro com prazo de fonte (269), manga
  idem; pulo do player fora da thread da tela
  (270); play direto na maior qualidade (259);
  torrent ajustado (251).
- Abertura: grafo preguiçoso, preferencias e
  Dispatchers.Main pre-carregados em thread,
  Coil com cache de memoria e paralelismo
  limitado; Historico/Atualizacoes do manga com
  fluxo assinado e porteiro de assinante.
- Capas via Coil com tamanho do recipiente;
  busca de extensoes atravessando filtros (263).

Desperdicios medidos (contagem estatica no
codigo, volume dele):

1. Biblioteca de Animes: toda volta pra tela
   (ON_RESUME) relia a biblioteca inteira —
   consulta com JOIN/GROUP BY sobre ~94 mil
   favoritos, montagem de ~94 mil objetos,
   categorias, atribuicoes, pastas — e depois
   remontava o indice de busca normalizando
   ~94 mil titulos e refiltrava/reordenava a
   lista, mesmo sem nada ter mudado.
2. Catalogo de extensoes de anime: as lojas
   cadastradas eram lidas em serie, uma
   esperando a outra (nos indices reais dele,
   267 + 103 + 299 extensoes), e o
   PackageManager era varrido duas vezes por
   atualizacao (instaladas e assinaturas, cada
   uma com getInstalledPackages de todos os
   apps do aparelho), com a deduplicacao do
   catalogo rodando na thread da tela.
3. Inicio: o avatar do cabecalho era
   decodificado do arquivo em tamanho cheio,
   na thread da tela, pra mostrar em 34dp; e
   as derivacoes de novidades/recentes (filtro,
   distinct, take) rodavam a cada recomposicao,
   gerando listas novas que redisparavam o
   efeito das recomendacoes.

## O que a fatia acelera

- Biblioteca de Animes com carimbo: antes de
  reler, uma consulta agregada barata
  (getAnimeLibraryStamp) resume o que a tela
  mostra — total de favoritos, tamanhos de
  titulo/capa/autor/artista/generos, estados,
  ultimo favorito, episodios, vistos, em
  progresso, ultimo visto, ultimo episodio e
  categorias/pastas com ligacoes. Carimbo igual
  ao da ultima leitura boa: nao rele nada, a
  lista e o indice de busca ficam. Mudou
  qualquer coisa visivel, rele igual a antes.
  Erro de leitura nao usa carimbo: tentar de
  novo continua forcando. O carimbo nao inclui
  last_update de proposito: sincronizar os
  detalhes carimba a hora mesmo sem mudar nada
  visivel, e incluir isso anularia o ganho na
  volta dos detalhes; episodio novo, visto,
  favorito e texto continuam mudando o carimbo.
- Catalogo de extensoes: lojas lidas em
  paralelo (async/awaitAll), instaladas e
  assinaturas numa passada so do PackageManager
  (instaladasEAssinaturasAnime). Resultado
  identico: mesma
  escolha de versao, mesmo selo, mesma ordem.
- Inicio: avatar decodificado ja reduzido pro
  tamanho de exibicao (amostragem por potencia
  de dois, alvo 128px) e derivacoes de
  novidades/recentes/ids memorizadas por lista
  de origem, sem lista nova a cada recomposicao.

Nada automatico nasce ligado e nenhuma funcao
sai pra ganhar velocidade.

## Fila das proximas fatias de velocidade

1. Busca global de anime e busca unica mantendo
   estado ao voltar dos detalhes (classe do
   266; item 3 da fila do plano 2027).
2. Historico de anime e Continuar assistindo
   com o mesmo carimbo da biblioteca, se a
   medicao no aparelho mostrar peso.
3. Abertura do episodio: medir o caminho
   toque -> primeiro quadro por tipo de fonte
   (stream, HLS, servidor local, torrent) antes
   de mexer; play direto ja e o 259.
4. Downloads e atualizacao de biblioteca:
   medir espera em serie entre fontes antes de
   paralelizar mais (hoje 3 fontes ao mesmo
   tempo na atualizacao manual).
5. Medicao no aparelho (antes/depois) dos
   tempos de abrir Inicio, Biblioteca de
   Animes, Navegar e voltar dos detalhes, pra
   decidir a fatia seguinte com numero real.
