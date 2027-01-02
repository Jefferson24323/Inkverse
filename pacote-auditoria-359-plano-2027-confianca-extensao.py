# Pacote 359 - plano 2027, item 2: origem e
# assinatura compreensiveis no dialogo de
# extensao nao confiavel.
#
# "Proxima" de 2027-01-02 09:27, continuando
# os itens do plano 2027 depois do 358
# (estado da atualizacao automatica).
#
# Conferido no codigo atual: o dialogo de
# confianca (ExtensionTrustDialog) so mostrava
# o titulo generico e a frase de risco herdada,
# sem dizer qual extensao e, de onde ela veio,
# o que a assinatura significa nem ate onde a
# confianca vale. Os botoes eram Confiar e
# Desinstalar, sem um "agora nao" pra fechar
# sem decidir. A protecao em si esta certa e
# nao muda: extensao cuja assinatura nao bate
# com nenhuma loja cadastrada fica parada sem
# carregar (ExtensionLoader + TrustExtension),
# confiar grava pacote + versao + carimbo, e
# revogar continua em Configuracoes -> Navegar.
# No anime nao ha dialogo de confianca: a
# assinatura la e conferida na instalacao
# (pacote 349), entao nada foi inventado la.
#
# Entrou, so no dialogo e em linguagem
# simples:
# - Qual extensao: nome e versao.
# - Origem: se ela veio de uma loja
#   cadastrada, o nome da loja; se nao, que
#   ela esta instalada no aparelho mas nao
#   veio de nenhuma loja cadastrada (pode ter
#   sido instalada por arquivo ou a loja
#   saiu do cadastro).
# - O que a assinatura significa: e o
#   carimbo de quem fez a extensao; o app
#   confere esse carimbo com o das lojas
#   cadastradas e, como nao bateu, ela ficou
#   parada sem carregar. O comeco do carimbo
#   aparece, pra conferir com a loja se
#   precisar.
# - O risco, dito claro: extensao roda codigo
#   dentro do app e pode ler login salvo.
# - Ate onde confiar vale: so esta versao
#   com este carimbo; atualizacao com outro
#   carimbo pergunta de novo; da pra revogar
#   depois em Configuracoes -> Navegar.
# - Botao "Agora nao" pra fechar sem confiar
#   nem desinstalar. Confiar continua
#   decisao dele e nenhuma protecao afrouxou.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 358\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 358 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


def trocar(texto, velho, novo, onde):
    if novo in texto:
        return texto
    if texto.count(velho) != 1:
        print(f"Ancora nao unica em {onde}: {velho[:60]}")
        sys.exit(1)
    return texto.replace(velho, novo, 1)


# Chamada: o dialogo passa a receber a extensao.
caminho = raiz / (
    "app/src/main/java/eu/kanade/presentation/"
    "browse/ExtensionsScreen.kt"
)
texto = caminho.read_text(encoding="utf-8")
texto = trocar(
    texto,
    """            ExtensionTrustDialog(
                onClickConfirm = {""",
    """            ExtensionTrustDialog(
                extension = extension,
                onClickConfirm = {""",
    "chamada do dialogo de confianca",
)

# Dialogo inteiro novo, com a anotacao junto
# na ancora (licao do 190).
velho_dialogo = """@Composable
private fun ExtensionTrustDialog(
    onClickConfirm: () -> Unit,
    onClickDismiss: () -> Unit,
    onDismissRequest: () -> Unit,
) {
    AlertDialog(
        title = {
            Text(text = stringResource(MR.strings.untrusted_extension))
        },
        text = {
            Text(text = stringResource(MR.strings.untrusted_extension_message))
        },
        confirmButton = {
            TextButton(onClick = onClickConfirm) {
                Text(text = stringResource(MR.strings.ext_trust))
            }
        },
        dismissButton = {
            TextButton(onClick = onClickDismiss) {
                Text(text = stringResource(MR.strings.ext_uninstall))
            }
        },
        onDismissRequest = onDismissRequest,
    )
}
"""
novo_dialogo = """// INKVERSE pacote 359 (plano 2027, item 2):
// origem e assinatura em linguagem simples.
// A protecao nao muda: sem bater com loja
// cadastrada, a extensao continua parada sem
// carregar, e confiar continua decisao dele.
@Composable
private fun ExtensionTrustDialog(
    extension: Extension.NotLoaded,
    onClickConfirm: () -> Unit,
    onClickDismiss: () -> Unit,
    onDismissRequest: () -> Unit,
) {
    val carimbo = (extension.reason as?
        Extension.NotLoaded.Reason.Untrusted)
        ?.signatureHash.orEmpty()
    val loja = extension.store
    val carimboCurto = carimbo.chunked(4)
        .take(4).joinToString(" ") +
        if (carimbo.length > 16) "…" else ""
    AlertDialog(
        title = {
            Text(text = stringResource(MR.strings.untrusted_extension))
        },
        text = {
            Column(
                verticalArrangement = Arrangement
                    .spacedBy(MaterialTheme.padding.small),
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_confianca_quem,
                        extension.name,
                        extension.versionName,
                    ),
                )
                Text(
                    text = if (loja != null) {
                        stringResource(
                            MR.strings.ink_confianca_origem_loja,
                            loja.name,
                        )
                    } else {
                        stringResource(
                            MR.strings.ink_confianca_origem_fora,
                        )
                    },
                )
                Text(
                    text = stringResource(
                        MR.strings.ink_confianca_assinatura,
                    ),
                )
                if (carimboCurto.isNotBlank()) {
                    Text(
                        text = stringResource(
                            MR.strings.ink_confianca_carimbo,
                            carimboCurto,
                        ),
                        style = MaterialTheme.typography.bodySmall,
                        fontFamily = FontFamily.Monospace,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
                Text(
                    text = stringResource(
                        MR.strings.ink_confianca_risco,
                    ),
                )
                Text(
                    text = stringResource(
                        MR.strings.ink_confianca_vale,
                    ),
                )
                TextButton(
                    onClick = onDismissRequest,
                    contentPadding = PaddingValues(0.dp),
                ) {
                    Text(
                        text = stringResource(
                            MR.strings.action_not_now,
                        ),
                    )
                }
            }
        },
        confirmButton = {
            TextButton(onClick = onClickConfirm) {
                Text(text = stringResource(MR.strings.ext_trust))
            }
        },
        dismissButton = {
            TextButton(onClick = onClickDismiss) {
                Text(text = stringResource(MR.strings.ext_uninstall))
            }
        },
        onDismissRequest = onDismissRequest,
    )
}
"""
texto = trocar(
    texto, velho_dialogo, novo_dialogo,
    "dialogo de confianca",
)
caminho.write_text(texto, encoding="utf-8")

# Textos novos nos tres idiomas, um a um pra
# convergir de estado parcial sem duplicar.
TEXTOS = {
    "base": [
        (
            "ink_confianca_quem",
            "%1$s, version %2$s, is installed but has not loaded yet.",
        ),
        (
            "ink_confianca_origem_loja",
            "Where it came from: the %s store, which you have registered.",
        ),
        (
            "ink_confianca_origem_fora",
            "Where it came from: it is on this device, but it did not come from any store you have registered. It may have been installed from a file, or its store may have been removed from your list.",
        ),
        (
            "ink_confianca_assinatura",
            "The signature is the stamp of whoever made the extension. INKVERSE checks that stamp against the stores you have registered, and this one does not match any of them, so the extension stayed stopped instead of loading.",
        ),
        (
            "ink_confianca_carimbo",
            "Stamp of this extension: %s",
        ),
        (
            "ink_confianca_risco",
            "An extension runs code inside the app. A bad one can read saved logins or do things you did not ask for. Only trust it if you know where it came from.",
        ),
        (
            "ink_confianca_vale",
            "Trusting covers only this version with this stamp. An update with a different stamp will ask again, and you can take the trust back later in Settings, Browse.",
        ),
    ],
    "pt-rBR": [
        (
            "ink_confianca_quem",
            "%1$s, versão %2$s, está instalada mas ainda não carregou.",
        ),
        (
            "ink_confianca_origem_loja",
            "De onde ela veio: da loja %s, que você tem cadastrada.",
        ),
        (
            "ink_confianca_origem_fora",
            "De onde ela veio: ela está neste aparelho, mas não veio de nenhuma loja que você tem cadastrada. Pode ter sido instalada por arquivo, ou a loja dela pode ter saído do seu cadastro.",
        ),
        (
            "ink_confianca_assinatura",
            "A assinatura é o carimbo de quem fez a extensão. O INKVERSE confere esse carimbo com o das lojas que você tem cadastradas, e este não bate com nenhuma delas, por isso a extensão ficou parada em vez de carregar.",
        ),
        (
            "ink_confianca_carimbo",
            "Carimbo desta extensão: %s",
        ),
        (
            "ink_confianca_risco",
            "Extensão roda código dentro do app. Uma extensão ruim pode ler login salvo ou fazer coisa que você não pediu. Só confie se você sabe de onde ela veio.",
        ),
        (
            "ink_confianca_vale",
            "Confiar vale só pra esta versão com este carimbo. Atualização com outro carimbo pergunta de novo, e dá pra tirar a confiança depois em Configurações, Navegar.",
        ),
    ],
    "pt": [
        (
            "ink_confianca_quem",
            "%1$s, versão %2$s, está instalada mas ainda não carregou.",
        ),
        (
            "ink_confianca_origem_loja",
            "De onde ela veio: da loja %s, que você tem cadastrada.",
        ),
        (
            "ink_confianca_origem_fora",
            "De onde ela veio: ela está neste aparelho, mas não veio de nenhuma loja que você tem cadastrada. Pode ter sido instalada por arquivo, ou a loja dela pode ter saído do seu cadastro.",
        ),
        (
            "ink_confianca_assinatura",
            "A assinatura é o carimbo de quem fez a extensão. O INKVERSE confere esse carimbo com o das lojas que você tem cadastradas, e este não bate com nenhuma delas, por isso a extensão ficou parada em vez de carregar.",
        ),
        (
            "ink_confianca_carimbo",
            "Carimbo desta extensão: %s",
        ),
        (
            "ink_confianca_risco",
            "Extensão roda código dentro do app. Uma extensão ruim pode ler login salvo ou fazer coisa que você não pediu. Só confie se você sabe de onde ela veio.",
        ),
        (
            "ink_confianca_vale",
            "Confiar vale só para esta versão com este carimbo. Atualização com outro carimbo pergunta de novo, e dá para tirar a confiança depois em Configurações, Navegar.",
        ),
    ],
}
for idioma, lista in TEXTOS.items():
    caminho = raiz / (
        "i18n/src/commonMain/moko-resources/"
        + idioma + "/strings.xml"
    )
    texto = caminho.read_text(encoding="utf-8")
    for indice, (chave, valor) in enumerate(lista):
        if 'name="' + chave + '"' in texto:
            continue
        linha = (
            '    <string name="' + chave + '">'
            + valor + "</string>\n"
        )
        anterior = None
        if indice > 0:
            chave_ant, valor_ant = lista[indice - 1]
            anterior = (
                '    <string name="' + chave_ant + '">'
                + valor_ant + "</string>\n"
            )
        if anterior is not None and anterior in texto:
            texto = texto.replace(
                anterior, anterior + linha, 1
            )
        elif texto.count("</resources>") == 1:
            texto = texto.replace(
                "</resources>", linha + "</resources>", 1
            )
        else:
            print(f"strings.xml inesperado: {idioma}")
            sys.exit(1)
    caminho.write_text(texto, encoding="utf-8")

criar(
    "docs/architecture/INKVERSE-PLANO-2027-CONFIANCA-359.md",
    "# Plano 2027 - origem e assinatura no dialogo de confianca (359)\n"
    "\n"
    "\"Proxima\" de 2027-01-02 09:27, continuando os\n"
    "itens do plano 2027 depois do 358 (estado da\n"
    "atualizacao automatica). O plano foi registrado\n"
    "no pacote 267.\n"
    "\n"
    "Conferido no codigo atual: o dialogo de\n"
    "confianca (ExtensionTrustDialog, em\n"
    "ExtensionsScreen) so mostrava o titulo generico\n"
    "e a frase de risco herdada, sem dizer qual\n"
    "extensao e, de onde ela veio, o que a\n"
    "assinatura significa nem ate onde a confianca\n"
    "vale. Os botoes eram Confiar e Desinstalar,\n"
    "sem um agora nao pra fechar sem decidir.\n"
    "\n"
    "A protecao em si esta certa e nao muda:\n"
    "extensao cuja assinatura nao bate com nenhuma\n"
    "loja cadastrada fica parada sem carregar\n"
    "(ExtensionLoader + TrustExtension), confiar\n"
    "grava pacote + versao + carimbo, atualizacao\n"
    "com outro carimbo pergunta de novo e revogar\n"
    "continua em Configuracoes -> Navegar. No anime\n"
    "nao ha dialogo de confianca: a assinatura la e\n"
    "conferida na instalacao (pacote 349), entao\n"
    "nada foi inventado la.\n"
    "\n"
    "Entrou (item 2 do plano), so no dialogo e em\n"
    "linguagem simples:\n"
    "\n"
    "- Qual extensao: nome e versao.\n"
    "- Origem: nome da loja cadastrada, ou que ela\n"
    "  esta no aparelho mas nao veio de nenhuma\n"
    "  loja cadastrada (arquivo, ou loja removida\n"
    "  do cadastro).\n"
    "- O que a assinatura significa: carimbo de\n"
    "  quem fez a extensao, conferido com o das\n"
    "  lojas cadastradas; como nao bateu, ela ficou\n"
    "  parada sem carregar. O comeco do carimbo\n"
    "  aparece, pra conferir com a loja.\n"
    "- O risco dito claro e ate onde confiar vale\n"
    "  (so esta versao com este carimbo; revogar\n"
    "  depois em Configuracoes -> Navegar).\n"
    "- Botao Agora nao, pra fechar sem confiar nem\n"
    "  desinstalar. Confiar continua decisao dele.\n"
    "\n"
    "Fila registrada que ainda falta: itens do\n"
    "plano 2027 (auditoria de acessibilidade das\n"
    "telas principais; medicoes antes/depois;\n"
    "validacao no aparelho pelo checklist com\n"
    "matriz de estados) e filas das\n"
    "referencias/Hikari.\n",
    "origem e assinatura no dialogo de confianca (359)",
)

# CHANGELOG: secao propria, com guarda.
texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 359\n" not in texto:
    texto = texto.rstrip() + (
        "\n\n## INKVERSE pacote 359\n"
        "- Plano 2027, item 2: origem e assinatura\n"
        "  compreensiveis no dialogo de extensao nao\n"
        "  confiavel (qual extensao, de onde veio,\n"
        "  assinatura como carimbo de quem fez,\n"
        "  comeco do carimbo, risco claro, ate onde\n"
        "  confiar vale e botao Agora nao), sem\n"
        "  afrouxar nenhuma protecao.\n"
    )
    changelog.write_text(texto, encoding="utf-8")

# NOVIDADES pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O aviso de extensão não confiável agora explica"
if guarda not in texto:
    item = (
        "- " + guarda + " de onde ela veio e o que "
        "a assinatura significa, em linguagem "
        "simples: qual é a extensão, se ela veio de "
        "uma loja cadastrada ou não, que a "
        "assinatura é o carimbo de quem fez a "
        "extensão e por isso ela ficou parada sem "
        "carregar, e até onde confiar vale. E agora "
        "tem um botão Agora não, pra fechar sem "
        "confiar nem desinstalar. A proteção "
        "continua a mesma.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The untrusted extension warning now explains" not in texto:
    item = (
        "- The untrusted extension warning now explains "
        "where it came from and what the signature "
        "means, in plain language: which extension "
        "it is, whether it came from a registered "
        "store or not, that the signature is the "
        "stamp of whoever made it and that is why "
        "it stayed stopped instead of loading, and "
        "how far trusting it goes. And there is now "
        "a Not now button, to close without trusting "
        "or uninstalling. The protection is the "
        "same as before.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n", "## English\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 359 aplicado.")
