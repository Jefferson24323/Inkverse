# Atualizacao achando os novos e barra cabendo (341)

Print dele de 2027-01-02: Atualizacoes de
animes atualizando, 12054 de 96618, 0
novo(s), barra de baixo apertada. AniZen
conferido no repositorio (Apache 2.0,
adaptar com credito): fila estavel
ordenada antes de comecar e barra com 5
abas; aqui sao 6 desde o pacote 335.

Por que nenhum novo: anime adicionado em
lote entra sem episodio salvo; a fila
ordenava pela data do episodio mais novo
e quem nao tinha episodio ia pro fim da
biblioteca, fora dos primeiros 12054.
Quando chegava, a primeira sincronizacao
era so base e contava 0. A lista aberta
tambem so recarregava no fim da rodada.

Entrou: fila fotografada em ids no comeco
da rodada, quem nunca foi verificado
primeiro, depois quem esta ha mais tempo
sem verificar; primeira sincronizacao
conta o episodio mais novo como novidade,
1 por anime; lista recarrega durante a
rodada; verificado sem mudanca marca a
data. Barra com 6 abas: margem, icone e
rotulo menores e rotulo curto (Novidades,
Lista) so na barra apertada, sem tirar
aba e sem sobrepor vizinho.

Limite honesto: titulo antigo de fonte
que nao posta episodio novo continua sem
novidade, porque nao ha episodio novo
pra achar; a rodada inteira de 96618
continua longa, mas os adicionados por
ultimo agora sao verificados primeiro.
