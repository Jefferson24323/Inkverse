# Pacote 73 - dividir os arquivos grandes do INKVERSE.
# Ultimo item da lista de 2026-12-29: PlayerActivity (4.661 linhas) e
# AnimeBrowseTab (3.103 linhas) quebrados em arquivos menores por
# assunto, no mesmo pacote (package) de cada um. So organizacao: o
# codigo e MOVIDO inteiro, sem reescrever - mesma tela, mesmos gestos,
# mesmas funcoes. Declaracao que era "private" no arquivo unico vira
# "internal" pra continuar visivel entre os arquivos do mesmo modulo.
# Idempotente: rodar de novo nao duplica nem quebra; estado parcial
# (um dos dois arquivos ja dividido) completa o outro.

import os
import re
import sys

RAIZ = os.getcwd()


def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()


def existe(caminho):
    return os.path.exists(os.path.join(RAIZ, caminho))


def gravar(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(conteudo)


def indice_ancora(linhas, ancora, caminho):
    achados = [i for i, linha in enumerate(linhas) if linha == ancora]
    if len(achados) != 1:
        sys.exit("ancora nao unica em " + caminho + ": " + ancora[:70])
    return achados[0]


def imports_usados(imports, texto):
    usados = []
    for imp in imports:
        nome = imp.split(" as ")[-1].strip().rsplit(".", 1)[-1].strip("`")
        # getValue/setValue entram pelo "by" do delegate, sem o nome
        # aparecer no texto; manter sempre que houver delegate.
        if nome in ("getValue", "setValue") and " by " in texto:
            usados.append(imp)
        elif re.search(r"\b" + re.escape(nome) + r"\b", texto):
            usados.append(imp)
    return usados


def montar_arquivo(pacote, imports, trechos):
    corpo = "".join(trechos).strip("\n") + "\n"
    usados = imports_usados(imports, corpo)
    cabeca = "package " + pacote + "\n\n"
    if usados:
        cabeca += "\n".join(usados) + "\n\n"
    return cabeca + corpo


def visibilidade(trecho):
    # Declaracao de topo que era private no arquivo unico precisa ser
    # internal pra ser vista dos outros arquivos do mesmo modulo.
    return re.sub(r"(?m)^private ", "internal ", trecho)


def dividir(caminho, partes, marca_pronto):
    """partes: lista de (destino ou None pra ficar, ancora de inicio,
    deslocamento). A primeira parte comeca depois do cabecalho
    (package/imports/comentario do arquivo), que fica no original."""
    texto = ler(caminho)
    linhas = texto.splitlines(keepends=True)
    limpas = [linha.rstrip("\n") for linha in linhas]

    # Cabecalho: package + imports (+ comentario/KDoc do arquivo).
    fim_cabeca = 0
    for i, linha in enumerate(limpas):
        if linha.startswith("import "):
            fim_cabeca = i + 1
    pacote = next(
        linha.removeprefix("package ").strip()
        for linha in limpas
        if linha.startswith("package ")
    )
    imports = [linha for linha in limpas[:fim_cabeca] if linha.startswith("import ")]

    # Ja dividido: nenhuma ancora de parte movida sobrou no original.
    movidas = [p for p in partes if p[0] is not None]
    if all(ancora not in limpas for _, ancora, _ in movidas):
        print("ja aplicado:", caminho, "-", marca_pronto)
        return

    cortes = []
    for destino, ancora, deslocamento in partes:
        cortes.append((destino, indice_ancora(limpas, ancora, caminho) + deslocamento))
    inicios = [c[1] for c in cortes]
    if inicios != sorted(inicios) or inicios[0] < fim_cabeca:
        sys.exit("ordem das ancoras inesperada em " + caminho)

    # Cabecalho do original vai ate o inicio da primeira parte,
    # incluindo o comentario de apresentacao do arquivo.
    cabeca_original = linhas[: inicios[0]]
    trechos_por_destino = {}
    ficam = []
    for pos, (destino, inicio) in enumerate(cortes):
        fim = cortes[pos + 1][1] if pos + 1 < len(cortes) else len(linhas)
        trecho = "".join(linhas[inicio:fim])
        if destino is None:
            ficam.append(trecho)
        else:
            trechos_por_destino.setdefault(destino, []).append(visibilidade(trecho))

    # Original: cabecalho (imports filtrados pelo que ficou) + partes
    # que ficam. O comentario de apresentacao continua no original.
    corpo_fica = "".join(ficam).rstrip("\n")
    if corpo_fica:
        corpo_fica += "\n"
    texto_cabeca = "".join(
        linha for linha in cabeca_original if not linha.startswith("import ")
    )
    usados = imports_usados(imports, corpo_fica + texto_cabeca)
    linhas_cabeca = [
        linha
        for linha in cabeca_original
        if not linha.startswith("import ") or linha.rstrip("\n") in usados
    ]
    gravar(caminho, "".join(linhas_cabeca) + corpo_fica)
    print("dividido:", caminho)

    pasta = os.path.dirname(caminho)
    for destino, trechos in trechos_por_destino.items():
        gravar(os.path.join(pasta, destino), montar_arquivo(pacote, imports, trechos))
        print("novo arquivo:", os.path.join(pasta, destino))


PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
dividir(
    PLAYER,
    [
        # Entrada: estado do episodio, tela inicial, escolher video,
        # marca de queda e a view do MPV.
        ("PlayerEntrada.kt", "/** Episodio em exibicao no player (auditoria 6). */", 0),
        # Fica: a tela do player em si (PlayerInkverse).
        (None, "private fun PlayerInkverse(", -1),
        # Controles: acao da fileira, setas de 10s, barra, episodio.
        ("PlayerControles.kt", "// Acao da fileira de baixo e do topo: icone branco com texto", 0),
        # Ajudantes: activity, proporcao, captura, capitulos, faixas.
        ("PlayerAjudantes.kt", "private fun Context.encontrarActivity(): Activity? {", 0),
        # Linha de faixa e controle: volta pros controles.
        ("PlayerControles.kt", "private fun LinhaFaixa(rotulo: String, selecionada: Boolean, onClick: () -> Unit) {", -1),
        # Ajudantes: link, caminho, tempos, headers, legendas, posicao.
        ("PlayerAjudantes.kt", "/** Link colado so vale http/https com host, content:// ou file://. */", 0),
    ],
    "PlayerEntrada.kt",
)

# A tela do player e chamada pela entrada: private -> internal.
texto_player = ler(PLAYER)
if "private fun PlayerInkverse(" in texto_player:
    gravar(PLAYER, texto_player.replace("private fun PlayerInkverse(", "internal fun PlayerInkverse(", 1))
    print("visibilidade:", PLAYER)

ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt"
dividir(
    ANIME,
    [
        # Repositorios: cadastro, leitura do indice (proto/json),
        # extensoes instaladas, instalar, site e copiar.
        ("AnimeRepositorios.kt", "data class RepositorioAnime(val nome: String, val indiceUrl: String) {", 0),
        # Fica: estado compartilhado e a entrada das tres abas.
        (None, "/** Estado compartilhado entre as abas Fontes e Extensões de anime. */", 0),
        # Aba Migrar.
        ("AnimeMigrarTab.kt", "private fun AnimeMigrarContent(", -1),
        # Aba Fontes: fonte resolvida, observar instalacoes, lista.
        ("AnimeFontesTab.kt", "/** Fonte instalada já resolvida pra exibição (nome, idioma, ícone). */", 0),
        # Aba Extensoes: catalogo e item da extensao.
        ("AnimeExtensoesTab.kt", "private fun AnimeExtensoesContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {", -1),
        # Lojas de extensoes: lista de repositorios e cartao.
        ("AnimeLojasTab.kt", "private fun RepositoriosAnimeContent(estado: AnimeCatalogoState, contentPadding: PaddingValues) {", -1),
        # Componentes compartilhados: titulo de secao, filtro de
        # fontes, selo 18+ e icone da extensao.
        ("AnimeComponentesTab.kt", "private fun TituloSecao(texto: String) {", -1),
    ],
    "AnimeRepositorios.kt",
)

print("Pacote 73 aplicado: arquivos grandes divididos por assunto.")
