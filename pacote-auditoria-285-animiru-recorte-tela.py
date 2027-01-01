#!/usr/bin/env python3
# INKVERSE pacote 285: primeira fatia do link
# do Animiru que o Jefferson mandou em
# 2027-01-01 (github.com/animiruorg/Animiru),
# conferido contra o app atual. Animiru ja e
# referencia dele desde 2026-12-27: fork do
# Mihon/Aniyomi, player MPV completo, fontes
# por repositorio cadastrado, trackers
# AniList/MyAnimeList/Kitsu/Shikimori/Simkl/
# Bangumi/Hikka, categorias, downloads e
# backup, sem conteudo embutido. Licenca
# GPLv3: codigo dele nao entra no INKVERSE,
# so comportamento com codigo proprio.
# Quase tudo ja existe: player MPV com play
# direto e folha HQ (259), pulo inteligente
# com tempos guardados (279), torrent (251,
# 272), Cast, legendas da internet (172),
# busca por voz (278), fontes e lojas
# cadastradas, Navegar de anime igual ao
# manga (275), busca global igual ao manga
# (276), biblioteca, historico, downloads,
# calendario, estatisticas, trackers dos
# dois lados e velocidade pra biblioteca
# grande (271).
# O que faltava e entra, ideia do Animiru
# (nao mostrar o video sobre o recorte da
# tela): opcao desligada por padrao em
# Configuracoes -> Player, grupo Tela. Ligada,
# a janela do player fica fora da area do
# recorte da camera (pode criar tarja preta);
# desligada, nada muda. Sobre o 284, sem
# desfazer pacote anterior. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Animiru conferido, evitar o
# recorte da tela (pacote 285)

Link que o Jefferson mandou em 2027-01-01:
github.com/animiruorg/Animiru. Animiru ja e
referencia dele desde 2026-12-27. Nada
subiu inteiro e nenhum codigo foi copiado.

## O que o repositorio e, e a licenca

- Animiru: fork do Mihon e do Aniyomi,
  player de video completo em MPV pra
  anime, donghua e series, fontes por
  repositorio cadastrado, trackers
  AniList/MyAnimeList/Kitsu/Shikimori/
  Simkl/Bangumi/Hikka, categorias, temas,
  downloads e backup local ou na nuvem do
  usuario. Sem conteudo embutido.
- Licenca GPLv3, conferida no LICENSE e no
  README: codigo dele nao entra no
  INKVERSE. So comportamento e layout de
  referencia, com codigo proprio, igual
  Project Nox, Yugen e Zangetsu.
- Novidades recentes dele: interface
  MPVStreamable pras extensoes, opcao de
  nao mostrar o video sobre os cantos/
  recorte da tela, calendario de exibicao,
  argumentos ffmpeg por faixa, modos de
  exibicao dos relacionados, gestos de
  zoom/pan/segurar pra acelerar, navegacao
  quadro a quadro e tamanho da miniatura
  do episodio.

## O que ja existia (nao refeito)

- Player MPV completo, play direto na maior
  qualidade com folha HQ (259), pulo
  inteligente com tempos guardados sem
  rede (279), torrent com cache pela
  memoria e envio limitado (251, 272),
  Cast, PiP, legendas da internet com
  chave dele (172) e previa da legenda
  (280).
- Fontes e lojas cadastradas pelo usuario,
  Navegar de anime igual ao manga (275),
  busca global igual ao manga (276),
  busca por voz (278), pesquisa
  atravessando filtros (263) e aviso de
  escondidas com Mostrar (250).
- Biblioteca com categorias, pastas, capa
  personalizada, selecao e migracao em
  lote, filtro por tracker vinculado
  (281), historico, downloads offline,
  calendario, estatisticas, widget de
  proximos episodios e atualizacao propria.
- Trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl e MangaBaka, com
  progresso nunca pra tras (277). Hikka e
  o unico tracker dele que falta aqui.
- Gestos de zoom e segurar pra acelerar ja
  existem; calendario de exibicao ja existe
  como Calendario.

## O que nao cabe ou esta adiado

- Marca dele, fonte embutida e scraping
  especifico: fora, como sempre.
- Backup na nuvem por servico de arquivo:
  item 48, adiado por ele em 2026-12-30. A
  conta Supabase e o caminho.
- Android TV: item 53, adiado por ele.

## O que entrou

Opcao "Evitar recorte da camera" em
Configuracoes -> Player, grupo Tela, perto
do video vertical e do PiP automatico.
Nasce desligada: desligada, o player abre
igual a antes, sem tocar na janela. Ligada,
a abertura do player pede pro Android
manter a janela fora da area do recorte da
camera (LAYOUT_IN_DISPLAY_CUTOUT_MODE_NEVER,
Android 9+), entao o video nao passa sobre
o recorte; em troca pode aparecer tarja
preta na borda do recorte. Vale na proxima
abertura do episodio, como as outras
opcoes de tela. Textos novos nos tres
idiomas. Sem migracao, sem apagar dado.

## Fila do Animiru pras proximas fatias

1. Tracker Hikka (login dele, vinculado na
   mao como os outros; nunca a biblioteca
   inteira).
2. Navegacao quadro a quadro no player
   pausado (avancar/voltar um quadro).
3. Tamanho da miniatura do episodio nos
   detalhes.
4. Modos de exibicao dos relacionados nos
   detalhes.
5. Interface MPVStreamable e argumentos
   ffmpeg por faixa: mexem no formato das
   extensoes, conferir contra as lojas
   reais dele antes de anunciar.
6. Pular faixa quebrada no download e nao
   comecar a tocar antes das faixas
   externas carregarem.
"""

CHANGELOG = """
## INKVERSE pacote 285
- Primeira fatia do link do Animiru
  conferido contra o app: fork do
  Mihon/Aniyomi, licenca GPLv3, so
  comportamento com codigo proprio. Quase
  tudo ja existia; nuvem e TV seguem
  adiados. Entra a opcao dele de nao
  mostrar o video sobre o recorte da
  tela: "Evitar recorte da camera" em
  Configuracoes -> Player, desligada por
  padrao; ligada, a janela do player fica
  fora da area do recorte (pode criar
  tarja preta).
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 284" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 284 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, guarda):
    texto = ler(caminho)
    if guarda in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica em " + caminho + ": " + antigo[:60])
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


PREFS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerPreferencias.kt"
)
PLAYER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerActivity.kt"
)
TELA = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)

# 1) Preferencia: campo, leitura, acesso direto
# e interruptor das Configuracoes.
trocar(
    PREFS,
    '    val videoVertical: String = "sem_cortar",\n)\n',
    '    val videoVertical: String = "sem_cortar",\n'
    "    // INKVERSE pacote 285: evitar o recorte da\n"
    "    // camera no player. Desligado (padrao), a\n"
    "    // janela abre igual a antes; ligado, o video\n"
    "    // nao passa sobre o recorte da tela.\n"
    "    val evitarRecorteTela: Boolean = false,\n"
    ")\n",
    "val evitarRecorteTela: Boolean = false,",
)
trocar(
    PREFS,
    '                ).takeIf { it in VIDEOS_VERTICAIS } ?: "sem_cortar",\n'
    "        )\n",
    '                ).takeIf { it in VIDEOS_VERTICAIS } ?: "sem_cortar",\n'
    "            evitarRecorteTela = guardado.getBoolean(\n"
    '                "evitar_recorte_tela",\n'
    "                false,\n"
    "            ),\n"
    "        )\n",
    "evitarRecorteTela = guardado.getBoolean(",
)
trocar(
    PREFS,
    "    fun pipAutomatico(context: Context): Boolean {\n"
    '        return prefs(context).getBoolean("pip_automatico", false)\n'
    "    }\n",
    "    fun pipAutomatico(context: Context): Boolean {\n"
    '        return prefs(context).getBoolean("pip_automatico", false)\n'
    "    }\n"
    "\n"
    "    // INKVERSE pacote 285: leitura direta pra\n"
    "    // abertura do player, igual a pipAutomatico.\n"
    "    fun evitarRecorteTela(context: Context): Boolean {\n"
    "        return prefs(context).getBoolean(\n"
    '            "evitar_recorte_tela",\n'
    "            false,\n"
    "        )\n"
    "    }\n",
    "fun evitarRecorteTela(context: Context): Boolean {",
)
trocar(
    PREFS,
    "    fun prefVideoVertical(context: Context): Preference<String> {\n"
    '        return prefTexto(context, "video_vertical", "sem_cortar")\n'
    "    }\n",
    "    fun prefVideoVertical(context: Context): Preference<String> {\n"
    '        return prefTexto(context, "video_vertical", "sem_cortar")\n'
    "    }\n"
    "\n"
    "    fun prefEvitarRecorteTela(\n"
    "        context: Context,\n"
    "    ): Preference<Boolean> {\n"
    "        return prefInterruptor(\n"
    "            context,\n"
    '            "evitar_recorte_tela",\n'
    "            false,\n"
    "        )\n"
    "    }\n",
    "fun prefEvitarRecorteTela(",
)

# 2) Player: import e janela fora do recorte,
# so com a opcao ligada.
trocar(
    PLAYER,
    "import android.os.Bundle\n",
    "import android.os.Build\n"
    "import android.os.Bundle\n",
    "import android.os.Build\n",
)
trocar(
    PLAYER,
    "        if (PlayerPreferencias.manterTelaLigada(this)) {\n"
    "            window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)\n"
    "        } else {\n"
    "            window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)\n"
    "        }\n",
    "        if (PlayerPreferencias.manterTelaLigada(this)) {\n"
    "            window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)\n"
    "        } else {\n"
    "            window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)\n"
    "        }\n"
    "        // INKVERSE pacote 285: com a opcao ligada, a\n"
    "        // janela fica fora da area do recorte da\n"
    "        // camera e o video nao passa sobre ele (pode\n"
    "        // criar tarja preta na borda). Desligada, nao\n"
    "        // mexe na janela: abertura igual a antes.\n"
    "        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P &&\n"
    "            PlayerPreferencias.evitarRecorteTela(this)\n"
    "        ) {\n"
    "            val atributos = window.attributes\n"
    "            atributos.layoutInDisplayCutoutMode =\n"
    "                WindowManager.LayoutParams\n"
    "                    .LAYOUT_IN_DISPLAY_CUTOUT_MODE_NEVER\n"
    "            window.attributes = atributos\n"
    "        }\n",
    "LAYOUT_IN_DISPLAY_CUTOUT_MODE_NEVER",
)

# 3) Configuracoes -> Player: interruptor no
# grupo Tela, antes do PiP automatico.
trocar(
    TELA,
    "                    Preference.PreferenceItem.SwitchPreference(\n"
    "                        preference = PlayerPreferencias.prefPipAutomatico(context),\n",
    "                    Preference.PreferenceItem.SwitchPreference(\n"
    "                        preference = PlayerPreferencias\n"
    "                            .prefEvitarRecorteTela(context),\n"
    "                        title = stringResource(\n"
    "                            MR.strings.ink_evitar_recorte_tela,\n"
    "                        ),\n"
    "                        subtitle = stringResource(\n"
    "                            MR.strings.ink_evitar_recorte_tela_sub,\n"
    "                        ),\n"
    "                    ),\n"
    "                    Preference.PreferenceItem.SwitchPreference(\n"
    "                        preference = PlayerPreferencias.prefPipAutomatico(context),\n",
    "prefEvitarRecorteTela(context)",
)

# 4) Textos novos nos tres idiomas, depois de
# ink_video_vertical_sub.
for caminho, titulo, resumo in (
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        "Avoid display cutout",
        "Keeps the video out of the camera cutout area; may add black bars",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        "Evitar recorte da câmera",
        "Não deixa o vídeo passar sobre o recorte da tela; pode criar tarja preta",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        "Evitar recorte da câmera",
        "Não deixa o vídeo passar sobre o recorte da tela; pode criar tarja preta",
    ),
):
    texto = ler(caminho)
    if 'name="ink_evitar_recorte_tela"' in texto:
        continue
    linhas = texto.splitlines(keepends=True)
    for indice, linha in enumerate(linhas):
        if 'name="ink_video_vertical_sub"' in linha:
            linhas.insert(
                indice + 1,
                '    <string name="ink_evitar_recorte_tela">'
                + titulo
                + "</string>\n"
                '    <string name="ink_evitar_recorte_tela_sub">'
                + resumo
                + "</string>\n",
            )
            break
    else:
        print("ink_video_vertical_sub nao achado em " + caminho)
        sys.exit(1)
    gravar(caminho, "".join(linhas))

# 5) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-ANIMIRU-RECORTE-TELA-285.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 285" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "evitar o recorte da câmera" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Nas Configurações do Player, evitar o recorte da câmera\n"
        "  não deixa o vídeo passar sobre o recorte da tela.\n"
        "  Vem desligado; ligado, pode criar tarja preta na borda.\n",
        1,
    )
if "avoid the display cutout" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- In Player settings, avoid the display cutout keeps\n"
        "  the video out of the camera cutout area. It starts\n"
        "  off; turned on, it may add a black bar at the edge.\n",
        1,
    )
gravar("NOVIDADES.md", texto)

print("Pacote 285 aplicado.")
