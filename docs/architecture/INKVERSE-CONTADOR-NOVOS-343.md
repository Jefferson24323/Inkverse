# Contador da selecao so com os novos (343)

Print dele de 2027-01-02: 418
selecionados e o botao Adicionar a
biblioteca (418). Ele: a pessoa vai
achar que adicionou essa quantidade
toda sem ter adicionado; nao precisa
de quantos ja estao salvos; no
AniZen nao tem isso. AniZen conferido
no repositorio (Apache 2.0, adaptar
com credito): o botao de adicionar
em lote nao traz numero e o aviso
depois nao conta ja salvos.

Causa: o botao somava a selecao
inteira, incluindo ja salvo visivel
na grade, e o aviso dizia quantos ja
estavam. Agora o contador da barra e
o do botao mostram so quantos vao
ser adicionados de verdade
(selecionado, conferido e fora da
biblioteca, consulta do pacote 342),
sem dizer quantos ja estao salvos em
lugar nenhum. O aviso diz so quantos
entraram; nenhum novo diz que nao ha
titulo novo pra adicionar e o botao
fica desligado com zero novo.
Categorias continua valendo pra
selecao inteira. Manga nao tem
selecao em lote na fonte e nao muda.
