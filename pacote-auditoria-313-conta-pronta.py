# Pacote 313 - conta pronta pra todo mundo, sem
# colar nada. Ele escolheu em 2027-01-01 19:22:
# "Conta pronta pra todo mundo, sem colar nada".
# O app passa a vir com o endereco do projeto
# INKVERSE dele como padrao e o lugar da chave
# publica (Publishable) marcado numa constante
# so: quem instala so cria a conta com e-mail e
# senha, sem criar projeto e sem colar URL nem
# chave. A opcao de trocar o projeto continua:
# valor salvo no aparelho manda por cima do
# padrao, e apagar o valor salvo volta pro
# padrao, sem apagar o que ele ja salvou.
# So a Publishable key entra no app;
# Secret/service_role nunca, em lugar nenhum.
# A chave publica dele nao esta em nenhum
# arquivo (so mascarada nos prints), entao a
# constante nasce vazia e marcada: falta ele
# mandar a Publishable uma vez, e um pacote de
# uma linha preenche. Ate la, aparelho novo sem
# nada salvo segue nao configurado, sem quebrar;
# o aparelho dele, com URL e chave salvas,
# continua igual.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 312" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 312 ainda nao aplicado; abortando sem escrever.")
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


CONTA = (
    "app/src/main/java/eu/kanade/domain/account/"
    "ContaInkverse.kt"
)
AUTH = (
    "app/src/main/java/eu/kanade/domain/account/"
    "ContaSupabaseAuth.kt"
)
SINCRONIZACAO = (
    "app/src/main/java/eu/kanade/domain/account/"
    "ContaSincronizacao.kt"
)
TELA = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsContaScreen.kt"
)

# 1) Padrao dentro do app e configuracao efetiva:
#    salvo no aparelho manda; sem salvo, vale o
#    projeto INKVERSE. A chave publica padrao
#    nasce vazia e marcada, esperando ele mandar
#    a Publishable uma vez.
editar(
    CONTA,
    """enum class EstadoConta {
""",
    """// INKVERSE pacote 313: conta pronta pra todo
// mundo, sem colar nada (escolha dele em
// 2027-01-01). O endereco do projeto INKVERSE
// vem dentro do app e a chave publica
// (Publishable) dele entra na constante abaixo:
// quem instala so cria a conta com e-mail e
// senha. A Publishable pode ir dentro do app -
// ela so deixa cada conta ver o que e dela, com
// as regras de acesso no servidor. A Secret e a
// service_role nunca entram, em lugar nenhum.
// FALTA: ele mandar a Publishable uma vez pra
// preencher esta constante; ate la ela fica
// vazia e aparelho novo sem nada salvo segue
// nao configurado, sem quebrar.
const val CONTA_URL_PADRAO =
    "https://ckrqrdqxcyzjjebcjqo.supabase.co"
const val CONTA_CHAVE_PUBLICA_PADRAO = ""

enum class EstadoConta {
""",
)
editar(
    CONTA,
    """    override fun configuracao(): ConfiguracaoConta {
        return ConfiguracaoConta(
            url = preferencias.supabaseUrl.get().trim(),
            chavePublica = preferencias.supabaseChavePublica.get().trim(),
        )
    }
""",
    """    override fun configuracao(): ConfiguracaoConta {
        return ConfiguracaoConta(
            url = urlContaEfetiva(
                preferencias.supabaseUrl.get(),
            ),
            chavePublica = chaveContaEfetiva(
                preferencias.supabaseChavePublica.get(),
            ),
        )
    }
""",
)

# Ajudantes da configuracao efetiva, no fim do
# arquivo, depois das validacoes que eles usam.
editar(
    CONTA,
    """    val partes = limpa.split(".")
    if (partes.size != 3) return false
    return runCatching {
        val payload = Base64.getUrlDecoder().decode(partes[1])
        String(payload, Charsets.UTF_8).contains("\\"anon\\"")
    }.getOrDefault(false)
}
""",
    """    val partes = limpa.split(".")
    if (partes.size != 3) return false
    return runCatching {
        val payload = Base64.getUrlDecoder().decode(partes[1])
        String(payload, Charsets.UTF_8).contains("\\"anon\\"")
    }.getOrDefault(false)
}

// INKVERSE pacote 313: valor salvo no aparelho
// manda por cima do padrao (trocar o projeto
// continua possivel); sem valor salvo valido,
// vale o projeto INKVERSE que vem no app.
// Apagar o valor salvo volta pro padrao.
fun urlContaEfetiva(salva: String): String {
    val limpa = normalizarUrlConta(salva)
    return if (limpa.isNotEmpty() && urlContaValida(limpa)) {
        limpa
    } else {
        CONTA_URL_PADRAO
    }
}

fun chaveContaEfetiva(salva: String): String {
    val limpa = limparValorConta(salva)
    return if (limpa.isNotEmpty() &&
        chavePublicaValida(limpa)
    ) {
        limpa
    } else {
        limparValorConta(CONTA_CHAVE_PUBLICA_PADRAO)
    }
}
""",
)

# 2) Entrar/criar conta e sincronizar usam a
#    configuracao efetiva, nao so a salva.
for caminho in (AUTH, SINCRONIZACAO):
    editar(
        caminho,
        """    private fun configuracao(): Pair<String, String>? {
        val url = normalizarUrlConta(preferencias.supabaseUrl.get())
        val chave = limparValorConta(
            preferencias.supabaseChavePublica.get(),
        )
""",
        """    private fun configuracao(): Pair<String, String>? {
        val url = urlContaEfetiva(
            preferencias.supabaseUrl.get(),
        )
        val chave = chaveContaEfetiva(
            preferencias.supabaseChavePublica.get(),
        )
""",
    )

# 3) Tela da conta: mostra o projeto em uso,
#    dizendo quando e o padrao, sem exigir colar
#    nada pra entrar. Tocar continua abrindo a
#    troca do projeto, e apagar o valor salvo
#    volta pro padrao.
editar(
    TELA,
    "import eu.kanade.domain.account.chavePareceServiceRole\n",
    "import eu.kanade.domain.account.chaveContaEfetiva\n"
    "import eu.kanade.domain.account.chavePareceServiceRole\n",
)
editar(
    TELA,
    "import eu.kanade.domain.account.normalizarUrlConta\n",
    "import eu.kanade.domain.account.normalizarUrlConta\n"
    "import eu.kanade.domain.account.urlContaEfetiva\n",
)
editar(
    TELA,
    """                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(MR.strings.ink_conta_url),
                        subtitle = url.ifBlank {
                            stringResource(
                                MR.strings.ink_conta_url_resumo,
                            )
                        },
""",
    """                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(MR.strings.ink_conta_url),
                        subtitle = urlContaEfetiva(url) +
                            if (url.isBlank()) {
                                " — " + stringResource(
                                    MR.strings
                                        .ink_conta_projeto_padrao,
                                )
                            } else {
                                ""
                            },
""",
)
editar(
    TELA,
    """                        subtitle = if (chave.length > 24) {
                            chave.take(15) + "…" + chave.takeLast(4)
                        } else {
                            stringResource(
                                MR.strings.ink_conta_chave_resumo,
                            )
                        },
""",
    """                        subtitle = chaveContaEfetiva(chave)
                            .let { efetiva ->
                                if (efetiva.length > 24) {
                                    efetiva.take(15) + "…" +
                                        efetiva.takeLast(4) +
                                        if (chave.isBlank()) {
                                            " — " + stringResource(
                                                MR.strings
                                                    .ink_conta_projeto_padrao,
                                            )
                                        } else {
                                            ""
                                        }
                                } else {
                                    stringResource(
                                        MR.strings
                                            .ink_conta_chave_resumo,
                                    )
                                }
                            },
""",
)

# 4) Textos: estado desconectado sem falar de
#    configuracao salva, resumo da troca de
#    projeto e o selo do padrao, nos tres
#    idiomas.
for caminho, antigo, novo in (
    (
        "base",
        "Setup saved on this device. Sign in or create an account below.",
        "Sign in or create an account with your e-mail and password.",
    ),
    (
        "pt-rBR",
        "Configuração salva neste aparelho. Entre ou crie uma conta abaixo.",
        "Entre ou crie uma conta com seu e-mail e senha.",
    ),
    (
        "pt",
        "Configuração salva neste aparelho. Entre ou crie uma conta abaixo.",
        "Entre ou crie uma conta com seu e-mail e senha.",
    ),
    (
        "base",
        "Stored only on this device. Paste the Publishable key (sb_publishable_); never the Secret key.",
        "Only change this to use your own project. Paste the Publishable key (sb_publishable_); never the Secret key.",
    ),
    (
        "pt-rBR",
        "Guardada só neste aparelho. Cole a Publishable (sb_publishable_); nunca a Secret.",
        "Só mude pra usar outro projeto. Cole a Publishable (sb_publishable_); nunca a Secret.",
    ),
    (
        "pt",
        "Guardada só neste aparelho. Cole a Publishable (sb_publishable_); nunca a Secret.",
        "Só mude pra usar outro projeto. Cole a Publishable (sb_publishable_); nunca a Secret.",
    ),
):
    editar(
        "i18n/src/commonMain/moko-resources/" +
        caminho +
        "/strings.xml",
        antigo,
        novo,
    )

for caminho, ancora, nova in (
    (
        "base",
        '<string name="ink_conta_url_sera_salva">',
        "INKVERSE project (default)",
    ),
    (
        "pt-rBR",
        '<string name="ink_conta_url_sera_salva">',
        "projeto INKVERSE (padrão)",
    ),
    (
        "pt",
        '<string name="ink_conta_url_sera_salva">',
        "projeto INKVERSE (padrão)",
    ),
):
    caminho_strings = (
        "i18n/src/commonMain/moko-resources/" +
        caminho +
        "/strings.xml"
    )
    texto = (raiz / caminho_strings).read_text(encoding="utf-8")
    if 'name="ink_conta_projeto_padrao"' not in texto:
        linha = (
            '    <string name="ink_conta_projeto_padrao">' +
            nova +
            "</string>\n    "
        )
        editar(caminho_strings, ancora, linha + ancora)

# 5) Registro da fatia no repo.
doc = raiz / "docs/architecture/INKVERSE-CONTA-PRONTA-313.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 313 - conta pronta pra\n"
        "# todo mundo, sem colar nada\n\n"
        "Jefferson escolheu em 2027-01-01 19:22:\n"
        "conta pronta pra todo mundo, sem colar\n"
        "nada, em vez de cada pessoa criar o projeto\n"
        "dela e colar URL e chave. O endereco do\n"
        "projeto INKVERSE dele vem dentro do app\n"
        "(CONTA_URL_PADRAO) e a chave publica\n"
        "(Publishable) dele entra em\n"
        "CONTA_CHAVE_PUBLICA_PADRAO, em\n"
        "ContaInkverse.kt. Quem instala so cria a\n"
        "conta com e-mail e senha: sem criar projeto,\n"
        "sem colar URL nem chave, e a tela da conta\n"
        "mostra o projeto em uso com o selo de\n"
        "padrao. A Publishable pode ir dentro do\n"
        "app: ela so deixa cada conta ver o que e\n"
        "dela, com as regras de acesso (RLS) no\n"
        "servidor. A Secret e a service_role nunca\n"
        "entram, em lugar nenhum.\n\n"
        "FALTA uma coisa: a Publishable dele nao\n"
        "esta em nenhum arquivo, so mascarada nos\n"
        "prints. A constante nasce vazia e marcada;\n"
        "ele manda a chave publica uma vez e um\n"
        "pacote de uma linha preenche. Ate la,\n"
        "aparelho novo sem nada salvo segue nao\n"
        "configurado, sem quebrar, e o aparelho dele\n"
        "com URL e chave salvas continua igual.\n\n"
        "Trocar o projeto continua possivel: valor\n"
        "salvo no aparelho manda por cima do padrao\n"
        "em entrar, criar conta e sincronizar, e\n"
        "apagar o valor salvo volta pro padrao, sem\n"
        "apagar sessao nem o resto do que esta\n"
        "salvo. Sem conta, o app continua inteiro e\n"
        "login nunca e obrigatorio.\n\n"
        "O que continua dele cuidar no painel: as\n"
        "contas de todo mundo ficam no projeto dele,\n"
        "o plano gratuito tem limite de uso e de\n"
        "usuarios, e projeto pausado por inatividade\n"
        "derruba o entrar ate ele restaurar. Antes\n"
        "de abrir pra muita gente, conferir no\n"
        "painel confirmacao de e-mail, limite de\n"
        "criacao de contas e o aviso de uso do\n"
        "plano.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A conta INKVERSE agora vem pronta no app"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": é só criar a conta com e-mail e "
        "senha, sem colar endereço nem chave. Quem quiser "
        "usar outro projeto continua podendo trocar nas "
        "configurações da conta, e sem conta o app continua "
        "inteiro.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The INKVERSE account now comes ready in the app: "
        "just create your account with e-mail and password, "
        "no address or key to paste. Anyone who wants "
        "another project can still change it in the account "
        "settings, and without an account the app keeps "
        "working in full.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 313" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 313\n"
        "- Conta pronta pra todo mundo, sem colar\n"
        "  nada: ele escolheu em 2027-01-01 19:22.\n"
        "  O endereco do projeto INKVERSE vem no\n"
        "  app (CONTA_URL_PADRAO) e a Publishable\n"
        "  dele entra em CONTA_CHAVE_PUBLICA_PADRAO;\n"
        "  quem instala so cria a conta com e-mail\n"
        "  e senha. Valor salvo no aparelho manda\n"
        "  por cima do padrao e apagar volta pro\n"
        "  padrao, sem apagar sessao. Secret/\n"
        "  service_role nunca no app. FALTA ele\n"
        "  mandar a Publishable uma vez: a\n"
        "  constante nasce vazia e marcada, e ate\n"
        "  la aparelho novo segue nao configurado.\n"
        "  Contas de todo mundo ficam no projeto\n"
        "  dele, no limite do plano gratuito.\n",
        encoding="utf-8",
    )

print("Pacote 313 aplicado.")
