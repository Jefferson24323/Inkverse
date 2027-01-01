#!/usr/bin/env python3
# INKVERSE pacote 280: primeira fatia dos zips
# OtakuWorld, NHApp e AniHyou que o Jefferson
# mandou em 2027-01-01, conferidos contra o
# app atual.
# OtakuWorld: manga, anime e novel num app so
# (Mihon/Aniyomi/LNReader), licenca Apache
# 2.0 - adaptar com credito, codigo proprio.
# AniHyou: cliente AniList, licenca GPLv3 - so
# comportamento, codigo proprio. NHApp:
# cliente de um site adulto especifico, sem
# arquivo de licenca - so comportamento, e a
# fonte embutida dele nao cabe aqui.
# Quase tudo ja existe: fontes cadastradas,
# buscas, biblioteca com rolagem rapida,
# historico, downloads, trackers, calendario,
# conta Supabase e legenda com tamanho, cor,
# borda, fundo, fonte e posicao.
# O que faltava e entra, ideia do OtakuWorld
# (estilo da legenda com previa ao vivo):
# Configuracoes -> Player mostra uma previa da
# legenda que muda na hora ao trocar tamanho,
# cor, borda, fundo, fonte e posicao, usando
# as mesmas instancias de preferencia das
# opcoes (sem isso a previa nao acompanhava).
# Sobre o 279, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — OtakuWorld, NHApp e AniHyou
# conferidos, previa da legenda (pacote 280)

Zips que o Jefferson mandou em 2027-01-01:
OtakuWorld-develop_11_9yli.zip,
NHApp-master.zip e
AniHyou-android-master_12_r628.zip, copias
datadas em repo-zip. Nenhum zip subiu inteiro
e nenhum codigo foi copiado.

## O que cada um e, e a licenca

- OtakuWorld: familia de apps (MangaWorld,
  AnimeWorld, NovelWorld e TV) pra ler manga,
  assistir anime e ler novel, com extensoes
  Mihon/Aniyomi/LNReader, sincronizacao pelo
  Supabase do proprio usuario e sem conteudo
  embutido. Licenca Apache 2.0: adaptar com
  credito; aqui a ideia entrou com codigo
  proprio.
- AniHyou: cliente nao oficial do AniList
  (listas, calendario de lancamentos,
  notificacoes, atividades, resenhas, forum,
  personagens, equipe e estudio). Licenca
  GPLv3: so comportamento de referencia,
  codigo proprio.
- NHApp: cliente Android (React Native) de
  um site adulto especifico, com favoritos,
  historico, downloads, tags e comentarios.
  Sem arquivo de licenca no zip: so
  comportamento de referencia, e a fonte
  embutida dele nao cabe no INKVERSE (fonte
  aqui e cadastrada pelo usuario).

## O que ja existia (nao refeito)

- Fontes/lojas cadastradas pelo usuario nos
  dois lados, busca global e busca unica,
  biblioteca com rolagem rapida por arrastar,
  historico, downloads, categorias, listas,
  notas por titulo, biometria, widget,
  calendario, estatisticas e atualizacao
  propria pelo GitHub Releases.
- Trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl e MangaBaka, elenco
  e personagens, trailer e temporada.
- Conta Supabase com login (261/268/273); a
  sincronizacao em si e a proxima etapa da
  conta, nao uma fatia de referencia.
- Legenda com tamanho, atraso, cor, borda,
  fundo, fonte, posicao e idioma (27/37),
  legenda da internet com chave dele (172) e
  palavras bloqueadas/permitidas.

## O que faltava e entrou

- Previa ao vivo da legenda (OtakuWorld):
  as opcoes de legenda nao mostravam o
  resultado; era trocar, abrir um episodio e
  conferir. Agora Configuracoes -> Player,
  no grupo Legendas e audio, mostra uma
  previa sobre fundo escuro que acompanha na
  hora tamanho, cor, borda, fundo, fonte e
  posicao, com as mesmas cores que o player
  manda pro MPV. As opcoes e a previa leem
  as mesmas instancias de preferencia, entao
  trocar uma opcao atualiza a previa sem
  sair da tela. Nada muda no player: e so a
  tela de configuracoes mostrando o que ja
  valia.

## Fila das tres referencias

1. Erros da atualizacao de biblioteca numa
   tela com tentar de novo e compartilhar, e
   escolher fontes que a atualizacao pula
   (OtakuWorld).
2. Resumo do dia: o que leu/assistiu ontem,
   com grafico por hora (OtakuWorld; a
   retrospectiva do ano ja existe).
3. Dicionario pessoal de termos, com atalho
   pra adicionar lendo (OtakuWorld).
4. Compartilhar titulo por QR code com
   cartao, e abrir link compartilhado no app
   (OtakuWorld).
5. Busca na biblioteca tambem na descricao
   e nas notas, e letra grande ao arrastar a
   rolagem rapida (OtakuWorld/NHApp).
6. Acoes rapidas num botao so: atualizar,
   busca global, listas, notificacoes
   (OtakuWorld).
7. Notificacoes e atividades do AniList
   dentro do app, pra quem ligou o tracker
   (AniHyou).
8. Linha do tempo de notificacoes com
   baralho de colocar em dia (OtakuWorld).
9. Protetor de tela com capas e entrar com
   as credenciais do sistema (OtakuWorld).
10. Novel com leitor de texto e plugins
    genericos estilo LNReader/CloudStream:
    fatia grande, junto das filas do Yugen
    (277) e do Zangetsu (278), sem duplicar.

## O que nao cabe ou esta adiado

- Fonte adulta embutida e comentarios do
  site (NHApp): fonte no INKVERSE e
  cadastrada pelo usuario, sem scraping
  especifico embutido.
- Android TV (OtakuWorld): item 53, adiado
  por ele em 2026-12-30.
- Cor dinamica seguindo a capa
  (OtakuWorld): briga com a identidade
  roxo/ciano e o preto absoluto; so como
  opcao se ele pedir.
- IA no aparelho pra resumo/notas e
  telemetria (OtakuWorld): Inkverse AI e a
  Etapa 3, atras da conta; telemetria do
  Mihon continua desligada.
- Forum e resenhas do AniList (AniHyou):
  comunidade e a Etapa 4, atras da conta;
  nao entra como tela solta agora.
"""

CHANGELOG = """
## INKVERSE pacote 280
- Primeira fatia dos zips OtakuWorld (Apache
  2.0), NHApp (sem licenca) e AniHyou (GPLv3)
  conferidos contra o app: quase tudo ja
  existia; fonte embutida, TV e cor dinamica
  ficam fora/adiados. Entra a ideia da previa
  ao vivo da legenda do OtakuWorld, com
  codigo proprio: Configuracoes -> Player
  mostra a legenda sobre fundo escuro mudando
  na hora com tamanho, cor, borda, fundo,
  fonte e posicao, lendo as mesmas
  instancias de preferencia das opcoes.
  Fila das tres referencias no doc.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 279" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 279 ainda nao aplicado; abortando sem escrever.")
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


TELA = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)

# 1) Imports da previa, na ordem da casa. Cada
# guarda e o proprio import, que so esta
# edicao escreve neste arquivo.
trocar(
    TELA,
    "import androidx.compose.foundation.layout.Column\n",
    "import androidx.compose.foundation.background\n"
    "import androidx.compose.foundation.layout.Box\n"
    "import androidx.compose.foundation.layout.Column\n",
    "import androidx.compose.foundation.background",
)
trocar(
    TELA,
    "import androidx.compose.foundation.layout.heightIn\n",
    "import androidx.compose.foundation.layout.heightIn\n"
    "import androidx.compose.foundation.layout.padding\n",
    "import androidx.compose.foundation.layout.padding",
)
trocar(
    TELA,
    "import androidx.compose.foundation.rememberScrollState\n",
    "import androidx.compose.foundation.rememberScrollState\n"
    "import androidx.compose.foundation.shape.RoundedCornerShape\n",
    "import androidx.compose.foundation.shape.RoundedCornerShape",
)
trocar(
    TELA,
    "import androidx.compose.ui.Modifier\n",
    "import androidx.compose.ui.Alignment\n"
    "import androidx.compose.ui.Modifier\n"
    "import androidx.compose.ui.draw.clip\n"
    "import androidx.compose.ui.graphics.Color\n"
    "import androidx.compose.ui.graphics.Shadow\n",
    "import androidx.compose.ui.graphics.Shadow",
)
trocar(
    TELA,
    "import androidx.compose.ui.text.input.PasswordVisualTransformation\n",
    "import androidx.compose.ui.text.TextStyle\n"
    "import androidx.compose.ui.text.font.FontFamily\n"
    "import androidx.compose.ui.text.input.PasswordVisualTransformation\n"
    "import androidx.compose.ui.text.style.TextAlign\n",
    "import androidx.compose.ui.text.style.TextAlign",
)
trocar(
    TELA,
    "import androidx.compose.ui.unit.dp\n",
    "import androidx.compose.ui.unit.dp\n"
    "import androidx.compose.ui.unit.sp\n",
    "import androidx.compose.ui.unit.sp",
)
trocar(
    TELA,
    "import tachiyomi.presentation.core.i18n.stringResource\n",
    "import tachiyomi.presentation.core.i18n.stringResource\n"
    "import tachiyomi.presentation.core.util.collectAsState\n",
    "import tachiyomi.presentation.core.util.collectAsState",
)

# 2) Mesmas instancias de preferencia pras
# opcoes e pra previa: cada PreferenciaLocal
# tem fluxo proprio, entao instancia separada
# nao acompanharia a troca na tela.
trocar(
    TELA,
    "        return listOf(\n",
    "        // INKVERSE pacote 280: mesmas instancias\n"
    "        // pras opcoes de legenda e pra previa ao\n"
    "        // vivo, pra previa acompanhar a troca.\n"
    "        val prefTamanhoLegenda =\n"
    "            PlayerPreferencias.prefTamanhoLegenda(context)\n"
    "        val prefCorLegenda =\n"
    "            PlayerPreferencias.prefCorLegenda(context)\n"
    "        val prefBordaLegenda =\n"
    "            PlayerPreferencias.prefBordaLegenda(context)\n"
    "        val prefFundoLegenda =\n"
    "            PlayerPreferencias.prefFundoLegenda(context)\n"
    "        val prefFonteLegenda =\n"
    "            PlayerPreferencias.prefFonteLegenda(context)\n"
    "        val prefPosicaoLegenda =\n"
    "            PlayerPreferencias.prefPosicaoLegenda(context)\n"
    "        val tamanhoLegenda by prefTamanhoLegenda.collectAsState()\n"
    "        val corLegenda by prefCorLegenda.collectAsState()\n"
    "        val bordaLegenda by prefBordaLegenda.collectAsState()\n"
    "        val fundoLegenda by prefFundoLegenda.collectAsState()\n"
    "        val fonteLegenda by prefFonteLegenda.collectAsState()\n"
    "        val posicaoLegenda by prefPosicaoLegenda.collectAsState()\n"
    "        return listOf(\n",
    "val tamanhoLegenda by prefTamanhoLegenda",
)

# 3) Opcoes passam a usar as instancias
# compartilhadas. Guarda de cada uma e o uso
# novo, que so esta edicao escreve.
for nome in (
    "Tamanho",
    "Cor",
    "Borda",
    "Fundo",
    "Fonte",
    "Posicao",
):
    trocar(
        TELA,
        "preference = PlayerPreferencias.pref"
        + nome
        + "Legenda(context),",
        "preference = pref" + nome + "Legenda,",
        "preference = pref" + nome + "Legenda,",
    )

# 4) Previa como primeiro item do grupo
# Legendas e audio. Ancora inclui o titulo do
# grupo e a primeira opcao; guarda e o
# argumento que so esta chamada escreve.
trocar(
    TELA,
    "                title = stringResource(MR.strings.ink_legendas_e_audio),\n"
    "                preferenceItems = listOf(\n",
    "                title = stringResource(MR.strings.ink_legendas_e_audio),\n"
    "                preferenceItems = listOf(\n"
    "                    Preference.PreferenceItem.CustomPreference(\n"
    "                        title = stringResource(\n"
    "                            MR.strings.ink_previa_legenda,\n"
    "                        ),\n"
    "                    ) {\n"
    "                        PreviaLegenda(\n"
    "                            tamanhoPercento = tamanhoLegenda,\n"
    "                            cor = corLegenda,\n"
    "                            borda = bordaLegenda,\n"
    "                            fundo = fundoLegenda,\n"
    "                            fonte = fonteLegenda,\n"
    "                            posicao = posicaoLegenda,\n"
    "                        )\n"
    "                    },\n",
    "tamanhoPercento = tamanhoLegenda",
)

# 5) A previa em si, antes do editor do
# OpenSubtitles, com a anotacao junto da
# declaracao (licao do 190). Cores iguais as
# que o player manda pro MPV.
trocar(
    TELA,
    "// INKVERSE pacote 172 (item 15 do PDF): chave do\n",
    "// INKVERSE pacote 280: previa ao vivo da legenda\n"
    "// (ideia do OtakuWorld, codigo proprio). Mostra o\n"
    "// resultado das opcoes de tamanho, cor, borda,\n"
    "// fundo, fonte e posicao sobre fundo escuro,\n"
    "// mudando na hora ao trocar uma opcao.\n"
    "@Composable\n"
    "private fun PreviaLegenda(\n"
    "    tamanhoPercento: Int,\n"
    "    cor: String,\n"
    "    borda: String,\n"
    "    fundo: String,\n"
    "    fonte: String,\n"
    "    posicao: Int,\n"
    ") {\n"
    "    val corTexto = when (cor) {\n"
    "        \"amarelo\" -> Color(0xFFFFFF00)\n"
    "        \"ciano\" -> Color(0xFF00E5FF)\n"
    "        \"verde\" -> Color(0xFF69F0AE)\n"
    "        \"rosa\" -> Color(0xFFFF80AB)\n"
    "        else -> Color.White\n"
    "    }\n"
    "    val familia = when (fonte) {\n"
    "        \"serif\" -> FontFamily.Serif\n"
    "        \"mono\" -> FontFamily.Monospace\n"
    "        else -> FontFamily.SansSerif\n"
    "    }\n"
    "    val sombra = when (borda) {\n"
    "        \"sem\" -> null\n"
    "        \"fina\" -> Shadow(Color.Black, blurRadius = 2f)\n"
    "        \"grossa\" -> Shadow(Color.Black, blurRadius = 10f)\n"
    "        else -> Shadow(Color.Black, blurRadius = 5f)\n"
    "    }\n"
    "    // Posicao 100 e embaixo, 80 e perto do meio:\n"
    "    // quanto menor, mais respiro embaixo.\n"
    "    val respiroBaixo = ((100 - posicao) * 3).dp + 10.dp\n"
    "    Box(\n"
    "        modifier = Modifier\n"
    "            .fillMaxWidth()\n"
    "            .heightIn(min = 150.dp)\n"
    "            .clip(RoundedCornerShape(12.dp))\n"
    "            .background(Color(0xFF101018))\n"
    "            .padding(horizontal = 16.dp),\n"
    "        contentAlignment = Alignment.BottomCenter,\n"
    "    ) {\n"
    "        Text(\n"
    "            text = stringResource(\n"
    "                MR.strings.ink_previa_legenda_texto,\n"
    "            ),\n"
    "            color = corTexto,\n"
    "            fontSize = (18 * tamanhoPercento / 100).sp,\n"
    "            fontFamily = familia,\n"
    "            textAlign = TextAlign.Center,\n"
    "            style = TextStyle(shadow = sombra),\n"
    "            modifier = Modifier\n"
    "                .padding(bottom = respiroBaixo)\n"
    "                .then(\n"
    "                    if (fundo == \"fundo\") {\n"
    "                        Modifier\n"
    "                            .clip(RoundedCornerShape(6.dp))\n"
    "                            .background(\n"
    "                                Color.Black.copy(alpha = 0.6f),\n"
    "                            )\n"
    "                            .padding(\n"
    "                                horizontal = 10.dp,\n"
    "                                vertical = 4.dp,\n"
    "                            )\n"
    "                    } else {\n"
    "                        Modifier\n"
    "                    },\n"
    "                ),\n"
    "        )\n"
    "    }\n"
    "}\n"
    "\n"
    "// INKVERSE pacote 172 (item 15 do PDF): chave do\n",
    "fun PreviaLegenda(",
)

# 6) Textos novos nos tres idiomas, depois do
# titulo do grupo. Guarda e o nome novo, que
# so esta edicao escreve em cada arquivo.
for caminho, ancora, novos in (
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '    <string name="ink_legendas_e_audio">'
        "Subtitles and audio</string>\n",
        '    <string name="ink_previa_legenda">'
        "Subtitle preview</string>\n"
        '    <string name="ink_previa_legenda_texto">'
        "This is how your subtitle will look</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '    <string name="ink_legendas_e_audio">'
        "Legendas e áudio</string>\n",
        '    <string name="ink_previa_legenda">'
        "Prévia da legenda</string>\n"
        '    <string name="ink_previa_legenda_texto">'
        "É assim que sua legenda vai ficar</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        '    <string name="ink_legendas_e_audio">'
        "Legendas e áudio</string>\n",
        '    <string name="ink_previa_legenda">'
        "Pré-visualização da legenda</string>\n"
        '    <string name="ink_previa_legenda_texto">'
        "É assim que a sua legenda vai ficar</string>\n",
    ),
):
    trocar(caminho, ancora, ancora + novos, "ink_previa_legenda")

# 7) Doc, CHANGELOG e NOVIDADES pt+en com
# guarda (nunca ancorar no topo mutavel).
gravar(
    "docs/architecture/"
    "INKVERSE-OTAKUWORLD-PREVIA-LEGENDA-280.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 280" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "previa ao vivo da" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Agora da pra ver a previa ao vivo da\n"
        "  legenda nas configuracoes do player:\n"
        "  trocou tamanho, cor, borda, fundo,\n"
        "  fonte ou posicao, a previa muda na\n"
        "  hora, sem precisar abrir um episodio.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- You can now see a live subtitle preview\n"
        "  in the player settings: change size,\n"
        "  color, border, background, font or\n"
        "  position and the preview updates right\n"
        "  away, no episode needed.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 280 aplicado.")
