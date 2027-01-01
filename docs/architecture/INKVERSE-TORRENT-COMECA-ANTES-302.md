# Torrent comeca antes (pacote 302)

Pedido do Jefferson: play de torrent demorando
uns 7 minutos com internet rapida, e se
precisa de outro servidor torrent. Nao
precisa: o motor TorrServer embutido e o
mesmo dos apps de referencia; o que segurava
era espera do app, nao o servidor.

Onde os minutos se perdiam: adicionar e
consultar o torrent usavam o cliente longo
(leitura 5 min, chamada 6 min), entao uma
chamada so podia segurar a tela por minutos
sem progresso; o preload era 10% de um cache
de ate 256 MB, ate ~25 MB antes do primeiro
quadro; e o envio era limitado a 1 MB/s
mesmo no Wi-Fi, o que pode baixar pouco de
volta na troca de pecas.

Entrou: adicionar com prazo curto e, se o
motor demorar, espera continua pelo hash do
magnet mostrando fontes e velocidade;
consultas de estado pelo cliente rapido, de
meio em meio segundo; preload 2% do cache;
conexoes 60 -> 100; DHT/PEX/UPnP/IPv6/TCP/
UTP ligados de forma explicita; envio sem
teto em rede nao medida e limitado nos dados
moveis; MPV sem esperar encher o cache pra
comecar (cache-pause-initial=no,
cache-pause-wait=2); tracker repetido fora
da lista padrao. A tela Torrent completa
(ligar/desligar, porta, proxy) continua na
fila do pacote 298, sem duplicar.

Limite honesto: torrent depende de quem esta
enviando. Poucas fontes ou fontes lentas
continuam demorando mesmo com internet
rapida; a tela de espera mostra fontes,
completas e velocidade pra conferir. Se
mostrar 0 fontes por minutos, o torrent esta
morto ou quase, e outro servidor do mesmo
episodio resolve mais que qualquer ajuste.
