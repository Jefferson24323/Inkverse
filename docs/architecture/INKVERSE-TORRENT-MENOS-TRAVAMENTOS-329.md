# Torrent com menos travamentos (329)

Arquivo de outra ferramenta mandado por
Jefferson em 2027-01-01 22:39
(pacote-torrent-menos-travamentos.py),
conferido contra o main: as quatro
mudancas ainda nao existiam e nenhuma
repetia os pacotes 251, 272, 302 ou a
tela Torrent do 316. O arquivo nao subiu
como veio (ancora no topo do
NOVIDADES.md, sem idempotencia e sem
gate); entrou so a diferenca, aqui.

- Envio no Wi-Fi com teto de 512 KB/s
  (antes sem teto, pacote 302); dados
  moveis seguem em 128 KB/s. Envio sem
  teto pode afogar a conexao e
  atrapalhar o proprio download.
- Depois de pausar esperando peca, o
  player junta 8s de video antes de
  retomar, em vez de 2s: menos pausas
  seguidas, uma pausa um pouco maior.
- Cache do MPV no torrent com teto de
  128 MiB e 32 MiB pra tras, igual ao
  stream comum; o motor ja guarda o
  cache dele na memoria.

Limite honesto: torrent continua
dependendo de fontes e da internet dele;
0 fontes por minutos e torrent morto e
nenhum ajuste cria fonte.
