# Correcao do Montar (328)

Log do Montar vermelho de 2027-01-01
22:35: erro de codigo, nao rede.
:app:compileReleaseKotlin parou com 2
erros em AnimeHistorico.kt, linhas 167
e 192: declaracoes conflitantes de
context na funcao
HistoricoEAtualizacoesMangas. O pacote
321 trouxe uma segunda declaracao junto
do selo de novos e a funcao ja tinha
uma no comeco.

Correcao: sai a segunda declaracao e o
selo continua usando o context que ja
existia. Nada muda na tela. Os outros
modulos compilaram; lint e R8 ainda nao
rodaram atras deste erro, entao o
proximo Montar e quem confirma o resto.
