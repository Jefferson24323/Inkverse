# INKVERSE — torrent: memoria e envio (pacote 272)

Arquivo do Jefferson de outra ferramenta
(`pacote-torrent-memoria-envio.py`, 2027-01-01),
conferido contra o codigo atual e adaptado no
padrao da casa, nunca subido como veio. Copia
datada guardada em
`workspace/inkverse/repo-zip/pacote-torrent-memoria-envio-2027-01-01.py`.

## O que o arquivo propunha

- Cache do torrent conforme a RAM do aparelho:
  aparelho fraco ou com menos de ~4,5 GB usa
  64 MB, ate ~6,5 GB usa 128 MB, acima disso
  256 MB — valendo pro motor (CacheSize) e pro
  cache do MPV no stream do torrent (demuxer,
  com um quarto pra voltar).
- Envio (upload) limitado: 64 KB/s em rede
  medida (dados moveis), 1024 KB/s fora dela.
  Baixar continua sem teto. Unidade conferida:
  UploadRateLimit do TorrServer e KB/s, 0 e sem
  limite.
- Reaplicar os ajustes quando o limite muda
  (trocou de rede), so quando nao ha torrent
  ativo, pra nao derrubar torrent tocando.

## O que ja existia (nao se refaz)

- Pacote 251: conexoes 25 para 60, cache fixo
  de 256 MB, preload 10%, leitura adiantada
  100%, trackers 14 para 22, espera viva com
  fontes/velocidade, MPV com cache 256/64 MiB
  so no torrent. Este pacote so troca o tamanho
  fixo pelo tamanho conforme a RAM; o resto do
  251 fica igual.
- Pacote 270: cache de stream comum/HLS
  (128 MiB) e pulo sem travar; nao mexido.
- Permissao ACCESS_NETWORK_STATE ja existe no
  manifesto e isActiveNetworkMetered ja e usado
  no contador de dados moveis.

## Adaptacoes sobre o original

- A checagem "sem torrent ativo" do original
  usava o cliente longo (leitura de 5 minutos,
  teto de 6): motor travado seguraria a subida
  por minutos. Aqui ela usa o cliente rapido
  (teto de 3 segundos) e aceita lista vazia,
  `null` ou corpo vazio como "sem torrent".
- Leitura de rede e de memoria com falha macia:
  se o sistema nao responder, vale o limite
  conservador (64 KB/s) e o cache do meio
  (128 MB), sem derrubar o player.
- Trackers padrao e extras so entram na
  primeira aplicacao; reaplicar por troca de
  rede nao duplica tracker no motor.
- Comentarios em `//`, no padrao da casa.

## Limites honestos

- Limitar o envio economiza dados moveis e nao
  satura a subida da conexao, mas torrent vive
  de troca entre fontes: em fonte fraca, enviar
  menos pode baixar um pouco mais devagar. O
  teto no Wi-Fi (1 MB/s) e generoso de
  proposito.
- Aparelho com RAM de sobra continua com
  256 MB, igual ao pacote 251; a mudanca so
  alivia aparelho com menos memoria.
- A reaplicacao acontece na proxima subida do
  motor sem torrent ativo; torrent tocando nao
  e interrompido pra trocar o limite.
