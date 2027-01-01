# Backup compativel com Mihon e AniZen (pacote 300)

Pergunta do Jefferson: o arquivo de backup funciona
em outro app, tipo Mihon e AniZen?

Formato: o mesmo .tachibk (protobuf com gzip).
Manga, categorias de manga, fontes, lojas de
extensoes e configuracoes vao nos campos padrao
do Mihon (1, 2, 101, 104, 105, 106): o Mihon
restaura a parte de manga e ignora os campos de
anime que nao conhece. Configuracao propria do
INKVERSE em chave desconhecida e ignorada la.

O anime ia so nos campos proprios 107-120. O
AniZen/Aniyomi guarda anime nos campos 501
(animes), 502 (categorias), 503 (fontes) e 505
(lojas): restaurando la, o anime sumia.

Entrou: escrita espelhada do anime nos campos
501/502/505, no formato deles (episodios vistos,
posicao em segundos, historico, categorias pela
ordem, lojas cadastradas). Na restauracao aqui,
o formato proprio manda: com anime nos campos
proprios, o espelho e ignorado, sem duplicar e
sem pular configuracoes. Backup antigo so do
AniZen continua restaurando como antes.

O que nao vai no espelho (so nos campos
proprios): pastas, anotacao, assistir depois,
capa personalizada, trackers de anime, fila de
downloads, buscas salvas, fontes fixadas/
desativadas e preferencias de anime/player.
Fontes de anime (campo 503) tambem nao vao:
sem elas, o outro app restaura o anime e so nao
sabe o nome da fonte nao instalada. Custo: o
arquivo fica maior, anime escrito duas vezes.

Antes de restaurar em outro app: instalar as
mesmas extensoes e cadastrar as mesmas lojas la
(o backup leva a lista de lojas, nao as
extensoes); login de tracker nao vai em backup
nenhum; segredo so com configuracoes privadas
ligado, e mesmo assim so o INKVERSE le.
