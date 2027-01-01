# INKVERSE pacote 303 - correcao do Montar

Montar de 2027-01-01 16:43 parou em
:app:compileReleaseKotlin com 2 erros:

- AnimeExtensionLoader.kt:604 (pacote 301):
  escape ilegal barra-ponto no texto do
  Regex que tira a extensao do episodio.
  Corrigido pra barra dobrada.
- AnimeFontesTab.kt:529 (pacote 275):
  LocalAppLayout.current lido direto no
  escopo da LazyColumn, fora de contexto
  @Composable. Leitura movida pro corpo da
  tela; a lista usa o valor pronto.

Varredura da leva 276-302 pelo mesmo tipo:
nenhum outro escape ilegal em texto Kotlin
do modulo app e nenhuma outra leitura de
Local*.current direto em escopo de lista
preguicosa. Tarefas depois da compilacao
(lint, R8, empacotamento) nao rodaram nesse
Montar; so o proximo mostra. Sem texto novo
de tela e sem NOVIDADES novo: o texto do
301/302 continua la, a versao nao saiu.
