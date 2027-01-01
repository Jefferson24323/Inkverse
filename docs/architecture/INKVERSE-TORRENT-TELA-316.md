# INKVERSE - tela Torrent (pacote 316)

Primeira fatia da fila registrada no pacote
298 (prints de outro app de 2027-01-01
15:32). Ele escolheu em 2027-01-01 20:16:
"Continua com a fila registrada".

O grupo Torrent que ja existia em
Configuracoes -> Player (trackers extras,
pacote 298) ganhou:

- Motor de torrent ligado/desligado
  (padrao ligado, como hoje). Desligado,
  o motor nao sobe, para se estiver no ar
  sem torrent, e o player diz o motivo em
  vez de culpar as fontes. Com torrent
  tocando, nao derruba o episodio.
- Porta do torrent: vazia = automatica
  (padrao de hoje); fixa entre 1024 e
  65535, validada na tela.
- Proxy do torrent: Nenhum (padrao) ou
  Completo, com endereco socks5:// ou
  http(s):// servidor:porta, validado e
  guardado so no aparelho.

Conferido na biblioteca real do motor
(torrentserver-aniyomi c18f58e51b): a API
tem startTorrentServer, stopTorrentServer
e addTrackers, e os ajustes tem
PeersListenPort e ProxyURL. Proxy
separado pra tracker e pra peers o motor
nao tem: e um endereco so. Os modos
Tracker/Peers dos prints ficam registrados
na fila, atras de suporte do motor, sem
botao morto. Campo que a versao do motor
nao conhece nao e escrito.

Porta e proxy novos reaplicam quando o
motor estiver sem torrent tocando, pela
assinatura dos ajustes (envio, porta,
proxy), sem derrubar episodio.
