# Banner Em alta com rotacao e arrastar (pacote 248)

Pedido do proprietario com print do Inicio: ajeitar o
banner "Em alta" com rotacao automatica e troca de item
passando o dedo pro lado.

## O que ja existia

- Banner do pacote 185 com capa e titulo reais do manga
  que ele esta lendo, pontinhos entre os 5 recentes e
  Continuar lendo abrindo o capitulo de onde parou.
- Banner acompanhando a leitura mais recente: leu um
  manga novo, ele troca sozinho ao voltar pro Inicio.

## O que entrou

- O conteudo do banner virou `HorizontalPager`: arrastar
  pro lado troca de item, com os pontinhos acompanhando
  a pagina atual e continuando clicaveis.
- Rotacao automatica a cada 5 segundos entre os
  recentes, sempre comecando do mais recente; lendo um
  manga novo, volta pro primeiro item.
- A rotacao pausa enquanto ele arrasta e espera um
  ciclo inteiro depois de uma troca manual, pra nao
  puxar o banner da mao dele.
- Com "Reduzir animacoes" (pacote 217) ligado, nao ha
  rotacao automatica; o arrastar continua valendo.
- Tocar na pagina, no Continuar lendo ou na capa abre o
  capitulo do item mostrado naquela pagina.
- Sem rolagem vertical aninhada: o pager e horizontal
  dentro da pagina que rola na vertical, gesto padrao
  do Compose, sem travar a rolagem da tela.
