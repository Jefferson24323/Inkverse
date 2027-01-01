#!/usr/bin/env python3
# INKVERSE pacote 273: criar conta nao para no
# "Unable to resolve host".
# Relato dele de 2027-01-01 com print: dialogo
# Criar conta e aviso cru em ingles "Nao deu pra
# entrar. Unable to resolve host ...", mesmo
# depois de apagar a URL salva e colar a certa.
# Conferido no codigo: a validacao da URL era
# fraca (aceitava host com caractere errado,
# caminho colado junto e link do painel), a tela
# nao mostrava o endereco salvo pra conferir, o
# cliente da conta usava so o DNS do aparelho
# (o resto do app tem DNS seguro opcional) e o
# erro de rede saia cru em ingles. Correcao:
# URL normalizada ao salvar e ao usar (aspas da
# colagem fora, sem esquema ganha https, caminho
# fora, link do painel vira o endereco do
# projeto), validacao de host de verdade,
# endereco salvo visivel na tela, nova tentativa
# com DNS seguro quando o do aparelho nao
# resolve e erro em portugues dizendo o que
# conferir. Nenhuma URL/chave dele no codigo.
# Sobre o 272, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — conta: URL e rede (pacote 273)

Relato do Jefferson de 2027-01-01, com print:
ao criar a conta, aviso cru em ingles "Nao deu
pra entrar. Unable to resolve host ...", mesmo
depois de apagar a URL salva e colar a certa.

## Causa conferida no codigo

- A validacao da URL so pedia comecar com
  https:// e ter um ponto no meio. Host com
  caractere errado da colagem (aspa no fim,
  sublinhado), caminho colado junto
  (/auth/v1, /dashboard/...) e ate o link do
  painel do Supabase passavam como validos e
  so quebravam no entrar, com erro de DNS ou
  de caminho.
- A tela nao mostrava o endereco salvo: o
  resumo era generico, entao nao dava pra
  conferir na tela se a URL guardada era a
  certa, letra por letra.
- O cliente HTTP proprio da conta usava so o
  DNS do aparelho/operadora. O resto do app
  tem DNS seguro opcional (DoH); se o DNS da
  rede nao resolve o projeto, a conta falhava
  mesmo com tudo certo.
- Erro de rede e erro conhecido do servidor
  saiam crus, em ingles, sem dizer o que
  conferir.

## O que a correcao muda

- `normalizarUrlConta`: espacos e aspas da
  colagem fora, endereco sem esquema ganha
  https://, maiusculas do host viram
  minusculas, caminho/consulta/fragmento fora
  (fica so esquema e host) e link do painel
  (supabase.com/dashboard/project/<ref>) vira
  o endereco do projeto (<ref>.supabase.co).
  Vale ao salvar na tela e ao usar no auth,
  entao URL salva antiga tambem e corrigida
  no uso, sem ele precisar colar de novo.
- Validacao de host de verdade: rotulos so
  com letra, numero e hifen, sem comecar ou
  terminar com hifen, final com pelo menos
  duas letras. Colagem errada e recusada na
  tela, com o motivo, em vez de virar erro
  de DNS no entrar.
- A tela mostra o que esta salvo: o endereco
  inteiro embaixo de "URL do projeto
  Supabase" e a chave mascarada (comeco e
  fim) embaixo da chave publica. No dialogo
  da URL, a previa mostra como o endereco
  vai ficar salvo.
- Nova tentativa com DNS seguro (Cloudflare,
  o mesmo do resto do app) quando o DNS do
  aparelho nao resolve o host. So nessa
  falha; o caminho normal nao muda.
- Erro em portugues dizendo o que conferir:
  host nao resolvido (com o endereco que
  falhou), sem conexao, demora demais, e os
  erros conhecidos do servidor (credenciais,
  e-mail ja cadastrado, senha fraca, muitas
  tentativas, confirmar e-mail). Erro
  desconhecido do servidor continua mostrando
  a mensagem dele.

## Limites honestos

- Se o endereco salvo tiver letra trocada no
  meio do nome do projeto, nenhum conserto
  adivinha o certo: a tela agora mostra o
  endereco salvo pra conferir e o erro nomeia
  o host que falhou.
- Sem internet de verdade, criar conta
  continua nao indo; a mensagem so fica
  clara.
- Nenhuma URL nem chave de ninguem entrou no
  codigo; continua tudo guardado so no
  aparelho, e a chave Secret segue recusada.
"""

CHANGELOG = """
## INKVERSE pacote 273
- Criar conta nao para no erro cru de DNS:
  URL do projeto normalizada ao salvar e ao
  usar (aspas da colagem fora, sem esquema
  ganha https, caminho fora, link do painel
  vira o endereco do projeto), validacao de
  host de verdade, endereco salvo visivel na
  tela da conta com previa no dialogo, nova
  tentativa com DNS seguro quando o DNS do
  aparelho nao resolve e erro em portugues
  dizendo o que conferir.
"""

NOV_PT = "- A conta ficou mais facil de ligar: o\n  endereco do projeto e arrumado sozinho ao\n  colar, da pra conferir o que ficou salvo\n  na tela e, se a rede nao achar o endereco,\n  o aplicativo tenta de outro jeito e explica\n  o erro em portugues.\n"
NOV_EN = "- The account got easier to connect: the\n  project address is fixed up automatically\n  when pasted, you can check what was saved\n  on screen and, if the network cannot find\n  the address, the app tries another way and\n  explains the error clearly.\n"

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-TORRENT-MEMORIA-ENVIO-272.md"
if not GATE.exists():
    print("Pacote 272 ainda nao aplicado; abortando sem escrever.")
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

# 1. URL normalizada e validacao de host de
# verdade, no lugar da validacao fraca.
trocar(
    CONTA,
    """// A URL do projeto precisa ser https; vazio limpa.
fun urlContaValida(url: String): Boolean {
    val limpa = limparValorConta(url)
    if (limpa.isEmpty()) return true
    val host = limpa.removePrefix("https://")
    return limpa.startsWith("https://") &&
        host.contains(".") && !host.startsWith(".") &&
        !host.endsWith(".")
}
""",
    """// INKVERSE pacote 273: arruma a URL colada antes
// de validar, guardar e usar. Aspas da colagem
// saem, endereco sem esquema ganha https://,
// maiusculas do host viram minusculas e caminho,
// consulta e fragmento saem (fica so esquema e
// host). Link do painel do Supabase colado por
// engano vira o endereco do projeto.
fun normalizarUrlConta(valor: String): String {
    val limpa = limparValorConta(valor)
        .trim('"', '\\'', '`', '<', '>', '(', ')', '[', ']')
    if (limpa.isEmpty()) return ""
    val painel = "supabase.com/dashboard/project/"
    val posicaoPainel = limpa.lowercase().indexOf(painel)
    if (posicaoPainel >= 0) {
        val referencia = limpa
            .substring(posicaoPainel + painel.length)
            .takeWhile { it.isLetterOrDigit() }
        if (referencia.isNotEmpty()) {
            return "https://" + referencia.lowercase() +
                ".supabase.co"
        }
    }
    val comEsquema = if (limpa.contains("://")) {
        limpa
    } else {
        "https://" + limpa
    }
    val esquema = comEsquema.substringBefore("://").lowercase()
    val host = comEsquema.substringAfter("://")
        .substringBefore("/")
        .substringBefore("?")
        .substringBefore("#")
        .substringBefore(":")
        .lowercase()
        .removePrefix("www.")
        .trimEnd('.')
    if (host.isEmpty()) return comEsquema
    return esquema + "://" + host
}

// A URL do projeto precisa ser https com host de
// verdade; vazio limpa. Rotulo so com letra,
// numero e hifen, sem comecar ou terminar com
// hifen, e final com pelo menos duas letras:
// colagem errada e recusada aqui, nao vira erro
// de DNS no entrar.
fun urlContaValida(url: String): Boolean {
    val limpa = normalizarUrlConta(url)
    if (limpa.isEmpty()) return true
    if (!limpa.startsWith("https://")) return false
    val rotulos = limpa.removePrefix("https://").split(".")
    if (rotulos.size < 2) return false
    val rotuloRuim = rotulos.any { rotulo ->
        rotulo.isEmpty() || rotulo.startsWith("-") ||
            rotulo.endsWith("-") ||
            !rotulo.all { it.isLetterOrDigit() || it == '-' }
    }
    if (rotuloRuim) return false
    val fim = rotulos.last()
    return fim.length >= 2 && fim.all { it.isLetter() }
}
""",
    "fun normalizarUrlConta",
)

# 2. Auth: imports do DNS seguro e das falhas de
# rede, na ordem da casa.
trocar(
    AUTH,
    """import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.util.concurrent.TimeUnit
""",
    """import eu.kanade.tachiyomi.network.dohCloudflare
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.IOException
import java.net.SocketTimeoutException
import java.net.UnknownHostException
import java.util.concurrent.TimeUnit
""",
    "dohCloudflare",
)

# 3. Cliente reserva com DNS seguro, so pra quando
# o DNS do aparelho nao resolve o projeto.
trocar(
    AUTH,
    """    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .build()
    }
""",
    """    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .build()
    }

    // INKVERSE pacote 273: reserva com o DNS seguro
    // do resto do app, so pra quando o DNS do
    // aparelho/operadora nao resolve o projeto.
    private val clienteDnsSeguro: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .dohCloudflare()
            .build()
    }
""",
    "clienteDnsSeguro",
)

# 4. URL salva antiga tambem e normalizada no uso.
trocar(
    AUTH,
    """        val url = limparValorConta(preferencias.supabaseUrl.get())
            .trimEnd('/')
""",
    """        val url = normalizarUrlConta(preferencias.supabaseUrl.get())
""",
    "normalizarUrlConta(preferencias",
)

# 5. Chamada com nova tentativa por DNS seguro e
# erro de rede/servidor virando codigo que a tela
# traduz, em vez de texto cru em ingles.
trocar(
    AUTH,
    """    private suspend fun chamar(
        url: String,
        chavePublica: String,
        corpo: JSONObject,
        tokenAcesso: String?,
    ): JSONObject = withContext(Dispatchers.IO) {
        val construtor = Request.Builder()
            .url(url)
            .header("apikey", chavePublica)
            .header("Content-Type", "application/json")
            .post(corpo.toString().toRequestBody(JSON))
        if (!tokenAcesso.isNullOrEmpty()) {
            construtor.header("Authorization", "Bearer $tokenAcesso")
        }
        cliente.newCall(construtor.build()).execute().use { resposta ->
            val texto = resposta.body?.string().orEmpty()
            val json = runCatching { JSONObject(texto) }
                .getOrElse { JSONObject() }
            if (!resposta.isSuccessful) {
                val motivo = json.optString("error_description")
                    .ifEmpty { json.optString("msg") }
                    .ifEmpty { json.optString("message") }
                    .ifEmpty { "HTTP ${resposta.code}" }
                throw IllegalStateException(motivo)
            }
            json
        }
    }
""",
    """    private suspend fun chamar(
        url: String,
        chavePublica: String,
        corpo: JSONObject,
        tokenAcesso: String?,
    ): JSONObject = withContext(Dispatchers.IO) {
        val construtor = Request.Builder()
            .url(url)
            .header("apikey", chavePublica)
            .header("Content-Type", "application/json")
            .post(corpo.toString().toRequestBody(JSON))
        if (!tokenAcesso.isNullOrEmpty()) {
            construtor.header("Authorization", "Bearer $tokenAcesso")
        }
        val pedido = construtor.build()
        try {
            executar(cliente, pedido)
        } catch (e: UnknownHostException) {
            // O DNS do aparelho nao resolveu: tenta o
            // DNS seguro antes de desistir.
            try {
                executar(clienteDnsSeguro, pedido)
            } catch (e2: UnknownHostException) {
                throw IllegalStateException(
                    ERRO_REDE_HOST + "|" + hostDe(url),
                )
            } catch (e2: SocketTimeoutException) {
                throw IllegalStateException(ERRO_REDE_TEMPO)
            } catch (e2: IOException) {
                throw IllegalStateException(ERRO_REDE)
            }
        } catch (e: SocketTimeoutException) {
            throw IllegalStateException(ERRO_REDE_TEMPO)
        } catch (e: IOException) {
            throw IllegalStateException(ERRO_REDE)
        }
    }

    private fun executar(
        clienteHttp: OkHttpClient,
        pedido: Request,
    ): JSONObject {
        clienteHttp.newCall(pedido).execute().use { resposta ->
            val texto = resposta.body?.string().orEmpty()
            val json = runCatching { JSONObject(texto) }
                .getOrElse { JSONObject() }
            if (!resposta.isSuccessful) {
                val motivo = json.optString("error_description")
                    .ifEmpty { json.optString("msg") }
                    .ifEmpty { json.optString("message") }
                    .ifEmpty { "HTTP ${resposta.code}" }
                throw IllegalStateException(codigoErroServidor(motivo))
            }
            return json
        }
    }

    private fun hostDe(url: String): String {
        return url.substringAfter("://")
            .substringBefore("/")
            .substringBefore(":")
    }

    // Erro conhecido do servidor vira codigo que a
    // tela traduz; desconhecido continua mostrando
    // a mensagem dele.
    private fun codigoErroServidor(motivo: String): String {
        val texto = motivo.lowercase()
        return when {
            "invalid login credentials" in texto ->
                ERRO_CREDENCIAIS
            "already registered" in texto ||
                "already exists" in texto ->
                ERRO_EMAIL_CADASTRADO
            "password should be" in texto ||
                "weak password" in texto ->
                ERRO_SENHA_FRACA
            "rate limit" in texto || "too many" in texto ->
                ERRO_MUITAS_TENTATIVAS
            "email not confirmed" in texto ->
                ERRO_CONFIRMAR_EMAIL
            else -> motivo
        }
    }
""",
    "codigoErroServidor",
)

# 6. Codigos de erro novos.
trocar(
    AUTH,
    """        const val ERRO_SEM_CONFIGURACAO = "conta_sem_configuracao"
        const val ERRO_CONFIRMAR_EMAIL = "conta_confirmar_email"
""",
    """        const val ERRO_SEM_CONFIGURACAO = "conta_sem_configuracao"
        const val ERRO_CONFIRMAR_EMAIL = "conta_confirmar_email"
        const val ERRO_REDE_HOST = "conta_erro_rede_host"
        const val ERRO_REDE = "conta_erro_rede"
        const val ERRO_REDE_TEMPO = "conta_erro_rede_tempo"
        const val ERRO_CREDENCIAIS = "conta_erro_credenciais"
        const val ERRO_EMAIL_CADASTRADO = "conta_erro_email_cadastrado"
        const val ERRO_SENHA_FRACA = "conta_erro_senha_fraca"
        const val ERRO_MUITAS_TENTATIVAS = "conta_erro_muitas_tentativas"
""",
    "ERRO_REDE_HOST =",
)

# 7. Tela: import da normalizacao.
trocar(
    TELA,
    "import eu.kanade.domain.account.limparValorConta\n",
    "import eu.kanade.domain.account.limparValorConta\n"
    "import eu.kanade.domain.account.normalizarUrlConta\n",
    "import eu.kanade.domain.account.normalizarUrlConta",
)

# 8. Tela: textos de erro novos lidos antes do uso.
trocar(
    TELA,
    """        val textoConfirmarEmail =
            stringResource(MR.strings.ink_conta_confirmar_email)
""",
    """        val textoConfirmarEmail =
            stringResource(MR.strings.ink_conta_confirmar_email)
        val textoErroRedeHost =
            stringResource(MR.strings.ink_conta_erro_rede_host)
        val textoErroRede =
            stringResource(MR.strings.ink_conta_erro_rede)
        val textoErroTempo =
            stringResource(MR.strings.ink_conta_erro_tempo)
        val textoErroCredenciais =
            stringResource(MR.strings.ink_conta_erro_credenciais)
        val textoErroEmailCadastrado = stringResource(
            MR.strings.ink_conta_erro_email_cadastrado,
        )
        val textoErroSenhaFraca =
            stringResource(MR.strings.ink_conta_erro_senha_fraca)
        val textoErroMuitasTentativas = stringResource(
            MR.strings.ink_conta_erro_muitas_tentativas,
        )
""",
    "textoErroRedeHost",
)

# 9. Tela: erro vira mensagem clara, com o host
# que falhou quando o problema e o endereco.
trocar(
    TELA,
    """                                    onFailure = { erro ->
                                        val motivo = erro.message.orEmpty()
                                        context.toast(
                                            if (
                                                motivo ==
                                                ContaSupabaseAuth
                                                    .ERRO_CONFIRMAR_EMAIL
                                            ) {
                                                textoConfirmarEmail
                                            } else {
                                                textoErro + " " + motivo
                                            },
                                        )
                                    },
""",
    """                                    onFailure = { erro ->
                                        val motivo = erro.message.orEmpty()
                                        context.toast(
                                            when {
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_CONFIRMAR_EMAIL ->
                                                    textoConfirmarEmail
                                                motivo.startsWith(
                                                    ContaSupabaseAuth
                                                        .ERRO_REDE_HOST,
                                                ) ->
                                                    textoErroRedeHost +
                                                        " " +
                                                        motivo
                                                            .substringAfter(
                                                                "|",
                                                                "",
                                                            )
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_REDE ->
                                                    textoErroRede
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_REDE_TEMPO ->
                                                    textoErroTempo
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_CREDENCIAIS ->
                                                    textoErroCredenciais
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_EMAIL_CADASTRADO ->
                                                    textoErroEmailCadastrado
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_SENHA_FRACA ->
                                                    textoErroSenhaFraca
                                                motivo ==
                                                    ContaSupabaseAuth
                                                        .ERRO_MUITAS_TENTATIVAS ->
                                                    textoErroMuitasTentativas
                                                else ->
                                                    textoErro + " " + motivo
                                            },
                                        )
                                    },
""",
    "textoErroRedeHost +",
)

# 10. Tela: campo da URL salva normalizado, com
# previa de como vai ficar.
trocar(
    TELA,
    "            val limpo = limparValorConta(textoCampo)\n",
    """            val limpo = if (editandoUrl) {
                normalizarUrlConta(textoCampo)
            } else {
                limparValorConta(textoCampo)
            }
""",
    "normalizarUrlConta(textoCampo)",
)
trocar(
    TELA,
    """                !editandoUrl -> stringResource(
                    MR.strings.ink_conta_chave_dica,
                )
                else -> null
""",
    """                !editandoUrl -> stringResource(
                    MR.strings.ink_conta_chave_dica,
                )
                limpo.isEmpty() -> null
                else -> stringResource(
                    MR.strings.ink_conta_url_sera_salva,
                ) + " " + limpo
""",
    "ink_conta_url_sera_salva",
)

# 11. Tela: endereco salvo visivel pra conferir e
# chave mascarada com comeco e fim.
trocar(
    TELA,
    """                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(MR.strings.ink_conta_url),
                        subtitle = stringResource(
                            MR.strings.ink_conta_url_resumo,
                        ),
""",
    """                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(MR.strings.ink_conta_url),
                        subtitle = url.ifBlank {
                            stringResource(
                                MR.strings.ink_conta_url_resumo,
                            )
                        },
""",
    "url.ifBlank",
)
trocar(
    TELA,
    """                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_conta_chave_publica,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_conta_chave_resumo,
                        ),
""",
    """                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_conta_chave_publica,
                        ),
                        subtitle = if (chave.length > 24) {
                            chave.take(15) + "…" + chave.takeLast(4)
                        } else {
                            stringResource(
                                MR.strings.ink_conta_chave_resumo,
                            )
                        },
""",
    "chave.take(15)",
)

# 12. Textos novos nos tres idiomas, depois da
# linha do estado conectado de cada arquivo.
TEXTOS = {
    "base": (
        "Connected as",
        [
            ("ink_conta_erro_rede_host",
             "Could not find the project address. "
             "Check the saved URL and your internet:"),
            ("ink_conta_erro_rede",
             "No connection to the project. "
             "Check your internet and try again."),
            ("ink_conta_erro_tempo",
             "The project took too long to answer. "
             "Try again."),
            ("ink_conta_erro_credenciais",
             "Wrong email or password."),
            ("ink_conta_erro_email_cadastrado",
             "This email already has an account. "
             "Sign in instead."),
            ("ink_conta_erro_senha_fraca",
             "Password too weak. Use a longer one."),
            ("ink_conta_erro_muitas_tentativas",
             "Too many tries. Wait a bit and try again."),
            ("ink_conta_url_sera_salva", "Will be saved as:"),
        ],
    ),
    "pt-rBR": (
        "Conectado como",
        [
            ("ink_conta_erro_rede_host",
             "Não achei o endereço do projeto. "
             "Confira a URL salva e sua internet:"),
            ("ink_conta_erro_rede",
             "Sem conexão com o projeto. "
             "Confira sua internet e tente de novo."),
            ("ink_conta_erro_tempo",
             "O projeto demorou demais pra responder. "
             "Tente de novo."),
            ("ink_conta_erro_credenciais",
             "E-mail ou senha errados."),
            ("ink_conta_erro_email_cadastrado",
             "Este e-mail já tem conta. "
             "Toque em Entrar."),
            ("ink_conta_erro_senha_fraca",
             "Senha fraca demais. Use uma maior."),
            ("ink_conta_erro_muitas_tentativas",
             "Muitas tentativas. Espere um pouco "
             "e tente de novo."),
            ("ink_conta_url_sera_salva", "Vai ficar salvo:"),
        ],
    ),
    "pt": (
        "Conectado como",
        [
            ("ink_conta_erro_rede_host",
             "Não achei o endereço do projeto. "
             "Confira a URL guardada e a sua internet:"),
            ("ink_conta_erro_rede",
             "Sem ligação ao projeto. "
             "Confira a sua internet e tente outra vez."),
            ("ink_conta_erro_tempo",
             "O projeto demorou demasiado a responder. "
             "Tente outra vez."),
            ("ink_conta_erro_credenciais",
             "E-mail ou palavra-passe errados."),
            ("ink_conta_erro_email_cadastrado",
             "Este e-mail já tem conta. "
             "Toque em Entrar."),
            ("ink_conta_erro_senha_fraca",
             "Palavra-passe fraca demais. "
             "Use uma maior."),
            ("ink_conta_erro_muitas_tentativas",
             "Muitas tentativas. Espere um pouco "
             "e tente outra vez."),
            ("ink_conta_url_sera_salva", "Vai ficar guardado:"),
        ],
    ),
}
for idioma, (ancora_texto, textos) in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/" + idioma + "/strings.xml"
    )
    ancora = (
        '    <string name="ink_conta_estado_conectada">'
        + ancora_texto
        + "</string>\n"
    )
    novos = "".join(
        '    <string name="' + nome + '">' + valor + "</string>\n"
        for nome, valor in textos
    )
    trocar(caminho, ancora, ancora + novos, "ink_conta_erro_rede_host")

# 13. Doc, CHANGELOG e NOVIDADES com guarda, sem
# ancorar no topo mutavel (licao da correcao 253).
gravar(
    "docs/architecture/INKVERSE-CONTA-URL-REDE-273.md",
    DOC,
)
if "## INKVERSE pacote 273" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "endereco do projeto e arrumado" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "project address is fixed up" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 273 aplicado.")
