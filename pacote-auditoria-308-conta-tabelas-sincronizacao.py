# Pacote 308 - conta: primeira fatia de tabelas
# e sincronizacao (Etapa 2), depois que o
# Jefferson confirmou em 2027-01-01 17:28 que a
# conta pegou no app e aparece conectada, e
# disse "ok pode fazer" pras tabelas, pra
# sincronizacao e depois pra Comunidade.
# Desenho registrado (ACCOUNT-SYNC-DESIGN):
# entidades nesta ordem - preferencias, listas/
# favoritos e progresso; RLS por usuario no
# servidor; login opcional; midia fora.
# Esta fatia e a menor que prova o caminho
# inteiro sem risco pra biblioteca dele (~94
# mil animes, 11.041 obras de manga): o SQL
# pronto pra ele colar no painel cria
# ink_perfis, ink_preferencias e ink_progresso
# com RLS (cada conta so le e grava as linhas
# dela; anon nao le nada), e o app ganha
# Sincronizacao na tela da conta: grava o
# perfil dele e le de volta, so o dele, com a
# sessao dele e a Publishable key ja salva.
# Nada da biblioteca sobe nesta fatia; sem
# conta o app continua inteiro. Secret e
# service_role nunca entram no app nem no SQL.
# Tabela ainda nao criada vira mensagem em
# portugues dizendo pra rodar o SQL no painel.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 307" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 307 ainda nao aplicado; abortando sem escrever.")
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


TELA = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsContaScreen.kt"
)

# 1) Sincronizacao do perfil: arquivo novo, so
#    rede quando ele toca, so a linha dele.
sincronizacao = raiz / (
    "app/src/main/java/eu/kanade/domain/account/"
    "ContaSincronizacao.kt"
)
if not sincronizacao.exists():
    sincronizacao.parent.mkdir(parents=True, exist_ok=True)
    sincronizacao.write_text(
        '''package eu.kanade.domain.account

import eu.kanade.tachiyomi.network.dohCloudflare
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.net.SocketTimeoutException
import java.net.UnknownHostException
import java.time.Instant
import java.util.Base64
import java.util.concurrent.TimeUnit

// INKVERSE pacote 308 (Etapa 2): primeira fatia
// de sincronizacao depois do login (261). Grava
// o perfil da conta e le de volta, so a linha
// dele: a tabela ink_perfis tem RLS por usuario
// no Supabase (SQL entregue ao dono pra colar
// no painel) e quem manda e a sessao dele com
// a chave publica ja salva neste aparelho.
// Nada da biblioteca sobe nesta fatia e sem
// conta nada aqui roda: o app segue local.
// Cliente proprio, sem interceptor de log, pra
// token nao ir parar em log nenhum.
class ContaSincronizacao(
    private val preferencias: ContaPreferences,
    private val auth: ContaSupabaseAuth,
) {

    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .build()
    }

    private val clienteDnsSeguro: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .dohCloudflare()
            .build()
    }

    // Grava o perfil (cria na primeira vez, sem
    // apagar nome/bio ja salvos) e le de volta.
    // Sucesso = tabelas e RLS certos no painel.
    suspend fun sincronizarPerfil(): Result<Unit> {
        val sessao = auth.sessaoValida()
            ?: return Result.failure(
                IllegalStateException(ERRO_SEM_SESSAO),
            )
        val configuracao = configuracao()
            ?: return Result.failure(
                IllegalStateException(ERRO_SEM_SESSAO),
            )
        val usuarioId = usuarioIdDaSessao(sessao)
            ?: return Result.failure(
                IllegalStateException(ERRO_SEM_SESSAO),
            )
        return try {
            val corpo = JSONObject()
                .put("user_id", usuarioId)
                .put("atualizado_em", Instant.now().toString())
            chamar(
                pedido = pedido(
                    url = configuracao.first +
                        "/rest/v1/ink_perfis" +
                        "?on_conflict=user_id",
                    chavePublica = configuracao.second,
                    tokenAcesso = sessao.tokenAcesso,
                    corpo = corpo,
                ),
            )
            val lido = chamar(
                pedido = pedido(
                    url = configuracao.first +
                        "/rest/v1/ink_perfis" +
                        "?select=user_id,visibilidade" +
                        "&user_id=eq." + usuarioId,
                    chavePublica = configuracao.second,
                    tokenAcesso = sessao.tokenAcesso,
                    corpo = null,
                ),
            )
            val linhas = runCatching { JSONArray(lido) }
                .getOrNull()
            if (linhas == null || linhas.length() == 0) {
                Result.failure(
                    IllegalStateException(ERRO_SEM_LINHA),
                )
            } else {
                Result.success(Unit)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    private fun configuracao(): Pair<String, String>? {
        val url = normalizarUrlConta(preferencias.supabaseUrl.get())
        val chave = limparValorConta(
            preferencias.supabaseChavePublica.get(),
        )
        if (!urlContaValida(url) || url.isEmpty() || chave.isEmpty()) {
            return null
        }
        if (!chavePublicaValida(chave)) return null
        return url to chave
    }

    // O id do usuario vem da propria sessao (sub
    // do token); quem confere de verdade e a RLS
    // no servidor, nunca so este filtro.
    private fun usuarioIdDaSessao(sessao: SessaoConta): String? {
        val partes = sessao.tokenAcesso.split(".")
        if (partes.size != 3) return null
        return runCatching {
            val payload = Base64.getUrlDecoder().decode(partes[1])
            JSONObject(String(payload, Charsets.UTF_8))
                .optString("sub")
                .ifEmpty { null }
        }.getOrNull()
    }

    private fun pedido(
        url: String,
        chavePublica: String,
        tokenAcesso: String,
        corpo: JSONObject?,
    ): Request {
        val construtor = Request.Builder()
            .url(url)
            .header("apikey", chavePublica)
            .header("Authorization", "Bearer $tokenAcesso")
        if (corpo == null) {
            construtor.get()
        } else {
            construtor
                .header("Content-Type", "application/json")
                .header(
                    "Prefer",
                    "resolution=merge-duplicates," +
                        "return=representation",
                )
                .post(corpo.toString().toRequestBody(JSON))
        }
        return construtor.build()
    }

    private suspend fun chamar(pedido: Request): String =
        withContext(Dispatchers.IO) {
            try {
                executar(cliente, pedido)
            } catch (e: UnknownHostException) {
                try {
                    executar(clienteDnsSeguro, pedido)
                } catch (e2: UnknownHostException) {
                    throw IllegalStateException(ERRO_REDE)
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
    ): String {
        clienteHttp.newCall(pedido).execute().use { resposta ->
            val texto = resposta.body?.string().orEmpty()
            if (!resposta.isSuccessful) {
                throw IllegalStateException(
                    codigoErroServidor(resposta.code, texto),
                )
            }
            return texto
        }
    }

    // Tabela ainda nao criada no painel e o erro
    // esperado antes do SQL rodar: vira codigo
    // que a tela traduz dizendo o passo que falta.
    private fun codigoErroServidor(
        codigoHttp: Int,
        texto: String,
    ): String {
        val corpo = texto.lowercase()
        return when {
            codigoHttp == 404 ||
                "pgrst205" in corpo ||
                "42p01" in corpo ||
                "could not find the table" in corpo ->
                ERRO_TABELAS_AUSENTES
            codigoHttp == 401 || codigoHttp == 403 ->
                ERRO_SEM_SESSAO
            else -> {
                val json = runCatching { JSONObject(texto) }
                    .getOrElse { JSONObject() }
                json.optString("message")
                    .ifEmpty { "HTTP $codigoHttp" }
            }
        }
    }

    companion object {
        const val ERRO_SEM_SESSAO = "conta_sync_sem_sessao"
        const val ERRO_TABELAS_AUSENTES =
            "conta_sync_tabelas_ausentes"
        const val ERRO_SEM_LINHA = "conta_sync_sem_linha"
        const val ERRO_REDE = "conta_sync_erro_rede"
        const val ERRO_REDE_TEMPO = "conta_sync_erro_tempo"
        private val JSON = "application/json".toMediaType()
    }
}
''',
        encoding="utf-8",
    )

# 2) Tela da conta: import, instancia, textos e
#    o item Sincronizacao quando conectado.
editar(
    TELA,
    "import eu.kanade.domain.account.ContaLocalRepositorio\n",
    "import eu.kanade.domain.account.ContaLocalRepositorio\n"
    "import eu.kanade.domain.account.ContaSincronizacao\n",
)
editar(
    TELA,
    "        val auth = remember { ContaSupabaseAuth(preferencias) }\n",
    "        val auth = remember { ContaSupabaseAuth(preferencias) }\n"
    "        val sincronizacao = remember {\n"
    "            ContaSincronizacao(preferencias, auth)\n"
    "        }\n",
)
editar(
    TELA,
    "        val textoSair = stringResource(MR.strings.ink_conta_sair)\n",
    "        val textoSair = stringResource(MR.strings.ink_conta_sair)\n"
    "        val textoSincronizar =\n"
    "            stringResource(MR.strings.ink_conta_sincronizar)\n"
    "        val textoSincronizarResumo = stringResource(\n"
    "            MR.strings.ink_conta_sincronizar_resumo,\n"
    "        )\n"
    "        val textoSincronizado =\n"
    "            stringResource(MR.strings.ink_conta_sincronizado)\n"
    "        val textoTabelasAusentes = stringResource(\n"
    "            MR.strings.ink_conta_tabelas_ausentes,\n"
    "        )\n",
)
editar(
    TELA,
    """                EstadoConta.CONECTADA -> listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = textoSair,
""",
    """                EstadoConta.CONECTADA -> listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = textoSincronizar,
                        subtitle = textoSincronizarResumo,
                        onClick = {
                            scope.launch {
                                val resultado =
                                    sincronizacao
                                        .sincronizarPerfil()
                                resultado.fold(
                                    onSuccess = {
                                        context.toast(
                                            textoSincronizado,
                                        )
                                    },
                                    onFailure = { erro ->
                                        val motivo =
                                            erro.message.orEmpty()
                                        context.toast(
                                            if (motivo ==
                                                ContaSincronizacao
                                                    .ERRO_TABELAS_AUSENTES
                                            ) {
                                                textoTabelasAusentes
                                            } else {
                                                textoErro +
                                                    " " + motivo
                                            },
                                        )
                                    },
                                )
                            }
                        },
                    ),
                    Preference.PreferenceItem.TextPreference(
                        title = textoSair,
""",
)

# 3) Textos novos nos tres idiomas, ancorados
#    na linha do erro de rede que ja existe.
for pasta, textos in (
    (
        "base",
        (
            "Synchronization",
            "Saves your profile to your account and reads it back. "
            "Nothing from your library is sent in this step.",
            "Profile synchronized with your account.",
            "The account tables do not exist yet in the project: "
            "run the SQL in the Supabase dashboard (SQL Editor) "
            "and try again.",
        ),
    ),
    (
        "pt-rBR",
        (
            "Sincronização",
            "Grava o seu perfil na sua conta e lê de volta. "
            "Nada da sua biblioteca sobe nesta etapa.",
            "Perfil sincronizado com a sua conta.",
            "As tabelas da conta ainda não existem no projeto: "
            "rode o SQL no painel do Supabase (SQL Editor) "
            "e tente de novo.",
        ),
    ),
    (
        "pt",
        (
            "Sincronização",
            "Grava o seu perfil na sua conta e lê de volta. "
            "Nada da sua biblioteca sobe nesta etapa.",
            "Perfil sincronizado com a sua conta.",
            "As tabelas da conta ainda não existem no projeto: "
            "execute o SQL no painel do Supabase (SQL Editor) "
            "e tente outra vez.",
        ),
    ),
):
    caminho = (
        "i18n/src/commonMain/moko-resources/" +
        pasta +
        "/strings.xml"
    )
    p = raiz / caminho
    conteudo = p.read_text(encoding="utf-8")
    if 'name="ink_conta_sincronizar"' in conteudo:
        continue
    ancora = '    <string name="ink_conta_erro_rede_host">'
    if conteudo.count(ancora) != 1:
        print(f"Ancora de texto nao unica em {caminho}")
        sys.exit(1)
    inicio = conteudo.index(ancora)
    linha = conteudo[inicio:conteudo.index("\n", inicio) + 1]
    novas = "".join(
        '    <string name="' + nome + '">' + texto + "</string>\n"
        for nome, texto in zip(
            (
                "ink_conta_sincronizar",
                "ink_conta_sincronizar_resumo",
                "ink_conta_sincronizado",
                "ink_conta_tabelas_ausentes",
            ),
            textos,
        )
    )
    p.write_text(
        conteudo.replace(linha, linha + novas, 1),
        encoding="utf-8",
    )

# 4) Registro da fatia com o SQL, no repo.
doc = raiz / "docs/architecture/INKVERSE-CONTA-TABELAS-308.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 308 - conta: tabelas e\n"
        "# primeira sincronizacao (Etapa 2)\n\n"
        "Jefferson confirmou em 2027-01-01 17:28 que\n"
        "a conta pegou no app e aparece conectada, e\n"
        "autorizou o proximo passo: tabelas e\n"
        "sincronizacao, depois a Comunidade (Etapa\n"
        "4), em fatias. Desenho em ACCOUNT-SYNC-\n"
        "DESIGN.md: preferencias, listas/favoritos e\n"
        "progresso nesta ordem, RLS por usuario,\n"
        "login opcional, midia fora.\n\n"
        "Esta fatia prova o caminho inteiro sem\n"
        "tocar na biblioteca dele (~94 mil animes,\n"
        "11.041 obras de manga): o SQL entregue ao\n"
        "dono pra colar no painel do Supabase (SQL\n"
        "Editor, uma vez, pode rodar de novo sem\n"
        "apagar nada) cria ink_perfis,\n"
        "ink_preferencias e ink_progresso com RLS -\n"
        "so conectado entra e cada conta so le e\n"
        "grava as linhas dela; anon nao le nada. O\n"
        "app ganha Sincronizacao em Configuracoes >\n"
        "Conta INKVERSE: grava o perfil dele e le\n"
        "de volta, so o dele, com a sessao dele e a\n"
        "Publishable key ja salva no aparelho.\n"
        "Secret/service_role nunca no app nem no\n"
        "SQL. Tabela ainda nao criada vira mensagem\n"
        "em portugues dizendo pra rodar o SQL.\n"
        "Sem conta, nada roda e o app segue local.\n\n"
        "Proximas fatias: preferencias de verdade,\n"
        "listas/favoritos, progresso em lotes do que\n"
        "mudou (nunca a biblioteca inteira), perfil\n"
        "editavel e so entao a Comunidade com\n"
        "denuncia, bloqueio e moderacao.\n\n"
        "SQL da fatia (o mesmo do passo a passo\n"
        "entregue ao dono):\n\n"
        "```sql\n"
        "create table if not exists public.ink_perfis (\n"
        "  user_id uuid primary key\n"
        "    references auth.users (id) on delete cascade,\n"
        "  nome_exibicao text\n"
        "    check (nome_exibicao is null\n"
        "      or char_length(nome_exibicao) <= 60),\n"
        "  bio text\n"
        "    check (bio is null or char_length(bio) <= 280),\n"
        "  visibilidade text not null default 'privado'\n"
        "    check (visibilidade in ('privado', 'publico')),\n"
        "  criado_em timestamptz not null default now(),\n"
        "  atualizado_em timestamptz not null default now()\n"
        ");\n\n"
        "create table if not exists public.ink_preferencias (\n"
        "  user_id uuid not null\n"
        "    references auth.users (id) on delete cascade,\n"
        "  chave text not null\n"
        "    check (char_length(chave) between 1 and 120),\n"
        "  valor jsonb not null default '{}'::jsonb,\n"
        "  atualizado_em timestamptz not null default now(),\n"
        "  primary key (user_id, chave)\n"
        ");\n\n"
        "create table if not exists public.ink_progresso (\n"
        "  user_id uuid not null\n"
        "    references auth.users (id) on delete cascade,\n"
        "  obra_chave text not null\n"
        "    check (char_length(obra_chave) between 1 and 500),\n"
        "  tipo text not null\n"
        "    check (tipo in ('manga', 'anime')),\n"
        "  capitulo_ou_episodio double precision,\n"
        "  posicao_segundos double precision,\n"
        "  concluido boolean not null default false,\n"
        "  apagado boolean not null default false,\n"
        "  atualizado_em timestamptz not null default now(),\n"
        "  primary key (user_id, obra_chave)\n"
        ");\n\n"
        "alter table public.ink_perfis\n"
        "  enable row level security;\n"
        "alter table public.ink_preferencias\n"
        "  enable row level security;\n"
        "alter table public.ink_progresso\n"
        "  enable row level security;\n\n"
        "revoke all on public.ink_perfis from anon;\n"
        "revoke all on public.ink_preferencias from anon;\n"
        "revoke all on public.ink_progresso from anon;\n\n"
        "grant select, insert, update, delete\n"
        "  on public.ink_perfis to authenticated;\n"
        "grant select, insert, update, delete\n"
        "  on public.ink_preferencias to authenticated;\n"
        "grant select, insert, update, delete\n"
        "  on public.ink_progresso to authenticated;\n\n"
        "drop policy if exists ink_perfis_proprio\n"
        "  on public.ink_perfis;\n"
        "create policy ink_perfis_proprio\n"
        "  on public.ink_perfis\n"
        "  for all to authenticated\n"
        "  using (auth.uid() = user_id)\n"
        "  with check (auth.uid() = user_id);\n\n"
        "drop policy if exists ink_preferencias_proprio\n"
        "  on public.ink_preferencias;\n"
        "create policy ink_preferencias_proprio\n"
        "  on public.ink_preferencias\n"
        "  for all to authenticated\n"
        "  using (auth.uid() = user_id)\n"
        "  with check (auth.uid() = user_id);\n\n"
        "drop policy if exists ink_progresso_proprio\n"
        "  on public.ink_progresso;\n"
        "create policy ink_progresso_proprio\n"
        "  on public.ink_progresso\n"
        "  for all to authenticated\n"
        "  using (auth.uid() = user_id)\n"
        "  with check (auth.uid() = user_id);\n"
        "```\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A conta INKVERSE ganhou Sincronização"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": com a conta conectada, tocar nela "
        "grava o seu perfil na sua conta e lê de volta, só o "
        "seu. Nada da sua biblioteca sobe nesta etapa, e sem "
        "conta o app continua funcionando inteiro.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The INKVERSE account gained Synchronization: with "
        "the account connected, tapping it saves your profile "
        "to your account and reads it back, only yours. "
        "Nothing from your library is sent in this step, and "
        "without an account the app keeps working in full.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 308" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 308\n"
        "- Conta, tabelas e primeira sincronizacao\n"
        "  (Etapa 2): ele confirmou em 2027-01-01\n"
        "  17:28 a conta conectada e autorizou o\n"
        "  proximo passo. SQL entregue ao dono pra\n"
        "  colar no painel do Supabase cria\n"
        "  ink_perfis, ink_preferencias e\n"
        "  ink_progresso com RLS (cada conta so as\n"
        "  linhas dela; anon nada). App ganha\n"
        "  Sincronizacao na tela da conta: grava o\n"
        "  perfil dele e le de volta, so o dele,\n"
        "  sessao + Publishable key ja salvas;\n"
        "  nada da biblioteca sobe; sem conta o\n"
        "  app segue local. Tabela ausente vira\n"
        "  mensagem em portugues (texto novo nos\n"
        "  tres idiomas). Proximas fatias:\n"
        "  preferencias, listas, progresso em\n"
        "  lotes, perfil editavel, Comunidade.\n",
        encoding="utf-8",
    )

print("Pacote 308 aplicado.")
