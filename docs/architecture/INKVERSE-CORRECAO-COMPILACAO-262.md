# INKVERSE — correcao da compilacao da conta (pacote 262)

O Montar de 2027-01-01 parou em
`:app:compileReleaseKotlin` com 3 erros
`Unresolved reference 'CONECTADA'`
(`ContaInkverse.kt` e `SettingsContaScreen.kt`).

Causa: no pacote 261, a guarda da edicao que
adicionava a entrada `CONECTADA` ao enum
`EstadoConta` era o texto solto `CONECTADA` — que
ja existia dentro de `DESCONECTADA`. A edicao foi
pulada como se ja estivesse aplicada, mas os usos
novos entraram.

Correcao: a entrada `CONECTADA` entra no enum, com
guarda exata do bloco inteiro. Varredura: os unicos
usos de `EstadoConta` sao `ContaInkverse.kt` e
`SettingsContaScreen.kt`, e os dois `when` da tela
ja cobrem os tres estados. Licao: guarda de presenca
nunca pode ser substring de um identificador que ja
existe no arquivo.
