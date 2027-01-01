#!/usr/bin/env python3
# INKVERSE pacote 282: primeira fatia do link
# do AniZen que o Jefferson mandou em
# 2027-01-01 (github.com/salmanbappi/AniZen),
# conferido contra o app atual. AniZen ja e a
# referencia principal de anime dele desde
# 2026-12-27 e a loja dele ja e uma das
# cadastradas. Licenca Apache 2.0: adaptar com
# credito. Estado atual: player MPV com
# Anime4K adaptativo, interpolacao de
# movimento, downloader resiliente, Feed por
# categorias, estatisticas de habito e saude
# das extensoes.
# Quase tudo ja existe aqui: Anime4K (66),
# pular filler, temporizador pra dormir (37),
# pinch-to-zoom (46), mpv.conf, PiP, torrent
# (251, 272), Feed, diagnostico de fontes,
# estatisticas e velocidade (271). Cor do
# tema seguindo a capa briga com a identidade
# roxo/ciano e o preto absoluto; assistente
# de diagnostico espera a Etapa 3.
# O que faltava e entra, do AniZen:
# interpolacao de movimento no player
# (quadros gerados pra movimento mais liso
# em tela de 90/120Hz), desligada por padrao
# em Configuracoes -> Player -> Imagem e
# decodificador, com os modos dele
# (oversample, mitchell, catmull-rom). Vale
# na proxima abertura do episodio, igual ao
# decodificador. Sobre o 281, sem desfazer
# pacote anterior. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — AniZen conferido, interpolacao
# de movimento (pacote 282)

Link que o Jefferson mandou em 2027-01-01:
github.com/salmanbappi/AniZen. AniZen ja e
a referencia principal de anime dele desde
2026-12-27 e o repositorio de extensoes
dele ja e um dos cadastrados no app. Nada
subiu inteiro.

## O que o repositorio e, e a licenca

- AniZen: cliente pessoal de anime e filme
  pra Android, nascido do Aniyomi/Anikku,
  player MPV com Anime4K, interpolacao de
  movimento, downloader proprio resiliente,
  Feed por categorias, estatisticas de
  habito e monitoramento das extensoes.
  Fontes vem de repositorios cadastrados,
  igual ao INKVERSE; sem conteudo embutido.
- Licenca Apache 2.0, conferida no LICENSE
  do repositorio: adaptar com credito, como
  ja registrado. O comportamento entrou com
  codigo proprio, no padrao da casa.

## O que ja existia (nao refeito)

- Player MPV completo: Anime4K com modos
  (66), filtros de imagem, mpv.conf e
  input.conf, PiP, pinch-to-zoom (46),
  temporizador pra dormir (37), pular
  filler, pular abertura inteligente com
  tempos guardados (279), play direto na
  maior qualidade com folha HQ (259),
  torrent rapido e conforme a memoria
  (251, 272), Cast, legendas da internet
  com chave dele (172).
- Fontes e lojas cadastradas, Navegar de
  anime igual ao manga (275), busca global
  igual ao manga (276) e por voz (278),
  Feed de buscas salvas, diagnostico e
  testar fontes, estatisticas, historico,
  downloads com limite de espaco e
  madrugada, trackers sem andar pra tras
  (277) e filtro por tracker (281).
- Velocidade pra biblioteca grande:
  carimbo da Biblioteca de animes e lojas
  em paralelo (271).

## O que nao cabe ou esta adiado

- Cor do tema e do player seguindo a capa
  do titulo: briga com a identidade
  roxo/ciano e o preto absoluto; so como
  opcao se ele pedir.
- Assistente de diagnostico com IA: Etapa
  3, atras da conta; nao entra agora.
- Marca dele, fonte embutida e scraping
  especifico: fora, como sempre.

## O que entrou

Interpolacao de movimento no player, ideia
do AniZen: em Configuracoes -> Player ->
Imagem e decodificador, depois do Anime4K,
a opcao "Interpolacao de movimento
(fluidez)" com Desligado (padrao),
Oversample (leve), Mitchell (equilibrado)
e Catmull-Rom (mais liso). Ligado, a
abertura do episodio manda pro MPV
video-sync display-resample, interpolation
yes, o tscale do modo escolhido e
interpolation-threshold -1, gerando
quadros entre os originais pra acompanhar
a taxa da tela. Desligado nao manda nada e
a abertura fica a de antes. Vale na
proxima abertura do episodio, igual ao
decodificador; o mpv.conf e as opcoes da
fonte continuam valendo depois, entao quem
ja configurou na mao nao perde o ajuste.
Usa mais bateria e pode esquentar, e o
texto da opcao diz isso e como desligar.

## Fila do AniZen pras proximas fatias

1. Anime4K adaptativo: baixar a qualidade
   sozinho quando o aparelho comeca a
   perder quadros, pra nao travar.
2. Pre-carregar o proximo episodio:
   resolver os links em segundo plano perto
   do fim, sem gastar dados a toa.
3. Legenda baixada junto do episodio
   (arquivo de legenda ao lado do video).
4. Entregar download pra gerenciador
   externo (1DM/ADM) com cabecalhos.
5. Conferir espaco livre antes de baixar,
   com margem de seguranca.
6. Feed por categorias com arrastar pra
   ordenar e estatisticas de habito
   (mapa de calor da semana, horarios).
"""

CHANGELOG = """
## INKVERSE pacote 282
- Primeira fatia do link do AniZen
  conferido contra o app: referencia
  principal de anime desde 2026-12-27,
  licenca Apache 2.0, adaptar com credito.
  Quase tudo ja existia; cor pela capa e
  assistente de IA seguem fora/adiados.
  Entra a interpolacao de movimento dele:
  opcao desligada por padrao em
  Configuracoes -> Player, modos
  oversample/mitchell/catmull-rom, valendo
  na proxima abertura do episodio.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 281" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 281 ainda nao aplicado; abortando sem escrever.")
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


PREF = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerPreferencias.kt"
)
TELA = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)
ACTIVITY = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerActivity.kt"
)

# 1) Preferencia: campo, leitura e acesso,
# junto do Anime4K. Desligado por padrao.
trocar(
    PREF,
    '    val anime4k: String = "desligado",\n',
    '    val anime4k: String = "desligado",\n'
    "    // INKVERSE pacote 282: interpolacao de\n"
    "    // movimento do AniZen, desligada por\n"
    "    // padrao; oversample/mitchell/\n"
    "    // catmull_rom ligam no MPV.\n"
    '    val interpolacaoMovimento: String = "desligado",\n',
    "val interpolacaoMovimento: String",
)
trocar(
    PREF,
    '            anime4k = (guardado.getString("anime4k", "desligado") ?: "desligado")\n'
    '                .takeIf { it in Anime4k.MODOS } ?: "desligado",\n',
    '            anime4k = (guardado.getString("anime4k", "desligado") ?: "desligado")\n'
    '                .takeIf { it in Anime4k.MODOS } ?: "desligado",\n'
    "            interpolacaoMovimento = (\n"
    '                guardado.getString("interpolacao_movimento", "desligado")\n'
    '                    ?: "desligado"\n'
    "                ).takeIf {\n"
    '                    it in setOf("oversample", "mitchell", "catmull_rom")\n'
    '                } ?: "desligado",\n',
    '"interpolacao_movimento"',
)
trocar(
    PREF,
    "    fun prefAnime4k(context: Context): Preference<String> {\n"
    '        return prefTexto(context, "anime4k", "desligado")\n'
    "    }\n",
    "    fun prefAnime4k(context: Context): Preference<String> {\n"
    '        return prefTexto(context, "anime4k", "desligado")\n'
    "    }\n"
    "\n"
    "    fun prefInterpolacaoMovimento(\n"
    "        context: Context,\n"
    "    ): Preference<String> {\n"
    '        return prefTexto(context, "interpolacao_movimento", "desligado")\n'
    "    }\n",
    "fun prefInterpolacaoMovimento(",
)

# 2) Configuracoes -> Player: opcao depois do
# Anime4K, no grupo Imagem e decodificador.
trocar(
    TELA,
    "                        subtitle = stringResource(MR.strings.ink_amplia_e_limpa_a_imagem_com_shaders),\n"
    "                    ),\n",
    "                        subtitle = stringResource(MR.strings.ink_amplia_e_limpa_a_imagem_com_shaders),\n"
    "                    ),\n"
    "                    Preference.PreferenceItem.ListPreference(\n"
    "                        preference = PlayerPreferencias.prefInterpolacaoMovimento(context),\n"
    "                        entries = mapOf(\n"
    '                            "desligado" to stringResource(MR.strings.ink_desligado_padrao),\n'
    '                            "oversample" to stringResource(MR.strings.ink_interpolacao_oversample),\n'
    '                            "mitchell" to stringResource(MR.strings.ink_interpolacao_mitchell),\n'
    '                            "catmull_rom" to stringResource(MR.strings.ink_interpolacao_catmull),\n'
    "                        ),\n"
    "                        title = stringResource(MR.strings.ink_interpolacao_movimento),\n"
    "                        subtitle = stringResource(MR.strings.ink_interpolacao_movimento_sub),\n"
    "                    ),\n",
    "MR.strings.ink_interpolacao_movimento",
)

# 3) Abertura do episodio: opcoes do MPV antes
# das opcoes da fonte, so com o modo ligado.
# Desligado nao manda nada.
trocar(
    ACTIVITY,
    "            // INKVERSE (auditoria 52): audio externo separado\n",
    "            // INKVERSE pacote 282: interpolacao de\n"
    "            // movimento do AniZen, so com o modo\n"
    "            // ligado. Gera quadros entre os\n"
    "            // originais pra acompanhar a taxa da\n"
    "            // tela; desligado nao manda nada e as\n"
    "            // opcoes da fonte e do mpv.conf valem depois.\n"
    '            if (configPlayer.interpolacaoMovimento != "desligado") {\n'
    '                opcoes += "video-sync" to "display-resample"\n'
    '                opcoes += "interpolation" to "yes"\n'
    '                opcoes += "tscale" to configPlayer.interpolacaoMovimento\n'
    '                opcoes += "interpolation-threshold" to "-1"\n'
    "            }\n"
    "            // INKVERSE (auditoria 52): audio externo separado\n",
    '"interpolation" to "yes"',
)

# 4) Textos novos nos tres idiomas, depois de
# ink_anime4k_melhorar_imagem.
TEXTOS = {
    "base": (
        "Motion interpolation (smoothness)",
        "Generates frames between the originals to match the screen refresh rate: %s. "
        "Uses more battery and may heat up; if the video stutters, turn it off here. "
        "Applies on the next episode opening",
        "Oversample (light)",
        "Mitchell (balanced)",
        "Catmull-Rom (smoothest)",
    ),
    "pt-rBR": (
        "Interpolação de movimento (fluidez)",
        "Gera quadros entre os originais pra acompanhar a taxa da tela: %s. "
        "Usa mais bateria e pode esquentar; se o vídeo travar, desligue aqui. "
        "Vale na próxima abertura do episódio",
        "Oversample (leve)",
        "Mitchell (equilibrado)",
        "Catmull-Rom (mais liso)",
    ),
    "pt": (
        "Interpolação de movimento (fluidez)",
        "Gera quadros entre os originais pra acompanhar a taxa da tela: %s. "
        "Usa mais bateria e pode esquentar; se o vídeo travar, desligue aqui. "
        "Vale na próxima abertura do episódio",
        "Oversample (leve)",
        "Mitchell (equilibrado)",
        "Catmull-Rom (mais liso)",
    ),
}
NOMES = (
    "ink_interpolacao_movimento",
    "ink_interpolacao_movimento_sub",
    "ink_interpolacao_oversample",
    "ink_interpolacao_mitchell",
    "ink_interpolacao_catmull",
)
for pasta, rotulos in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + pasta
        + "/strings.xml"
    )
    texto = ler(caminho)
    if 'name="ink_interpolacao_movimento"' in texto:
        continue
    linhas = texto.splitlines(keepends=True)
    for indice, linha in enumerate(linhas):
        if 'name="ink_anime4k_melhorar_imagem"' in linha:
            novas = [
                '    <string name="' + nome + '">' + rotulo + "</string>\n"
                for nome, rotulo in zip(NOMES, rotulos)
            ]
            linhas[indice + 1:indice + 1] = novas
            break
    else:
        print("ink_anime4k_melhorar_imagem nao achado em " + caminho)
        sys.exit(1)
    gravar(caminho, "".join(linhas))

# 5) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-ANIZEN-INTERPOLACAO-282.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 282" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "O player ganhou interpolacao" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- O player ganhou interpolacao de\n"
        "  movimento pra deixar o video mais\n"
        "  liso em tela rapida: fica em\n"
        "  Configuracoes, Player, desligada por\n"
        "  padrao. Se travar ou esquentar,\n"
        "  desligue la mesmo.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The player gained motion interpolation\n"
        "  to make video smoother on fast\n"
        "  screens: find it in Settings, Player,\n"
        "  off by default. If it stutters or\n"
        "  heats up, turn it off right there.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 282 aplicado.")
