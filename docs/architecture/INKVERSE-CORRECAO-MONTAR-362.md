# Correcao do Montar (362)

Log do Montar vermelho de 2027-01-02
09:51: erro de codigo, nao rede nem
push recusado. O pacote 361 ja tinha
aplicado e a raiz estava limpa; o log
e do Montar anterior a ele, com a leva
342-360 ainda sem compilar.
:app:compileReleaseKotlin parou com 23
erros em 4 arquivos:

- AnimeBanco.kt 2426-2427 (pacote 352):
  o primeiro dia assistido vem de um
  agregado do SQL que o SQLDelight gera
  como Long anulavel, e o codigo usava
  sem tratar o nulo.
- AnimeDetailsScreen.kt 4288 (353): a
  capa do cabecalho pode ser nula e o
  modelo de capa pede texto.
- ExtensionsViewModel.kt 161-172 (349):
  combine com 6 fluxos perde o tipo de
  cada um; o combine com tipos vai ate
  5 fluxos.
- UpdatesTab.kt 72 (344): remember usado
  sem o import.

Correcao: nulo tratado nos dois
lugares, instalador e erro de
instalacao juntos num par dentro do
combine e o import que faltava. Nada
muda na tela e nenhuma funcao sai.
Varredura da leva: nenhum outro modelo
de capa com capa anulavel, nenhum outro
combine da leva acima de 5 fluxos e
nenhum outro remember sem import. Lint
e R8 ainda nao rodaram atras destes
erros, entao o proximo Montar e quem
confirma o resto.
