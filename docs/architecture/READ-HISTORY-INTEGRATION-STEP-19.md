# INKVERSE — Etapa 19: contrato de histórico de leitura

## Entregue
- `ReadHistoryEntry`: posição normalizada por obra/capítulo, página visível (base 1), instante opcional e estado de conclusão.
- `ReadHistoryPolicy`: conversão do índice legado (base 0) para número de página visível e associação segura da última posição ao item da biblioteca.
- `Chapter.toInkverseReadHistory`: adaptador da entidade persistida existente; ignora IDs inválidos e não inventa timestamp.
- Testes unitários para normalização e associação por `contentId`.

## Fonte de verdade e limites
O leitor existente já grava `Chapter.lastPageRead` e `Chapter.read` através de `ReaderViewModel`/`UpdateChapter`. Esta etapa não cria uma segunda base de dados nem altera esse fluxo. O timestamp não existe na entidade `Chapter`; por isso o adaptador recebe-o opcionalmente e não o fabrica. Para mostrar a retomada na biblioteca, a camada de consulta ainda precisa obter o capítulo mais recentemente atualizado e fornecer o timestamp real, quando disponível.

## Não incluído
- Nenhuma nova tela ou botão de retomar foi conectado.
- Nenhuma consulta de banco para descobrir o último capítulo foi adicionada.
- Não foi afirmada compilação ou execução de testes nesta etapa.
