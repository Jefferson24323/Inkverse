# Capas das fontes mais rapidas (340)

Print dele de 2027-01-02: fonte de anime
aberta com a grade inteira sem capa. Pedido:
melhorar o carregamento das imagens das
fontes. AniZen conferido no repositorio
(github.com/salmanbappi/AniZen, LICENSE
Apache 2.0, adaptar com credito).

Como o AniZen faz: capa de anime e modelo
proprio (AnimeCover) baixado por buscador
proprio (AnimeCoverFetcher) com o cliente e
os cabecalhos da fonte, cache em disco de
500 MB, cache aquecido na abertura, 8
buscas e 3 decodificacoes em paralelo.

O que segurava aqui: o manga ja tinha esse
buscador, mas o anime passava a URL crua
pro Coil na fonte aberta, busca global,
Feed e busca unificada (o manga da busca
unificada tambem). Sem cliente/cabecalhos
da fonte, fonte que protege a imagem
devolve erro e a grade fica vazia; sem
cache de capa da biblioteca nem pedidos
iguais juntos, rolava baixando de novo. O
buscador tentava uma vez so e endereco
relativo ou sem protocolo virava erro. O
cache em disco do Coil nao tinha tamanho
explicito nem aquecimento.

Entrou: CapaFonteAnime reusando o buscador
do manga com a fonte de anime (cliente,
cabecalhos, cache em disco, cache de capa
na biblioteca, pedidos iguais juntos),
usado na fonte aberta, busca global, Feed
e busca unificada; manga da busca
unificada usa o modelo de capa do manga.
Buscador com nova tentativa em 403/429/5xx
e falha de rede, endereco sem protocolo e
relativo resolvidos contra o site da fonte
e &amp; desfeito, dos dois lados. Cache em
disco de 500 MB igual ao AniZen, aquecido
em segundo plano na abertura. Tamanho
pedido continua o da celula da grade.

Limite honesto: capa que a fonte nao tem,
endereco quebrado ou site fora do ar
continua sem imagem; a nova tentativa
ajuda em falha passageira, nao cria capa.
Outras telas de anime ainda passam URL
crua (biblioteca, detalhes, historico) e
entram em fatia seguinte se ele pedir.
