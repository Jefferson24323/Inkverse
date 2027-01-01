# Pacote 256 - correcao da compilacao do Montar.
# Log dele de 2026-12-31 22:56 (logs_143552873694.zip):
# Montar INKVERSE de 2027-01-01 01:50 UTC, versao
# automatica 0.6.8, parando em :app:compileReleaseKotlin
# FAILED com 5 erros, todos no ExtensionInstaller.kt do
# pacote 255 (linhas 108, 126, 127, 145 e 148). Nao e
# 429, lint nem push recusado: e erro de codigo do 255,
# que aplicou verde (Aplicar pacote nao compila) e so
# apareceu no Montar.
# Causa: stringResource e extensao de Context
# (tachiyomi.core.common.i18n), mas as quatro chamadas
# novas do 255 ficaram sem receptor dentro do
# scope.launch/withContext, onde o receptor implicito e
# CoroutineScope. O erro da linha 126 (ambiguidade do
# construtor Exception) e cascata do argumento que nao
# resolveu na linha 127.
# Correcao: context.stringResource(...) nos quatro
# pontos. O context ja e propriedade da classe e ja era
# usado ao lado (context.toast, context.cacheDir).
# Varredura do mesmo tipo no 255: so esses quatro; o
# toast da ExtensionInstallActivity e da Activity
# (Context) e o context.toast(...) ja tinha receptor.
# Sem NOVIDADES novo: correcao interna, o item do 255
# continua pendente no NOVIDADES.md porque o Montar
# falhou antes de publicar.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 255" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 255 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def editar_com_guarda(caminho, guarda, antigo, novo):
    # Licao da correcao 253: ancora de CHANGELOG e
    # NOVIDADES nao pode depender de qual item esta no
    # topo. A guarda e o que diz se ja entrou.
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if guarda in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def novo_arquivo(caminho, conteudo):
    p = raiz / caminho
    if p.exists():
        if p.read_text(encoding="utf-8") == conteudo:
            return
        print(f"Arquivo existente diferente: {caminho}")
        sys.exit(1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


INSTALADOR = (
    "app/src/main/java/eu/kanade/tachiyomi/extension/util/"
    "ExtensionInstaller.kt"
)

# 1) stringResource e extensao de Context: receptor
# explicito nos quatro pontos novos do pacote 255.
editar(
    INSTALADOR,
    "                            stringResource(MR.strings.ink_extensao_baixar_erro),\n",
    "                            context.stringResource(MR.strings.ink_extensao_baixar_erro),\n",
)
editar(
    INSTALADOR,
    """                        stringResource(
                            MR.strings.ink_extensao_assinatura_diferente,
""",
    """                        context.stringResource(
                            MR.strings.ink_extensao_assinatura_diferente,
""",
)
editar(
    INSTALADOR,
    "                    ?: stringResource(MR.strings.ink_extensao_erro_desconhecido)\n",
    "                    ?: context.stringResource(MR.strings.ink_extensao_erro_desconhecido)\n",
)
editar(
    INSTALADOR,
    "                        stringResource(MR.strings.ink_extensao_instalar_erro, motivo),\n",
    "                        context.stringResource(MR.strings.ink_extensao_instalar_erro, motivo),\n",
)

# 2) Documento da correcao.
novo_arquivo(
    "docs/architecture/INKVERSE-CORRECAO-COMPILACAO-256.md",
    """# Correcao da compilacao do Montar (pacote 256)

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
""",
)

# 3) Changelog com guarda, sem depender do topo.
editar_com_guarda(
    "CHANGELOG.md",
    "## INKVERSE pacote 256",
    "## INKVERSE pacote 255\n",
    """## INKVERSE pacote 256

Correcao da compilacao do Montar (log dele de
2026-12-31 22:56, Montar da 0.6.8 parando em
:app:compileReleaseKotlin com 5 erros no
ExtensionInstaller.kt do pacote 255). Causa:
stringResource e extensao de Context e as quatro
chamadas novas ficaram sem receptor dentro da
corrotina, onde o receptor implicito e CoroutineScope;
o erro de ambiguidade do Exception era cascata.
Agora context.stringResource(...) nos quatro pontos.
Varredura do mesmo tipo no 255 sem outro caso. Sem
NOVIDADES novo: o item do 255 continua pendente.

## INKVERSE pacote 255
""",
)

print("Pacote 256 aplicado.")
