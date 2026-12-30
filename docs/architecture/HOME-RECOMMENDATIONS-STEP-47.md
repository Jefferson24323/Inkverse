# INKVERSE v47 — recomendações explicáveis

## Objetivo

Preparar a personalização da Home sem criar catálogo fictício nem acoplar regras de recomendação à interface.

## Contratos

- `HomeRecommendationProfile`: pesos de gêneros, formatos preferidos e IDs que devem ser excluídos.
- `HomeRecommendation`: item real do catálogo, pontuação, gêneros correspondentes e indicação de correspondência de formato.
- `HomeRecommendationPolicy.rank`: recebe o catálogo e o perfil, remove itens excluídos, calcula pontuação e mantém a ordem original em caso de empate.

## Regras

1. Somente itens recebidos de provedores são elegíveis.
2. Cada gênero correspondente soma o peso definido no perfil.
3. O formato preferido adiciona `FORMAT_MATCH_BONUS`.
4. Itens com pontuação zero não são recomendados.
5. IDs excluídos são comparados sem diferenciar maiúsculas/minúsculas.
6. Sem sinais compatíveis, o resultado é vazio; não há recomendações inventadas.

## Limites desta etapa

A v47 entrega a política de domínio e seus testes. Ainda não coleta automaticamente preferências do histórico, não persiste preferências do usuário e não adiciona uma nova seção visual à Home. Essas integrações exigem adapters e decisões de UX posteriores.

## Validação

Os testes unitários foram adicionados ao módulo `feature:home`. A compilação Android deve ser confirmada no workflow Gradle do projeto.
