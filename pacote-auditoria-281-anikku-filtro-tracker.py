#!/usr/bin/env python3
# INKVERSE pacote 281: primeira fatia do zip
# anikku-master.zip que o Jefferson mandou em
# 2027-01-01, conferido contra o app atual.
# Anikku: player completo de anime baseado no
# Aniyomi (mesmo mantenedor do Komikku), fontes
# por repositorio cadastrado, trackers
# AniList/MyAnimeList/Kitsu/Shikimori/Bangumi/
# Simkl, torrent e Cast. Licenca GPLv3 (o
# LICENSE do zip; nao Apache 2.0 como estava
# registrado desde 2026-12-27): codigo dele
# nao entra no INKVERSE, so comportamento com
# codigo proprio, igual Animiru/Project Nox.
# Quase tudo ja existe: player MPV, fontes e
# lojas cadastradas, buscas, biblioteca,
# historico, downloads, torrent, Cast,
# trackers dos dois lados, migracao em lote,
# atualizacoes agrupadas por dia com erros,
# capa personalizada, Feed de buscas salvas,
# aviso de fontes escondidas e velocidade pra
# biblioteca grande (271). Android TV esta
# adiado por ele (item 53), cor seguindo a
# capa briga com a identidade roxo/ciano e o
# preto absoluto, e sync por Google Drive e
# o backup na nuvem adiado (item 48).
# O que faltava e entra, ideia do Anikku
# (filtro de tracking) e paridade com o
# manga, cuja biblioteca ja filtra por
# tracker: a Biblioteca de animes ganha o
# filtro de tres estados "Com tracker
# vinculado" (so esses / esconder esses),
# lendo os vinculos ja guardados no aparelho.
# Nada sai do aparelho e nenhum vinculo novo
# e criado. Sobre o 280, sem desfazer pacote
# anterior. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Anikku conferido, filtro de
# tracker na Biblioteca de animes (pacote 281)

Zip que o Jefferson mandou em 2027-01-01:
anikku-master.zip, copia datada em
repo-zip/anikku-master-2027-01-01.zip.
Nenhum zip subiu inteiro e nenhum codigo
foi copiado.

## O que o zip e, e a licenca

- Anikku: player completo de anime baseado
  no Aniyomi, do mesmo mantenedor do
  Komikku (leitor de manga). Fontes de
  anime por repositorio cadastrado,
  trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl, torrent, Cast,
  Android TV e sincronizacao de biblioteca.
  Estrutura de modulos igual a familia
  Mihon/Aniyomi (app, domain, data,
  source-api, i18n proprio).
- Licenca GPLv3, conferida no LICENSE do
  zip. Corrige o registro antigo de
  Apache 2.0 (2026-12-27): codigo dele nao
  entra no INKVERSE. So comportamento e
  layout de referencia, com codigo proprio,
  igual Animiru, Project Nox e Yugen.

## O que ja existia (nao refeito)

- Player MPV completo, play direto na maior
  qualidade com folha HQ (259), pulo
  inteligente com tempos guardados (279),
  torrent (251, 272), Cast, legendas da
  internet com chave dele (172).
- Fontes e lojas cadastradas pelo usuario,
  Navegar de anime igual ao manga (275),
  busca global igual ao manga (276),
  pesquisa atravessando filtros (263),
  aviso de escondidas com Mostrar (250).
- Biblioteca com categorias, pastas, capa
  personalizada, selecao em lote, migracao
  em lote, atualizacoes agrupadas por dia
  com erros em portugues, Feed de buscas
  salvas, historico, downloads offline,
  widget de proximos episodios.
- Trackers dos dois lados, inclusive
  MangaBaka, com progresso nunca pra tras
  (277) e login do manga reaproveitado.
- Velocidade pra biblioteca grande: carimbo
  da Biblioteca de animes e lojas em
  paralelo (271).

## O que nao cabe ou esta adiado

- Android TV e Fire TV: item 53, adiado
  por ele em 2026-12-30.
- Cor do tema seguindo a capa do titulo:
  briga com a identidade roxo/ciano e o
  preto absoluto; so como opcao se ele
  pedir.
- Sincronizacao de biblioteca por Google
  Drive/SyncYomi: backup na nuvem, item 48
  adiado. A conta Supabase e o caminho.
- Marca dele, fonte embutida e scraping
  especifico: fora, como sempre.

## O que entrou

Filtro de tres estados "Com tracker
vinculado" na folha Filtrar da Biblioteca
de animes, igual aos outros filtros da
tela e ao filtro de tracking que a
biblioteca de manga ja tem: um toque so
mostra anime com vinculo em algum tracker,
outro esconde esses, outro volta ao normal.
A lista de vinculados vem das chaves de
vinculo ja guardadas no aparelho
(AnimeTrackers.chavesVinculadas), lida fora
da thread da tela junto do filtro; nada sai
do aparelho e nenhum vinculo e criado ou
apagado pelo filtro. A escolha fica salva
como as outras e "limpar filtros" tambem
zera essa.

## Fila do Anikku pras proximas fatias

1. Sugestoes da fonte nos detalhes
   (recomendados/relacionados que a propria
   fonte mostra, pra toda fonte).
2. Mesclar anime: juntar entradas/episodios
   separados numa so.
3. Categorias dinamicas e categorias
   proprias de fontes na biblioteca/Navegar.
4. Tela do que vai ser atualizado e tela de
   erros de atualizacao com migrar dali.
5. Fixar anime no topo da biblioteca e
   toque longo pra por/tirar da biblioteca
   em qualquer tela.
6. Pular faixa quebrada no download e nao
   comecar a tocar antes das faixas externas
   carregarem.
"""

CHANGELOG = """
## INKVERSE pacote 281
- Primeira fatia do zip anikku-master.zip
  conferido contra o app: Anikku e player
  de anime baseado no Aniyomi, licenca
  GPLv3 (corrige o registro Apache 2.0 de
  2026-12-27), so comportamento com codigo
  proprio. Quase tudo ja existia; TV, cor
  pela capa e nuvem seguem fora/adiados.
  Entra o filtro de tracking dele, que e
  tambem paridade com o manga: Biblioteca
  de animes filtra por "Com tracker
  vinculado" em tres estados, lendo os
  vinculos ja guardados no aparelho.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 280" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 280 ainda nao aplicado; abortando sem escrever.")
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


BIB = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeBiblioteca.kt"
)
TRACKERS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeTrackers.kt"
)

# 1) AnimeTrackers: conjunto de animes vinculados
# (fonte + endereco), so das chaves ja guardadas.
trocar(
    TRACKERS,
    "    fun nomeServico(servico: String): String {\n",
    "    // INKVERSE pacote 281: animes com vinculo em\n"
    "    // algum tracker (fonte + endereco), so das\n"
    "    // chaves ja guardadas no aparelho. Token,\n"
    "    // usuario e titulo nao saem daqui; serve pro\n"
    "    // filtro da Biblioteca de animes.\n"
    "    fun chavesVinculadas(\n"
    "        context: Context,\n"
    "    ): Set<Pair<Long, String>> {\n"
    "        val vinculadas = mutableSetOf<Pair<Long, String>>()\n"
    "        for (chave in prefs(context).all.keys) {\n"
    "            if (!chave.startsWith(\"vinculo:\") ||\n"
    "                chave.endsWith(\":titulo\")\n"
    "            ) {\n"
    "                continue\n"
    "            }\n"
    "            val resto = chave.removePrefix(\"vinculo:\")\n"
    "            val anime = resto.substringAfter(':', \"\")\n"
    "            val fonteId = anime.substringBefore('|')\n"
    "                .toLongOrNull() ?: continue\n"
    "            val url = anime.substringAfter('|', \"\")\n"
    "            if (url.isBlank()) continue\n"
    "            vinculadas += fonteId to url\n"
    "        }\n"
    "        return vinculadas\n"
    "    }\n"
    "\n"
    "    fun nomeServico(servico: String): String {\n",
    "fun chavesVinculadas(",
)

# 2) Biblioteca: campo do filtro na configuracao,
# leitura, gravacao e limpar filtros.
trocar(
    BIB,
    "    val soBaixados: Int = 0,\n",
    "    val soBaixados: Int = 0,\n"
    "    val comTracker: Int = 0,\n",
    "val comTracker: Int = 0,",
)
trocar(
    BIB,
    "        soBaixados = lerTri(prefs, \"bib_so_baixados\"),\n",
    "        soBaixados = lerTri(prefs, \"bib_so_baixados\"),\n"
    "        comTracker = lerTri(prefs, \"bib_com_tracker\"),\n",
    "bib_com_tracker\"),",
)
trocar(
    BIB,
    "        .putInt(\"bib_so_baixados_tri\", config.soBaixados)\n",
    "        .putInt(\"bib_so_baixados_tri\", config.soBaixados)\n"
    "        .putInt(\"bib_com_tracker_tri\", config.comTracker)\n",
    "bib_com_tracker_tri",
)
trocar(
    BIB,
    "                soBaixados = 0,\n",
    "                soBaixados = 0,\n"
    "                comTracker = 0,\n",
    "                comTracker = 0,",
)
trocar(
    BIB,
    "        config.soBaixados != 0 ||\n",
    "        config.soBaixados != 0 ||\n"
    "        config.comTracker != 0 ||\n",
    "config.comTracker != 0",
)

# 3) Biblioteca: o filtro em si, junto dos outros,
# fora da thread da tela. Vinculados lidos na hora
# so quando o filtro esta ligado.
trocar(
    BIB,
    "            if (config.fonteId >= 0) lista = lista.filter { it.fonteId == config.fonteId }\n",
    "            // INKVERSE pacote 281: com tracker\n"
    "            // vinculado, igual ao filtro de\n"
    "            // tracking do manga. So le as chaves\n"
    "            // de vinculo quando o filtro esta\n"
    "            // ligado; nada sai do aparelho.\n"
    "            if (config.comTracker != 0) {\n"
    "                val vinculados =\n"
    "                    AnimeTrackers.chavesVinculadas(context)\n"
    "                lista = lista.filter {\n"
    "                    passaTri(\n"
    "                        config.comTracker,\n"
    "                        (it.fonteId to it.url) in vinculados,\n"
    "                    )\n"
    "                }\n"
    "            }\n"
    "            if (config.fonteId >= 0) lista = lista.filter { it.fonteId == config.fonteId }\n",
    "AnimeTrackers.chavesVinculadas(context)",
)

# 4) Folha Filtrar: linha de tres estados depois
# de "So baixados".
trocar(
    BIB,
    "                    LinhaTriEstado(\n"
    "                        stringResource(MR.strings.ink_so_baixados),\n"
    "                        config.soBaixados,\n"
    "                    ) {\n"
    "                        onMudar(config.copy(soBaixados = it))\n"
    "                    }\n",
    "                    LinhaTriEstado(\n"
    "                        stringResource(MR.strings.ink_so_baixados),\n"
    "                        config.soBaixados,\n"
    "                    ) {\n"
    "                        onMudar(config.copy(soBaixados = it))\n"
    "                    }\n"
    "                    LinhaTriEstado(\n"
    "                        stringResource(MR.strings.ink_com_tracker),\n"
    "                        config.comTracker,\n"
    "                    ) {\n"
    "                        onMudar(config.copy(comTracker = it))\n"
    "                    }\n",
    "MR.strings.ink_com_tracker",
)

# 5) Texto novo nos tres idiomas, depois de
# ink_so_baixados.
for caminho, rotulo in (
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        "With tracker linked",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        "Com tracker vinculado",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        "Com tracker vinculado",
    ),
):
    texto = ler(caminho)
    if 'name="ink_com_tracker"' in texto:
        continue
    linhas = texto.splitlines(keepends=True)
    for indice, linha in enumerate(linhas):
        if 'name="ink_so_baixados"' in linha:
            linhas.insert(
                indice + 1,
                '    <string name="ink_com_tracker">'
                + rotulo
                + "</string>\n",
            )
            break
    else:
        print("ink_so_baixados nao achado em " + caminho)
        sys.exit(1)
    gravar(caminho, "".join(linhas))

# 6) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-ANIKKU-FILTRO-TRACKER-281.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 281" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "filtrar a Biblioteca de animes" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Da pra filtrar a Biblioteca de animes\n"
        "  por quem tem tracker vinculado: na\n"
        "  folha Filtrar, toque em Com tracker\n"
        "  vinculado pra ver so esses, toque de\n"
        "  novo pra esconder e de novo pra voltar.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- You can filter the Anime Library by\n"
        "  titles with a tracker linked: in the\n"
        "  Filter sheet, tap With tracker linked\n"
        "  to see only those, tap again to hide\n"
        "  them and again to go back.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 281 aplicado.")
