#!/usr/bin/env python3
# INKVERSE pacote 288: primeira fatia do
# editotsu, link que o Jefferson mandou em
# 2027-01-01, conferido contra o app atual.
# Editotsu: fork do Dantotsu, anime/manga/
# novel com AniList e MyAnimeList, extensoes,
# downloads, calendario, widgets e temas.
# Licenca Unabandon Public License, baseada
# na GPLv3: codigo dele nao entra, so
# comportamento com codigo proprio.
# Quase tudo ja existe: layouts do app,
# Inicio configuravel, menu inferior
# personalizavel, player MPV com legenda
# estilizada e pular abertura, trackers,
# calendario, widgets e temas.
# O que faltava e entra, ideia dele (forma
# da capa escolhivel): Configuracoes ->
# Aparencia -> Layout do app ganha Forma da
# capa (do layout, reta, suave, redonda),
# valendo na hora em manga e anime, porque
# o canto da capa e um so no app inteiro.
# Padrao continua o canto de cada layout.
# Sobre o 287, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — editotsu conferido, forma da
# capa (pacote 288)

Link que o Jefferson mandou em 2027-01-01:
github.com/patrykjaki/editotsu. Clone raso
conferido e apagado; nada subiu inteiro e
nenhum codigo foi copiado.

## O que ele e, e a licenca

- Editotsu: fork do Dantotsu. Anime, manga
  e novels por extensoes, AniList e
  MyAnimeList atualizados enquanto le e
  assiste, downloads, calendario, widgets
  e temas, sem conteudo embutido.
- O que ele acrescenta ao Dantotsu:
  personalizacao (barra de navegacao,
  fileiras e banner do Inicio, forma das
  capas, botoes do player), telas em
  Material 3 Expressive, player proprio em
  mpv com legenda estilizada, upscaling e
  botao de pular abertura, musicas de
  abertura/encerramento pra tocar,
  favoritar e baixar, listas sincronizadas
  entre AniList e MyAnimeList com modo
  Rescue quando o AniList cai, e extensoes
  Cloudstream ao lado das Aniyomi.
- Licenca Unabandon Public License (UPL),
  baseada na GPLv3: codigo dele nao entra
  no INKVERSE. So comportamento de
  referencia, com codigo proprio, igual
  Animiru, Project Nox, Yugen e Zangetsu.

## O que ja existia (nao refeito)

- Seis layouts do app mudando a estrutura
  das telas (74/75/156/175), Inicio
  configuravel com fileiras e banner
  (232/248), menu inferior personalizavel
  (236), densidade e tamanho de texto com
  previa (234) e preto absoluto em
  qualquer layout (239).
- Player MPV com legenda estilizada e
  previa ao vivo (27/37/280), pular
  abertura/encerramento inteligente e
  offline (279), Anime4K (66) e botoes
  grandes do player.
- Trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl e MangaBaka, com
  progresso que nunca anda pra tras (277).
- Fontes/lojas cadastradas pelo usuario,
  buscas, biblioteca, historico, downloads,
  calendario, widgets e atualizacao
  propria pelo GitHub Releases.

## O que faltava e entrou

- Forma da capa escolhivel (editotsu): o
  canto da capa vinha fixo de cada layout,
  sem escolha. Agora Configuracoes ->
  Aparencia -> Layout do app tem Forma da
  capa: Do layout (padrao, como sempre
  foi), Reta, Suave ou Redonda. Vale na
  hora, sem reiniciar, em manga e anime,
  porque todas as capas leem o mesmo canto
  (biblioteca, Navegar, busca, historico,
  Inicio e detalhes dos dois lados). A
  previa de cada layout no seletor continua
  mostrando o canto proprio daquele layout.

## Fila do editotsu

1. Musicas de abertura/encerramento nos
   detalhes do anime (tocar, favoritar,
   baixar): a API publica conhecida esta
   marcada como depreciada, entao so com
   fonte de dados estavel conferida.
2. Modo Rescue: tracker fora do ar nao
   perde a sincronizacao, guarda e envia
   quando voltar (casa com a conta).
3. Sincronizar listas entre AniList e
   MyAnimeList pra quem usa os dois.
4. Botoes do player escolhiveis (mostrar/
   esconder), sem tirar funcao de ninguem.
5. Extensoes Cloudstream como
   compatibilidade generica, junto da fila
   de plugins do Zangetsu (278).

## O que nao cabe ou esta adiado

- Marca, nome e visual dele: identidade
  do INKVERSE fica.
- Fonte embutida ou scraping especifico:
  fonte aqui e cadastrada pelo usuario.
- Cor dinamica seguindo a capa: briga com
  a identidade roxo/ciano e o preto
  absoluto; so como opcao se ele pedir.
"""

CHANGELOG = """
## INKVERSE pacote 288
- Primeira fatia do editotsu (link dele de
  2027-01-01; fork do Dantotsu, licenca UPL
  baseada na GPLv3: so comportamento,
  codigo proprio). Quase tudo ja existia:
  layouts, Inicio e menu configuraveis,
  player MPV com legenda e pular abertura,
  trackers, calendario e widgets. Entra a
  forma da capa escolhivel: Configuracoes
  -> Aparencia -> Layout do app ganha Forma
  da capa (do layout, reta, suave, redonda),
  valendo na hora em manga e anime pelo
  canto unico das capas; padrao continua o
  canto de cada layout e a previa do
  seletor mostra o canto proprio dele.
  Fila do editotsu no doc.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 287" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 287 ainda nao aplicado; abortando sem escrever.")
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


# 1) Enum da forma da capa, arquivo com o nome
# da classe.
gravar(
    "app/src/main/java/eu/kanade/domain/ui/model/FormaCapa.kt",
    """package eu.kanade.domain.ui.model

// INKVERSE pacote 288 (editotsu): forma da
// capa escolhida em Configuracoes ->
// Aparencia. PADRAO mantem o canto de cada
// layout, como sempre foi; as outras valem
// por cima em manga e anime. Os nomes da
// tela ficam nos recursos de idioma.
enum class FormaCapa {
    PADRAO,
    RETA,
    SUAVE,
    REDONDA,
}
""",
)

# 2) Preferencia, padrao do layout.
PREFS = "app/src/main/java/eu/kanade/domain/ui/UiPreferences.kt"
trocar(
    PREFS,
    "import eu.kanade.domain.ui.model.AppTheme\n",
    "import eu.kanade.domain.ui.model.AppTheme\n"
    "import eu.kanade.domain.ui.model.FormaCapa\n",
    "import eu.kanade.domain.ui.model.FormaCapa",
)
trocar(
    PREFS,
    """    val appLayout: Preference<AppLayout> = preferenceStore.getEnum(
        "pref_app_layout",
        AppLayout.INKVERSE,
    )
""",
    """    val appLayout: Preference<AppLayout> = preferenceStore.getEnum(
        "pref_app_layout",
        AppLayout.INKVERSE,
    )

    // INKVERSE pacote 288 (editotsu): forma da
    // capa por cima do layout; PADRAO mantem o
    // canto de cada layout.
    val formaCapa: Preference<FormaCapa> = preferenceStore.getEnum(
        "pref_forma_capa",
        FormaCapa.PADRAO,
    )
""",
    '"pref_forma_capa"',
)

# 3) Canto unico: a escolha vale por cima do
# layout em toda capa que le cantoCapa.
TOKENS = (
    "app/src/main/java/eu/kanade/presentation/"
    "theme/AppLayoutTokens.kt"
)
trocar(
    TOKENS,
    "import androidx.compose.runtime.compositionLocalOf\n",
    "import androidx.compose.runtime.Composable\n"
    "import androidx.compose.runtime.compositionLocalOf\n",
    "import androidx.compose.runtime.Composable",
)
trocar(
    TOKENS,
    "import eu.kanade.domain.ui.model.AppLayout\n",
    "import eu.kanade.domain.ui.model.AppLayout\n"
    "import eu.kanade.domain.ui.model.FormaCapa\n",
    "import eu.kanade.domain.ui.model.FormaCapa",
)
trocar(
    TOKENS,
    "val LocalAppLayout = compositionLocalOf { AppLayout.INKVERSE }\n",
    "val LocalAppLayout = compositionLocalOf { AppLayout.INKVERSE }\n"
    "\n"
    "// INKVERSE pacote 288 (editotsu): forma da\n"
    "// capa escolhida, disponivel pra qualquer\n"
    "// tela sem passar parametro. Quem fornece\n"
    "// e o TachiyomiTheme, lendo a preferencia.\n"
    "val LocalFormaCapa = compositionLocalOf { FormaCapa.PADRAO }\n",
    "val LocalFormaCapa",
)
trocar(
    TOKENS,
    """// Cantos de cada layout. As cores continuam vindo do tema de cor
// escolhido (pacote 72) onde o layout nao define as dele.
val AppLayout.cantoCapa: Dp
    get() = when (this) {
""",
    """// Cantos de cada layout. As cores continuam vindo do tema de cor
// escolhido (pacote 72) onde o layout nao define as dele.
// INKVERSE pacote 288 (editotsu): a forma da
// capa escolhida vale por cima do layout em
// toda capa; PADRAO mantem o canto do layout.
val FormaCapa.cantoFixo: Dp?
    get() = when (this) {
        FormaCapa.PADRAO -> null
        FormaCapa.RETA -> 0.dp
        FormaCapa.SUAVE -> 6.dp
        FormaCapa.REDONDA -> 20.dp
    }

val AppLayout.cantoCapa: Dp
    @Composable
    get() = LocalFormaCapa.current.cantoFixo ?: cantoDoLayout

val AppLayout.cantoDoLayout: Dp
    get() = when (this) {
""",
    "val AppLayout.cantoDoLayout",
)

# 4) Tema fornece a escolha, reativa igual ao
# layout: trocar muda na hora.
TEMA = "app/src/main/java/eu/kanade/presentation/theme/TachiyomiTheme.kt"
trocar(
    TEMA,
    "    val appLayout by uiPreferences.appLayout.collectAsState()\n",
    "    val appLayout by uiPreferences.appLayout.collectAsState()\n"
    "    // INKVERSE pacote 288 (editotsu): forma da\n"
    "    // capa reativa, igual ao layout.\n"
    "    val formaCapa by uiPreferences.formaCapa.collectAsState()\n",
    "val formaCapa by uiPreferences.formaCapa",
)
trocar(
    TEMA,
    "            CompositionLocalProvider(LocalAppLayout provides appLayout) {\n",
    "            CompositionLocalProvider(\n"
    "                LocalAppLayout provides appLayout,\n"
    "                LocalFormaCapa provides formaCapa,\n"
    "            ) {\n",
    "LocalFormaCapa provides formaCapa",
)

# 5) Previa do seletor de layout mostra o
# canto proprio de cada layout, nao a escolha.
WIDGET = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/widget/AppLayoutPreferenceWidget.kt"
)
trocar(
    WIDGET,
    "import eu.kanade.presentation.theme.cantoCapa\n",
    "import eu.kanade.presentation.theme.cantoDoLayout\n",
    "import eu.kanade.presentation.theme.cantoDoLayout",
)
texto = ler(WIDGET)
if "layout.cantoCapa" in texto:
    gravar(WIDGET, texto.replace("layout.cantoCapa", "layout.cantoDoLayout"))

# 6) Opcao na tela de Aparencia, no grupo do
# layout do app.
TELA = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsAppearanceScreen.kt"
)
trocar(
    TELA,
    "import eu.kanade.domain.ui.model.TabletUiMode\n",
    "import eu.kanade.domain.ui.model.FormaCapa\n"
    "import eu.kanade.domain.ui.model.TabletUiMode\n",
    "import eu.kanade.domain.ui.model.FormaCapa",
)
trocar(
    TELA,
    """                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(MR.strings.ink_estilo_das_telas),
                ) {
                    AppLayoutPreferenceWidget(
                        value = appLayout,
                        onItemClick = { appLayoutPref.set(it) },
                    )
                },
""",
    """                Preference.PreferenceItem.CustomPreference(
                    title = stringResource(MR.strings.ink_estilo_das_telas),
                ) {
                    AppLayoutPreferenceWidget(
                        value = appLayout,
                        onItemClick = { appLayoutPref.set(it) },
                    )
                },
                // INKVERSE pacote 288 (editotsu):
                // forma da capa por cima do layout.
                Preference.PreferenceItem.ListPreference(
                    preference = uiPreferences.formaCapa,
                    entries = mapOf(
                        FormaCapa.PADRAO to stringResource(
                            MR.strings.ink_forma_capa_padrao,
                        ),
                        FormaCapa.RETA to stringResource(
                            MR.strings.ink_forma_capa_reta,
                        ),
                        FormaCapa.SUAVE to stringResource(
                            MR.strings.ink_forma_capa_suave,
                        ),
                        FormaCapa.REDONDA to stringResource(
                            MR.strings.ink_forma_capa_redonda,
                        ),
                    ),
                    title = stringResource(MR.strings.ink_forma_da_capa),
                ),
""",
    "MR.strings.ink_forma_da_capa",
)

# 7) Textos novos nos tres idiomas.
trocar(
    "i18n/src/commonMain/moko-resources/base/strings.xml",
    '    <string name="ink_estilo_das_telas">Screen style</string>\n',
    '    <string name="ink_estilo_das_telas">Screen style</string>\n'
    '    <string name="ink_forma_da_capa">Cover shape</string>\n'
    '    <string name="ink_forma_capa_padrao">From the layout</string>\n'
    '    <string name="ink_forma_capa_reta">Square</string>\n'
    '    <string name="ink_forma_capa_suave">Soft</string>\n'
    '    <string name="ink_forma_capa_redonda">Round</string>\n',
    'name="ink_forma_da_capa"',
)
for idioma in ("pt-rBR", "pt"):
    trocar(
        "i18n/src/commonMain/moko-resources/" + idioma + "/strings.xml",
        '    <string name="ink_estilo_das_telas">Estilo das telas</string>\n',
        '    <string name="ink_estilo_das_telas">Estilo das telas</string>\n'
        '    <string name="ink_forma_da_capa">Forma da capa</string>\n'
        '    <string name="ink_forma_capa_padrao">Do layout</string>\n'
        '    <string name="ink_forma_capa_reta">Reta</string>\n'
        '    <string name="ink_forma_capa_suave">Suave</string>\n'
        '    <string name="ink_forma_capa_redonda">Redonda</string>\n',
        'name="ink_forma_da_capa"',
    )

# 8) Doc, CHANGELOG e NOVIDADES pt+en com
# guarda (nunca ancorar no topo mutavel: a
# guarda e a frase, a troca e na secao).
gravar(
    "docs/architecture/INKVERSE-EDITOTSU-FORMA-CAPA-288.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 288" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "escolher a forma da" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Agora da pra escolher a forma da\n"
        "  capa em Configuracoes, Aparencia:\n"
        "  do layout, reta, suave ou redonda.\n"
        "  Vale na hora, em mangas e animes.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- You can now choose the cover shape\n"
        "  in Settings, Appearance: from the\n"
        "  layout, square, soft or round. It\n"
        "  applies right away, for manga and\n"
        "  anime.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 288 aplicado.")
