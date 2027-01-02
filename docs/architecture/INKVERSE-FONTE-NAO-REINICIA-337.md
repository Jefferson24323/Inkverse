# Fonte de anime nao reinicia (337)

Print dele de 2027-01-02 00:32: fonte
em Popular na tela "Procurando titulos
fora da sua biblioteca...", depois de
adicionar 27 e ja ter 75 na biblioteca.
"Quando vai pra essa tela ele reiniciar
a fonte".

Causa: o estado da fonte aberta (pacote
266) morava so no ViewModel da entrada
de navegacao. Voltar dos detalhes
mantinha busca, filtros, paginas e
rolagem, mas sair da fonte descartava
tudo. Reabrir a mesma fonte comecava da
pagina 1 e, com ocultar na biblioteca
ligado, a procura por titulo fora da
biblioteca (pacotes 265 e 318) revarria
desde o comeco as paginas ja
adicionadas.

Correcao: AnimeFonteEstadoGuardado guarda
o estado por fonte fora da entrada, as
ultimas fontes abertas, so em memoria.
Reabrir a mesma fonte continua de onde
estava e a procura retoma da pagina
carregada. Entrada pedindo busca ou
Recentes so reusa se for o mesmo pedido;
pedido diferente comeca a listagem nova.
Tarefa cancelada ao sair nao deixa
carregando preso. Se a instancia da
fonte mudou (preferencia da extensao),
a listagem recarrega como antes, zerando
pagina e proxima junto.

Lado manga: o BrowseSourceViewModel e da
familia Mihon, com Pager preso ao escopo
dele; guardar alem da entrada nao e
seguro ali e fica como esta.
