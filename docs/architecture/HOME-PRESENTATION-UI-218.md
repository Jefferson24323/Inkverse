# INKVERSE — UI consumindo HomePresentation (pacote 218)

Ultima fatia da fila da arquitetura registrada no
pacote 209: a apresentacao consistente da Home
(`HomePresentation`/`HomePresentationPolicy`, pacote
149) ligada de verdade na tela do Inicio.

## O que mudou

- A secao Para voce / Novidades pra voce do
  `InicioTab` (`SecaoNovidadesInicio`, todos os
  layouts) agora monta um `HomeContentSection` com os
  itens reais ja ranqueados/excluidos como antes e
  passa por `HomePresentationPolicy.prepare`: a lista
  exibida e a da apresentacao normalizada (sem
  duplicados, sem titulo em branco, limite por secao
  da politica) e o estado vazio vem de
  `HomeContentState.EMPTY`.
- Visual, ordem, ranking por generos, exclusao do
  Continuar, capas, selo, textos e toques sao os
  mesmos dos prints aprovados: a apresentacao so
  normaliza o que ja ia pra tela, nao inventa item
  nem recomendacao.
- Sem migracao, sem apagar dado, biblioteca,
  historico ou progresso.

## Etapa 2 registrada, nao aplicada

O zip da Etapa 2 (conta e sincronizacao) foi
conferido e o documento entrou em
`docs/implementation/ETAPA-2-ORIENTACOES-PARA-IMPLEMENTACAO.md`
com a conferencia. A pre-condicao do documento (Etapa
1 integrada e compilando) nao estava cumprida e a
decisao de backend e do Jefferson: nenhum backend,
login ou sincronizacao entrou neste pacote.
