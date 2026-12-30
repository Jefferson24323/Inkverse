# INKVERSE — Etapa 17: editor de formato na biblioteca

## Entrega

- A biblioteca exibe a ação **Classificar N selecionada(s)** quando há obras selecionadas.
- O diálogo permite escolher Mangá, Manhwa, Manhua, HQ ou Automático.
- A ação aplica a classificação a todas as obras selecionadas pelo `LibraryViewModel`.
- A classificação é persistida pelo mecanismo `ReadContentTypeOverride` no campo de notas existente, preservando o conteúdo não relacionado.
- Após salvar, a seleção é limpa; a biblioteca volta a refletir os dados emitidos pelo repositório.

## Como usar

1. Na biblioteca, mantenha pressionada uma obra para entrar no modo de seleção.
2. Selecione uma ou mais obras.
3. Toque em **Classificar N selecionada(s)**.
4. Escolha o formato e toque em **Salvar**.
5. Escolha **Automático** para remover a substituição manual e voltar à classificação por metadados.

## Limites

- O editor é em lote para as obras selecionadas; não foi adicionado um menu individual em cada capa.
- A atualização visual depende da emissão de dados atualizados pelo repositório de mangás.
- A compilação e os testes devem ser executados em ambiente Android/Gradle configurado.
