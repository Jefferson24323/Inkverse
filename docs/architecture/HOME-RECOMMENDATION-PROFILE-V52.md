# INKVERSE v52 — Provedor do perfil de recomendação

## Objetivo
Conectar a persistência de interações criada anteriormente ao motor de aprendizagem já existente.

## Implementação
`HomeRecommendationProfileProvider` lê `HomePreferenceInteractionStore.getAll()` e delega o cálculo a `HomePreferenceLearning.learn()`. O chamador informa o timestamp atual, pesos explícitos e IDs excluídos.

## Limite intencional
O provider não tenta converter IDs do histórico de leitura ou anime em IDs de catálogo. Essa resolução precisa continuar sendo feita pela camada de integração com IDs qualificados pela fonte, evitando associar obras diferentes por coincidência de IDs.

## Validação pendente
Executar testes do módulo `:feature:home` e build completo no GitHub Actions. A integração com a Home visual ainda depende de um ponto de composição que forneça interações com IDs resolvidos.
