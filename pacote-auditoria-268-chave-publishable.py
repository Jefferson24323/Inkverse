#!/usr/bin/env python3
# INKVERSE pacote 268: chave Publishable nova do
# Supabase aceita na tela Conta INKVERSE.
# Relato dele de 2027-01-01 colando a chave:
# "quando copio ela na vai o ok fica cinza como
# si proibisse de usar". Causa conferida: a
# validacao nao barrava a publishable
# (sb_publishable_); quem desabilitava o OK sem
# explicar era o dialogo generico de texto
# (OK so com texto diferente do salvo e nao
# vazio), e a tela falava so da anon antiga e da
# service_role, sem o formato novo. Correcao:
# dialogo proprio da conta, com o motivo na tela
# quando o OK esta cinza, espacos/quebras da
# colagem removidos, publishable nova e anon
# antiga aceitas, Secret (sb_secret_) e
# service_role recusadas com mensagem clara.
# Cabecalhos conferidos: publishable vai so no
# apikey; Authorization e so o token do usuario
# logado, como ja estava. Sobre o 267, sem
# desfazer pacote anterior. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — chave Publishable nova (pacote 268)

Relato do Jefferson em 2027-01-01, colando a
chave do projeto novo dele no Supabase:
"quando copio ela na vai o ok fica cinza como
si proibisse de usar".

## Causa conferida no codigo

- A validacao da fundacao (pacotes 220/261) nao
  barrava a chave nova: `chavePareceServiceRole`
  so recusava texto com `service_role` ou JWT
  com esse papel no payload. A publishable
  (`sb_publishable_...`) passava.
- Quem deixava o OK cinza sem explicar era o
  dialogo generico de texto das configuracoes:
  OK so habilita com texto diferente do ja
  salvo e nao vazio. Valor igual ao salvo, ou
  colagem que nao entrou, virava OK cinza sem
  motivo nenhum na tela.
- A tela so falava da chave anon antiga e da
  `service_role`; projeto novo do Supabase usa
  Publishable (`sb_publishable_`) e Secret
  (`sb_secret_`), sem anon/service_role na tela
  de API Keys.

## Correcao

- Dialogo proprio pra URL e chave na tela Conta
  INKVERSE: espacos e quebras de linha da
  colagem sao removidos na hora, e o campo diz
  o motivo quando o OK esta cinza — valor ja
  salvo, URL invalida, formato de chave
  invalido ou chave secreta recusada.
- Aceitas: publishable nova (`sb_publishable_`)
  e anon antiga (JWT com papel anon). Recusadas
  com mensagem clara: Secret (`sb_secret_`) e
  service_role (texto ou papel no JWT). Vazio
  continua limpando o campo.
- Cliente de auth com a mesma validacao e a
  mesma limpeza, pra valor guardado torto nao
  virar chamada quebrada.
- Cabecalhos conferidos na documentacao do
  Supabase: a publishable vai so no cabecalho
  `apikey`; `Authorization: Bearer` e so o
  token do usuario logado. O app ja fazia assim
  (sem Authorization no entrar/criar/renovar, e
  com o token da sessao no sair), entao nenhum
  cabecalho muda.

Sem migracao, nada apagado, nenhuma chave no
codigo nem no repositorio: URL e chave publica
continuam so neste aparelho, coladas pelo dono.
"""

CHANGELOG = """
## INKVERSE pacote 268
- Conta INKVERSE aceita a chave Publishable nova
  do Supabase (sb_publishable_) alem da anon
  antiga, recusa Secret/service_role com motivo
  na tela e o dialogo de URL/chave explica
  quando o OK esta cinza.
"""

NOV_PT = "- A tela da conta agora aceita a chave\n  Publishable nova do Supabase, a que começa\n  com sb_publishable_, além da anon antiga.\n  Se o OK ficar cinza, a tela diz o motivo, e\n  a chave Secret continua recusada.\n"
NOV_EN = "- The account screen now accepts the new\n  Supabase Publishable key, the one starting\n  with sb_publishable_, besides the old anon\n  key. If OK stays grey, the screen says why,\n  and the Secret key is still refused.\n"

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-PLANO-2027-267.md"
if not GATE.exists():
    print("Pacote 267 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


CONTA = "app/src/main/java/eu/kanade/domain/account/ContaInkverse.kt"
AUTH = "app/src/main/java/eu/kanade/domain/account/ContaSupabaseAuth.kt"
TELA = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsContaScreen.kt"
)

# 1. Validacao: publishable nova e anon antiga
# aceitas, Secret/service_role recusadas, limpeza
# de espacos da colagem. Guarda e o bloco novo
# inteiro, nunca substring de identificador que ja
# existe (licao do pacote 262).
trocar(
    CONTA,
    """// A URL do projeto precisa ser https; vazio limpa.
fun urlContaValida(url: String): Boolean {
    val limpa = url.trim()
    return limpa.isEmpty() ||
        (limpa.startsWith("https://") && limpa.contains("."))
}

// A chave publica (anon) pode ficar no aparelho; a de
// servico (service_role) nunca. As duas sao JWT: o
// papel vai no meio do token, entao da pra recusar a
// errada antes de guardar.
fun chavePareceServiceRole(chave: String): Boolean {
    val limpa = chave.trim()
    if (limpa.contains("service_role")) return true
    val partes = limpa.split(".")
    if (partes.size != 3) return false
    return runCatching {
        val payload = Base64.getUrlDecoder().decode(partes[1])
        String(payload, Charsets.UTF_8).contains("service_role")
    }.getOrDefault(false)
}
""",
    """// Colagem de URL/chave costuma vir com espaco ou
// quebra de linha junto; nenhum dos dois faz parte
// do valor, entao sai tudo antes de validar/guardar.
fun limparValorConta(valor: String): String {
    return valor.filterNot { it.isWhitespace() }
}

// A URL do projeto precisa ser https; vazio limpa.
fun urlContaValida(url: String): Boolean {
    val limpa = limparValorConta(url)
    if (limpa.isEmpty()) return true
    val host = limpa.removePrefix("https://")
    return limpa.startsWith("https://") &&
        host.contains(".") && !host.startsWith(".") &&
        !host.endsWith(".")
}

// A chave publica pode ficar no aparelho; a secreta
// nunca. Projeto novo do Supabase usa Publishable
// (sb_publishable_) e Secret (sb_secret_); projeto
// antigo usa anon e service_role, as duas JWT com o
// papel no meio do token. Da pra recusar a errada
// antes de guardar nos dois formatos.
fun chavePareceServiceRole(chave: String): Boolean {
    val limpa = limparValorConta(chave)
    if (limpa.startsWith("sb_secret_")) return true
    if (limpa.contains("service_role")) return true
    val partes = limpa.split(".")
    if (partes.size != 3) return false
    return runCatching {
        val payload = Base64.getUrlDecoder().decode(partes[1])
        String(payload, Charsets.UTF_8).contains("service_role")
    }.getOrDefault(false)
}

// Chave publica valida: vazio limpa, publishable
// nova ou anon antiga (JWT com papel anon). Secret
// e service_role nunca, e texto qualquer tambem
// nao, pra colagem errada nao virar erro so no
// entrar.
fun chavePublicaValida(chave: String): Boolean {
    val limpa = limparValorConta(chave)
    if (limpa.isEmpty()) return true
    if (chavePareceServiceRole(limpa)) return false
    if (limpa.startsWith("sb_publishable_")) {
        val resto = limpa.removePrefix("sb_publishable_")
        return resto.length >= 10 &&
            resto.all { it.isLetterOrDigit() || it == '_' || it == '-' }
    }
    val partes = limpa.split(".")
    if (partes.size != 3) return false
    return runCatching {
        val payload = Base64.getUrlDecoder().decode(partes[1])
        String(payload, Charsets.UTF_8).contains("\\"anon\\"")
    }.getOrDefault(false)
}
""",
    "fun chavePublicaValida(chave: String): Boolean {",
)

# 2. Cliente de auth com a mesma validacao/limpeza.
# Cabecalhos ja certos: publishable so no apikey,
# Authorization so com o token do usuario.
trocar(
    AUTH,
    """    private fun configuracao(): Pair<String, String>? {
        val url = preferencias.supabaseUrl.get().trim().trimEnd('/')
        val chave = preferencias.supabaseChavePublica.get().trim()
        if (!urlContaValida(url) || url.isEmpty() || chave.isEmpty()) {
            return null
        }
        if (chavePareceServiceRole(chave)) return null
        return url to chave
    }
""",
    """    private fun configuracao(): Pair<String, String>? {
        val url = limparValorConta(preferencias.supabaseUrl.get())
            .trimEnd('/')
        val chave = limparValorConta(
            preferencias.supabaseChavePublica.get(),
        )
        if (!urlContaValida(url) || url.isEmpty() || chave.isEmpty()) {
            return null
        }
        if (!chavePublicaValida(chave)) return null
        return url to chave
    }
""",
    "if (!chavePublicaValida(chave)) return null",
)

# 3. Tela: imports da validacao nova, na ordem.
trocar(
    TELA,
    "import eu.kanade.domain.account.chavePareceServiceRole\n"
    "import eu.kanade.domain.account.urlContaValida\n",
    "import eu.kanade.domain.account.chavePareceServiceRole\n"
    "import eu.kanade.domain.account.chavePublicaValida\n"
    "import eu.kanade.domain.account.limparValorConta\n"
    "import eu.kanade.domain.account.urlContaValida\n",
    "import eu.kanade.domain.account.chavePublicaValida\n",
)

# 4. Estado do dialogo proprio de URL/chave.
trocar(
    TELA,
    """        var mostrarDialogo by remember { mutableStateOf(false) }
        var criandoConta by remember { mutableStateOf(false) }
""",
    """        var mostrarDialogo by remember { mutableStateOf(false) }
        var criandoConta by remember { mutableStateOf(false) }
        // 0 = fechado, 1 = URL, 2 = chave publica.
        var editandoCampo by remember { mutableStateOf(0) }
        var textoCampo by remember { mutableStateOf("") }
""",
    "var editandoCampo by remember { mutableStateOf(0) }",
)

# 5. Dialogo proprio, com o motivo do OK cinza na
# tela, antes da lista de itens da conta.
DIALOGO = """        if (editandoCampo != 0) {
            val editandoUrl = editandoCampo == 1
            val valorAtual = if (editandoUrl) url else chave
            val limpo = limparValorConta(textoCampo)
            val segredo = !editandoUrl &&
                chavePareceServiceRole(limpo)
            val valido = if (editandoUrl) {
                urlContaValida(limpo)
            } else {
                chavePublicaValida(limpo)
            }
            val motivo = when {
                limpo == valorAtual -> stringResource(
                    MR.strings.ink_conta_campo_ja_salvo,
                )
                segredo -> stringResource(
                    MR.strings.ink_conta_chave_secreta_recusada,
                )
                !valido && editandoUrl -> stringResource(
                    MR.strings.ink_conta_url_invalida,
                )
                !valido -> stringResource(
                    MR.strings.ink_conta_chave_formato_invalido,
                )
                !editandoUrl -> stringResource(
                    MR.strings.ink_conta_chave_dica,
                )
                else -> null
            }
            AlertDialog(
                onDismissRequest = { editandoCampo = 0 },
                title = {
                    Text(
                        text = stringResource(
                            if (editandoUrl) {
                                MR.strings.ink_conta_url
                            } else {
                                MR.strings.ink_conta_chave_publica
                            },
                        ),
                    )
                },
                text = {
                    OutlinedTextField(
                        value = textoCampo,
                        onValueChange = {
                            textoCampo = limparValorConta(it)
                        },
                        label = {
                            Text(
                                text = stringResource(
                                    if (editandoUrl) {
                                        MR.strings.ink_conta_url
                                    } else {
                                        MR.strings
                                            .ink_conta_chave_publica
                                    },
                                ),
                            )
                        },
                        supportingText = motivo?.let { texto ->
                            { Text(text = texto) }
                        },
                        isError = limpo.isNotEmpty() && !valido,
                        singleLine = true,
                    )
                },
                dismissButton = {
                    TextButton(onClick = { editandoCampo = 0 }) {
                        Text(
                            text = stringResource(
                                MR.strings.action_cancel,
                            ),
                        )
                    }
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            if (editandoUrl) {
                                preferencias.supabaseUrl.set(limpo)
                            } else {
                                preferencias.supabaseChavePublica
                                    .set(limpo)
                            }
                            editandoCampo = 0
                        },
                        enabled = valido && limpo != valorAtual,
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.action_ok,
                            ),
                        )
                    }
                },
            )
        }

"""
trocar(
    TELA,
    "        val itensConta:",
    DIALOGO + "        val itensConta:",
    "val editandoUrl = editandoCampo == 1",
)

# 6. Itens de URL/chave abrem o dialogo proprio em
# vez do generico que desabilitava o OK calado.
trocar(
    TELA,
    """                    Preference.PreferenceItem.EditTextPreference(
                        preference = preferencias.supabaseUrl,
                        title = stringResource(MR.strings.ink_conta_url),
                        subtitle = stringResource(
                            MR.strings.ink_conta_url_resumo,
                        ),
                        onValueChanged = {
                            if (!urlContaValida(it)) {
                                context.toast(
                                    MR.strings.ink_conta_valor_invalido,
                                )
                                return@EditTextPreference false
                            }
                            true
                        },
                    ),
                    Preference.PreferenceItem.EditTextPreference(
                        preference = preferencias.supabaseChavePublica,
                        title = stringResource(
                            MR.strings.ink_conta_chave_publica,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_conta_chave_resumo,
                        ),
                        onValueChanged = {
                            if (chavePareceServiceRole(it)) {
                                context.toast(
                                    MR.strings.ink_conta_valor_invalido,
                                )
                                return@EditTextPreference false
                            }
                            true
                        },
                    ),
""",
    """                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(MR.strings.ink_conta_url),
                        subtitle = stringResource(
                            MR.strings.ink_conta_url_resumo,
                        ),
                        onClick = {
                            textoCampo = url
                            editandoCampo = 1
                        },
                    ),
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_conta_chave_publica,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_conta_chave_resumo,
                        ),
                        onClick = {
                            textoCampo = chave
                            editandoCampo = 2
                        },
                    ),
""",
    "textoCampo = chave\n                            editandoCampo = 2",
)

# 7. Textos nos tres idiomas: titulo/resumo/info
# falando da Publishable nova e textos do motivo.
IDIOMAS = [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        "Public key (anon)",
        "Public key (Publishable)",
        "Stored only on this device. Never paste the service_role key.",
        "Stored only on this device. Paste the Publishable key "
        "(sb_publishable_); never the Secret key.",
        "The account is optional: reading, library and player work "
        "without it. The service key (service_role) never goes "
        "into the app.",
        "The account is optional: reading, library and player work "
        "without it. The Secret key (sb_secret_) never goes into "
        "the app.",
        [
            (
                "ink_conta_campo_ja_salvo",
                "This value is already saved. Paste a different one "
                "to enable OK, or cancel.",
            ),
            (
                "ink_conta_chave_secreta_recusada",
                "This is the Secret key — it never goes into the app. "
                "Paste the Publishable key (sb_publishable_).",
            ),
            (
                "ink_conta_chave_formato_invalido",
                "This does not look like a public key. Paste the "
                "Publishable key (sb_publishable_) or the old anon key.",
            ),
            (
                "ink_conta_url_invalida",
                "Invalid URL. It starts with https:// and looks like "
                "https://yourproject.supabase.co",
            ),
            (
                "ink_conta_chave_dica",
                "Publishable key (sb_publishable_) or old anon key. "
                "Never the Secret key.",
            ),
        ],
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        "Chave pública (anon)",
        "Chave pública (Publishable)",
        "Guardada só neste aparelho. Nunca cole a service_role.",
        "Guardada só neste aparelho. Cole a Publishable "
        "(sb_publishable_); nunca a Secret.",
        "A conta é opcional: leitura, biblioteca e player "
        "funcionam sem ela. A chave de serviço (service_role) "
        "nunca entra no aplicativo.",
        "A conta é opcional: leitura, biblioteca e player "
        "funcionam sem ela. A chave Secret (sb_secret_) nunca "
        "entra no aplicativo.",
        [
            (
                "ink_conta_campo_ja_salvo",
                "Este valor já está salvo. Cole um diferente pra "
                "habilitar o OK, ou cancele.",
            ),
            (
                "ink_conta_chave_secreta_recusada",
                "Esta é a chave Secret — ela nunca entra no app. "
                "Cole a Publishable (sb_publishable_).",
            ),
            (
                "ink_conta_chave_formato_invalido",
                "Isso não parece uma chave pública. Cole a "
                "Publishable (sb_publishable_) ou a anon antiga.",
            ),
            (
                "ink_conta_url_invalida",
                "URL inválida. Ela começa com https:// e é parecida "
                "com https://seuprojeto.supabase.co",
            ),
            (
                "ink_conta_chave_dica",
                "Chave Publishable (sb_publishable_) ou anon antiga. "
                "Nunca a Secret.",
            ),
        ],
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        "Chave pública (anon)",
        "Chave pública (Publishable)",
        "Guardada só neste aparelho. Nunca cole a service_role.",
        "Guardada só neste aparelho. Cole a Publishable "
        "(sb_publishable_); nunca a Secret.",
        "A conta é opcional: leitura, biblioteca e player "
        "funcionam sem ela. A chave de serviço (service_role) "
        "nunca entra no aplicativo.",
        "A conta é opcional: leitura, biblioteca e player "
        "funcionam sem ela. A chave Secret (sb_secret_) nunca "
        "entra no aplicativo.",
        [
            (
                "ink_conta_campo_ja_salvo",
                "Este valor já está salvo. Cole um diferente pra "
                "habilitar o OK, ou cancele.",
            ),
            (
                "ink_conta_chave_secreta_recusada",
                "Esta é a chave Secret — ela nunca entra no app. "
                "Cole a Publishable (sb_publishable_).",
            ),
            (
                "ink_conta_chave_formato_invalido",
                "Isso não parece uma chave pública. Cole a "
                "Publishable (sb_publishable_) ou a anon antiga.",
            ),
            (
                "ink_conta_url_invalida",
                "URL inválida. Ela começa com https:// e é parecida "
                "com https://seuprojeto.supabase.co",
            ),
            (
                "ink_conta_chave_dica",
                "Chave Publishable (sb_publishable_) ou anon antiga. "
                "Nunca a Secret.",
            ),
        ],
    ),
]
for caminho, titulo_velho, titulo_novo, resumo_velho, resumo_novo, \
        info_velha, info_nova, novos in IDIOMAS:
    trocar(
        caminho,
        'name="ink_conta_chave_publica">' + titulo_velho + "</string>",
        'name="ink_conta_chave_publica">' + titulo_novo + "</string>",
        'name="ink_conta_chave_publica">' + titulo_novo,
    )
    trocar(
        caminho,
        'name="ink_conta_chave_resumo">' + resumo_velho + "</string>",
        'name="ink_conta_chave_resumo">' + resumo_novo + "</string>",
        "sb_publishable_); ",
    )
    trocar(
        caminho,
        'name="ink_conta_info">' + info_velha + "</string>",
        'name="ink_conta_info">' + info_nova + "</string>",
        "sb_secret_) never" if "never" in info_nova else "sb_secret_) nunca",
    )
    texto = ler(caminho)
    faltando = [
        '    <string name="' + nome + '">' + valor + "</string>\n"
        for nome, valor in novos
        if 'name="' + nome + '"' not in texto
    ]
    if faltando:
        ancora = '    <string name="ink_conta_estado_conectada">'
        if texto.count(ancora) != 1:
            print("Ancora de strings nao unica em " + caminho)
            sys.exit(1)
        gravar(
            caminho,
            texto.replace(ancora, "".join(faltando) + ancora, 1),
        )

# 8. Doc, CHANGELOG e NOVIDADES com guarda, sem
# ancorar no topo mutavel (licao da correcao 253).
gravar(
    "docs/architecture/INKVERSE-CHAVE-PUBLISHABLE-268.md",
    DOC,
)
if "## INKVERSE pacote 268" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "Publishable nova do Supabase" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "new\n  Supabase Publishable key" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 268 aplicado.")
