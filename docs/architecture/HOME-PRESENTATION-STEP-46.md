# INKVERSE v46 — apresentação consistente da Home

## Objetivo

Preparar os dados das seções da Home para renderização consistente, sem acoplar o módulo de domínio à UI e sem criar recomendações que não estejam apoiadas por dados de repositório.

## Implementação

`HomePresentationPolicy.prepare`:

- valida e normaliza IDs e títulos das seções;
- mantém apenas a primeira ocorrência de cada ID de seção (ignorando diferenças de caixa);
- remove cartões com ID ou título em branco;
- mantém apenas a primeira ocorrência de cada ID de cartão por seção;
- normaliza título, subtítulo e URL da arte;
- limita a quantidade de cartões por seção;
- remove seções que ficaram sem cartões;
- retorna `CONTENT` ou `EMPTY` e a contagem exata de cartões visíveis.

## Limites

A política não escolhe nem gera recomendações personalizadas. A ordenação e a relevância continuam sob responsabilidade das fontes/repositorios que fornecem as seções. A integração com a UI deve consumir `HomePresentation` no ponto em que os dados de Home são preparados.

## Verificação

Foram adicionados testes unitários para deduplicação, estado vazio e limite por seção. A execução dos testes e a compilação Android devem ser confirmadas pelo workflow Gradle do repositório.
