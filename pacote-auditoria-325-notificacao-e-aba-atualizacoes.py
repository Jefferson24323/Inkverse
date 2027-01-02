# Pacote 325 - notificacao de progresso
# aparecendo e aba Atualizacoes ajeitada.
# Ele mandou dois prints em 2027-01-01 21:49:
# a tela de bloqueio com a notificacao de
# outro app "Atualizando a biblioteca...
# (83%)", barra, titulo passando e Cancelar,
# e a tela Atualizacoes de outro app com
# "Ultima atualizacao da biblioteca: Ha 3
# horas", lista de hoje e baixar em cada
# item. Disse: "Quando to atualizado nao
# mostra na notificacao, pode ajeitar ajeitar
# a aba atualizacao".
#
# Causa, conferida no codigo: a notificacao
# de progresso existe desde o pacote 311,
# nos tres trabalhos, manual e automatico.
# Mas ela some em silencio quando a
# permissao de notificacao do Android esta
# desligada: o notify() devolve sem postar e
# nada no app avisa nem pede a permissao de
# novo (ela so era pedida nas boas-vindas).
# No aparelho dele ela esta desligada, entao
# atualizar nao mostra nada fora do app.
#
# Correcao: as telas de Atualizacoes dos
# dois lados mostram um aviso quando as
# notificacoes estao desligadas, com botao
# Ativar que pede a permissao na hora; se ja
# foi negada, o botao abre as configuracoes
# de notificacao do app. Com a permissao
# ligada, o aviso some e a notificacao do
# 311 aparece com porcentagem, barra,
# titulos e Cancelar. A aba de animes ganha
# "Ultima atualizacao da biblioteca: ..." no
# topo, igual a de manga, gravando o horario
# quando a rodada termina. Lista de hoje e
# baixar em cada item ja existiam nos dois
# lados; contador (321), aviso do outro lado
# (322) e filtros nao mudam.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 324" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 324 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


ATUALIZACOES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeAtualizacoes.kt"
)
ABA_MANGA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "updates/UpdatesTab.kt"
)

# 1) Imports do aviso de notificacoes e do
#    horario da ultima atualizacao.
editar(
    ATUALIZACOES,
    "import android.content.Context\n",
    "import android.Manifest\n"
    "import android.content.Context\n"
    "import android.content.Intent\n"
    "import android.os.Build\n"
    "import android.provider.Settings\n"
    "import androidx.activity.compose."
    "rememberLauncherForActivityResult\n"
    "import androidx.activity.result.contract."
    "ActivityResultContracts\n",
)
editar(
    ATUALIZACOES,
    "import androidx.core.app.NotificationCompat\n",
    "import androidx.core.app.NotificationCompat\n"
    "import androidx.core.app.NotificationManagerCompat\n"
    "import androidx.core.content.PermissionChecker\n",
)
editar(
    ATUALIZACOES,
    "import androidx.compose.ui.text.font.FontWeight\n",
    "import androidx.compose.ui.text.font.FontStyle\n"
    "import androidx.compose.ui.text.font.FontWeight\n",
)
editar(
    ATUALIZACOES,
    "import eu.kanade.presentation.theme.LocalAppLayout\n",
    "import eu.kanade.presentation.theme.LocalAppLayout\n"
    "import eu.kanade.presentation.util.relativeTimeSpanString\n",
)

# 2) Grava o horario quando a rodada de
#    animes termina, pra aba mostrar a
#    ultima atualizacao igual a de manga.
editar(
    ATUALIZACOES,
    "            publicar(mensagemFinal = resumo, rodando = false)\n",
    "            // INKVERSE pacote 325: horario da\n"
    "            // ultima atualizacao, pra aba mostrar\n"
    "            // no topo igual a de manga.\n"
    "            runCatching {\n"
    "                context.getSharedPreferences(\n"
    "                    \"inkverse_anime\",\n"
    "                    Context.MODE_PRIVATE,\n"
    "                ).edit().putLong(\n"
    "                    \"ultima_atualizacao_biblioteca\",\n"
    "                    System.currentTimeMillis(),\n"
    "                ).apply()\n"
    "            }\n"
    "            publicar(mensagemFinal = resumo, rodando = false)\n",
)

# 3) Aviso de notificacoes desligadas, com
#    botao que pede a permissao na hora ou
#    abre as configuracoes do app. Vale pras
#    Atualizacoes dos dois lados.
editar(
    ATUALIZACOES,
    "@Composable\nfun AtualizacoesAnimesContent(\n",
    "// INKVERSE pacote 325: a notificacao de\n"
    "// progresso (311) some em silencio sem a\n"
    "// permissao de notificacao do Android, e\n"
    "// ela so era pedida nas boas-vindas. Este\n"
    "// aviso aparece nas Atualizacoes dos dois\n"
    "// lados enquanto estiver desligada, com\n"
    "// botao pra ativar na hora; negada uma\n"
    "// vez, o botao abre as configuracoes de\n"
    "// notificacao do app.\n"
    "@Composable\n"
    "fun AvisoNotificacoesDesligadas() {\n"
    "    val context = LocalContext.current\n"
    "    var permitidas by remember {\n"
    "        mutableStateOf(notificacoesPermitidas(context))\n"
    "    }\n"
    "    var jaPediu by remember { mutableStateOf(false) }\n"
    "    val pedirPermissao =\n"
    "        rememberLauncherForActivityResult(\n"
    "            ActivityResultContracts.RequestPermission(),\n"
    "        ) { concedida ->\n"
    "            jaPediu = true\n"
    "            permitidas = concedida ||\n"
    "                notificacoesPermitidas(context)\n"
    "        }\n"
    "    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {\n"
    "        permitidas = notificacoesPermitidas(context)\n"
    "    }\n"
    "    if (permitidas) return\n"
    "    Row(\n"
    "        verticalAlignment = Alignment.CenterVertically,\n"
    "        modifier = Modifier\n"
    "            .fillMaxWidth()\n"
    "            .padding(horizontal = 12.dp, vertical = 4.dp)\n"
    "            .clip(RoundedCornerShape(16.dp))\n"
    "            .background(\n"
    "                MaterialTheme.colorScheme.surfaceContainerLow,\n"
    "            )\n"
    "            .padding(start = 12.dp, end = 4.dp),\n"
    "    ) {\n"
    "        Icon(\n"
    "            MaterialSymbols.Rounded.Notifications,\n"
    "            contentDescription = null,\n"
    "            tint = MaterialTheme.colorScheme.primary,\n"
    "        )\n"
    "        Spacer(Modifier.width(10.dp))\n"
    "        Text(\n"
    "            text = stringResource(\n"
    "                MR.strings.ink_notificacoes_desligadas_aviso,\n"
    "            ),\n"
    "            style = MaterialTheme.typography.bodyMedium,\n"
    "            modifier = Modifier.weight(1f),\n"
    "        )\n"
    "        TextButton(\n"
    "            onClick = {\n"
    "                if (!jaPediu &&\n"
    "                    Build.VERSION.SDK_INT >=\n"
    "                    Build.VERSION_CODES.TIRAMISU\n"
    "                ) {\n"
    "                    pedirPermissao.launch(\n"
    "                        Manifest.permission.POST_NOTIFICATIONS,\n"
    "                    )\n"
    "                } else {\n"
    "                    runCatching {\n"
    "                        context.startActivity(\n"
    "                            Intent(\n"
    "                                Settings.\n"
    "                                    ACTION_APP_NOTIFICATION_SETTINGS,\n"
    "                            ).putExtra(\n"
    "                                Settings.EXTRA_APP_PACKAGE,\n"
    "                                context.packageName,\n"
    "                            ),\n"
    "                        )\n"
    "                    }\n"
    "                }\n"
    "            },\n"
    "        ) {\n"
    "            Text(stringResource(MR.strings.ink_ativar))\n"
    "        }\n"
    "    }\n"
    "}\n"
    "\n"
    "private fun notificacoesPermitidas(context: Context): Boolean {\n"
    "    if (!NotificationManagerCompat.from(context)\n"
    "            .areNotificationsEnabled()\n"
    "    ) {\n"
    "        return false\n"
    "    }\n"
    "    return Build.VERSION.SDK_INT <\n"
    "        Build.VERSION_CODES.TIRAMISU ||\n"
    "        PermissionChecker.checkSelfPermission(\n"
    "            context,\n"
    "            Manifest.permission.POST_NOTIFICATIONS,\n"
    "        ) == PermissionChecker.PERMISSION_GRANTED\n"
    "}\n"
    "\n"
    "@Composable\n"
    "fun AtualizacoesAnimesContent(\n",
)

# 4) Aba de animes: aviso no topo e ultima
#    atualizacao da biblioteca, igual a de
#    manga. O horario relê quando a rodada
#    comeca/termina e ao voltar pra tela.
editar(
    ATUALIZACOES,
    "    val novosMangas by fluxoNovosMangas.collectAsState(\n"
    "        initial = context.appGraph.libraryPreferences\n"
    "            .newUpdatesCount.get(),\n"
    "    )\n",
    "    val novosMangas by fluxoNovosMangas.collectAsState(\n"
    "        initial = context.appGraph.libraryPreferences\n"
    "            .newUpdatesCount.get(),\n"
    "    )\n"
    "    // INKVERSE pacote 325: ultima atualizacao\n"
    "    // da biblioteca no topo, igual a de manga.\n"
    "    val ultimaAtualizacao = remember(recarregar, estado.rodando) {\n"
    "        prefsAtualizacoes.getLong(\n"
    "            \"ultima_atualizacao_biblioteca\",\n"
    "            0L,\n"
    "        )\n"
    "    }\n",
)
editar(
    ATUALIZACOES,
    "        BannerAtualizacaoAnimes()\n"
    "        // INKVERSE pacote 196: filtros igual aos do manga,\n",
    "        BannerAtualizacaoAnimes()\n"
    "        AvisoNotificacoesDesligadas()\n"
    "        if (ultimaAtualizacao > 0L) {\n"
    "            Text(\n"
    "                text = stringResource(\n"
    "                    MR.strings.updates_last_update_info,\n"
    "                    relativeTimeSpanString(ultimaAtualizacao),\n"
    "                ),\n"
    "                style = MaterialTheme.typography.bodyMedium,\n"
    "                fontStyle = FontStyle.Italic,\n"
    "                color = MaterialTheme.colorScheme.onSurfaceVariant,\n"
    "                modifier = Modifier.padding(\n"
    "                    horizontal = 16.dp,\n"
    "                    vertical = 4.dp,\n"
    "                ),\n"
    "            )\n"
    "        }\n"
    "        // INKVERSE pacote 196: filtros igual aos do manga,\n",
)

# 5) Aba de manga: mesmo aviso no topo. O
#    resto da tela nao muda.
editar(
    ABA_MANGA,
    "import androidx.compose.runtime.Composable\n",
    "import androidx.compose.foundation.layout.Column\n"
    "import androidx.compose.foundation.layout.fillMaxSize\n"
    "import androidx.compose.runtime.Composable\n",
)
editar(
    ABA_MANGA,
    "import androidx.compose.ui.platform.LocalContext\n",
    "import androidx.compose.ui.Modifier\n"
    "import androidx.compose.ui.platform.LocalContext\n",
)
editar(
    ABA_MANGA,
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloAtualizacoesAnime\n",
    "import eu.kanade.tachiyomi.ui.browse.anime."
    "AvisoNotificacoesDesligadas\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloAtualizacoesAnime\n",
)
editar(
    ABA_MANGA,
    "    UpdateScreen(\n        state = state,\n",
    "    Column(modifier = Modifier.fillMaxSize()) {\n"
    "        // INKVERSE pacote 325: sem a permissao\n"
    "        // de notificacao, o progresso da\n"
    "        // atualizacao nao aparece fora do app.\n"
    "        AvisoNotificacoesDesligadas()\n"
    "        UpdateScreen(\n"
    "            state = state,\n",
)
editar(
    ABA_MANGA,
    "        animeNovos = seloAnime,\n"
    "        onVerAnimes = onVerAnimes,\n"
    "    )\n",
    "            animeNovos = seloAnime,\n"
    "            onVerAnimes = onVerAnimes,\n"
    "        )\n"
    "    }\n",
)

# 6) Texto novo nos tres idiomas.
for caminho, ancora, texto in [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '    <string name="ink_atualizacoes">Updates</string>\n',
        "Notifications are off, so update progress "
        "will not show outside the app. Turn them "
        "on to follow it.",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '    <string name="ink_atualizacoes">Atualizações</string>\n',
        "As notificações estão desligadas, então o "
        "progresso da atualização não aparece fora "
        "do app. Ative pra acompanhar.",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        '    <string name="ink_atualizacoes">Atualizações</string>\n',
        "As notificações estão desligadas, por isso "
        "o progresso da atualização não aparece fora "
        "da aplicação. Ative para acompanhar.",
    ),
]:
    editar(
        caminho,
        ancora,
        ancora
        + '    <string name="ink_notificacoes_desligadas_aviso">'
        + texto
        + "</string>\n",
    )

# 7) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-NOTIFICACAO-ABA-325.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Notificacao de progresso e aba "
        "Atualizacoes (325)\n"
        "\n"
        "Ele mandou a tela de bloqueio com a\n"
        "notificacao de outro app atualizando a\n"
        "biblioteca (83%, barra, titulo, Cancelar)\n"
        "e a tela Atualizacoes de outro app com a\n"
        "ultima atualizacao no topo, lista de hoje\n"
        "e baixar em cada item. Disse que no\n"
        "INKVERSE a notificacao nao mostra.\n"
        "\n"
        "Causa: a notificacao de progresso existe\n"
        "desde o pacote 311 nos tres trabalhos,\n"
        "manual e automatico, mas some em\n"
        "silencio sem a permissao de notificacao\n"
        "do Android: o notify() devolve sem\n"
        "postar e nada avisava nem pedia a\n"
        "permissao de novo fora das boas-vindas.\n"
        "\n"
        "Correcao: aviso nas Atualizacoes dos\n"
        "dois lados enquanto as notificacoes\n"
        "estiverem desligadas, com botao Ativar\n"
        "pedindo a permissao na hora; negada, o\n"
        "botao abre as configuracoes de\n"
        "notificacao do app. A aba de animes\n"
        "ganha a ultima atualizacao da biblioteca\n"
        "no topo, igual a de manga, com o horario\n"
        "gravado ao fim da rodada. Lista de hoje\n"
        "e baixar em cada item ja existiam nos\n"
        "dois lados; contador, aviso do outro\n"
        "lado e filtros nao mudam.\n",
        encoding="utf-8",
    )

# 8) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A aba Atualizações agora avisa se as notificações estão desligadas"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ", com botão pra ativar "
        "na hora e ver o progresso da atualização "
        "fora do app; a aba de animes também mostra "
        "quando foi a última atualização da "
        "biblioteca, igual à de mangás.\n",
        1,
    )
if "The Updates tab now warns when notifications are off" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The Updates tab now warns when "
        "notifications are off, with a button to "
        "turn them on right away and see update "
        "progress outside the app; the anime tab "
        "also shows when the library was last "
        "updated, like the manga tab.\n",
        1,
    )
texto = texto.replace("mangás.\n\n\n", "mangás.\n\n")
texto = texto.replace("manga tab.\n\n\n", "manga tab.\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 325" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 325\n"
        "- Notificacao de progresso e aba\n"
        "  Atualizacoes: prints dele com a\n"
        "  notificacao de outro app na tela de\n"
        "  bloqueio e a aba Atualizacoes de outro\n"
        "  app. A notificacao do 311 existia, mas\n"
        "  some em silencio sem a permissao de\n"
        "  notificacao do Android, so pedida nas\n"
        "  boas-vindas. Agora as Atualizacoes dos\n"
        "  dois lados avisam com botao Ativar\n"
        "  pedindo a permissao na hora ou abrindo\n"
        "  as configuracoes do app, e a aba de\n"
        "  animes mostra a ultima atualizacao da\n"
        "  biblioteca no topo igual a de manga,\n"
        "  com o horario gravado ao fim da\n"
        "  rodada. Lista de hoje e baixar em cada\n"
        "  item ja existiam; contador, aviso do\n"
        "  outro lado e filtros nao mudam.\n",
        encoding="utf-8",
    )

print("Pacote 325 aplicado.")
