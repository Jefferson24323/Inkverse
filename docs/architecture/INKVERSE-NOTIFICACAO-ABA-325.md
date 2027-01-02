# Notificacao de progresso e aba Atualizacoes (325)

Ele mandou a tela de bloqueio com a
notificacao de outro app atualizando a
biblioteca (83%, barra, titulo, Cancelar)
e a tela Atualizacoes de outro app com a
ultima atualizacao no topo, lista de hoje
e baixar em cada item. Disse que no
INKVERSE a notificacao nao mostra.

Causa: a notificacao de progresso existe
desde o pacote 311 nos tres trabalhos,
manual e automatico, mas some em
silencio sem a permissao de notificacao
do Android: o notify() devolve sem
postar e nada avisava nem pedia a
permissao de novo fora das boas-vindas.

Correcao: aviso nas Atualizacoes dos
dois lados enquanto as notificacoes
estiverem desligadas, com botao Ativar
pedindo a permissao na hora; negada, o
botao abre as configuracoes de
notificacao do app. A aba de animes
ganha a ultima atualizacao da biblioteca
no topo, igual a de manga, com o horario
gravado ao fim da rodada. Lista de hoje
e baixar em cada item ja existiam nos
dois lados; contador, aviso do outro
lado e filtros nao mudam.
