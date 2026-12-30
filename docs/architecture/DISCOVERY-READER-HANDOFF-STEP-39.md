# INKVERSE v39 — Encaminhamento da descoberta para o fluxo de leitura

## Objetivo
Conectar as ações da lista de capítulos da descoberta ao fluxo de leitura já existente, sem criar um segundo leitor.

## Implementação
- A ação de cada capítulo prepara/adiciona a obra pelo `NetworkToLocalManga` existente.
- Após obter o ID local, abre `MangaRoute(localMangaId, true)`, reutilizando a ficha padrão e o leitor já integrado ao app.
- O ID local fica no estado da tela para que ações seguintes não repitam a inclusão enquanto a tela estiver aberta.
- A ação principal também muda para “Abrir obra na biblioteca” após a primeira inclusão.

## Limite explícito
A ação do capítulo ainda encaminha para a ficha padrão da obra; ela não seleciona nem abre aquele capítulo diretamente. A lista remota ainda não é sincronizada aqui. O próximo passo deve integrar `UpdateMangaFromRemote`/`SyncChaptersWithSource` antes de implementar abertura direta, para garantir IDs locais e progresso consistentes.
