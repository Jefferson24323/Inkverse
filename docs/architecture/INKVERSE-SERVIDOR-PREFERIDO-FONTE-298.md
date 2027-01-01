# INKVERSE — servidor preferido por fonte e organizacao (pacote 298)

Prints de outro app enviados pelo Jefferson em
2027-01-01: detalhes com menu de tres pontos,
configuracao da fonte com servidor e qualidade
preferidos, Configuracoes do Player em secoes,
tela Torrent (ligar/desligar, porta, trackers,
modo de proxy) e Avancado com arquivos MPV do
usuario. Complemento dele: organizar as
configuracoes espalhadas, cada uma na parte onde
faz mais sentido, sem perder opcao nem valor.

## O que ja existia (nao refeito)

- Detalhes do anime com menu (Recarregar,
  Compartilhar, Anotacoes, Configuracoes), acoes
  Adicionar a biblioteca/Monitoramento/WebView,
  sinopse expansivel, generos em pilulas, lista
  de episodios com baixar, Iniciar/Continuar e
  relacionados (pacotes 39 e 55).
- Qualidade preferida por fonte na engrenagem da
  fonte (pacote 54), valendo na escolha
  automatica.
- Configuracoes do Player em secoes: Reproducao,
  Legendas e audio, Gestos, Tela, Imagem e
  decodificador, avancados, Player interno,
  Botoes customizados e layout (com input.conf
  seguro, pacote 49) e Avancado com editor de
  mpv.conf (pacote 42).
- Motor TorrServer embutido (pacote 22) e
  trackers extras editaveis (pacote 48).

## O que entrou

- Servidor preferido por fonte, na mesma tela da
  engrenagem, em portugues: "Automatico (maior
  qualidade)" e os servidores que aquela fonte ja
  mostrou num episodio (a lista e lembrada por
  fonte; fonte nunca aberta explica que os
  servidores aparecem depois de abrir um
  episodio). Nasce automatico pra toda fonte.
- A preferencia dele manda: com servidor e/ou
  qualidade preferidos na fonte, o toque direto
  entra neles (a folha HQ continua trocando
  dentro do player e a queda pra proxima
  alternativa continua). Sem preferencia, nada
  muda: maior qualidade primeiro, como ele
  escolheu no pacote 259. Isso fica dito na tela
  da fonte. Vale tambem na escolha automatica de
  baixar em lote/proximos e retomar, que ja usava
  a qualidade da fonte.
- Organizacao, primeira fatia: "Trackers extras
  do torrent" saiu do grupo Player interno e foi
  pro grupo proprio Torrent nas Configuracoes do
  Player, junto de onde o resto do torrent vai
  morar. Mesma chave de sempre: o valor que ele
  ja colou continua valendo, nada foi apagado
  nem resetado.

## Fila registrada no roteiro

- Tela Torrent completa: ligar/desligar o motor,
  porta e modo de proxy (Nenhum/Tracker/Peers/
  Completo), conferindo o que o motor embutido
  aceita de verdade antes de prometer.
- Usar arquivos MPV do usuario (pasta mpv-config)
  alem do editor de mpv.conf/input.conf que ja
  existe, com a mesma validacao de seguranca.
- Relations como item do menu dos detalhes,
  levando aos relacionados que ja existem.
- Botoes customizados Lua e editor de script:
  continuam fora por seguranca (codigo livre
  rodando no app); input.conf seguro cobre os
  botoes. So entra com decisao dele sabendo do
  risco.
- Organizacao das configuracoes, resto: mapear
  cada opcao dos dois lados (mangas e animes) e
  mover em fatias, sempre mesma chave e mesmo
  valor.

Sem migracao. Textos novos como recurso de
idioma nos tres idiomas.
