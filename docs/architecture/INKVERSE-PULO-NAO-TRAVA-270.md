# INKVERSE — pular no player nao trava (pacote 270)

Relato do Jefferson em 2027-01-01: "E quando do o
play e vou pular o play trava". Ele nao disse se
era toque duplo, arrastar a barra, +85s, pular
abertura ou setas de 10s, nem qual fonte/servidor,
entao o caminho inteiro do seek foi conferido.

## Onde travava

- Todo pulo (toque duplo, setas, +85s, barra,
  capitulos, pular abertura/encerramento, busca
  horizontal, input.conf, controles de midia,
  pulo guardado da abertura e pular filler)
  mandava o seek direto pro MPV na thread da
  tela (`motor.command("seek", ...)` ou
  `setPropertyDouble("time-pos", ...)`), que pode
  esperar o nucleo/demuxer bem quando o ponto
  novo ainda nao tem dado.
- Nao existia estado de "buscando o ponto": o
  carregando so vinha de `paused-for-cache` ou
  duracao ainda desconhecida, e a posicao na
  barra nao andava ate o MPV responder — quadro
  congelado sem aviso, parecendo travamento.
- Nao existia prazo nem volta: seek pra ponto
  sem dado (stream/HLS lento, servidor local,
  torrent sem peca no ponto novo) podia ficar
  esperando pra sempre. O erro de 30s so valia
  pra abertura, com duracao desconhecida.
- Toque repetido enfileirava um seek relativo
  em cima do outro, cada um esperando o
  anterior, em vez de juntar num destino so.
- O salvamento periodico lia a posicao do MPV
  durante o pulo e podia gravar o destino ainda
  nao carregado como posicao pra retomar.
- Cache maior do MPV so existia no torrent
  (pacote 251); stream comum/HLS ficava no
  padrao pequeno, entao pular pra frente quase
  sempre caia fora do que ja tinha baixado.
- A miniatura da barra ja rodava fora da thread
  da tela e descartava pedido velho (pacote 65),
  mas o pedido em andamento continuava disputando
  rede com o seek ao soltar a barra.

## O que a correcao muda

- Caminho unico `executarPulo`: todo pulo do
  celular passa por ele (TV/Cast continua como
  estava). O comando pro MPV roda fora da thread
  da tela, com respiro de 120ms: toques seguidos
  (dois toques, setas, +85s) juntam num destino
  so, a partir do destino anterior, sem
  enfileirar seek em cima de seek.
- Resposta na hora: a posicao na barra anda pro
  destino no toque e, se o ponto demorar mais de
  600ms pra carregar, aparece o carregando —
  tela e controles continuam respondendo, da pra
  pular de novo, pausar ou voltar no meio.
- Prazo de 15s por pulo, conferido no ciclo de
  estado que ja existia: chegou perto do destino
  e saiu do cache, acabou. Nao carregou, volta
  sozinho pro ponto de onde ele pulou, com aviso
  "Nao consegui pular pra esse ponto. Voltei pra
  onde estava."; se nem a volta carregar em
  outro prazo, aviso pra tentar de novo ou
  trocar de servidor/qualidade no HQ, sem tela
  de erro e sem congelar.
- Durante o pulo, o salvamento grava a posicao
  de antes, nunca o destino nao carregado.
- Stream comum/HLS/servidor local ganha cache
  do MPV (128MiB, volta de 32MiB, 60s de leitura
  adiantada); torrent mantem o maior do 251 e
  arquivo baixado fica como estava.
- Soltar a barra invalida a miniatura em
  andamento, pra rede ir pro seek.

Limite honesto: ponto que a fonte/servidor nao
entrega (torrent sem peca, segmento que nao vem)
continua nao tocando naquele ponto — agora com
carregando, prazo e volta, em vez de congelar.
