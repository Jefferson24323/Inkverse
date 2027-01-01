#!/usr/bin/env python3
# INKVERSE pacote 293: link do Kototoro que o
# Jefferson mandou em 2027-01-01, conferido
# contra o app atual. Kototoro ja e referencia
# de layout dele desde 2026-12-27 e o layout
# Kototoro do INKVERSE ja foi confirmado no
# aparelho. Estado atual: manga, novel e video
# num app so, OCR + traducao local no leitor,
# Anime4K, DLNA, espacos personalizados,
# importacao de arquivo local e sync WebDAV.
# Licenca Apache 2.0 (LICENSE do repositorio):
# adaptar com credito; a ideia entra com codigo
# proprio.
# Quase tudo ja existe: layout Kototoro, fontes
# e lojas cadastradas, Navegar de anime igual
# ao manga (275), busca global igual (276) e
# por voz (278), biblioteca/historico/
# downloads/categorias, player MPV com play
# direto (259), Anime4K, Cast, pulo offline
# (279), escurecer (286), arquivo de video do
# celular, trackers inclusive MangaBaka,
# estatisticas, widget e conta Supabase.
# O que faltava e entra, do suporte a controle
# dele: teclas no player. Espaco, play/pause do
# controle, centro do direcional e botao A do
# controle de jogo pausam e retomam; setas,
# L1/R1 e voltar/avancar do controle pulam
# 10 segundos, pelas mesmas funcoes dos botoes
# da tela e da sessao de midia. Volume e
# voltar continuam do sistema.
# Sobre o 292, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Kototoro conferido, teclas no
# player (pacote 293)

Link que o Jefferson mandou em 2027-01-01:
github.com/Kototoro-app/Kototoro. Clone raso
conferido e apagado; nada subiu inteiro e
nenhum codigo foi copiado.

## O que o repositorio traz, e a licenca

- Kototoro: app Compose de manga, novel e
  video num so, derivado originalmente do
  Kotatsu e hoje independente. OCR + traducao
  local dentro do leitor (balao de zoom
  inteligente com consulta de texto offline
  no commit mais recente), Anime4K/NCNN,
  DLNA, espacos personalizados por tipo/
  idioma/fonte, importacao local CBZ/EPUB/
  TXT/MKV/MP4, fontes Mihon/Aniyomi/IReader/
  Legado/TVBox/CloudStream cadastradas,
  trackers MAL/Kitsu/AniList/Bangumi/
  Shikimori/MangaUpdates, estatisticas,
  widget, atualizacao pelo GitHub Releases e
  sync WebDAV. Windows e iOS em previa.
- Licenca Apache 2.0, conferida no LICENSE
  do repositorio. Adaptar com credito; a
  fatia entrou com codigo proprio.

## O que ja existia (nao refeito)

- Layout Kototoro selecionavel, confirmado
  no aparelho dele, com a identidade
  roxo/ciano e preto absoluto por cima.
- Fontes e lojas cadastradas pelo usuario
  nos dois lados, Navegar de anime igual ao
  manga (275), busca global igual ao manga
  (276) e por voz (278), biblioteca com
  categorias/pastas/filtros, historico unico,
  downloads, atualizacoes agrupadas.
- Player MPV com play direto na maior
  qualidade e folha HQ (259), Anime4K, Cast,
  PiP, torrent (251, 272), pulo com tempos
  guardados offline (279), previa da legenda
  (280), escurecer alem do minimo (286),
  abrir arquivo de video do celular e
  controles de midia (fone, Bluetooth, tela
  de bloqueio).
- Trackers dos dois lados inclusive
  MangaBaka, progresso nunca pra tras (277),
  filtro de tracker (281), estatisticas e
  retrospectiva, widget de proximos
  episodios, conta Supabase e atualizacao
  propria com origem/tamanho/SHA-256.

## O que nao cabe ou esta adiado

- Marca e visual dele: fora; a identidade
  do INKVERSE e roxo/ciano com preto absoluto
  e os layouts escolhiveis que ja existem.
- Fonte embutida e scraping especifico: fora,
  como sempre; fonte aqui e cadastrada pelo
  usuario.
- OCR + traducao de pagina: atras da Etapa 3
  (Inkverse AI) e da conta, como registrado
  nas filas do 277 e do 289; nao entra agora.
- Sync WebDAV e backup em nuvem por arquivo:
  item 48 adiado por ele em 2026-12-30; o
  caminho e a conta Supabase.
- Android TV, Windows e iOS: fora (TV e o
  item 53 adiado por ele).
- Cor dinamica seguindo a capa: briga com a
  identidade, fora como nas outras referencias.

## O que entrou

Teclas no player, do suporte a controle do
Kototoro: o player nao ouvia teclado nem
controle de jogo (so toque, gestos e sessao
de midia). Agora, com o episodio aberto:

- Espaco, play/pause do controle, centro do
  direcional, Enter e botao A do controle de
  jogo pausam e retomam. Segurar nao repete.
- Seta esquerda/direita, L1/R1 e voltar/
  avancar do controle pulam 10 segundos pra
  tras ou pra frente; segurar repete o pulo.
- Volume e voltar continuam do sistema, sem
  interceptacao.

As teclas chamam as mesmas funcoes dos
botoes da tela e da sessao de midia
(alternarPausa e pular, com aviso na tela,
Cast e pulo guardado enquanto carrega), por
pontes registradas enquanto o player esta
na tela e limpas ao sair. Nada nasce ligado:
sem tecla, o player e o mesmo de antes.

## Fila do Kototoro pras proximas fatias

1. Espacos personalizados: escopos salvos
   por tipo, idioma e fonte no Navegar e na
   Biblioteca, sem perder Mangas | Animes.
2. DLNA alem do Cast, descobrindo aparelho
   na rede local, com o mesmo cuidado de
   nao derrubar o episodio tocando.
3. OCR + traducao no leitor quando a Etapa
   3 destravar, com chave propria e desligado
   por padrao.
4. Importar novel local (EPUB/TXT) como obra
   da biblioteca, junto das filas do 277/278.
5. Fonte quebrada marcada e filtro pra
   esconder/mostrar no Navegar, com aviso de
   quantas e por que, nos dois lados.
6. Transicao da capa ate os detalhes
   configuravel, respeitando reduzir
   animacoes e o preto absoluto.
"""

CHANGELOG = """
## INKVERSE pacote 293
- Link do Kototoro conferido contra o app:
  manga, novel e video num so, OCR local,
  DLNA e espacos, licenca Apache 2.0, adaptar
  com credito. Quase tudo ja existia,
  inclusive o layout Kototoro confirmado no
  aparelho. Entra o suporte a teclas do
  player: espaco, play/pause, centro do
  direcional e botao A pausam e retomam;
  setas, L1/R1 e voltar/avancar pulam
  10 segundos, pelas mesmas funcoes da tela.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 292" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 292 ainda nao aplicado; abortando sem escrever.")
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

# 1) Import da tecla, na ordem alfabetica.
trocar(
    PLAYER,
    "import android.util.Rational\n"
    "import android.view.WindowManager\n",
    "import android.util.Rational\n"
    "import android.view.KeyEvent\n"
    "import android.view.WindowManager\n",
    "import android.view.KeyEvent\n",
)

# 2) Pontes das teclas no companion, ao lado
# do estado que o PiP ja le.
ANTIGO = """        // INKVERSE pacote 252: dimensoes do video atual pro
        // PiP (manual e automatico) usar a proporcao real.
        @Volatile
        var dimensoesAgora: Pair<Int, Int> = 0 to 0
"""
NOVO = """        // INKVERSE pacote 252: dimensoes do video atual pro
        // PiP (manual e automatico) usar a proporcao real.
        @Volatile
        var dimensoesAgora: Pair<Int, Int> = 0 to 0

        // INKVERSE pacote 293: pontes das teclas do
        // player (teclado e controle de jogo, ideia
        // do Kototoro, Apache 2.0, codigo proprio).
        // Registradas enquanto o player esta na tela
        // e limpas ao sair; nulas, a tecla volta pro
        // sistema.
        @Volatile
        var aoAlternarPausaTecla: (() -> Unit)? = null

        @Volatile
        var aoPularTecla: ((Int) -> Unit)? = null
"""
trocar(PLAYER, ANTIGO, NOVO, "pontes das teclas do")

# 3) A Activity ouve as teclas. Pausar nao
# repete ao segurar; pular repete. Volume e
# voltar nao sao interceptados.
ANTIGO = """    // INKVERSE (auditoria 27): PiP automatico ao sair do app
"""
NOVO = """    // INKVERSE pacote 293: teclas do player.
    // Espaco, play/pause, centro do direcional,
    // Enter e botao A pausam e retomam; setas,
    // L1/R1 e voltar/avancar pulam 10 segundos.
    override fun onKeyDown(
        keyCode: Int,
        event: KeyEvent?,
    ): Boolean {
        when (keyCode) {
            KeyEvent.KEYCODE_SPACE,
            KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE,
            KeyEvent.KEYCODE_DPAD_CENTER,
            KeyEvent.KEYCODE_ENTER,
            KeyEvent.KEYCODE_NUMPAD_ENTER,
            KeyEvent.KEYCODE_BUTTON_A,
            -> {
                val alternar = aoAlternarPausaTecla
                    ?: return super.onKeyDown(keyCode, event)
                if ((event?.repeatCount ?: 0) == 0) {
                    alternar()
                }
                return true
            }
            KeyEvent.KEYCODE_DPAD_LEFT,
            KeyEvent.KEYCODE_BUTTON_L1,
            KeyEvent.KEYCODE_MEDIA_REWIND,
            -> {
                val pular = aoPularTecla
                    ?: return super.onKeyDown(keyCode, event)
                pular(-10)
                return true
            }
            KeyEvent.KEYCODE_DPAD_RIGHT,
            KeyEvent.KEYCODE_BUTTON_R1,
            KeyEvent.KEYCODE_MEDIA_FAST_FORWARD,
            -> {
                val pular = aoPularTecla
                    ?: return super.onKeyDown(keyCode, event)
                pular(10)
                return true
            }
        }
        return super.onKeyDown(keyCode, event)
    }

    // INKVERSE (auditoria 27): PiP automatico ao sair do app
"""
trocar(PLAYER, ANTIGO, NOVO, "override fun onKeyDown(")

# 4) As pontes apontam pras mesmas funcoes da
# sessao de midia e sao limpas ao sair.
ANTIGO = """    val proximoMidiaAtual by rememberUpdatedState { trocarEpisodio(1) }
"""
NOVO = """    // INKVERSE pacote 293: teclas apontam pras
    // mesmas funcoes da sessao de midia.
    SideEffect {
        PlayerActivity.aoAlternarPausaTecla = {
            alternarMidiaAtual()
        }
        PlayerActivity.aoPularTecla = { segundos ->
            pularMidiaAtual(segundos)
        }
    }
    DisposableEffect(Unit) {
        onDispose {
            PlayerActivity.aoAlternarPausaTecla = null
            PlayerActivity.aoPularTecla = null
        }
    }
    val proximoMidiaAtual by rememberUpdatedState { trocarEpisodio(1) }
"""
trocar(PLAYER, ANTIGO, NOVO, "teclas apontam pras")

# 5) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-KOTOTORO-TECLAS-PLAYER-293.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 293" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "teclado ou controle de jogo no player" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Agora da pra usar teclado ou controle de jogo no player:\n"
        "  espaco ou botao A pausa e retoma, e as setas ou L1/R1\n"
        "  pulam 10 segundos pra tras ou pra frente.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- You can now use a keyboard or game controller in the\n"
        "  player: space or the A button pauses and resumes, and\n"
        "  the arrows or L1/R1 skip 10 seconds back or forward.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 293 aplicado.")
