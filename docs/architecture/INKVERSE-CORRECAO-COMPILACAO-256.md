# Correcao da compilacao do Montar (pacote 256)

Log do proprietario de 2026-12-31 22:56
(`logs_143552873694.zip`): Montar INKVERSE de
2027-01-01 01:50 UTC, versao automatica 0.6.8,
`:app:compileReleaseKotlin FAILED` com 5 erros, todos
no `ExtensionInstaller.kt` do pacote 255 (linhas 108,
126, 127, 145 e 148). Nao e rede (429), lint nem push
recusado. O 255 aplicou verde porque o Aplicar pacote
nao compila; o erro so aparece no Montar.

## Causa

`stringResource` e extensao de `Context`
(`tachiyomi.core.common.i18n`), mas as quatro chamadas
novas do pacote 255 ficaram sem receptor dentro do
`scope.launch`/`withContext`, onde o receptor implicito
e `CoroutineScope`. O erro da linha 126 (ambiguidade do
construtor `Exception`) e cascata do argumento que nao
resolveu na linha 127.

## Correcao

- `context.stringResource(...)` nos quatro pontos. O
  `context` ja e propriedade da classe e ja era usado
  ao lado (`context.toast`, `context.cacheDir`).
- Varredura do mesmo tipo no pacote 255: so esses
  quatro. O `toast(...)` da `ExtensionInstallActivity`
  e da Activity (Context) e o `context.toast(...)` ja
  tinha receptor.
- Sem texto novo, sem NOVIDADES novo: correcao
  interna. O item do pacote 255 continua pendente no
  `NOVIDADES.md`, porque o Montar falhou antes de
  publicar a 0.6.8; o proximo Montar publica com ele.
