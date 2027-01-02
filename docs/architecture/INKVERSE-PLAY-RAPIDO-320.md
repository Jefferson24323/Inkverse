# Play comecando mais rapido (320)

Ele relatou que tocar num episodio demorou
uns 40s pra comecar e pediu carregar em
ate uns 10s.

Causa: o toque direto esperava todos os
servidores responderem antes de entrar na
maior qualidade, mesmo com a busca
progressiva recebendo os rapidos primeiro.
Cada chamada a fonte tem prazo de 90s, um
servidor lento segurava o play, e os videos
de um mesmo servidor resolviam em fila.

Correcao: janela curta de decisao. Chegou
servidor ou qualidade preferidos, ou 1080p,
entra na hora. Chegou outro tocavel, espera
ate 2,5s a mais por um melhor, com teto de
8s, e entra no melhor que respondeu,
cancelando o resto. Videos do mesmo servidor
resolvem em paralelo. A tela de carregando
diz buscando, fonte demorando ou servidor
respondeu. Folha HQ, posicao e baixar nao
mudam.

Limite honesto: fonte que demora pra listar
servidores, ou nenhum servidor respondendo,
continua dependendo da fonte e da internet;
sem video tocavel nao ha play pra comecar.
