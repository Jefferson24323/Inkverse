#!/usr/bin/env python3
# INKVERSE pacote 294: primeira fatia do link
# do Moku que o Jefferson mandou em
# 2027-01-01, conferido contra o app atual.
# Moku: leitor de computador (Tauri, sem
# Electron) de manga, novel e anime numa
# biblioteca so, com o backend Tsunagu,
# fontes por extensao cadastrada compativeis
# com Mihon/Aniyomi e LNReader, sem conteudo
# embutido. Licenca Apache 2.0 no LICENSE do
# repositorio: adaptar com credito, codigo
# proprio. Quase tudo ja existe: biblioteca
# com pastas/categorias e ordenacao por
# categoria (202), filtros de estado e de
# genero, historico e estatisticas com
# sequencia, trackers dos dois lados, pular
# abertura com tempos guardados, downloads
# com fila e notificacao, temas inclusive
# monocromatico de alto contraste, backup
# .tachibk e atualizacao propria. Sincronizar
# pela rede de casa e o backup na nuvem
# adiado (item 48; o caminho e a conta
# Supabase) e presenca no Discord ja esta na
# fila do Zangetsu/Kiroku.
# O que faltava e entra, ideia da automacao
# por obra do Moku (nos detalhes da serie):
# nos detalhes do anime, o menu ganha
# "Baixar automaticamente os proximos 3
# episodios" so daquele anime, mesmo com o
# automatico geral desligado. Nasce
# desligado pra todo anime; quem liga e ele,
# anime por anime. As travas de sempre valem
# (so Wi-Fi, espaco, carregando, madrugada,
# anonimo nao dispara). Sobre o 293, sem
# desfazer pacote anterior. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Moku conferido, automacao
# de download por anime (pacote 294)

Link que o Jefferson mandou em 2027-01-01:
github.com/moku-project/Moku. Nada subiu
inteiro e nenhum codigo foi copiado.

## O que o repositorio e, e a licenca

- Moku: leitor de computador (Tauri, sem
  Electron) de manga, novel e anime numa
  biblioteca so, com o backend Tsunagu
  embutido nas versoes de desktop. Fontes
  por extensao cadastrada, compativeis com
  repositorios Mihon/Aniyomi e LNReader,
  sem conteudo embutido. Pastas com
  ordenacao e filtro proprios, historico e
  estatisticas, tracker AniList com
  sincronizacao nos dois sentidos,
  automacao por obra nos detalhes da serie
  (baixar antes e apagar depois de ler),
  sincronizacao entre aparelhos pela rede
  de casa com codigo/QR, presenca no
  Discord, temas inclusive alto contraste
  e backup .tachibk.
- Licenca Apache 2.0, conferida no
  LICENSE: adaptar com credito, com codigo
  proprio, igual AniZen/Aniyomi/Animetail.

## O que ja existia (nao refeito)

- Biblioteca de mangas e animes com
  categorias/pastas, ordenacao por
  categoria (202), filtros de estado,
  genero, tracker (281) e busca.
- Historico, estatisticas com sequencia de
  dias, calendario, retrospectiva.
- Trackers dos dois lados com progresso
  nunca pra tras (277), pular abertura com
  tempos guardados sem rede (279).
- Downloads com fila, notificacao,
  baixar adiantado com numero a escolha
  (204), apagar depois de assistir com
  categorias/pastas protegidas, so Wi-Fi,
  madrugada, espaco e carregando.
- Temas e layouts, inclusive
  monocromatico de alto contraste e preto
  absoluto; backup e restauracao;
  atualizacao propria com origem e
  integridade conferidas.

## Nao cabe / adiado

- Sincronizar aparelhos pela rede de casa
  com QR: e o backup na nuvem adiado por
  ele (item 48); o caminho e a conta
  Supabase e a Comunidade.
- Presenca no Discord: ja esta na fila do
  Zangetsu (278) e do Kiroku (291).
- Marca dele, fonte embutida e scraping
  especifico: fora, como sempre.

## O que entrou

Automacao por obra do Moku, nos detalhes:
o menu dos detalhes do anime ganha o item
"Baixar automaticamente os proximos 3
episodios" (texto que ja existia) valendo
so pra aquele anime, com o sinal de ligado
no icone. Ligado, ao abrir um episodio no
player os 3 seguintes entram na fila mesmo
com o automatico geral desligado; se o
geral ja manda baixar mais, vale o numero
geral. Nasce desligado pra todo anime e
so ele liga, anime por anime. As travas
de sempre continuam valendo: so Wi-Fi,
limite de espaco, so carregando, janela
da madrugada e modo anonimo nao dispara;
quem ja esta baixado, na fila, pausado ou
com erro nao duplica nem reativa sozinho.

## Fila do Moku

1. Automacao por obra tambem no manga
   (paridade: baixar os proximos capitulos
   so daquela obra, nos detalhes).
2. Apagar depois de ler por obra, alem do
   geral que ja existe nos dois lados.
3. Filtro 18+ por tags ampliado, sem
   esconder nada por padrao e com aviso do
   que ficou escondido, igual as fontes.
4. Aviso curto na tela quando um download
   termina com o app aberto, alem da
   notificacao que ja existe.
"""

CHANGELOG = """
## INKVERSE pacote 294
- Primeira fatia do link do Moku conferido
  contra o app: leitor de computador
  (Tauri) de manga/novel/anime com fontes
  cadastradas, licenca Apache 2.0, adaptar
  com credito. Quase tudo ja existia;
  sincronizar pela rede de casa e o backup
  na nuvem adiado. Entra a automacao por
  obra dele: nos detalhes do anime, baixar
  automaticamente os proximos 3 episodios
  so daquele anime, mesmo com o automatico
  geral desligado, nascendo desligado.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 293" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 293 ainda nao aplicado; abortando sem escrever.")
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


BASE = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
DOWNLOADS = BASE + "AnimeDownloads.kt"
AUTOMATICO = BASE + "BaixarProximosAutomatico.kt"
DETALHES = BASE + "AnimeDetailsScreen.kt"

# 1) Conjunto de animes com automacao ligada,
# guardado no aparelho como os outros conjuntos.
ANTIGO = """    fun apagarPastasProtegidas(context: Context): Set<Long> {
        return conjuntoLongs(context, "apagar_pastas_protegidas")
    }
"""
NOVO = """    fun apagarPastasProtegidas(context: Context): Set<Long> {
        return conjuntoLongs(context, "apagar_pastas_protegidas")
    }

    // INKVERSE pacote 294: automacao por obra,
    // ideia do Moku (Apache 2.0, codigo
    // proprio). Conjunto de animes em que ele
    // ligou baixar os proximos episodios so
    // daquele anime, nos detalhes. Nasce vazio:
    // nenhum anime baixa sozinho sem ele ligar.
    fun automacaoBaixarAnime(
        context: Context,
        animeId: Long,
    ): Boolean {
        if (animeId <= 0) return false
        return animeId in conjuntoLongs(
            context,
            "automacao_baixar_animes",
        )
    }

    fun definirAutomacaoBaixarAnime(
        context: Context,
        animeId: Long,
        ligado: Boolean,
    ) {
        if (animeId <= 0) return
        val atuais = conjuntoLongs(
            context,
            "automacao_baixar_animes",
        )
        definirConjuntoLongs(
            context,
            "automacao_baixar_animes",
            if (ligado) atuais + animeId else atuais - animeId,
        )
    }
"""
trocar(DOWNLOADS, ANTIGO, NOVO, "automacao_baixar_animes")

# 2) O automatico do player respeita a escolha
# por anime quando o geral esta desligado.
ANTIGO = """    val quantidade = AnimeDownloads.baixarAdiantadoQuantidade(app)
    if (quantidade <= 0) return 0
"""
NOVO = """    val quantidadeGeral =
        AnimeDownloads.baixarAdiantadoQuantidade(app)
    // INKVERSE pacote 294: automacao por obra
    // do Moku. Com o geral desligado, o anime
    // que ele ligou nos detalhes baixa os
    // proximos 3; com o geral ligado, vale o
    // numero geral, como antes.
    val quantidade = if (quantidadeGeral > 0) {
        quantidadeGeral
    } else if (AnimeDownloads.automacaoBaixarAnime(app, animeId)) {
        3
    } else {
        0
    }
    if (quantidade <= 0) return 0
"""
trocar(AUTOMATICO, ANTIGO, NOVO, "automacaoBaixarAnime")

# 3) Estado do interruptor nos detalhes, ao
# lado do estado do menu.
ANTIGO = """            var menuDetalhesAberto by remember { mutableStateOf(false) }
"""
NOVO = """            var menuDetalhesAberto by remember { mutableStateOf(false) }
            // INKVERSE pacote 294: automacao por
            // obra do Moku, ligada nos detalhes
            // so pra este anime.
            var automacaoBaixarAnime by remember(animeIdSalvo) {
                mutableStateOf(
                    animeIdSalvo?.let {
                        AnimeDownloads.automacaoBaixarAnime(
                            context,
                            it,
                        )
                    } ?: false,
                )
            }
"""
trocar(DETALHES, ANTIGO, NOVO, "var automacaoBaixarAnime")

# 4) Item no menu dos detalhes, antes das
# configuracoes da fonte, com o sinal de
# ligado no icone.
ANTIGO = """                    // INKVERSE (auditoria 54): configuracoes
                    // sempre no menu, com tela do INKVERSE
                    // quando a fonte nao tem a propria.
"""
NOVO = """                    // INKVERSE pacote 294: automacao
                    // por obra do Moku. So aparece com
                    // o anime salvo; ligar aqui nao
                    // liga o automatico geral.
                    if (animeIdSalvo != null) {
                        DropdownMenuItem(
                            text = {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_baixar_proximos_3_automatico,
                                    ),
                                )
                            },
                            leadingIcon = {
                                Icon(
                                    imageVector = if (
                                        automacaoBaixarAnime
                                    ) {
                                        MaterialSymbols
                                            .Rounded.Check
                                    } else {
                                        MaterialSymbols
                                            .Rounded.Download
                                    },
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuDetalhesAberto = false
                                val id = animeIdSalvo
                                if (id != null) {
                                    automacaoBaixarAnime =
                                        !automacaoBaixarAnime
                                    AnimeDownloads
                                        .definirAutomacaoBaixarAnime(
                                            context,
                                            id,
                                            automacaoBaixarAnime,
                                        )
                                }
                            },
                        )
                    }
                    // INKVERSE (auditoria 54): configuracoes
                    // sempre no menu, com tela do INKVERSE
                    // quando a fonte nao tem a propria.
"""
trocar(DETALHES, ANTIGO, NOVO, "definirAutomacaoBaixarAnime")

# 5) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-MOKU-AUTOMACAO-ANIME-294.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 294" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "so daquele anime" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Nos detalhes de um anime da pra ligar baixar\n"
        "  automaticamente os proximos 3 episodios so daquele anime,\n"
        "  mesmo com o automatico geral desligado.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- On an anime's details you can turn on automatically\n"
        "  downloading the next 3 episodes for that anime only,\n"
        "  even with the general automatic download off.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 294 aplicado.")
