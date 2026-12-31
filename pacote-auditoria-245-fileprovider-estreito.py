# Pacote 245 - Etapa 11: estreitar os caminhos do FileProvider.
# Antes ele expunha cache inteiro, armazenamento externo inteiro
# e a raiz /storage/. Agora so as pastas que compartilhar,
# exportar, instalar e abrir em outro app realmente usam.
# Sem chave/token no app, nada destrutivo, conta por ultimo,
# Etapa 6 dispensada.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 244" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 244 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def novo_arquivo(caminho, conteudo):
    p = raiz / caminho
    if p.exists():
        if p.read_text(encoding="utf-8") == conteudo:
            return
        print(f"Arquivo existente diferente: {caminho}")
        sys.exit(1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


# 1) Caminhos do provedor: sai cache inteiro, externo inteiro
# e a raiz /storage/. Fica so o que e usado de verdade:
# - cache/compartilhado: imagem de progresso e retrospectiva
#   (movidas pra ca neste pacote);
# - cache/shared_image: imagem de pagina/capa compartilhada
#   pelo leitor (cacheImageDir que ja existia);
# - cache/anime-extensions: APK de extensao de anime pra
#   instalar pelo Android;
# - cache externo/compartilhado: arquivo temporario de
#   compartilhar (createFileInCacheDir, backup/log/imagem) e
#   o update.apk da atualizacao do app (movidos pra ca);
# - arquivos externos/anime-downloads: episodio baixado
#   abrindo em player externo;
# - arquivos externos/Pictures/INKVERSE: captura e GIF no
#   caminho antigo de compartilhar.
# Exportar episodio usa o seletor de arquivos do Android e
# nao passa pelo provedor; abrir backup continua pelo
# seletor/deep link, sem caminho novo.
editar(
    "app/src/main/res/xml/provider_paths.xml",
    """<?xml version="1.0" encoding="utf-8"?>
<paths>
    <cache-path
        name="cache_files"
        path="." />
    <external-path
        name="ext"
        path="." />
    <external-cache-path
        name="ext_cache_files"
        path="." />
    <external-files-path
        name="ext_files"
        path="." />
    <!--suppress AndroidElementNotAllowed -->
    <root-path
        name="ext_storage"
        path="/storage/" />
</paths>
""",
    """<?xml version="1.0" encoding="utf-8"?>
<!-- INKVERSE pacote 245 (Etapa 11): so as pastas que
     compartilhar, instalar e abrir em outro app usam.
     Sem cache inteiro, sem externo inteiro e sem a raiz
     de armazenamento. -->
<paths>
    <cache-path
        name="cache_compartilhado"
        path="compartilhado/" />
    <cache-path
        name="cache_shared_image"
        path="shared_image/" />
    <cache-path
        name="cache_anime_extensions"
        path="anime-extensions/" />
    <external-cache-path
        name="ext_cache_compartilhado"
        path="compartilhado/" />
    <external-files-path
        name="ext_anime_downloads"
        path="anime-downloads/" />
    <external-files-path
        name="ext_pictures_inkverse"
        path="Pictures/INKVERSE/" />
</paths>
""",
)

# 2) Arquivo temporario de compartilhar nasce na subpasta
# propria do cache externo (backup, log de erro e imagem
# compartilhada passam por este ajudante).
editar(
    "app/src/main/java/eu/kanade/tachiyomi/util/system/ContextExtensions.kt",
    """fun Context.createFileInCacheDir(name: String): File {
    val file = File(externalCacheDir, name)
""",
    """fun Context.createFileInCacheDir(name: String): File {
    // INKVERSE pacote 245 (Etapa 11): subpasta propria, que e
    // o unico caminho do cache externo no FileProvider.
    val pasta = File(externalCacheDir, "compartilhado").apply { mkdirs() }
    val file = File(pasta, name)
""",
)

# 3) APK da atualizacao do app na mesma subpasta, pra tela de
# atualizacao continuar oferecendo instalar pelo Android.
editar(
    "app/src/main/java/eu/kanade/tachiyomi/ui/more/NewUpdateScreenModel.kt",
    """    private val apkFile: File
        get() = File(context.externalCacheDir, "update.apk")
""",
    """    private val apkFile: File
        get() {
            // INKVERSE pacote 245 (Etapa 11): subpasta propria,
            // unico caminho do cache externo no FileProvider.
            val pasta = File(context.externalCacheDir, "compartilhado")
            pasta.mkdirs()
            return File(pasta, "update.apk")
        }
""",
)

# 4) Compartilhar progresso: imagem na subpasta do cache.
editar(
    "app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt",
    """        val arquivo = File(context.cacheDir, "inkverse-progresso.png")
""",
    """        val pastaCompartilhado = File(context.cacheDir, "compartilhado")
        pastaCompartilhado.mkdirs()
        val arquivo = File(pastaCompartilhado, "inkverse-progresso.png")
""",
)

# 5) Retrospectiva: mesma subpasta do cache.
editar(
    "app/src/main/java/eu/kanade/presentation/more/stats/RetrospectivaInkverse.kt",
    """        val arquivo = File(context.cacheDir, "inkverse-retrospectiva.png")
""",
    """        val pastaCompartilhado = File(context.cacheDir, "compartilhado")
        pastaCompartilhado.mkdirs()
        val arquivo = File(pastaCompartilhado, "inkverse-retrospectiva.png")
""",
)

# 6) Registro da fatia na Etapa 11.
novo_arquivo(
    "docs/architecture/ETAPA-11-FILEPROVIDER-245.md",
    """# Etapa 11 — FileProvider estreito (pacote 245)

Terceira fatia da Etapa 11, depois das lojas e do APK de
extensão só https (pacotes 243 e 244). Conta por último e
Etapa 6 dispensada seguem valendo. Sem chave ou token no
aplicativo e nada destrutivo.

## O que existia

`provider_paths.xml` expunha o cache inteiro, o
armazenamento externo inteiro, o cache externo inteiro, os
arquivos externos inteiros e a raiz `/storage/`. A concessão
de leitura continua sendo por URI e temporária, mas qualquer
arquivo dessas áreas podia virar URI compartilhável se algum
caminho do app fosse induzido a isso.

## Correção desta fatia

O provedor agora expõe só as pastas usadas de verdade:

- `cache/compartilhado/` — imagem de compartilhar progresso
  e retrospectiva, movidas pra cá neste pacote;
- `cache/shared_image/` — imagem de página/capa do leitor,
  que já nascia nessa subpasta (`cacheImageDir`);
- `cache/anime-extensions/` — APK de extensão de anime
  entregue ao instalador do Android;
- cache externo `compartilhado/` — arquivo temporário de
  compartilhar (`createFileInCacheDir`: backup, log de erro,
  imagem) e o `update.apk` da atualização do app, movidos
  pra cá neste pacote;
- arquivos externos `anime-downloads/` — episódio baixado
  abrindo em player externo;
- arquivos externos `Pictures/INKVERSE/` — captura de tela
  e GIF no caminho antigo de compartilhar.

Saíram o cache inteiro, o externo inteiro e a raiz
`/storage/`. Exportar episódio usa o seletor de arquivos do
Android e não passa pelo provedor; abrir backup continua
pelo seletor e pelo deep link `.tachibk`, sem caminho novo.
Nenhum dado é apagado: arquivo antigo fora das subpastas só
deixa de ser compartilhável, e cada fluxo recria o seu na
subpasta nova ao ser usado.

## Fila da Etapa 11

- Revisar WebView (acesso a arquivo/conteúdo, conteúdo
  misto) e logs com URL, sem quebrar fonte que precisa de
  login.
- Auditoria de dependências e análise estática no pipeline
  (workflow é edição manual do proprietário), com relatório
  sem segredo.
- Procedimento de incidente: triagem, correção, comunicação
  e release emergencial pelo fluxo de pacotes atual.
- Validação no aparelho: compartilhar progresso e
  retrospectiva, compartilhar backup, instalar atualização
  do app, instalar extensão de anime, episódio baixado em
  player externo e captura/GIF compartilhando normal.
""",
)

# 7) Changelog e novidades (mudanca visivel pra quem instala).
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 244\n",
    """## INKVERSE pacote 245

Etapa 11, terceira fatia: caminhos do FileProvider
estreitos. Antes o provedor de arquivos compartilhados
expunha cache inteiro, armazenamento externo inteiro e a
raiz de armazenamento; agora so as pastas que compartilhar
progresso/retrospectiva/backup, instalar atualizacao e
extensao de anime, abrir episodio baixado em outro player e
compartilhar captura/GIF realmente usam, com os arquivos
temporarios movidos pra subpastas proprias. Exportar
episodio e abrir backup nao mudam. Sem chave/token no app,
conta por ultimo, Etapa 6 dispensada.
NOVIDADES anotado pt+en.

## INKVERSE pacote 244
""",
)
editar(
    "NOVIDADES.md",
    "## Português\n",
    """## Português

- Segurança: o compartilhamento de arquivos do app agora só alcança as pastas que ele realmente compartilha, em vez do armazenamento inteiro. Compartilhar progresso, backup e episódio baixado continua igual.
""",
)
editar(
    "NOVIDADES.md",
    "## English\n",
    """## English

- Security: file sharing in the app now only reaches the folders it actually shares, instead of the whole storage. Sharing progress, backups and downloaded episodes works the same.
""",
)

print("Pacote 245 aplicado: Etapa 11, FileProvider estreito.")
