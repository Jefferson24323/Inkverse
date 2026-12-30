# INKVERSE — Etapa 10: domínio da biblioteca de leitura

## Entregue
- Snapshot imutável `ReadLibraryEntry` para representar um título salvo.
- Progresso agregado por capítulos, contadores normalizados e indicador de retomada.
- Filtros puros: todos, em andamento, não lidos e concluídos.
- Ordenação determinística: leitura recente, título, mais não lidos e maior progresso.
- Testes unitários cobrindo filtros, ordenações, limites e retomada.

## Limites desta etapa
Os contratos foram adicionados ao módulo `feature:read`, mas ainda não foram ligados ao `LibraryViewModel`, às consultas SQLDelight nem à interface Compose. O campo `lastPageNumber` representa a página salva pelo leitor legado (base 1). Não há mudança de schema nem migração de banco.

## Próxima integração
Criar um adaptador de `LibraryViewModel` para mapear os dados reais de `libraryView` e `chapter` em `ReadLibraryEntry`, preservando categorias, filtros existentes e o suporte a anime em separado.

## Validação
Os testes foram escritos, mas não executados neste ambiente. É necessário executar a suíte Gradle do módulo `feature:read` e a compilação do projeto no ambiente Android/Gradle configurado.
