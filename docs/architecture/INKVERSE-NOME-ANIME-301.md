# O nome do anime nao some (pacote 301)

Print do Jefferson: detalhes de um anime da
fonte Hentai Torrent com titulo so "Anime",
capa vazia, autor desconhecido e estado
Desconhecido, com o nome de verdade na
sinopse e no episodio.

Causa: a tela trocava o anime da lista (com
nome e capa) pelo objeto dos detalhes da
fonte; fonte que nao preenche titulo/capa/
autor/estado nos detalhes apagava tudo e o
cabecalho caia no generico. Ao gravar, o
upsert sobrescrevia o titulo salvo pelo
vazio e o estado pelo Desconhecido (capa e
autor so eram preservados se nulos, nao em
branco): biblioteca, historico e backup
ficavam sem nome. No manga a protecao ja
existia (titulo/capa vazios da fonte sao
ignorados); faltava no anime.

Entrou: mesclarDetalhesAnime preenche campo
em branco dos detalhes com o que a lista/
salvo ja tinha e, sem nome em lugar nenhum,
usa o nome do episodio limpo ou a primeira
linha curta da sinopse. Detalhes e migracao
(manual e em lote) usam a mescla. O upsert
do anime nunca sobrescreve nome/capa/autor/
artista/sinopse/generos/estado salvos por
vazio ou generico, valendo tambem pra
restauracao de backup. So consulta, sem
migracao de banco. Titulo ja apagado antes
desta correcao volta ao reabrir os detalhes
pela lista ou ao atualizar a fonte; linha
nova sem nome em lugar nenhum continua sem
nome inventado.
