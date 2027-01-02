# Atualizacoes sem sobrepor os lados (344)

Video dele de 2027-01-02 na aba
Atualizacoes, trocando entre os
chips Mangas e Animes durante a
atualizacao da biblioteca: cartoes
de anime deslocados por cima das
linhas de manga, textos misturados,
tela piscando e progresso
aparecendo e sumindo. AniZen
conferido no repositorio (Apache
2.0, adaptar com credito): lista
unica, sem animacao de posicao nos
itens e sem dois lados desenhando
juntos.

Causas: itens de manga com animacao
de posicao na mesma lista em que os
cartoes altos de anime entram
depois, carregados a parte ao
trocar de chip, com a animacao
recomecando a cada recarga da
rodada; trocar de chip destruia a
lista do outro lado, que voltava
vazia e enchia de novo; recarga do
lado anime gravando em pedacos e
redesenhando com dado parcial; e a
rodinha de puxar girando por cima
da lista a rodada inteira.

Agora: sem animacao de posicao nos
itens, igual ao AniZen; listas
guardadas fora da tela nos dois
lados, trocar de chip mostra a
lista na hora; cada lado com chave
propria, um sai antes de o outro
entrar; recarga gravando tudo de
uma vez so; progresso so na faixa,
sem rodinha por cima. Lista junta
(330/333) e contador sumindo ao
abrir (322) nao mudam.
