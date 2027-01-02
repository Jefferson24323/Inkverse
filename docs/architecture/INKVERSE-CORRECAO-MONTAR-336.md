# Correcao do Montar (336)

Log do Montar vermelho de 2027-01-02
00:17: erro de codigo, nao rede nem
push recusado.
:app:compileReleaseKotlin parou com 2
erros em AnimeAtualizacoes.kt, linhas
2367 e 2538: referencia nao resolvida
a fillMaxHeight. Os itens da aba
Atualizacoes igual ao AniZen (pacote
333) usam Modifier.fillMaxHeight() na
capa do item lider e o import nao
tinha entrado no arquivo.

Correcao: entra o import que faltava.
Nada muda na tela. Varredura da leva
330-335: os outros modulos compilaram
e nenhum outro nome usado nos arquivos
da leva ficou sem import. Lint e R8
ainda nao rodaram atras deste erro,
entao o proximo Montar e quem confirma
o resto.
