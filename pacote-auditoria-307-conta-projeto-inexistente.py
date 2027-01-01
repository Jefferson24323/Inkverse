# Pacote 307 - conta: projeto que nao existe
# no DNS diz isso na tela
# Print dele de 2027-01-01 17:18: tela Conta
# INKVERSE, dialogo Criar conta preenchido e
# aviso "Nao achei o endereco do projeto.
# Confira a URL salva e sua intern..." cortado.
# Conferido no codigo: a URL salva e
# normalizada ao usar (273), nenhum caminho
# usa URL antiga, a nova tentativa com DNS
# seguro roda e o erro mostrado e o de
# verdade (UnknownHost nos dois DNS).
# Conferido fora do app, so leitura publica:
# o host do projeto responde NXDOMAIN
# (Status 3) no DNS publico da Cloudflare e
# do Google, em A, AAAA e CNAME, enquanto
# supabase.co resolve normal. Ou seja: esse
# endereco de projeto nao existe no DNS
# hoje - URL salva diferente da do painel
# (letra trocada), projeto pausado no plano
# FREE ou projeto apagado. Nenhum pacote cria
# o projeto; quem resolve e conferir no
# painel do Supabase.
# O defeito do app era a mensagem: culpava a
# internet dele e o aviso cortava o endereco.
# Correcao: quando os dois DNS nao acham o
# host, o app pergunta ao DNS publico
# (Cloudflare, reserva Google; so o host do
# projeto, sem chave nem dado pessoal) se o
# endereco existe. NXDOMAIN vira mensagem
# propria em portugues dizendo pra conferir
# a URL letra por letra e se o projeto esta
# ativo no painel; o erro tambem fica escrito
# dentro do dialogo, sem cortar.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 306" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 306 ainda nao aplicado; abortando sem escrever.")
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


AUTH = (
    "app/src/main/java/eu/kanade/domain/account/"
    "ContaSupabaseAuth.kt"
)
TELA = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsContaScreen.kt"
)

# 1) Os dois DNS nao acharam: pergunta ao DNS
#    publico se o endereco existe, pra separar
#    projeto inexistente/pausado de DNS do
#    aparelho quebrado.
editar(
    AUTH,
    """            } catch (e2: UnknownHostException) {
                throw IllegalStateException(
                    ERRO_REDE_HOST + "|" + hostDe(url),
                )
""",
    """            } catch (e2: UnknownHostException) {
                // INKVERSE pacote 307: nem o DNS do
                // aparelho nem o seguro acharam o
                // host. Antes de culpar a internet,
                // pergunta ao DNS publico se esse
                // endereco de projeto existe:
                // NXDOMAIN e URL diferente da do
                // painel, projeto pausado ou
                // apagado, e a tela diz isso.
                val host = hostDe(url)
                if (projetoInexistente(host)) {
                    throw IllegalStateException(
                        ERRO_PROJETO_INEXISTENTE + "|" + host,
                    )
                }
                throw IllegalStateException(
                    ERRO_REDE_HOST + "|" + host,
                )
""",
)
editar(
    AUTH,
    """    private fun hostDe(url: String): String {
""",
    """    // INKVERSE pacote 307: consulta publica de
    // DNS (Cloudflare, reserva Google) so com o
    // host do projeto, sem chave e sem dado
    // pessoal. Status 3 e NXDOMAIN: o endereco
    // nao existe. Qualquer falha da consulta
    // devolve false e o erro continua sendo o
    // de rede de antes.
    private fun projetoInexistente(host: String): Boolean {
        val consultas = listOf(
            "https://cloudflare-dns.com/dns-query" +
                "?name=" + host + "&type=A",
            "https://dns.google/resolve" +
                "?name=" + host + "&type=A",
        )
        for (consulta in consultas) {
            val status = runCatching {
                val pedido = Request.Builder()
                    .url(consulta)
                    .header("accept", "application/dns-json")
                    .get()
                    .build()
                clienteDnsSeguro.newBuilder()
                    .callTimeout(10, TimeUnit.SECONDS)
                    .build()
                    .newCall(pedido)
                    .execute()
                    .use { resposta ->
                        JSONObject(
                            resposta.body?.string().orEmpty(),
                        ).optInt("Status", -1)
                    }
            }.getOrDefault(-1)
            if (status == 3) return true
            if (status == 0) return false
        }
        return false
    }

    private fun hostDe(url: String): String {
""",
)
editar(
    AUTH,
    """        const val ERRO_REDE_HOST = "conta_erro_rede_host"
""",
    """        const val ERRO_REDE_HOST = "conta_erro_rede_host"
        const val ERRO_PROJETO_INEXISTENTE =
            "conta_erro_projeto_inexistente"
""",
)

# 2) Tela: mensagem propria pro projeto
#    inexistente e erro escrito dentro do
#    dialogo, sem o aviso cortado.
editar(
    TELA,
    """import androidx.compose.material3.AlertDialog
import androidx.compose.material3.OutlinedTextField
""",
    """import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
""",
)
editar(
    TELA,
    """        val textoErroRedeHost =
            stringResource(MR.strings.ink_conta_erro_rede_host)
""",
    """        val textoErroRedeHost =
            stringResource(MR.strings.ink_conta_erro_rede_host)
        val textoErroProjetoInexistente = stringResource(
            MR.strings.ink_conta_erro_projeto_inexistente,
        )
""",
)
editar(
    TELA,
    """        var ocupado by remember { mutableStateOf(false) }
""",
    """        var ocupado by remember { mutableStateOf(false) }
        // INKVERSE pacote 307: erro fica escrito
        // no dialogo, inteiro, em vez de so no
        // aviso que cortava o endereco.
        var erroDialogo by remember { mutableStateOf("") }
""",
)
editar(
    TELA,
    """                            visualTransformation =
                            PasswordVisualTransformation(),
                        )
                    }
                },
""",
    """                            visualTransformation =
                            PasswordVisualTransformation(),
                        )
                        if (erroDialogo.isNotEmpty()) {
                            Text(
                                text = erroDialogo,
                                color = MaterialTheme
                                    .colorScheme.error,
                            )
                        }
                    }
                },
""",
)
editar(
    TELA,
    """                                    onFailure = { erro ->
                                        val motivo = erro.message.orEmpty()
                                        context.toast(
                                            when {
""",
    """                                    onFailure = { erro ->
                                        val motivo = erro.message.orEmpty()
                                        val mensagemErro =
                                            when {
""",
)
editar(
    TELA,
    """                                                motivo.startsWith(
                                                    ContaSupabaseAuth
                                                        .ERRO_REDE_HOST,
                                                ) ->
""",
    """                                                motivo.startsWith(
                                                    ContaSupabaseAuth
                                                        .ERRO_PROJETO_INEXISTENTE,
                                                ) ->
                                                    textoErroProjetoInexistente +
                                                        " " +
                                                        motivo
                                                            .substringAfter(
                                                                "|",
                                                                "",
                                                            )
                                                motivo.startsWith(
                                                    ContaSupabaseAuth
                                                        .ERRO_REDE_HOST,
                                                ) ->
""",
)
editar(
    TELA,
    """                                                else ->
                                                    textoErro + " " + motivo
                                            },
                                        )
                                    },
""",
    """                                                else ->
                                                    textoErro + " " + motivo
                                            }
                                        erroDialogo = mensagemErro
                                        context.toast(mensagemErro)
                                    },
""",
)
editar(
    TELA,
    """                        onClick = {
                            criandoConta = false
                            mostrarDialogo = true
                        },
""",
    """                        onClick = {
                            criandoConta = false
                            erroDialogo = ""
                            mostrarDialogo = true
                        },
""",
)
editar(
    TELA,
    """                        onClick = {
                            criandoConta = true
                            mostrarDialogo = true
                        },
""",
    """                        onClick = {
                            criandoConta = true
                            erroDialogo = ""
                            mostrarDialogo = true
                        },
""",
)

# 3) Texto novo nos tres idiomas, logo depois
#    do erro de host que ja existe.
for pasta, texto_novo in (
    (
        "base",
        "This project address does not exist in DNS: "
        "check the saved URL letter by letter against "
        "the Supabase dashboard and see whether the "
        "project is active there (a paused or deleted "
        "project disappears from DNS). Address that "
        "was not found:",
    ),
    (
        "pt-rBR",
        "Esse endereço de projeto não existe no DNS: "
        "confira a URL salva letra por letra com a do "
        "painel do Supabase e veja se o projeto está "
        "ativo lá (projeto pausado ou apagado some do "
        "DNS). Endereço que não foi achado:",
    ),
    (
        "pt",
        "Esse endereço de projeto não existe no DNS: "
        "confira a URL guardada letra a letra com a do "
        "painel do Supabase e veja se o projeto está "
        "ativo lá (projeto pausado ou apagado some do "
        "DNS). Endereço que não foi achado:",
    ),
):
    caminho = (
        "i18n/src/commonMain/moko-resources/" +
        pasta +
        "/strings.xml"
    )
    p = raiz / caminho
    conteudo = p.read_text(encoding="utf-8")
    if 'name="ink_conta_erro_projeto_inexistente"' not in conteudo:
        ancora = '    <string name="ink_conta_erro_rede_host">'
        if conteudo.count(ancora) != 1:
            print(f"Ancora de texto nao unica em {caminho}")
            sys.exit(1)
        inicio = conteudo.index(ancora)
        linha = conteudo[inicio:conteudo.index("\n", inicio) + 1]
        nova = (
            '    <string name="ink_conta_erro_projeto_inexistente">' +
            texto_novo +
            "</string>\n"
        )
        p.write_text(
            conteudo.replace(linha, linha + nova, 1),
            encoding="utf-8",
        )

doc = raiz / "docs/architecture/INKVERSE-CONTA-PROJETO-INEXISTENTE-307.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 307 - conta: projeto\n"
        "# inexistente no DNS\n\n"
        "Print de 2027-01-01 17:18: Criar conta\n"
        "com o aviso \"Nao achei o endereco do\n"
        "projeto. Confira a URL salva e sua\n"
        "intern...\" cortado.\n\n"
        "Conferido no codigo: URL salva\n"
        "normalizada ao usar (273), nenhum\n"
        "caminho com URL antiga, nova tentativa\n"
        "com DNS seguro rodando e erro de verdade\n"
        "(UnknownHost nos dois DNS). Conferido\n"
        "fora do app, so leitura publica: o host\n"
        "do projeto responde NXDOMAIN (Status 3)\n"
        "no DNS publico da Cloudflare e do\n"
        "Google, em A, AAAA e CNAME, enquanto\n"
        "supabase.co resolve normal. Esse\n"
        "endereco de projeto nao existe no DNS:\n"
        "URL salva diferente da do painel, projeto\n"
        "pausado no plano FREE ou apagado. Quem\n"
        "resolve e o painel do Supabase (conferir\n"
        "a URL letra por letra, projeto ativo e\n"
        "restaurar se estiver pausado); nenhum\n"
        "pacote cria o projeto.\n\n"
        "O defeito do app era a mensagem culpar a\n"
        "internet e o aviso cortar o endereco.\n"
        "Agora, quando os dois DNS nao acham o\n"
        "host, o app consulta o DNS publico\n"
        "(Cloudflare, reserva Google; so o host,\n"
        "sem chave nem dado pessoal): NXDOMAIN\n"
        "vira mensagem propria em portugues, e o\n"
        "erro fica escrito inteiro dentro do\n"
        "dialogo. So a Publishable key entra no\n"
        "app; Secret/service_role nunca.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Criar conta com endereço de projeto que não existe"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + " agora diz isso na tela, em português, "
        "em vez de culpar sua internet: confira a URL salva letra "
        "por letra e se o projeto está ativo no painel do "
        "Supabase. O erro também fica escrito inteiro dentro da "
        "janela de entrar, sem cortar.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Creating an account with a project address that does "
        "not exist now says so on screen instead of blaming your "
        "internet: check the saved URL letter by letter and "
        "whether the project is active in the Supabase dashboard. "
        "The error also stays written in full inside the sign-in "
        "dialog, without being cut off.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 307" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 307\n"
        "- Conta, projeto inexistente no DNS: print\n"
        "  dele de 2027-01-01 17:18, Criar conta\n"
        "  com \"Nao achei o endereco do projeto\"\n"
        "  cortado. Codigo conferido: URL\n"
        "  normalizada ao usar (273), DNS seguro\n"
        "  tentado, erro de verdade. Fora do app,\n"
        "  o host responde NXDOMAIN no DNS publico\n"
        "  da Cloudflare e do Google (A, AAAA e\n"
        "  CNAME): endereco nao existe - URL\n"
        "  diferente da do painel, projeto pausado\n"
        "  no FREE ou apagado; quem resolve e o\n"
        "  painel do Supabase. Agora o app\n"
        "  consulta o DNS publico (so o host, sem\n"
        "  chave nem dado pessoal) e diz isso em\n"
        "  portugues, com o erro inteiro dentro do\n"
        "  dialogo (texto novo nos tres idiomas).\n",
        encoding="utf-8",
    )

print("Pacote 307 aplicado.")
