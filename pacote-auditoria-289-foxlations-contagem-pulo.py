#!/usr/bin/env python3
# INKVERSE pacote 289: primeira fatia do link
# github.com/Foxlations/Foxlations que o
# Jefferson mandou em 2027-01-01, conferido
# contra o app atual. Foxlations: leitor
# Flutter de manga, manhwa, light novel e
# video pra Android/iOS, fontes por extensao
# cadastrada (Mihon/Aniyomi/JS/Dart), trackers
# AniList/MyAnimeList/Kitsu, backup, sem
# conteudo embutido e sem conta/analytics.
# Licenca Apache 2.0 (LICENSE e NOTICE do
# repositorio): adaptar com credito; a ideia
# entra com codigo proprio.
# Quase tudo ja existe: fontes e lojas
# cadastradas, buscas, biblioteca, historico,
# downloads, leitor com pagina dupla, filtro
# de cor/conforto, definir pagina como capa,
# volume pra virar pagina, player MPV com
# AniSkip e tempos guardados offline (279),
# trackers dos dois lados, estatisticas,
# boas-vindas, tela segura, DNS seguro e
# atualizacao propria.
# O que faltava e entra, ideia do Foxlations
# (Skip Intro/Outro com contagem ao vivo): o
# botao Pular abertura/encerramento mostra
# quantos segundos faltam pro fim do trecho
# quando o tempo e conhecido (AniSkip, tempos
# da fonte ou capitulo), contando conforme o
# episodio toca. Sem tempo conhecido, o
# rotulo fica igual ao de antes. Nenhum
# comportamento de pulo muda.
# Sobre o 288, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Foxlations conferido, contagem
# no botao de pular (pacote 289)

Link que o Jefferson mandou em 2027-01-01:
github.com/Foxlations/Foxlations. Clone
raso conferido e apagado; nada subiu
inteiro e nenhum codigo foi copiado.

## O que o repositorio e, e a licenca

- Foxlations: leitor Flutter de manga,
  manhwa, light novel e video pra Android
  e iOS, com fontes por extensao cadastrada
  (Mihon/Aniyomi em Kotlin, JS e Dart),
  trackers AniList/MyAnimeList/Kitsu,
  backup/restauracao, estatisticas no
  aparelho e traducao de pagina por IA com
  chave propria (desligada por padrao) e
  reconhecimento de texto no aparelho.
  Sem conteudo embutido, sem conta e sem
  analytics; a pessoa adiciona as fontes.
- Licenca Apache 2.0, conferida no LICENSE
  (com NOTICE). Adaptar com credito; a
  fatia entrou com codigo proprio.

## O que ja existia (nao refeito)

- Fontes e lojas cadastradas pelo usuario
  nos dois lados, Navegar de anime igual
  ao manga (275), busca global igual ao
  manga (276) e busca por voz (278).
- Leitor com pagina dupla, filtro de cor
  e brilho proprio (conforto pros olhos),
  pagina como capa, compartilhar/salvar
  pagina e volume pra virar pagina.
- Player MPV com pulo inteligente na
  janela certa, AniSkip com tempos
  guardados offline (279), play direto na
  maior qualidade (259), torrent (251,
  272), legendas da internet com chave
  dele (172) e previa da legenda (280).
- Biblioteca, historico, downloads com
  baixar a frente, atualizacao com
  pulados e motivos, trackers dos dois
  lados inclusive MangaBaka, estatisticas,
  boas-vindas, tela segura, DNS seguro,
  conta Supabase e atualizacao propria.

## O que nao cabe ou esta adiado

- Traducao de pagina por IA com chave
  propria e reconhecimento de texto:
  e a Etapa 3 (Inkverse AI), registrada
  como documentacao e atras da conta;
  nao entra sem ele pedir essa etapa.
- iOS/Windows e marca dele: fora.
- Fonte embutida e scraping especifico:
  fora, como sempre; fonte aqui e
  cadastrada pelo usuario.

## O que entrou

Contagem regressiva no botao Pular
abertura/encerramento, ideia do
Foxlations: quando o fim do trecho e
conhecido (AniSkip, tempos que a fonte
manda ou capitulo de abertura/
encerramento), o rotulo vira "Pular
abertura · 42s" e conta conforme o
episodio toca, nos dois lugares onde o
botao aparece (com controles escondidos
e nos controles). Sem tempo conhecido
(estimativa pela posicao), o rotulo fica
igual ao de antes, sem contagem
inventada. O pulo em si nao muda: mesmo
destino, mesma janela, mesmo toque.

## Fila do Foxlations pras proximas fatias

1. Ajuda e dicas reabriveis na tela Mais
   (tutorial ilustrado dele; aqui as
   boas-vindas so aparecem na primeira
   vez).
2. Backup compativel escolhendo o app de
   destino e os tipos de conteudo, e
   importar backup de outros apps alem
   do AniZen/Aniyomi.
3. Atualizar capas da biblioteca em lote
   buscando a capa nova na fonte, manga
   e anime.
4. Resumo da atualizacao expansivel por
   categoria com tentar de novo por grupo
   ou titulo (casa com a fila do 280).
5. Leitor de novel com ouvir (texto pra
   fala) junto das filas do Yugen (277)
   e do Zangetsu (278).
6. Construtor de fonte generico estilo
   RepoForge e fontes JS de outro
   ecossistema, como compatibilidade
   generica.
"""

CHANGELOG = """
## INKVERSE pacote 289
- Primeira fatia do link do Foxlations
  conferido contra o app: leitor Flutter
  de manga/novel/video com fontes
  cadastradas, licenca Apache 2.0,
  adaptar com credito. Quase tudo ja
  existia; traducao por IA segue na
  Etapa 3 atras da conta. Entra a
  contagem ao vivo dele no botao Pular
  abertura/encerramento: com tempo
  conhecido, o rotulo mostra os segundos
  que faltam pro fim do trecho.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 288" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 288 ainda nao aplicado; abortando sem escrever.")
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


PLAYER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerActivity.kt"
)

# 1) Rotulo do pulo com contagem regressiva
# quando o destino e conhecido. A ordem de
# prioridade fica a mesma: AniSkip, tempos
# da fonte, capitulo.
ANTIGO = """    fun rotuloPuloAbertura(): String {
        val destinoAniSkip = AniSkip.destino(
            intervalosAniSkip,
            posicaoMs / 1000.0,
            duracaoMs / 1000.0,
        )
        if (destinoAniSkip != null) {
            return if (destinoAniSkip.second == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
        }
        val destinoFonte = destinoPuloTimestamps(
            timestamps,
            posicaoMs / 1000.0,
            duracaoMs / 1000.0,
        )
        if (destinoFonte != null) {
            return if (destinoFonte.second == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
        }
        val destino = destinoPuloCapitulo(
            capitulos,
            posicaoMs / 1000.0,
            duracaoMs / 1000.0,
        )
        if (destino != null) {
            return if (destino.second == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
        }
        return janelaPulo() ?: "Pular abertura"
    }
"""

NOVO = """    fun rotuloPuloAbertura(): String {
        val posicaoSeg = posicaoMs / 1000.0
        val duracaoSeg = duracaoMs / 1000.0
        val destino = AniSkip.destino(
            intervalosAniSkip,
            posicaoSeg,
            duracaoSeg,
        ) ?: destinoPuloTimestamps(
            timestamps,
            posicaoSeg,
            duracaoSeg,
        ) ?: destinoPuloCapitulo(
            capitulos,
            posicaoSeg,
            duracaoSeg,
        )
        if (destino != null) {
            val rotulo = if (destino.second == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
            // INKVERSE pacote 289: contagem ao vivo
            // no botao de pular, ideia do Foxlations
            // (Apache 2.0, codigo proprio). So com
            // fim de trecho conhecido e faltando ate
            // 3 min; estimativa nao ganha contagem
            // inventada.
            val restanteSeg = kotlin.math.ceil(
                destino.first - posicaoSeg,
            ).toInt()
            return if (restanteSeg in 1..180) {
                rotulo + " \\u00b7 " + restanteSeg + "s"
            } else {
                rotulo
            }
        }
        return janelaPulo() ?: "Pular abertura"
    }
"""

trocar(PLAYER, ANTIGO, NOVO, "contagem ao vivo")

# 2) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-FOXLATIONS-CONTAGEM-PULO-289.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 289" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "mostra quantos segundos faltam" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- O botao de pular abertura mostra quantos segundos faltam\n"
        "  pro fim da abertura ou do encerramento, contando\n"
        "  conforme o episodio toca, quando esse tempo e conhecido.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The skip opening button shows how many seconds are left\n"
        "  until the opening or ending ends, counting down as the\n"
        "  episode plays, when that timing is known.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 289 aplicado.")
