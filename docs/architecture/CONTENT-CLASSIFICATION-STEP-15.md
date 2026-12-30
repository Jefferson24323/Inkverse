# INKVERSE — classificação de conteúdo (etapa 15)

## Implementado

- Criada política de classificação conservadora e independente da UI.
- Marcadores explícitos de `manhwa`/`webtoon`, `manhua` e `graphic novel`/`comic book` são reconhecidos em título e gêneros.
- A classificação manual passada ao adaptador tem prioridade sobre qualquer sugestão automática.
- O adaptador `LibraryManga.toInkverseReadLibraryEntry` agora usa título e gêneros existentes, em vez de fixar sempre `MANGA`.
- Adicionados testes para prioridade manual, marcadores explícitos e fallback ambíguo.

## Limites e próximo trabalho

- O projeto ainda não possui armazenamento de classificação manual por obra. O parâmetro `manualContentType` permite a integração, mas a seleção ainda não é persistida nem apresentada numa tela de edição.
- Não se infere a origem pelo idioma da fonte ou país: isso produziria falsos positivos.
- Metadados sem marcadores inequívocos continuam em `MANGA` como fallback compatível. Revisão manual será necessária para obras ambíguas.
