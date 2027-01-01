#!/usr/bin/env python3
# INKVERSE pacote 279: primeira fatia dos zips
# Shinyomi e NyanTV que o Jefferson mandou em
# 2027-01-01, conferidos contra o app atual.
# Shinyomi: app de computador (Rust + web) de
# manga, novel e anime, licenca GPLv3 - so
# comportamento, codigo proprio. NyanTV: app
# de Android TV de acompanhamento (AniList,
# MyAnimeList, Simkl), licenca AGPLv3 - idem.
# Quase tudo ja existe: trackers (inclusive
# MangaBaka), layouts/temas, servidor local,
# trailer, segurar pra acelerar, previa ao
# arrastar, widget de proximos, importar loja
# por link, atualizacao propria. Android TV
# esta adiado por ele (item 53) e cor seguindo
# a capa briga com a identidade roxo/ciano e
# o preto absoluto. Nuvem (GitHub/Dropbox/
# WebDAV do Shinyomi) e o item 48, adiado.
# O que faltava e entra, ideia do NyanTV
# (tempos de pular offline): os intervalos de
# abertura/encerramento achados uma vez ficam
# guardados no aparelho. Reassistir ou abrir
# sem rede usa o guardado, sem esperar a rede;
# achou de novo na rede, atualiza o guardado.
# So no aparelho, nada sai daqui alem do que
# ja saia (titulo, ID, episodio, duracao).
# Sobre o 278, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Shinyomi e NyanTV conferidos,
# pulo offline (pacote 279)

Zips que o Jefferson mandou em 2027-01-01:
Shinyomi-main.zip e NyanTV-main.zip, copias
datadas em repo-zip. Nenhum zip subiu inteiro
e nenhum codigo foi copiado.

## O que cada um e, e a licenca

- Shinyomi: app de computador (servidor Rust
  com tela web) de manga, light novel e
  anime, com extensoes Mihon/Aniyomi, temas
  em pacotes, servidor na rede local e
  sincronizacao por GitHub/Dropbox/OneDrive/
  WebDAV. Licenca GPLv3: so comportamento e
  layout de referencia, codigo proprio.
- NyanTV: app de Android TV de
  acompanhamento de anime, serie e filme
  (AniList, MyAnimeList, Simkl), com
  controle remoto, trailer e tempos de pular
  offline. Licenca AGPLv3: idem.

## O que ja existia (nao refeito)

- Trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl e MangaBaka.
- Layouts e temas selecionaveis, servidor
  local, trailer, segurar pra acelerar,
  previa ao arrastar a barra, widget de
  proximos episodios, importar loja por link
  (tachiyomi/mihon/aniyomi/inkverse) e
  atualizacao propria pelo GitHub Releases.
- Pular abertura/encerramento inteligente
  com tempos da comunidade (AniSkip, 41) e
  cache local do ID pelo titulo.

## O que nao cabe ou esta adiado

- Android TV e controle remoto (NyanTV):
  item 53, adiado por ele em 2026-12-30.
- Cor seguindo a capa do titulo (Shinyomi):
  briga com a identidade roxo/ciano e o
  preto absoluto; so como opcao se ele pedir.
- Sincronizacao em nuvem por arquivo
  (Shinyomi): item 48, adiado por ele. A
  conta Supabase e o caminho escolhido.
- Pacote de tema da comunidade em zip,
  novel EPUB local e fonte JS de outro
  ecossistema: ficam na fila, fatias
  proprias se ele quiser.

## O que faltava e entrou

- Tempos de pular guardados no aparelho,
  ideia dos tempos offline do NyanTV com
  codigo proprio: achou os intervalos uma
  vez, guarda por anime/episodio/duracao no
  mesmo cache local do AniSkip. Sem rede ou
  com a rede falhando, o botao Pular usa o
  guardado na hora; achando de novo na rede,
  o guardado e atualizado. Intervalo
  guardado passa pela mesma validacao de
  tamanho e de caber no episodio.
"""

CHANGELOG = """
## INKVERSE pacote 279
- Primeira fatia dos zips Shinyomi (GPLv3,
  app de computador) e NyanTV (AGPLv3,
  Android TV) conferidos contra o app: quase
  tudo ja existia; TV e nuvem seguem adiados
  por ele. Entra a ideia dos tempos de pular
  offline do NyanTV, com codigo proprio: os
  intervalos de abertura/encerramento do
  AniSkip ficam guardados no aparelho por
  anime/episodio/duracao e valem sem rede,
  atualizando quando a rede responde.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 278" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 278 ainda nao aplicado; abortando sem escrever.")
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


ANISKIP = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "AniSkip.kt"
)

# 1) Guardar e ler os intervalos no cache local
# que ja existe (mesmas preferencias do ID).
# Entra antes da edicao que usa, e a guarda e
# o nome da funcao nova, que so esta edicao
# escreve (licao do 271/274).
trocar(
    ANISKIP,
    "    // Executa e devolve o corpo em texto, ou null em qualquer\n",
    "    // INKVERSE pacote 279: intervalos guardados no\n"
    "    // aparelho (ideia dos tempos offline do NyanTV,\n"
    "    // codigo proprio). Chave por anime, episodio e\n"
    "    // duracao arredondada; valor \"inicio:fim:tipo\"\n"
    "    // separado por ponto e virgula, tipo 0 abertura\n"
    "    // e 1 encerramento. Leitura valida igual a rede:\n"
    "    // dentro do episodio e tamanho de abertura.\n"
    "    private fun chaveIntervalos(\n"
    "        malId: Int,\n"
    "        numeroEpisodio: Int,\n"
    "        duracaoSeg: Double,\n"
    "    ): String {\n"
    "        return \"skip_\" + malId + \"_\" + numeroEpisodio +\n"
    "            \"_\" + duracaoArredondada(duracaoSeg)\n"
    "    }\n"
    "\n"
    "    private fun lerIntervalosGuardados(\n"
    "        context: Context,\n"
    "        malId: Int,\n"
    "        numeroEpisodio: Int,\n"
    "        duracaoSeg: Double,\n"
    "    ): List<IntervaloAniSkip> {\n"
    "        val texto = runCatching {\n"
    "            context.getSharedPreferences(\n"
    "                PREFS_CACHE,\n"
    "                Context.MODE_PRIVATE,\n"
    "            ).getString(\n"
    "                chaveIntervalos(malId, numeroEpisodio, duracaoSeg),\n"
    "                null,\n"
    "            )\n"
    "        }.getOrNull() ?: return emptyList()\n"
    "        val intervalos = mutableListOf<IntervaloAniSkip>()\n"
    "        for (parte in texto.split(\";\")) {\n"
    "            val campos = parte.split(\":\")\n"
    "            if (campos.size != 3) continue\n"
    "            val inicio = campos[0].toDoubleOrNull() ?: continue\n"
    "            val fim = campos[1].toDoubleOrNull() ?: continue\n"
    "            if (inicio.isNaN() || fim.isNaN()) continue\n"
    "            if (inicio < 0 || fim <= inicio) continue\n"
    "            if (fim > duracaoSeg + 5) continue\n"
    "            val tamanho = fim - inicio\n"
    "            if (tamanho < 5 || tamanho > 600) continue\n"
    "            intervalos.add(\n"
    "                IntervaloAniSkip(\n"
    "                    inicioSeg = inicio,\n"
    "                    fimSeg = fim,\n"
    "                    encerramento = campos[2] == \"1\",\n"
    "                ),\n"
    "            )\n"
    "        }\n"
    "        return intervalos.sortedBy { it.inicioSeg }\n"
    "    }\n"
    "\n"
    "    private fun guardarIntervalos(\n"
    "        context: Context,\n"
    "        malId: Int,\n"
    "        numeroEpisodio: Int,\n"
    "        duracaoSeg: Double,\n"
    "        intervalos: List<IntervaloAniSkip>,\n"
    "    ) {\n"
    "        if (intervalos.isEmpty()) return\n"
    "        val texto = intervalos.joinToString(\";\") { intervalo ->\n"
    "            val tipo = if (intervalo.encerramento) \"1\" else \"0\"\n"
    "            intervalo.inicioSeg.toString() + \":\" +\n"
    "                intervalo.fimSeg.toString() + \":\" + tipo\n"
    "        }\n"
    "        runCatching {\n"
    "            context.getSharedPreferences(\n"
    "                PREFS_CACHE,\n"
    "                Context.MODE_PRIVATE,\n"
    "            ).edit().putString(\n"
    "                chaveIntervalos(malId, numeroEpisodio, duracaoSeg),\n"
    "                texto,\n"
    "            ).apply()\n"
    "        }\n"
    "    }\n"
    "\n"
    "    // Executa e devolve o corpo em texto, ou null em qualquer\n",
    "private fun guardarIntervalos(",
)

# 2) Usar: rede achou, guarda e devolve; rede
# nao achou (sem rede, falha, sem dados), vale
# o guardado. Guarda e o nome da variavel nova,
# que so esta edicao escreve.
trocar(
    ANISKIP,
    "            buscarIntervalos(malId, numeroEpisodio, duracaoSeg)\n",
    "            val intervalosRede279 = buscarIntervalos(\n"
    "                malId,\n"
    "                numeroEpisodio,\n"
    "                duracaoSeg,\n"
    "            )\n"
    "            if (intervalosRede279.isNotEmpty()) {\n"
    "                guardarIntervalos(\n"
    "                    context,\n"
    "                    malId,\n"
    "                    numeroEpisodio,\n"
    "                    duracaoSeg,\n"
    "                    intervalosRede279,\n"
    "                )\n"
    "                intervalosRede279\n"
    "            } else {\n"
    "                lerIntervalosGuardados(\n"
    "                    context,\n"
    "                    malId,\n"
    "                    numeroEpisodio,\n"
    "                    duracaoSeg,\n"
    "                )\n"
    "            }\n",
    "intervalosRede279",
)

# 3) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-SHINYOMI-NYANTV-PULO-OFFLINE-279.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 279" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "botao de pular abertura funciona" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- O botao de pular abertura funciona sem\n"
        "  internet no episodio que voce ja abriu:\n"
        "  os tempos ficam guardados no aparelho e\n"
        "  atualizam sozinhos quando tem rede.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The skip opening button works offline\n"
        "  on episodes you already opened: the\n"
        "  times are kept on your device and\n"
        "  refresh themselves when you are online.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 279 aplicado.")
