# Descobrir conteudo rapido (327)

Print dele no Inicio, Descobrir conteudo
com Mushuko digitado, botao Buscar cinza
e tres cartoes de espera: ta demorando
pra achar.

Causa: a busca consultava todas as fontes
instaladas dos dois lados e so mostrava
resultado depois que todas respondiam.
Manga disparava todas ao mesmo tempo sem
limite, prazo de 60s por fonte; anime ia
4 por vez com prazo de 90s. Fonte lenta
segurava as rapidas e a tela nao dizia
quantas ja tinham respondido.

Correcao: resultado parcial a cada fonte
que responde, texto e barra com quantas
de quantas responderam, no maximo 8
fontes ao mesmo tempo no total, manga e
anime intercalados, prazo de 20s por
fonte nesta busca do Inicio e teto de
30 resultados por fonte de manga, igual
ao anime. Cartoes de espera so ate o
primeiro resultado e botao dizendo
Buscando enquanto roda.

Limite honesto: fonte lenta continua
lenta e, com muitas fontes, a rodada
inteira pode demorar; fonte que passa
de 20s fica fora desta busca e continua
na busca global. O que muda e ver os
primeiros resultados sem esperar todas.
