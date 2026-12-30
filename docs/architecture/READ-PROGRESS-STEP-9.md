# INKVERSE — Etapa 9: integração do progresso de leitura

## Implementado

- O `ReaderViewModel` agora utiliza `ReadProgressPolicy` do módulo `feature:read` para normalizar o índice da página recebida.
- O estado visual `currentPage` continua usando numeração iniciada em 1; capítulos sem páginas retornam 0.
- O índice normalizado é usado ao atualizar a página solicitada e o progresso pendente, evitando valores fora dos limites do capítulo.
- Foi adicionada a conversão explícita entre índice zero-based e número de página armazenado (one-based), com teste unitário.
- A gravação no banco continua sendo feita pelo fluxo existente `ChapterUpdate`, e o histórico continua usando `upsertHistory`. O modo anônimo permanece respeitado.

## Limites desta etapa

- Não foi criado um segundo banco de progresso: a persistência existente foi preservada.
- A conclusão continua ocorrendo na última página, conforme o comportamento legado; o limiar de 90% permanece uma regra de domínio disponível, mas não substitui a regra do leitor nesta etapa.
- Não foi possível confirmar compilação ou execução dos testes neste ambiente.

## Próximo passo

Conectar a apresentação do progresso de leitura à biblioteca/detalhes do conteúdo, consumindo os dados persistidos sem duplicar o histórico.
