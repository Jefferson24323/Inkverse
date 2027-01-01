# Pacote 312 - conta: preferencias sincronizando
# de verdade (Etapa 2, segunda fatia). Ele
# confirmou no aparelho em 2027-01-01 19:18 e
# 19:19: conta conectada, Sincronizacao na tela
# e "Perfil sincronizado com a sua conta." - a
# fatia das tabelas (308) funcionou, com o SQL
# rodado no painel. Ele disse "Pode fazer" pras
# proximas fatias. Ordem registrada no desenho
# (ACCOUNT-SYNC-DESIGN): preferencias, listas/
# favoritos e progresso; conflito pelo
# updatedAt maior por registro; login opcional.
# A tabela ink_preferencias ja existe do 308,
# entao nao tem SQL novo nem passo no painel.
# Lista fechada de preferencias de aparencia e
# personalizacao (tema, layout, forma da capa,
# densidade, texto, Home, menu, conteudo): URL,
# chave, sessao, login de tracker e segredo
# nunca sobem. Nada da biblioteca sobe nesta
# fatia. Sem conta, nada roda.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 311" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 311 ainda nao aplicado; abortando sem escrever.")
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


CONTA_PREF = (
    "app/src/main/java/eu/kanade/domain/account/"
    "ContaPreferences.kt"
)
SINCRONIZACAO = (
    "app/src/main/java/eu/kanade/domain/account/"
    "ContaSincronizacao.kt"
)
TELA = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsContaScreen.kt"
)

# 1) Foto da ultima sincronizacao de preferencias,
#    so neste aparelho: e ela que diz o que mudou
#    aqui desde a ultima vez, sem apagar escolha.
editar(
    CONTA_PREF,
    """    val sessaoExpiraEm: Preference<Long> =
        preferenceStore.getLong("pref_conta_sessao_expira_em", 0L)
}
""",
    """    val sessaoExpiraEm: Preference<Long> =
        preferenceStore.getLong("pref_conta_sessao_expira_em", 0L)

    // INKVERSE pacote 312 (Etapa 2): foto das
    // preferencias na ultima sincronizacao, so
    // neste aparelho. Comparar com ela diz o que
    // mudou aqui e o que veio mais novo da conta,
    // sem apagar escolha de ninguem.
    val syncPreferenciasFoto: Preference<String> =
        preferenceStore.getString(
            "pref_conta_sync_preferencias_foto",
            "",
        )
}
""",
)

# 2) Sincronizacao das preferencias: import,
#    construtor e o metodo novo com os ajudantes.
editar(
    SINCRONIZACAO,
    "import eu.kanade.tachiyomi.network.dohCloudflare\n",
    "import eu.kanade.domain.ui.UiPreferences\n"
    "import eu.kanade.domain.ui.model.AppLayout\n"
    "import eu.kanade.domain.ui.model.AppTheme\n"
    "import eu.kanade.domain.ui.model.FormaCapa\n"
    "import eu.kanade.domain.ui.model.ThemeMode\n"
    "import eu.kanade.tachiyomi.network.dohCloudflare\n",
)
editar(
    SINCRONIZACAO,
    """class ContaSincronizacao(
    private val preferencias: ContaPreferences,
    private val auth: ContaSupabaseAuth,
) {
""",
    """class ContaSincronizacao(
    private val preferencias: ContaPreferences,
    private val auth: ContaSupabaseAuth,
    private val uiPreferences: UiPreferences,
) {
""",
)
editar(
    SINCRONIZACAO,
    "    private fun configuracao(): Pair<String, String>? {\n",
    '''    // INKVERSE pacote 312 (Etapa 2): preferencias
    // de aparencia e personalizacao na conta, uma
    // linha por chave em ink_preferencias (tabela
    // do pacote 308, RLS por usuario). Lista
    // fechada: URL, chave, sessao, login de
    // tracker e segredo nunca sobem, e nada da
    // biblioteca sobe nesta fatia. Conflito pelo
    // instante maior por chave, como no desenho:
    // mudou aqui desde a ultima sincronizacao,
    // este aparelho manda; nao mudou aqui e a
    // conta tem mais novo, a conta manda. Na
    // primeira sincronizacao deste aparelho, o
    // que ja esta na conta vence o padrao daqui,
    // pra aparelho novo nao apagar a escolha.
    suspend fun sincronizarPreferencias(): Result<Unit> {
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
            val lido = chamar(
                pedido = pedido(
                    url = configuracao.first +
                        "/rest/v1/ink_preferencias" +
                        "?select=chave,valor" +
                        "&user_id=eq." + usuarioId,
                    chavePublica = configuracao.second,
                    tokenAcesso = sessao.tokenAcesso,
                    corpo = null,
                ),
            )
            val remotas = mutableMapOf<String, Pair<String, Long>>()
            val linhas = runCatching { JSONArray(lido) }
                .getOrNull() ?: JSONArray()
            for (i in 0 until linhas.length()) {
                val linha = linhas.optJSONObject(i) ?: continue
                val valor = linha.optJSONObject("valor")
                    ?: continue
                remotas[linha.optString("chave")] =
                    valor.optString("v") to valor.optLong("em")
            }
            val foto = lerFoto()
            val primeiraVez = foto.isEmpty()
            val agora = System.currentTimeMillis()
            val enviar = JSONArray()
            val novaFoto = JSONObject()
            for (item in itensSincronizaveis()) {
                val local = item.ler()
                val remota = remotas[item.chave]
                val fotoItem = foto[item.chave]
                val mudouAqui = fotoItem != null &&
                    fotoItem.first != local
                when {
                    remota == null -> {
                        enviar.put(
                            linhaPreferencia(
                                usuarioId,
                                item.chave,
                                local,
                                agora,
                            ),
                        )
                        novaFoto.put(
                            item.chave,
                            fotoJson(local, agora),
                        )
                    }
                    remota.first == local -> {
                        novaFoto.put(
                            item.chave,
                            fotoJson(local, remota.second),
                        )
                    }
                    mudouAqui -> {
                        enviar.put(
                            linhaPreferencia(
                                usuarioId,
                                item.chave,
                                local,
                                agora,
                            ),
                        )
                        novaFoto.put(
                            item.chave,
                            fotoJson(local, agora),
                        )
                    }
                    primeiraVez ||
                        remota.second > (fotoItem?.second ?: 0L) -> {
                        item.gravar(remota.first)
                        novaFoto.put(
                            item.chave,
                            fotoJson(remota.first, remota.second),
                        )
                    }
                    else -> {
                        novaFoto.put(
                            item.chave,
                            fotoJson(local, fotoItem?.second ?: agora),
                        )
                    }
                }
            }
            if (enviar.length() > 0) {
                chamar(
                    pedido = pedidoTexto(
                        url = configuracao.first +
                            "/rest/v1/ink_preferencias" +
                            "?on_conflict=user_id,chave",
                        chavePublica = configuracao.second,
                        tokenAcesso = sessao.tokenAcesso,
                        corpoTexto = enviar.toString(),
                    ),
                )
            }
            preferencias.syncPreferenciasFoto.set(
                novaFoto.toString(),
            )
            Result.success(Unit)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    private class ItemSincronizavel(
        val chave: String,
        val ler: () -> String,
        val gravar: (String) -> Unit,
    )

    // So aparencia e personalizacao. Valor que
    // nao existe mais nesta versao e ignorado na
    // leitura, nunca quebra a sincronizacao.
    private fun itensSincronizaveis(): List<ItemSincronizavel> {
        val ui = uiPreferences
        return listOf(
            ItemSincronizavel(
                "tema_modo",
                { ui.themeMode.get().name },
                { valor ->
                    runCatching {
                        ui.themeMode.set(
                            ThemeMode.valueOf(valor),
                        )
                    }
                },
            ),
            ItemSincronizavel(
                "tema_cor",
                { ui.appTheme.get().name },
                { valor ->
                    runCatching {
                        ui.appTheme.set(
                            AppTheme.valueOf(valor),
                        )
                    }
                },
            ),
            ItemSincronizavel(
                "tema_preto_absoluto",
                { ui.themeDarkAmoled.get().toString() },
                { ui.themeDarkAmoled.set(it.toBoolean()) },
            ),
            ItemSincronizavel(
                "layout_app",
                { ui.appLayout.get().name },
                { valor ->
                    runCatching {
                        ui.appLayout.set(
                            AppLayout.valueOf(valor),
                        )
                    }
                },
            ),
            ItemSincronizavel(
                "forma_capa",
                { ui.formaCapa.get().name },
                { valor ->
                    runCatching {
                        ui.formaCapa.set(
                            FormaCapa.valueOf(valor),
                        )
                    }
                },
            ),
            ItemSincronizavel(
                "reduzir_animacoes",
                { ui.reduceAnimations.get().toString() },
                { ui.reduceAnimations.set(it.toBoolean()) },
            ),
            ItemSincronizavel(
                "densidade_visual",
                { ui.visualDensityPercent.get().toString() },
                { valor ->
                    valor.toIntOrNull()?.let {
                        ui.visualDensityPercent.set(it)
                    }
                },
            ),
            ItemSincronizavel(
                "tamanho_texto",
                { ui.textSizePercent.get().toString() },
                { valor ->
                    valor.toIntOrNull()?.let {
                        ui.textSizePercent.set(it)
                    }
                },
            ),
            ItemSincronizavel(
                "home_ordem",
                { ui.homeSectionsOrder.get() },
                { ui.homeSectionsOrder.set(it) },
            ),
            ItemSincronizavel(
                "home_ocultas",
                { ui.homeSectionsHidden.get() },
                { ui.homeSectionsHidden.set(it) },
            ),
            ItemSincronizavel(
                "home_atalhos_ordem",
                { ui.homeShortcutsOrder.get() },
                { ui.homeShortcutsOrder.set(it) },
            ),
            ItemSincronizavel(
                "home_atalhos_ocultos",
                { ui.homeShortcutsHidden.get() },
                { ui.homeShortcutsHidden.set(it) },
            ),
            ItemSincronizavel(
                "menu_inferior_ordem",
                { ui.bottomMenuOrder.get() },
                { ui.bottomMenuOrder.set(it) },
            ),
            ItemSincronizavel(
                "menu_inferior_ocultos",
                { ui.bottomMenuHidden.get() },
                { ui.bottomMenuHidden.set(it) },
            ),
            ItemSincronizavel(
                "conteudo_generos",
                { ui.contentGenres.get() },
                { ui.contentGenres.set(it) },
            ),
            ItemSincronizavel(
                "conteudo_categorias",
                { ui.contentCategories.get() },
                { ui.contentCategories.set(it) },
            ),
            ItemSincronizavel(
                "conteudo_tipos",
                { ui.contentTypes.get() },
                { ui.contentTypes.set(it) },
            ),
            ItemSincronizavel(
                "recomendacoes_personalizadas",
                {
                    ui.recommendationsPersonalization
                        .get().toString()
                },
                {
                    ui.recommendationsPersonalization
                        .set(it.toBoolean())
                },
            ),
        )
    }

    private fun lerFoto(): Map<String, Pair<String, Long>> {
        val texto = preferencias.syncPreferenciasFoto.get()
        if (texto.isEmpty()) return emptyMap()
        val json = runCatching { JSONObject(texto) }
            .getOrNull() ?: return emptyMap()
        val foto = mutableMapOf<String, Pair<String, Long>>()
        val chaves = json.keys()
        while (chaves.hasNext()) {
            val chave = chaves.next()
            val item = json.optJSONObject(chave) ?: continue
            foto[chave] = item.optString("v") to
                item.optLong("em")
        }
        return foto
    }

    private fun fotoJson(valor: String, em: Long): JSONObject =
        JSONObject().put("v", valor).put("em", em)

    private fun linhaPreferencia(
        usuarioId: String,
        chave: String,
        valor: String,
        em: Long,
    ): JSONObject = JSONObject()
        .put("user_id", usuarioId)
        .put("chave", chave)
        .put("valor", fotoJson(valor, em))
        .put(
            "atualizado_em",
            Instant.ofEpochMilli(em).toString(),
        )

    private fun configuracao(): Pair<String, String>? {
''',
)

# Pedido com corpo em texto, pro lote de
# preferencias subir num pedido so.
editar(
    SINCRONIZACAO,
    """        if (corpo == null) {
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
""",
    """        if (corpo == null) {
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

    private fun pedidoTexto(
        url: String,
        chavePublica: String,
        tokenAcesso: String,
        corpoTexto: String,
    ): Request = Request.Builder()
        .url(url)
        .header("apikey", chavePublica)
        .header("Authorization", "Bearer $tokenAcesso")
        .header("Content-Type", "application/json")
        .header(
            "Prefer",
            "resolution=merge-duplicates,return=minimal",
        )
        .post(corpoTexto.toRequestBody(JSON))
        .build()
""",
)

# 3) Tela da conta: passa as preferencias de
#    aparencia e o toque sincroniza perfil e
#    preferencias, nessa ordem.
editar(
    TELA,
    """        val sincronizacao = remember {
            ContaSincronizacao(preferencias, auth)
        }
""",
    """        val uiPreferences = remember {
            context.appGraph.uiPreferences
        }
        val sincronizacao = remember {
            ContaSincronizacao(
                preferencias,
                auth,
                uiPreferences,
            )
        }
""",
)
editar(
    TELA,
    """                                val resultado =
                                    sincronizacao
                                        .sincronizarPerfil()
""",
    """                                val perfil =
                                    sincronizacao
                                        .sincronizarPerfil()
                                val resultado = if (
                                    perfil.isSuccess
                                ) {
                                    sincronizacao
                                        .sincronizarPreferencias()
                                } else {
                                    perfil
                                }
""",
)

# 4) Textos do resumo e do sucesso, nos tres
#    idiomas, dizendo que as preferencias entram.
for caminho, antigo, novo in (
    (
        "base",
        "Saves your profile to your account and reads it back. "
        "Nothing from your library is sent in this step.",
        "Saves your profile and your appearance preferences "
        "to your account and reads back what is newer. "
        "Nothing from your library is sent in this step.",
    ),
    (
        "pt-rBR",
        "Grava o seu perfil na sua conta e lê de volta. "
        "Nada da sua biblioteca sobe nesta etapa.",
        "Grava o seu perfil e as suas preferências de "
        "aparência na sua conta e lê de volta o que for "
        "mais novo. Nada da sua biblioteca sobe nesta etapa.",
    ),
    (
        "pt",
        "Grava o seu perfil na sua conta e lê de volta. "
        "Nada da sua biblioteca sobe nesta etapa.",
        "Grava o seu perfil e as suas preferências de "
        "aparência na sua conta e lê de volta o que for "
        "mais novo. Nada da sua biblioteca sobe nesta etapa.",
    ),
    (
        "base",
        "Profile synchronized with your account.",
        "Profile and preferences synchronized with your account.",
    ),
    (
        "pt-rBR",
        "Perfil sincronizado com a sua conta.",
        "Perfil e preferências sincronizados com a sua conta.",
    ),
    (
        "pt",
        "Perfil sincronizado com a sua conta.",
        "Perfil e preferências sincronizados com a sua conta.",
    ),
):
    editar(
        "i18n/src/commonMain/moko-resources/" +
        caminho +
        "/strings.xml",
        antigo,
        novo,
    )

# 5) Registro da fatia no repo.
doc = raiz / "docs/architecture/INKVERSE-CONTA-PREFERENCIAS-312.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 312 - conta: preferencias\n"
        "# sincronizando de verdade (Etapa 2)\n\n"
        "Jefferson confirmou no aparelho em\n"
        "2027-01-01 19:18 e 19:19: conta conectada,\n"
        "Sincronizacao na tela e perfil sincronizado\n"
        "com a conta - a fatia das tabelas (308)\n"
        "funcionou com o SQL rodado no painel. Ele\n"
        "autorizou as proximas fatias. Ordem do\n"
        "desenho (ACCOUNT-SYNC-DESIGN): preferencias,\n"
        "listas/favoritos e progresso; conflito pelo\n"
        "instante maior por registro; login opcional;\n"
        "midia fora.\n\n"
        "Esta fatia sincroniza as preferencias de\n"
        "aparencia e personalizacao na tabela\n"
        "ink_preferencias que ja existe do 308, sem\n"
        "SQL novo e sem passo no painel: modo e cor\n"
        "do tema, preto absoluto, layout do app,\n"
        "forma da capa, reduzir animacoes, densidade\n"
        "e tamanho de texto, ordem e ocultos do\n"
        "Inicio e do menu inferior, preferencias de\n"
        "conteudo e recomendacoes personalizadas.\n"
        "Lista fechada no codigo: URL do projeto,\n"
        "chave publica, sessao, login de tracker e\n"
        "segredo nunca sobem; nada da biblioteca\n"
        "sobe nesta fatia. So a linha dele, com a\n"
        "sessao dele e a Publishable key ja salva;\n"
        "Secret/service_role nunca no app.\n\n"
        "Conflito: a foto da ultima sincronizacao\n"
        "fica so neste aparelho e diz o que mudou\n"
        "aqui. Mudou aqui, este aparelho manda com\n"
        "instante novo; nao mudou aqui e a conta tem\n"
        "mais novo, a conta manda. Na primeira\n"
        "sincronizacao de um aparelho, o que ja esta\n"
        "na conta vence o padrao daqui, pra aparelho\n"
        "novo nao apagar a escolha. Valor que nao\n"
        "existe mais nesta versao e ignorado. O lote\n"
        "que muda sobe num pedido so. Sem conta,\n"
        "nada roda e o app segue local inteiro.\n\n"
        "Proximas fatias: listas/favoritos, progresso\n"
        "em lotes pequenos so do que mudou (nunca a\n"
        "biblioteca inteira de uma vez), perfil\n"
        "editavel e so entao a Comunidade (Etapa 4),\n"
        "com denuncia, bloqueio e moderacao antes de\n"
        "abrir pra outras pessoas.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A Sincronização da conta agora leva também"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + " as suas preferências de aparência: "
        "tema, layout, forma da capa, densidade, texto, "
        "Início e menu ficam guardados na sua conta e voltam "
        "no outro aparelho. Nada da sua biblioteca sobe "
        "nesta etapa, e sem conta o app continua inteiro.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Account Synchronization now also carries your "
        "appearance preferences: theme, layout, cover shape, "
        "density, text, Home and menu are kept in your "
        "account and come back on another device. Nothing "
        "from your library is sent in this step, and without "
        "an account the app keeps working in full.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 312" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 312\n"
        "- Conta, preferencias sincronizando (Etapa\n"
        "  2): ele confirmou no aparelho em\n"
        "  2027-01-01 19:19 o perfil sincronizado e\n"
        "  autorizou as proximas fatias. A tabela\n"
        "  ink_preferencias do 308 passa a guardar\n"
        "  aparencia e personalizacao (tema, layout,\n"
        "  forma da capa, densidade, texto, Inicio,\n"
        "  menu, conteudo, recomendacoes), lista\n"
        "  fechada sem URL, chave, sessao, login de\n"
        "  tracker nem segredo; nada da biblioteca\n"
        "  sobe. Conflito pelo instante maior por\n"
        "  chave com foto local da ultima\n"
        "  sincronizacao; primeira vez num aparelho,\n"
        "  a conta vence o padrao. Sem SQL novo.\n"
        "  Proximas: listas, progresso em lotes,\n"
        "  perfil editavel, Comunidade.\n",
        encoding="utf-8",
    )

print("Pacote 312 aplicado.")
