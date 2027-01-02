# Capa na atualizacao da biblioteca (324)

Ele mandou a Biblioteca de animes
atualizando com varios cartoes sem capa,
so o fundo escuro e o titulo, e pediu:
"Quando atualizar a biblioteca pode
carregar a capa".

Causa: no anime, a atualizacao pedia so
os episodios (fetchDetails = false),
entao titulo que entrou sem capa ficava
sem capa pra sempre. No manga, os
detalhes ja eram buscados, mas a capa
era descartada quando a opcao de
atualizar metadados estava desligada.

Correcao: anime sem capa pede os
detalhes junto na mesma chamada e grava
so a capa, so onde faltava, antes de
qualquer retorno por lista igual ou
vazia; se os detalhes falharem, tenta de
novo so os episodios. Manga sem capa
aproveita a capa que ja veio, sem mudar
titulo nem metadados. Quem ja tem capa
nao busca nada a mais nos dois lados, e
capa personalizada nao e tocada. Sem
migracao: a consulta nova so grava.

Limite honesto: fonte sem capa, ou com
endereco de capa quebrado, continua sem
imagem no cartao. O app nao inventa
capa, e conferir imagem por imagem de
94960 titulos pesaria a rodada inteira.
