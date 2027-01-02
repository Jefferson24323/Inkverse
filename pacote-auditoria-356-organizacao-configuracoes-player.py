# Pacote 356 - organizacao das configuracoes,
# fatia 2: grupos avancados do Player junto
# dos grupos base.
#
# "Proxima" dele de 2027-01-02 08:38,
# continuando a fila registrada depois do
# 355. A organizacao comecou no pacote 298
# (trackers extras do torrent pro grupo
# proprio Torrent, mesma chave/valor).
#
# Mapeando as telas atuais: Aparencia,
# Biblioteca, Navegar, Downloads, Leitor,
# Dados, Seguranca e Avancado ja estao em
# grupos nomeados. O Player tinha o mesmo
# assunto partido em dois grupos distantes:
# Gestos e Gestos avancado, Imagem e
# decodificador e Decodificador avancado,
# Legendas e audio, Audio avancado e
# Legendas avancado - quem procurava uma
# opcao de gesto ou de legenda tinha que
# rolar a tela inteira pra achar o resto.
#
# Entrou: cada grupo avancado foi juntado
# no seu grupo base, na mesma tela e na
# mesma ordem interna. Nenhuma opcao mudou
# de chave, valor, padrao ou comportamento
# - so onde ela mora. Os titulos dos grupos
# avancados sairam da tela; os textos deles
# continuam nos recursos de idioma.
#
# Lado manga: o Leitor ja tem os grupos
# nomeados sem grupo avancado partido
# (Exibicao, E-Ink, Leitura, rolagem
# automatica e paginado), entao nao havia
# o que juntar la sem inventar mudanca.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 355\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 355 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


PLAYER = (
    "app/src/main/java/eu/kanade/presentation/"
    "more/settings/screen/SettingsPlayerScreen.kt"
)


def fecha_parentese(texto, abre):
    # Indice do ) que fecha o ( em abre,
    # ignorando parenteses dentro de texto.
    profundidade = 0
    i = abre
    while i < len(texto):
        c = texto[i]
        if c == '"':
            i += 1
            while i < len(texto) and texto[i] != '"':
                if texto[i] == "\\":
                    i += 1
                i += 1
        elif c == "(":
            profundidade += 1
        elif c == ")":
            profundidade -= 1
            if profundidade == 0:
                return i
        i += 1
    print("Parentese sem fechar; abortando sem escrever.")
    sys.exit(1)


def grupo(texto, titulo):
    # (inicio do grupo, inicio dos itens,
    # fim dos itens, fim do grupo) ou None.
    marca = "title = stringResource(MR.strings." + titulo + "),"
    pos = texto.find(marca)
    if pos < 0:
        return None
    if texto.count(marca) > 1:
        print(f"Titulo nao unico: {titulo}")
        sys.exit(1)
    inicio = texto.rfind("Preference.PreferenceGroup(", 0, pos)
    if inicio < 0:
        print(f"Grupo nao achado: {titulo}")
        sys.exit(1)
    lista = texto.find("preferenceItems = listOf(", pos)
    abre = texto.index("(", lista)
    fecha = fecha_parentese(texto, abre)
    fim_grupo = fecha_parentese(
        texto, texto.index("(", inicio)
    )
    return inicio, abre + 1, fecha, fim_grupo + 1


def juntar(texto, origem, destino):
    # Move os itens do grupo origem pro fim
    # do grupo destino e tira o grupo origem.
    # Origem ausente = ja juntado, nao duplica.
    g_origem = grupo(texto, origem)
    if g_origem is None:
        return texto
    g_destino = grupo(texto, destino)
    if g_destino is None:
        print(f"Grupo destino nao achado: {destino}")
        sys.exit(1)
    itens = texto[g_origem[1]:g_origem[2]]
    if not itens.strip():
        print(f"Grupo origem vazio: {origem}")
        sys.exit(1)
    # Tira o grupo origem inteiro, com a
    # virgula e a quebra de linha dele.
    fim = g_origem[3]
    if texto[fim:fim + 2] == ",\n":
        fim += 2
    texto = texto[:g_origem[0]] + texto[fim:]
    # Insere os itens antes do fecha da
    # lista do destino, com a marca da fatia.
    g_destino = grupo(texto, destino)
    pos = texto.rfind("\n", 0, g_destino[2]) + 1
    marca = (
        "                    // INKVERSE pacote 356: opcoes do\n"
        "                    // grupo avancado junto do grupo\n"
        "                    // base, mesma chave e valor.\n"
    )
    return texto[:pos] + marca + itens.lstrip("\n") + texto[pos:]


caminho = raiz / PLAYER
texto = caminho.read_text(encoding="utf-8")
for origem, destino in [
    ("ink_gestos_avancado", "ink_gestos"),
    ("ink_decodificador_avancado", "ink_imagem_e_decodificador"),
    ("ink_audio_avancado", "ink_legendas_e_audio"),
    ("ink_legendas_avancado", "ink_legendas_e_audio"),
]:
    texto = juntar(texto, origem, destino)
caminho.write_text(texto, encoding="utf-8")

criar(
    "docs/architecture/INKVERSE-ORGANIZACAO-CONFIGURACOES-356.md",
    "# Organizacao das configuracoes - fatia 2 (356)\n"
    "\n"
    "\"Proxima\" de 2027-01-02 08:38, continuando a\n"
    "fila registrada depois do 355. A organizacao\n"
    "comecou no pacote 298 (trackers extras do\n"
    "torrent pro grupo proprio Torrent, mesma\n"
    "chave/valor).\n"
    "\n"
    "Mapeamento das telas atuais: Aparencia,\n"
    "Biblioteca, Navegar, Downloads, Leitor, Dados,\n"
    "Seguranca e Avancado ja estao em grupos\n"
    "nomeados. O Player tinha o mesmo assunto\n"
    "partido em dois grupos distantes na mesma\n"
    "tela.\n"
    "\n"
    "Entrou:\n"
    "\n"
    "- Gestos avancado junto de Gestos.\n"
    "- Decodificador avancado junto de Imagem e\n"
    "  decodificador.\n"
    "- Audio avancado e Legendas avancado junto de\n"
    "  Legendas e audio, nessa ordem.\n"
    "- Nenhuma opcao mudou de chave, valor, padrao\n"
    "  ou comportamento: so onde ela mora. Os\n"
    "  titulos dos grupos avancados sairam da tela;\n"
    "  os textos continuam nos recursos de idioma.\n"
    "- Lado manga: o Leitor ja tem os grupos\n"
    "  nomeados sem grupo avancado partido, entao\n"
    "  nao havia o que juntar la.\n"
    "\n"
    "Fila registrada que ainda falta: resto da\n"
    "organizacao das configuracoes dos dois lados em\n"
    "fatias (textos fixos em portugues da atualizacao\n"
    "automatica de animes na Biblioteca e da traducao\n"
    "automatica no Navegar virando recurso de idioma;\n"
    "grupos Biblioteca/Leitor/Extensoes dentro do\n"
    "Avancado avaliados pras telas proprias); itens\n"
    "do plano 2027 e filas das referencias/Hikari.\n",
    "Organizacao das configuracoes - fatia 2 (356)",
)

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 356\n" not in texto:
    changelog.write_text(
        texto.rstrip()
        + "\n\n## INKVERSE pacote 356\n"
        + "- Organizacao das configuracoes, fatia 2:\n"
        + "  grupos avancados do Player juntados nos\n"
        + "  grupos base da mesma tela (Gestos,\n"
        + "  Imagem e decodificador, Legendas e audio),\n"
        + "  mesma chave, valor e comportamento, so\n"
        + "  onde a opcao mora. Leitor ja estava em\n"
        + "  grupos nomeados, sem o que juntar.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "As configurações do Player ficaram mais fáceis de achar"
if guarda not in texto:
    item = (
        "- " + guarda + ": as opções que ficavam nos "
        "grupos avançados, longe do resto, agora ficam "
        "junto do grupo delas — gestos com gestos, "
        "decodificador com imagem, áudio e legenda "
        "avançados com legendas e áudio. Nada mudou de "
        "valor, só de lugar.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Player settings are now easier to find" not in texto:
    item = (
        "- Player settings are now easier to find: the "
        "options that lived in the advanced groups, far "
        "from the rest, now sit with their own group — "
        "gestures with gestures, decoder with image, "
        "advanced audio and subtitles with subtitles "
        "and audio. Nothing changed value, only place.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n", "## English\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 356 aplicado.")
