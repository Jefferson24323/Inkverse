# Pacote 361 - versao propria pra Windows:
# plano registrado e pasta desktop/ fora do
# build Android.
#
# Pedido dele em 2027-01-02 09:46: "pode
# fazer pegar em notebook", notebook Windows,
# escolheu versao propria em vez de emulador.
#
# Limite honesto, conferido no codigo atual:
# extensao de manga/anime e APK Android e nao
# roda no Windows. A versao Windows nasce
# lendo o backup dele (.tachibk, protobuf com
# gzip, modelos kotlinx-serialization que ja
# existem), com biblioteca, historico e
# progresso, leitor e player proprios, e as
# fontes entram depois pelo caminho do plano,
# sem fonte embutida, sem scraping especifico
# e sem tela falsa.
#
# Tecnologia escolhida: Kotlin com Compose
# Multiplatform no desktop (JVM/Windows), no
# mesmo repositorio, pasta desktop/ fora do
# settings.gradle.kts ate a fatia que ligar o
# build dela. domain/data/source-api hoje sao
# android.library, entao nao entram direto no
# desktop; o que se reaproveita de verdade e
# o formato do backup, os conceitos do dominio
# e a identidade roxo/ciano com preto absoluto.
# Extrair modulo comum so quando uma fatia
# precisar, sem regredir o Android.
#
# Esta fatia e so plano + pasta: nenhum codigo
# Windows entra sem poder compilar e testar, e
# nada do Android muda. Sem NOVIDADES, porque
# quem instala o Android nao ve mudanca.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 360\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 360 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


PLANO = """# INKVERSE pra Windows — plano

Pedido do Jefferson em 2027-01-02: versão própria
do INKVERSE pra notebook Windows, em vez de rodar
o app Android num emulador.

## O limite, em linguagem simples

Extensão de mangá e de anime é um aplicativo
Android (APK). Ela não roda no Windows, do mesmo
jeito que programa de Windows não roda no celular.
Então a versão Windows não nasce com as fontes do
celular. Ela nasce lendo o backup que ele já faz
no app: biblioteca, categorias, histórico e
progresso de leitura e de episódios. Leitor de
mangá e player de vídeo são próprios da versão
Windows. As fontes entram depois, pelo caminho
deste plano, sem fonte embutida no programa, sem
coleta escondida de site nenhum e sem tela falsa
prometendo o que não funciona.

Distribuição igual à do Android: pelo GitHub, sem
loja de aplicativos. Nada de Play Store e nada de
Microsoft Store sem decisão dele.

## O que o código atual já tem de reaproveitável

Conferido no repositório antes de propor:

- O backup `.tachibk` é protobuf com gzip, com
  modelos em kotlinx-serialization
  (`data/backup/models`, campos numerados, anime
  nos campos 107 em diante e espelho AniZen/Aniyomi
  só de leitura nos 501 em diante). Esse formato é
  Kotlin puro e lê igual no Windows: é a porta de
  entrada da biblioteca dele, sem converter nada.
- Os conceitos do domínio (obra, capítulo,
  episódio, categoria, histórico, progresso,
  tracker) já estão separados por módulo
  (`domain`, `feature:home/read/watch`), mas os
  módulos hoje são biblioteca Android
  (`android.library`), então o código deles não
  entra direto no Windows. O que se reaproveita é
  o desenho e as regras, não o binário.
- A identidade é a mesma: roxo e ciano neon sobre
  preto absoluto, logo e kanji 宇宙.
- O banco é SQLDelight com SQLite, que também
  existe no desktop. A versão Windows pode ter o
  banco dela no mesmo desenho, sem tocar no banco
  do celular.

## Tecnologia escolhida e por quê

Kotlin com Compose Multiplatform no desktop
(JVM rodando no Windows), no mesmo repositório,
na pasta `desktop/`.

- É a mesma linguagem e o mesmo jeito de montar
  tela do app Android, então regra e visual se
  reaproveitam sem reescrever em outra língua.
- Lê o backup com a mesma biblioteca de
  serialização, sem formato novo.
- O player pode usar o MPV do Windows (libmpv),
  o mesmo motor do celular, em vez de trocar de
  motor e repetir os problemas que o Media3 deu.
- A pasta `desktop/` fica fora do
  `settings.gradle.kts` até a fatia que ligar o
  build dela. Enquanto isso, o build Android não
  enxerga a pasta e não pode regredir por causa
  dela. Ligar o build é fatia própria, com
  workflow manual dele pra gerar o programa
  Windows, igual ao Montar do Android — workflow
  nunca entra por pacote.

Alternativas descartadas: emulador (ele recusou),
Electron/web (reescreve tudo em outra língua e o
player sofreria), .NET/WinUI (nada se reaproveita).

## Fontes no Windows: o caminho

Nesta ordem, cada passo só quando o anterior
estiver de pé no notebook dele:

1. Arquivos dele: mangá em pasta/CBZ e vídeo
   local que ele já tem no computador, lidos e
   assistidos dentro do programa, com progresso
   guardado. É o equivalente da fonte local que o
   Android já tem.
2. Lojas cadastradas por ele, igual ao celular:
   ele cola o endereço e o programa lê o índice.
   A fonte em si precisa ser um formato que rode
   no Windows — regras declarativas em arquivo
   (JSON) lidas pelo programa, sem código de
   terceiro rodando dentro dele. APK de extensão
   nunca é executado, emulado ou traduzido.
3. Só depois, se ele quiser e sabendo do risco,
   avaliar fonte com código. Sem essa decisão,
   não entra.

Sem fonte embutida, sem endereço fixo no código e
sem coleta específica de site: quem cadastra a
loja é ele, igual ao Android.

## Fatias, na ordem

- W0 (pacote 361): este plano registrado e a
  pasta `desktop/` fora do build Android. Nenhum
  código Windows ainda, porque código que não dá
  pra compilar e testar aqui não entra como base.
- W1: projeto desktop ligável — build próprio da
  pasta, janela vazia com a identidade INKVERSE e
  o passo a passo do workflow manual que gera o
  programa Windows no GitHub. Só fecha com o
  programa abrindo no notebook dele.
- W2: ler o backup `.tachibk` dele e mostrar a
  biblioteca (mangás e animes, categorias, capas
  pelo endereço guardado), sem gravar nada por
  cima do backup. Biblioteca enorme dele é o
  teste de tamanho desde a primeira tela.
- W3: histórico e progresso, Continuar lendo e
  Continuar assistindo, busca na biblioteca.
- W4: leitor de mangá de arquivo local
  (pasta/CBZ), com progresso guardado no banco
  do desktop e exportação compatível com o
  backup do celular.
- W5: player de vídeo local com MPV do Windows,
  posição guardada e os controles principais.
- W6: lojas cadastradas por ele com fonte em
  regras declarativas, busca e detalhes, nos dois
  lados. Sem isso, Navegar não existe no Windows.
- W7: atualização da biblioteca pelas fontes do
  W6, downloads e o resto da paridade que fizer
  sentido no computador, fatia a fatia.

Cada fatia é um pacote numerado, um de cada vez
aguardando o verde, e só avança com o programa
abrindo no notebook dele. O Android continua
como está em todas elas: se uma fatia precisar
mexer em código compartilhado, ela prova que o
Android não regrediu antes de entrar.

## O que não entra

- Extensão APK rodando, emulada ou traduzida.
- Fonte embutida, scraping específico, tela falsa.
- Conta ou sincronização: ele mandou tirar do
  app em 2027-01-01 e isso vale pro Windows. A
  ponte entre celular e notebook é o arquivo de
  backup, levado por ele.
- Loja de aplicativos sem decisão dele.
"""

DESKTOP_README = """# INKVERSE Desktop (Windows)

Versão própria do INKVERSE pra Windows, pedida em
2027-01-02. O plano completo, com o limite das
extensões APK, a tecnologia escolhida e as fatias
W0 a W7, está em
`docs/architecture/INKVERSE-WINDOWS-PLANO-361.md`.

Esta pasta fica fora do `settings.gradle.kts` de
propósito: o build Android não enxerga nada daqui
e não pode regredir por causa dela. O build
próprio do desktop entra na fatia W1, junto do
passo a passo do workflow manual que gera o
programa Windows no GitHub.
"""

criar(
    "docs/architecture/INKVERSE-WINDOWS-PLANO-361.md",
    PLANO,
    "INKVERSE pra Windows — plano",
)
criar(
    "desktop/README.md",
    DESKTOP_README,
    "INKVERSE Desktop (Windows)",
)

# CHANGELOG: secao propria no fim, com guarda.
texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 361\n" not in texto:
    texto = texto.rstrip() + "\n\n" + (
        "## INKVERSE pacote 361\n"
        "- Versao propria pra Windows, fatia W0: plano\n"
        "  registrado (extensao APK nao roda no Windows;\n"
        "  nasce lendo o backup .tachibk, leitor e player\n"
        "  proprios, fontes depois por loja cadastrada\n"
        "  com regras declarativas, sem fonte embutida)\n"
        "  e pasta desktop/ fora do build Android, sem\n"
        "  mudar nada do app. Kotlin com Compose\n"
        "  Multiplatform no desktop, fatias W0 a W7.\n"
    )
    changelog.write_text(texto, encoding="utf-8")

print("Pacote 361 aplicado.")
