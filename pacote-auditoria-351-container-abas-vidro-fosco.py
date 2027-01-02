# Pacote 351 - Estilos de container por aba
# e vidro fosco nas barras, igual ao AniZen.
#
# "Proximo" dele de 2027-01-02 07:27,
# continuando a fila registrada do AniZen
# (339): personalizacao, estilos de
# container por aba e vidro fosco nas
# barras. Cor pela capa continua fora:
# identidade roxo/ciano e preto absoluto
# mandam.
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen, LICENSE
# Apache 2.0, adaptar com credito): la o
# container e o interruptor "Tachi Style"
# em Aparencia - desligado, as secoes
# viram cartao arredondado de 16dp em
# surfaceContainerLow com titulo em caixa
# alta na cor primaria (MoreSection com
# LocalMoreUseContainer); ligado, lista
# simples e plana, sem cartao. Vale nas
# telas principais: Mais, Configuracoes,
# Atualizacoes, Historico, Biblioteca e
# Navegar.
#
# Aqui nao existia esse estilo: a Mais ja
# tinha cartao neon no layout principal
# (185) e as outras abas nao tinham
# escolha nenhuma. Entra por aba, como a
# fila pede: cada aba principal (Inicio,
# Minha lista, Atualizacoes, Historico,
# Navegar e Mais) escolhe Padrao,
# Container ou Simples em Configuracoes
# -> Aparencia -> Exibicao, tocando no
# estilo pra trocar. Padrao e exatamente
# o visual de antes: quem nao mexer nao
# ve mudanca nenhuma. Container poe a
# aba dentro de um painel arredondado com
# borda roxo/ciano e, na Mais, os itens
# em cartao em qualquer layout. Simples
# tira o painel e, na Mais, volta pra
# lista plana sem cartao neon.
#
# Vidro fosco nas barras, desligado por
# padrao: a barra de baixo (e a lateral
# no tablet) fica translucida com brilho
# de vidro e borda roxo/ciano, mantendo
# icone e rotulo nitidos. Limite honesto:
# sem biblioteca de desfoque de fundo, o
# que passa atras nao desfoca de verdade;
# e translucido com brilho, nao desfoque.
# Preto absoluto e paleta de cada layout
# continuam valendo por cima.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 350\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 350 ainda nao aplicado; abortando sem escrever.")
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


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


MODELO = (
    "app/src/main/java/eu/kanade/domain/ui/"
    "model/EstiloContainer.kt"
)
PREFS = "app/src/main/java/eu/kanade/domain/ui/UiPreferences.kt"
TOKENS = (
    "app/src/main/java/eu/kanade/presentation/"
    "theme/AppLayoutTokens.kt"
)
HOME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "home/HomeScreen.kt"
)
MAIS = "app/src/main/java/eu/kanade/presentation/more/MoreScreen.kt"
CONFIG = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsAppearanceScreen.kt"
)

# 1) Modelo: estilo por aba, guardado em
#    texto "aba=estilo" separado por
#    virgula. Vazio = padrao em todas.
criar(
    MODELO,
    """package eu.kanade.domain.ui.model

// INKVERSE pacote 351: estilo de container
// por aba, igual ao container do AniZen
// (Apache 2.0, adaptado com credito). La e
// um interruptor so pra todas as telas;
// aqui cada aba principal escolhe o seu.
// PADRAO e exatamente o visual de antes
// deste pacote: quem nao mexer nao ve
// mudanca nenhuma.
enum class EstiloContainer {
    PADRAO,
    CONTAINER,
    SIMPLES,
}

// As abas principais que escolhem estilo,
// na ordem da barra de baixo.
val ABAS_CONTAINER = listOf(
    "inicio",
    "biblioteca",
    "atualizacoes",
    "historico",
    "navegar",
    "mais",
)

// Le o guardado "aba=estilo,aba=estilo":
// aba ou estilo desconhecido sai, e aba
// sem escolha fica no padrao.
fun analisarEstilosContainer(
    guardado: String,
): Map<String, EstiloContainer> {
    if (guardado.isBlank()) return emptyMap()
    return guardado.split(",")
        .mapNotNull { parte ->
            val (aba, estilo) = parte.split("=", limit = 2)
                .takeIf { it.size == 2 } ?: return@mapNotNull null
            val valor = EstiloContainer.entries
                .firstOrNull { it.name == estilo.trim() }
                ?: return@mapNotNull null
            aba.trim().takeIf { it in ABAS_CONTAINER }
                ?.let { it to valor }
        }
        .toMap()
}

// Grava so quem saiu do padrao: voltar
// tudo pro padrao apaga a escolha.
fun codificarEstilosContainer(
    estilos: Map<String, EstiloContainer>,
): String {
    return ABAS_CONTAINER
        .mapNotNull { aba ->
            estilos[aba]
                ?.takeIf { it != EstiloContainer.PADRAO }
                ?.let { aba + "=" + it.name }
        }
        .joinToString(",")
}
""",
    "enum class EstiloContainer",
)

# 2) Preferencias: estilo por aba e vidro
#    fosco, os dois nascendo sem mudar o
#    visual de quem nao mexer.
editar(
    PREFS,
    """    val reduceAnimations: Preference<Boolean> =
        preferenceStore.getBoolean("pref_reduce_animations", false)
""",
    """    val reduceAnimations: Preference<Boolean> =
        preferenceStore.getBoolean("pref_reduce_animations", false)

    // INKVERSE pacote 351: estilo de container
    // por aba, igual ao container do AniZen.
    // Vazio = padrao em todas, visual de antes.
    val estiloContainerAbas: Preference<String> =
        preferenceStore.getString(
            "pref_estilo_container_abas",
            "",
        )

    // INKVERSE pacote 351: vidro fosco nas
    // barras, nasce desligado.
    val vidroFoscoBarra: Preference<Boolean> =
        preferenceStore.getBoolean(
            "pref_vidro_fosco_barra",
            false,
        )
""",
)

# 3) Estilo da aba aberta, disponivel pra
#    qualquer tela sem passar parametro.
editar(
    TOKENS,
    "import eu.kanade.domain.ui.model.AppLayout\n",
    "import eu.kanade.domain.ui.model.AppLayout\n"
    "import eu.kanade.domain.ui.model.EstiloContainer\n",
)
editar(
    TOKENS,
    "val LocalFormaCapa = compositionLocalOf { FormaCapa.PADRAO }\n",
    """val LocalFormaCapa = compositionLocalOf { FormaCapa.PADRAO }

// INKVERSE pacote 351: estilo de container
// da aba aberta, igual ao container do
// AniZen. Quem fornece e a tela principal,
// lendo a preferencia por aba: trocar em
// Configuracoes -> Aparencia muda na hora.
val LocalEstiloContainerAba = compositionLocalOf {
    EstiloContainer.PADRAO
}
""",
)

# 4) Tela principal: le as escolhas, poe
#    cada aba no seu estilo e o vidro
#    fosco na barra lateral do tablet.
editar(
    HOME,
    "import androidx.compose.runtime.Composable\n"
    "import androidx.compose.runtime.LaunchedEffect\n",
    "import androidx.compose.runtime.Composable\n"
    "import androidx.compose.runtime.CompositionLocalProvider\n"
    "import androidx.compose.runtime.LaunchedEffect\n",
)
editar(
    HOME,
    "import eu.kanade.domain.ui.model.AppLayout\n",
    "import eu.kanade.domain.ui.model.AppLayout\n"
    "import eu.kanade.domain.ui.model.EstiloContainer\n"
    "import eu.kanade.domain.ui.model.analisarEstilosContainer\n",
)
editar(
    HOME,
    "import eu.kanade.presentation.theme.LocalAppLayout\n",
    "import eu.kanade.presentation.theme.LocalAppLayout\n"
    "import eu.kanade.presentation.theme.LocalEstiloContainerAba\n",
)
editar(
    HOME,
    """    val menuOcultosSalvos by uiPreferences
        .bottomMenuHidden.collectAsState()
""",
    """    val menuOcultosSalvos by uiPreferences
        .bottomMenuHidden.collectAsState()
    // INKVERSE pacote 351: estilo de container
    // por aba e vidro fosco nas barras, igual
    // ao AniZen. Padrao e desligado nao mudam
    // o visual de antes.
    val estilosContainerSalvos by uiPreferences
        .estiloContainerAbas.collectAsState()
    val estilosContainer = analisarEstilosContainer(
        estilosContainerSalvos,
    )
    val vidroFosco by uiPreferences.vidroFoscoBarra
        .collectAsState()
""",
)
editar(
    HOME,
    """            navigationRailContainerColor = MaterialTheme.colorScheme
                .surfaceColorAtElevation(3.dp),
""",
    """            navigationRailContainerColor = if (vidroFosco) {
                MaterialTheme.colorScheme
                    .surfaceColorAtElevation(3.dp)
                    .copy(alpha = 0.72f)
            } else {
                MaterialTheme.colorScheme
                    .surfaceColorAtElevation(3.dp)
            },
""",
)
for chave, rota, tela in [
    ("inicio", "Inicio", "InicioTab()"),
    ("biblioteca", "Library", "BibliotecaComAnimes()"),
    ("atualizacoes", "Updates", "AtualizacoesComAnimes()"),
    ("historico", "History", "HistoricoComAnimes()"),
    ("navegar", "Browse", "BrowseTab()"),
    ("mais", "More", "MoreTab()"),
]:
    editar(
        HOME,
        f"""                        entry<TopLevelRoute.{rota}> {{
                            {tela}
                        }}
""",
        f"""                        entry<TopLevelRoute.{rota}> {{
                            AbaComContainer(
                                estilo = estilosContainer["{chave}"]
                                    ?: EstiloContainer.PADRAO,
                            ) {{
                                {tela}
                            }}
                        }}
""",
    )
editar(
    HOME,
    """                    BarraFlutuanteInkverse(
                        tabNavigator = tabNavigator,
                        abas = abas,
                    )
""",
    """                    BarraFlutuanteInkverse(
                        tabNavigator = tabNavigator,
                        abas = abas,
                        vidroFosco = vidroFosco,
                    )
""",
)

# 5) Painel da aba em Container e vidro
#    fosco na barra de baixo.
editar(
    HOME,
    """@Composable
private fun BarraFlutuanteInkverse(
    tabNavigator: Navigator,
    abas: List<TopLevelRoute>,
    modifier: Modifier = Modifier,
) {
""",
    """// INKVERSE pacote 351: aba no estilo de
// container que ele escolheu, igual ao
// container do AniZen (cartao arredondado
// em surfaceContainerLow). Padrao e
// Simples nao poe painel: o visual fica o
// de antes, e na Mais o Simples tambem
// tira o cartao neon dos itens.
@Composable
private fun AbaComContainer(
    estilo: EstiloContainer,
    content: @Composable () -> Unit,
) {
    CompositionLocalProvider(
        LocalEstiloContainerAba provides estilo,
    ) {
        if (estilo == EstiloContainer.CONTAINER) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(horizontal = 12.dp, vertical = 8.dp)
                    .clip(RoundedCornerShape(24.dp))
                    .background(
                        MaterialTheme.colorScheme
                            .surfaceContainerLow,
                    )
                    .border(
                        width = 1.dp,
                        brush = Brush.horizontalGradient(
                            listOf(
                                Color(0xFF7C3AED),
                                Color(0xFF06B6D4),
                            ),
                        ),
                        shape = RoundedCornerShape(24.dp),
                    ),
            ) {
                content()
            }
        } else {
            content()
        }
    }
}

@Composable
private fun BarraFlutuanteInkverse(
    tabNavigator: Navigator,
    abas: List<TopLevelRoute>,
    modifier: Modifier = Modifier,
    vidroFosco: Boolean = false,
) {
""",
)
editar(
    HOME,
    """        shape = formaBarra,
        color = when (layout) {
            AppLayout.NETFLIX -> Color.Black
            AppLayout.KOTOTORO -> MaterialTheme.colorScheme.surfaceContainerHigh
            else -> MaterialTheme.colorScheme.surfaceContainer.copy(alpha = 0.95f)
        },
""",
    """        shape = formaBarra,
        // INKVERSE pacote 351: vidro fosco
        // ligado, a barra fica translucida
        // com brilho de vidro por cima, sem
        // apagar icone nem rotulo. Desligado,
        // a cor e exatamente a de antes.
        color = when {
            vidroFosco && layout == AppLayout.NETFLIX ->
                Color.Black.copy(alpha = 0.72f)
            vidroFosco -> MaterialTheme.colorScheme
                .surfaceContainer.copy(alpha = 0.72f)
            layout == AppLayout.NETFLIX -> Color.Black
            layout == AppLayout.KOTOTORO ->
                MaterialTheme.colorScheme.surfaceContainerHigh
            else -> MaterialTheme.colorScheme
                .surfaceContainer.copy(alpha = 0.95f)
        },
""",
)
editar(
    HOME,
    """        Row(
            modifier = Modifier.padding(
                horizontal = if (apertado) 2.dp else 8.dp,
                vertical = if (flutuante) 8.dp else 6.dp,
            ),
""",
    """        Row(
            modifier = Modifier
                .then(
                    if (vidroFosco) {
                        Modifier.background(
                            Brush.verticalGradient(
                                listOf(
                                    Color.White.copy(alpha = 0.10f),
                                    Color.Transparent,
                                ),
                            ),
                        )
                    } else {
                        Modifier
                    },
                )
                .padding(
                    horizontal = if (apertado) 2.dp else 8.dp,
                    vertical = if (flutuante) 8.dp else 6.dp,
                ),
""",
)

# 6) Mais: Container poe item em cartao em
#    qualquer layout; Simples volta pra
#    lista plana, igual ao AniZen.
editar(
    MAIS,
    "import eu.kanade.domain.ui.model.AppLayout\n",
    "import eu.kanade.domain.ui.model.AppLayout\n"
    "import eu.kanade.domain.ui.model.EstiloContainer\n",
)
editar(
    MAIS,
    "import eu.kanade.presentation.theme.LocalAppLayout\n",
    "import eu.kanade.presentation.theme.LocalAppLayout\n"
    "import eu.kanade.presentation.theme.LocalEstiloContainerAba\n",
)
editar(
    MAIS,
    """    // INKVERSE pacote 185 (v53): itens da Mais em cartoes
    // neon no layout principal, igual ao conceito.
    val principal = LocalAppLayout.current == AppLayout.INKVERSE
""",
    """    // INKVERSE pacote 185 (v53): itens da Mais em cartoes
    // neon no layout principal, igual ao conceito.
    // INKVERSE pacote 351: estilo de container
    // da aba Mais, igual ao AniZen: Container
    // poe cartao em qualquer layout e Simples
    // volta pra lista plana sem cartao.
    val estiloContainer = LocalEstiloContainerAba.current
    val principal = estiloContainer ==
        EstiloContainer.CONTAINER ||
        (LocalAppLayout.current == AppLayout.INKVERSE &&
            estiloContainer != EstiloContainer.SIMPLES)
""",
)

# 7) Configuracoes -> Aparencia -> Exibicao:
#    editor por aba e interruptor do vidro.
editar(
    CONFIG,
    "import eu.kanade.domain.ui.model.FormaCapa\n",
    "import eu.kanade.domain.ui.model.ABAS_CONTAINER\n"
    "import eu.kanade.domain.ui.model.EstiloContainer\n"
    "import eu.kanade.domain.ui.model.FormaCapa\n"
    "import eu.kanade.domain.ui.model.analisarEstilosContainer\n"
    "import eu.kanade.domain.ui.model.codificarEstilosContainer\n",
)
editar(
    CONFIG,
    """                // INKVERSE pacote 217 (Etapa 1): reduzir
                // animacoes, nasce desligado.
                Preference.PreferenceItem.SwitchPreference(
                    preference = uiPreferences.reduceAnimations,
                    title = stringResource(MR.strings.ink_reduzir_animacoes),
                    subtitle = stringResource(
                        MR.strings.ink_reduzir_animacoes_resumo,
                    ),
                ),
""",
    """                // INKVERSE pacote 217 (Etapa 1): reduzir
                // animacoes, nasce desligado.
                Preference.PreferenceItem.SwitchPreference(
                    preference = uiPreferences.reduceAnimations,
                    title = stringResource(MR.strings.ink_reduzir_animacoes),
                    subtitle = stringResource(
                        MR.strings.ink_reduzir_animacoes_resumo,
                    ),
                ),
                // INKVERSE pacote 351: estilo de
                // container por aba e vidro fosco
                // nas barras, igual ao AniZen.
                // Padrao e desligado nao mudam o
                // visual de quem nao mexer.
                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(
                        MR.strings.ink_estilo_container_abas,
                    ),
                ) {
                    EditorEstiloContainerAbas(uiPreferences)
                },
                Preference.PreferenceItem.SwitchPreference(
                    preference = uiPreferences.vidroFoscoBarra,
                    title = stringResource(
                        MR.strings.ink_vidro_fosco,
                    ),
                    subtitle = stringResource(
                        MR.strings.ink_vidro_fosco_resumo,
                    ),
                ),
""",
)
editar(
    CONFIG,
    "private val DateFormats = listOf(\n",
    """// INKVERSE pacote 351: editor do estilo de
// container por aba, igual ao container do
// AniZen (Apache 2.0, adaptado com credito).
// Tocar no estilo troca Padrao, Container
// e Simples daquela aba, valendo na hora.
@Composable
private fun EditorEstiloContainerAbas(
    uiPreferences: UiPreferences,
) {
    val salvo by uiPreferences.estiloContainerAbas
        .collectAsState()
    val estilos = analisarEstilosContainer(salvo)
    val nomes = mapOf(
        "inicio" to stringResource(MR.strings.ink_inicio),
        "biblioteca" to stringResource(
            MR.strings.ink_minha_lista,
        ),
        "atualizacoes" to stringResource(
            MR.strings.ink_atualizacoes,
        ),
        "historico" to stringResource(
            MR.strings.ink_historico,
        ),
        "navegar" to stringResource(MR.strings.ink_navegar),
        "mais" to stringResource(MR.strings.label_more),
    )
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
    ) {
        Text(
            text = stringResource(
                MR.strings.ink_estilo_container_abas_ajuda,
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        ABAS_CONTAINER.forEach { chave ->
            val estilo = estilos[chave]
                ?: EstiloContainer.PADRAO
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    text = nomes[chave] ?: chave,
                    modifier = Modifier.weight(1f),
                    style = MaterialTheme.typography.bodyMedium,
                )
                TextButton(
                    onClick = {
                        val proximo = when (estilo) {
                            EstiloContainer.PADRAO ->
                                EstiloContainer.CONTAINER
                            EstiloContainer.CONTAINER ->
                                EstiloContainer.SIMPLES
                            EstiloContainer.SIMPLES ->
                                EstiloContainer.PADRAO
                        }
                        uiPreferences.estiloContainerAbas.set(
                            codificarEstilosContainer(
                                estilos + (chave to proximo),
                            ),
                        )
                    },
                ) {
                    Text(
                        text = when (estilo) {
                            EstiloContainer.PADRAO ->
                                stringResource(
                                    MR.strings
                                        .ink_container_padrao,
                                )
                            EstiloContainer.CONTAINER ->
                                stringResource(
                                    MR.strings
                                        .ink_container_cartao,
                                )
                            EstiloContainer.SIMPLES ->
                                stringResource(
                                    MR.strings
                                        .ink_container_simples,
                                )
                        },
                    )
                }
            }
        }
    }
}

private val DateFormats = listOf(
""",
)

# 8) Textos novos nos tres idiomas.
TEXTOS = {
    "base": [
        ("ink_estilo_container_abas", "Container style per tab"),
        (
            "ink_estilo_container_abas_ajuda",
            "Tap the style to change each tab: Default keeps "
            "the current look, Container puts the tab in a "
            "rounded panel with card items, and Simple goes "
            "back to a flat list without cards.",
        ),
        ("ink_container_padrao", "Default"),
        ("ink_container_cartao", "Container"),
        ("ink_container_simples", "Simple"),
        ("ink_vidro_fosco", "Frosted glass bars"),
        (
            "ink_vidro_fosco_resumo",
            "The bottom bar turns translucent with a glass "
            "shine, keeping icons and labels sharp",
        ),
    ],
    "pt-rBR": [
        ("ink_estilo_container_abas", "Estilo de container por aba"),
        (
            "ink_estilo_container_abas_ajuda",
            "Toque no estilo pra trocar cada aba: Padrão "
            "mantém o visual de hoje, Container põe a aba "
            "num painel arredondado com itens em cartão e "
            "Simples volta pra lista plana, sem cartão.",
        ),
        ("ink_container_padrao", "Padrão"),
        ("ink_container_cartao", "Container"),
        ("ink_container_simples", "Simples"),
        ("ink_vidro_fosco", "Vidro fosco nas barras"),
        (
            "ink_vidro_fosco_resumo",
            "A barra de baixo fica translúcida com brilho "
            "de vidro, com ícone e nome nítidos",
        ),
    ],
    "pt": [
        ("ink_estilo_container_abas", "Estilo de container por aba"),
        (
            "ink_estilo_container_abas_ajuda",
            "Toque no estilo para trocar cada aba: Padrão "
            "mantém o visual de hoje, Container põe a aba "
            "num painel arredondado com itens em cartão e "
            "Simples volta para a lista plana, sem cartão.",
        ),
        ("ink_container_padrao", "Padrão"),
        ("ink_container_cartao", "Container"),
        ("ink_container_simples", "Simples"),
        ("ink_vidro_fosco", "Vidro fosco nas barras"),
        (
            "ink_vidro_fosco_resumo",
            "A barra de baixo fica translúcida com brilho "
            "de vidro, com ícone e nome nítidos",
        ),
    ],
}
for idioma, textos in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    for nome, valor in textos:
        if f'name="{nome}"' in texto:
            continue
        linhas = texto.splitlines(keepends=True)
        nomes_grupo = [n for n, _ in textos]
        for i, linha in enumerate(linhas):
            if 'name="ink_reduzir_animacoes_resumo"' in linha:
                antes = nomes_grupo[: nomes_grupo.index(nome)]
                j = i + 1
                while j < len(linhas) and any(
                    f'name="{n}"' in linhas[j] for n in antes
                ):
                    j += 1
                linhas.insert(
                    j,
                    f'    <string name="{nome}">{valor}</string>\n',
                )
                break
        else:
            print(f"Ancora de texto nao achada em {caminho}")
            sys.exit(1)
        texto = "".join(linhas)
    p.write_text(texto, encoding="utf-8")

# 9) Documento da fatia.
criar(
    "docs/architecture/INKVERSE-CONTAINER-ABAS-351.md",
    """# Container por aba e vidro fosco (351)

"Proximo" dele de 2027-01-02 07:27,
continuando a fila registrada do AniZen
(339): personalizacao, estilos de
container por aba e vidro fosco nas
barras. Cor pela capa continua fora:
identidade roxo/ciano e preto absoluto
mandam.

AniZen conferido no repositorio
(github.com/salmanbappi/AniZen, LICENSE
Apache 2.0, adaptar com credito): la o
container e o interruptor "Tachi Style"
em Aparencia - desligado, as secoes
viram cartao arredondado de 16dp em
surfaceContainerLow com titulo em caixa
alta na cor primaria; ligado, lista
simples e plana. Vale em Mais,
Configuracoes, Atualizacoes, Historico,
Biblioteca e Navegar.

Aqui nao existia esse estilo: a Mais ja
tinha cartao neon no layout principal
(185) e as outras abas nao tinham
escolha. Entrou por aba: Inicio, Minha
lista, Atualizacoes, Historico, Navegar
e Mais escolhem Padrao, Container ou
Simples em Configuracoes -> Aparencia ->
Exibicao, tocando no estilo pra trocar.
Padrao e exatamente o visual de antes.
Container poe a aba num painel
arredondado com borda roxo/ciano e, na
Mais, itens em cartao em qualquer
layout. Simples tira o painel e, na
Mais, volta pra lista plana.

Vidro fosco nas barras, desligado por
padrao: barra de baixo e lateral do
tablet translucidas com brilho de vidro,
icone e rotulo nitidos. Limite honesto:
sem biblioteca de desfoque de fundo, o
que passa atras nao desfoca de verdade.
Preto absoluto e paleta de cada layout
continuam valendo.

Fila do AniZen que ainda falta:
estatisticas de habito, exportar
diagnostico e distribuicao de notas.
Fora: cor pela capa, assistente de IA,
sincronizacao retirada por ele e Discord
sem conta no app.
""",
    "Container por aba e vidro fosco (351)",
)

# 10) CHANGELOG e NOVIDADES.
texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 351\n" not in texto:
    changelog.write_text(
        texto.rstrip()
        + "\n\n## INKVERSE pacote 351\n"
        + "- Personalizacao: estilos de container\n"
        + "  por aba e vidro fosco nas barras,\n"
        + "  proximo dele de 2027-01-02\n"
        + "  continuando a fila registrada do\n"
        + "  AniZen (339). AniZen conferido\n"
        + "  (Apache 2.0, credito): container em\n"
        + "  cartao arredondado surfaceContainerLow\n"
        + "  contra lista simples plana, nas telas\n"
        + "  principais. Aqui cada aba escolhe\n"
        + "  Padrao, Container ou Simples em\n"
        + "  Aparencia -> Exibicao, com Padrao\n"
        + "  exatamente igual ao visual de antes;\n"
        + "  Container poe painel arredondado com\n"
        + "  borda roxo/ciano e cartao na Mais em\n"
        + "  qualquer layout, Simples volta pra\n"
        + "  lista plana. Vidro fosco desligado por\n"
        + "  padrao: barra de baixo e lateral do\n"
        + "  tablet translucidas com brilho, sem\n"
        + "  desfoque de fundo de verdade. Preto\n"
        + "  absoluto e paleta de cada layout\n"
        + "  continuam valendo. Textos novos nos\n"
        + "  tres idiomas.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Agora cada aba pode ter o seu estilo"
if guarda not in texto:
    item = (
        "- " + guarda + " em Configurações, "
        "Aparência, Exibição: toque no estilo de "
        "cada aba pra deixar no padrão de hoje, "
        "em container com painel arredondado e "
        "itens em cartão, ou simples, em lista "
        "plana sem cartão. E o vidro fosco nas "
        "barras, desligado por padrão, deixa a "
        "barra de baixo translúcida com brilho "
        "de vidro. Quem não mexer continua com "
        "o visual do mesmo jeito de antes.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Each tab can now have its own style" not in texto:
    item = (
        "- Each tab can now have its own style in "
        "Settings, Appearance, Display: tap each "
        "tab's style to keep today's look, use a "
        "container with a rounded panel and card "
        "items, or go simple with a flat list and "
        "no cards. Frosted glass bars, off by "
        "default, make the bottom bar translucent "
        "with a glass shine. If you change "
        "nothing, everything looks exactly as "
        "before.\n"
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

print("Pacote 351 aplicado.")
