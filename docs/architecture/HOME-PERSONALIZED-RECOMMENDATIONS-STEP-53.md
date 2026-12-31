# Recomendações personalizadas — etapa 53

## Objetivo

A etapa 53 compõe o perfil aprendido a partir das interações persistidas com o
ranking de recomendações já existente. O novo `HomePersonalizedRecommendationEngine`
é a entrada única para esse fluxo: recebe um catálogo real, solicita o perfil atual
ao `HomeRecommendationProfileProvider` e delega a ordenação ao
`HomeRecommendationPolicy`.

## Fluxo

1. Fontes reais entregam `HomeCatalogSourceEntry`.
2. `HomeCatalogAdapter` converte os registros em `HomeCatalogItem`, preservando
   IDs qualificados por fonte (`sourceKey:contentId`).
3. O engine consulta as interações persistidas e constrói o perfil no instante
   informado pelo chamador.
4. `HomeRecommendationPolicy` pontua apenas itens presentes no catálogo recebido.
5. IDs excluídos são removidos e o limite solicitado é respeitado.

## Garantias e limites

- Não cria títulos, capas, gêneros ou IDs fictícios.
- Não mistura IDs iguais de fontes diferentes quando os IDs foram adaptados
  pelo `HomeCatalogAdapter`.
- Mantém o cálculo determinístico: o relógio é fornecido pelo chamador.
- Não realiza consultas de rede nem acessa fontes diretamente.
- Não grava novas interações; a coleta deve continuar sendo feita pelos pontos
  reais de abertura/leitura/visualização do aplicativo.
- No main atual a seção visual já consome recomendações reais
  (pacote 187, novidades da biblioteca ranqueadas pelo perfil).
  O pacote 212 ligou o `RecomendacoesInicioViewModel` neste
  engine como entrada única do fluxo, sem mudar o que a tela
  mostra: mesmos candidatos reais, mesmas exclusões (o que já
  está no Continuar) e mesmo limite.

## Testes adicionados

- Combinação de interações persistidas, IDs qualificados e exclusões.
- Preferências explícitas e limite de resultados.
- Ausência de resultados quando não há catálogo ou sinais de preferência.

Os testes foram adicionados ao módulo `feature:home` (adaptados
de `kotlin.test` pra JUnit Jupiter, padrão do projeto). A
compilação é confirmada no Montar INKVERSE, não localmente.
