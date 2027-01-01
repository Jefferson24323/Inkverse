# INKVERSE — fonte mantem busca e filtro (pacote 266)

Relato do Jefferson em 2027-01-01: "quando to em
uma fonte pesquisando quando filtro pra achar uma
coisa que procuro eu clico no que eu quero e
quando volto dps que clicei ele reiniciar e
preciso colocar o filtro de novo".

## Causa

- A tela da fonte de anime guardava o estado
  inteiro em `remember` local do composable:
  listagem (Popular/Recentes/busca), texto da
  busca, filtros da fonte com os estados
  aplicados, animes carregados, pagina, selecao e
  o resto.
- Ao tocar num titulo, os detalhes entram na
  pilha e a tela da fonte sai da composicao; o
  `remember` e descartado. Na volta, a tela
  nascia do zero: Popular pagina 1, sem busca,
  sem filtro, sem rolagem.
- As cargas rodavam no escopo do composable, que
  tambem morre ao sair da tela: pagina carregando
  ao abrir um titulo era cancelada.
- O lado manga ja estava certo, conferido: busca,
  filtros e listagem moram no
  `BrowseSourceViewModel`, e o ViewModel da
  entrada de navegacao sobrevive enquanto a tela
  esta na pilha. A rolagem da grade usa o estado
  salvavel padrao.

## Correcao

- Novo `AnimeFonteEstado` com os mesmos campos,
  segurado por `AnimeFonteEstadoViewModel`, um
  ViewModel comum da entrada de navegacao (sem
  registro no grafo de injecao, sem dependencia
  nova: `lifecycle-viewmodel-compose` ja esta no
  app). A tela le e escreve nos mesmos nomes, por
  delegacao.
- Cargas e acoes da tela rodam no
  `viewModelScope`: abrir os detalhes nao cancela
  a pagina que estava carregando.
- Voltar dos detalhes mantem listagem, busca,
  filtros aplicados, paginas ja carregadas,
  selecao e posicao da grade/lista, sem
  recarregar do zero. Sair da fonte de vez (a
  entrada sai da pilha) descarta o estado e abrir
  de novo comeca limpo, como antes. Duas entradas
  da mesma fonte empilhadas tem estados
  separados.
- O que e so da folha aberta continua local:
  folha de filtros aberta e a foto dos estados
  pra cancelar.
- Mesma classe de erro conferida fora da fonte:
  busca global de anime e busca unica ainda
  guardam estado em `remember` local e reiniciam
  ao voltar dos detalhes; ficam registradas pra
  proxima leva, sem misturar neste pacote. A
  busca global de manga ja tem ViewModel.
- Sem texto novo de tela, sem migracao, nada
  apagado.
