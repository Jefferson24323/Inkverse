# Pacote 360 - plano 2027: auditoria de
# acessibilidade das telas principais.
#
# "Proxima" de 2027-01-02 09:36, continuando
# os itens do plano 2027 depois do 359
# (origem e assinatura no dialogo de
# extensao nao confiavel).
#
# Conferido no codigo atual (Inicio,
# Biblioteca, Atualizacoes, Historico,
# Navegar, Mais, detalhes, leitor e player):
# a maioria dos icones sem descricao e
# decorativa, do lado de texto que ja diz o
# nome, e leitor/Mais ja nomeiam os botoes.
# O que estava errado de verdade:
# - Player: a seta de voltar/avancar e
#   desenho em Canvas, sem nome nenhum pro
#   leitor de tela; acao da fileira lia icone
#   e texto separados, sem papel de botao;
#   HQ idem; linha de episodio/faixa nao
#   dizia qual esta selecionada.
# - Inicio: avatar de 34dp tocavel, sem nome
#   e abaixo do alvo minimo de 48dp; chips
#   de filtro sem papel nem estado.
# - Atualizacoes: botao de expandir/recolher
#   grupo sem nome, nos dois lados.
# - Detalhes do anime: acao inativa em
#   alpha 0.38, rotulo quase ilegivel, icone
#   e texto lidos separados, sem estado.
#
# Entrou, sem mudar o visual de quem nao usa
# acessibilidade (so o rotulo inativo dos
# detalhes clareia pra cor secundaria, que
# continua distinguindo do ativo):
# - Nome e papel de botao nas acoes do
#   player, voltar/avancar com os segundos,
#   HQ como servidor e qualidade, episodio
#   atual e faixa selecionada anunciados.
# - Avatar do Inicio com nome de perfil e
#   alvo minimo de 48dp; chips como aba
#   selecionada ou nao.
# - Expandir/recolher nomeado nas
#   Atualizacoes de manga e de anime.
# - Acoes dos detalhes lidas como um botao
#   so, com estado ativo e contraste legivel.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 359\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 359 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


def trocar(texto, velho, novo, onde):
    if novo in texto:
        return texto
    if texto.count(velho) != 1:
        print(f"Ancora nao unica em {onde}: {velho[:60]}")
        sys.exit(1)
    return texto.replace(velho, novo, 1)


def trocar_todos(texto, velho, novo, onde):
    if velho not in texto:
        if novo in texto:
            return texto
        print(f"Ancora sumiu em {onde}: {velho[:60]}")
        sys.exit(1)
    return texto.replace(velho, novo)


def importar(texto, linha, depois_de, onde):
    if linha in texto:
        return texto
    if texto.count(depois_de) != 1:
        print(f"Ancora de import nao unica em {onde}")
        sys.exit(1)
    return texto.replace(depois_de, depois_de + linha, 1)


def ler(caminho):
    return (raiz / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    (raiz / caminho).write_text(texto, encoding="utf-8")


# ---------- Player ----------
caminho = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerControles.kt"
)
texto = ler(caminho)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.Role\n",
    "import androidx.compose.ui.layout.ContentScale\n",
    "imports de semantica do player",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.contentDescription\n",
    "import androidx.compose.ui.semantics.Role\n",
    "imports de semantica do player",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.role\n",
    "import androidx.compose.ui.semantics.contentDescription\n",
    "imports de semantica do player",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.selected\n",
    "import androidx.compose.ui.semantics.role\n",
    "imports de semantica do player",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.semantics\n",
    "import androidx.compose.ui.semantics.selected\n",
    "imports de semantica do player",
)# Acao da fileira: um botao so, sem ler icone
# e texto separados.
texto = trocar(
    texto,
    """    Column(
        modifier = Modifier
            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 8.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(
            imageVector = icone,
            contentDescription = texto,""",
    """    Column(
        modifier = Modifier
            .semantics(mergeDescendants = true) {
                role = Role.Button
            }
            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 8.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(
            imageVector = icone,
            contentDescription = null,""",
    "acao do player como botao",
)
# HQ: nome do que ele abre.
texto = trocar(
    texto,
    """                Box(
                    modifier = Modifier
                        .size(48.dp)
                        .clickable { onHq() },""",
    """                val nomeHq = stringResource(
                    MR.strings.ink_a11y_servidor_qualidade,
                )
                Box(
                    modifier = Modifier
                        .size(48.dp)
                        .semantics(mergeDescendants = true) {
                            role = Role.Button
                            contentDescription = nomeHq
                        }
                        .clickable { onHq() },""",
    "botao HQ nomeado",
)
# Seta desenhada: nome com os segundos.
texto = trocar(
    texto,
    """internal fun BotaoPularDez(segundos: Int, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .size(72.dp)
            .clickable { onClick() },""",
    """internal fun BotaoPularDez(segundos: Int, onClick: () -> Unit) {
    val nomePular = if (segundos < 0) {
        stringResource(
            MR.strings.ink_a11y_voltar_segundos,
            -segundos,
        )
    } else {
        stringResource(
            MR.strings.ink_a11y_avancar_segundos,
            segundos,
        )
    }
    Box(
        modifier = Modifier
            .size(72.dp)
            .semantics(mergeDescendants = true) {
                role = Role.Button
                contentDescription = nomePular
            }
            .clickable { onClick() },""",
    "seta de pular nomeada",
)
# Linha de episodio: atual anunciado.
texto = trocar(
    texto,
    """            .clickable { onClick() }
            .padding(horizontal = 12.dp, vertical = 10.dp),""",
    """            .semantics(mergeDescendants = true) {
                role = Role.Button
                selected = atual
            }
            .clickable { onClick() }
            .padding(horizontal = 12.dp, vertical = 10.dp),""",
    "episodio atual anunciado",
)
# Linha de faixa: selecionada anunciada.
texto = trocar(
    texto,
    """            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 12.dp),""",
    """            .semantics(mergeDescendants = true) {
                role = Role.Button
                selected = selecionada
            }
            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 12.dp),""",
    "faixa selecionada anunciada",
)
gravar(caminho, texto)

# ---------- Inicio ----------
caminho = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "inicio/InicioTab.kt"
)
texto = ler(caminho)
texto = importar(
    texto,
    "import androidx.compose.material3.minimumInteractiveComponentSize\n",
    "import androidx.compose.material3.MaterialTheme\n",
    "imports de semantica do inicio",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.Role\n",
    "import androidx.compose.material3.minimumInteractiveComponentSize\n",
    "imports de semantica do inicio",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.contentDescription\n",
    "import androidx.compose.ui.semantics.Role\n",
    "imports de semantica do inicio",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.role\n",
    "import androidx.compose.ui.semantics.contentDescription\n",
    "imports de semantica do inicio",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.selected\n",
    "import androidx.compose.ui.semantics.role\n",
    "imports de semantica do inicio",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.semantics\n",
    "import androidx.compose.ui.semantics.selected\n",
    "imports de semantica do inicio",
)# Avatar: nome de perfil e alvo de 48dp, com
# o desenho continuando de 34dp.
texto = trocar(
    texto,
    """                            val modificadorAvatar = Modifier
                                .size(34.dp)""",
    """                            val nomePerfil = stringResource(
                                MR.strings.ink_a11y_perfil,
                            )
                            val modificadorAvatar = Modifier
                                .minimumInteractiveComponentSize()
                                .semantics {
                                    role = Role.Button
                                    contentDescription = nomePerfil
                                }
                                .size(34.dp)""",
    "avatar nomeado com alvo minimo",
)
# Chips de filtro: aba com estado.
texto = trocar(
    texto,
    """                    .clickable { onSelecionar(indice) }
                    .padding(horizontal = 16.dp, vertical = 8.dp),""",
    """                    .semantics(mergeDescendants = true) {
                        role = Role.Tab
                        selected = ativo
                    }
                    .clickable { onSelecionar(indice) }
                    .padding(horizontal = 16.dp, vertical = 8.dp),""",
    "chip de filtro como aba",
)
gravar(caminho, texto)

# ---------- Atualizacoes ----------
caminho = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeAtualizacoes.kt"
)
texto = ler(caminho)
texto = trocar_todos(
    texto,
    """                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.primary,
                    )
                }
            }
            IconButton(""",
    """                        contentDescription = stringResource(
                            if (expandido) {
                                MR.strings.ink_a11y_recolher_grupo
                            } else {
                                MR.strings.ink_a11y_expandir_grupo
                            },
                        ),
                        tint = MaterialTheme.colorScheme.primary,
                    )
                }
            }
            IconButton(""",
    "expandir grupo nomeado",
)
gravar(caminho, texto)

# ---------- Detalhes do anime ----------
caminho = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeDetailsScreen.kt"
)
texto = ler(caminho)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.Role\n",
    "import androidx.compose.ui.platform.LocalContext\n",
    "imports de semantica dos detalhes",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.role\n",
    "import androidx.compose.ui.semantics.Role\n",
    "imports de semantica dos detalhes",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.selected\n",
    "import androidx.compose.ui.semantics.role\n",
    "imports de semantica dos detalhes",
)
texto = importar(
    texto,
    "import androidx.compose.ui.semantics.semantics\n",
    "import androidx.compose.ui.semantics.selected\n",
    "imports de semantica dos detalhes",
)# Inativo legivel: cor secundaria no lugar do
# alpha 0.38; ativo continua na primaria.
texto = trocar(
    texto,
    """    val cor = if (ativo) {
        MaterialTheme.colorScheme.primary
    } else {
        MaterialTheme.colorScheme.onSurface.copy(alpha = 0.38f)
    }
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier
            .weight(1f)
            .combinedClickable(""",
    """    val cor = if (ativo) {
        MaterialTheme.colorScheme.primary
    } else {
        MaterialTheme.colorScheme.onSurfaceVariant
    }
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier
            .weight(1f)
            .semantics(mergeDescendants = true) {
                role = Role.Button
                selected = ativo
            }
            .combinedClickable(""",
    "acao dos detalhes legivel e anunciada",
)
texto = trocar(
    texto,
    """        Icon(
            imageVector = icone,
            contentDescription = rotulo,
            tint = cor,
            modifier = Modifier.size(20.dp),
        )""",
    """        Icon(
            imageVector = icone,
            contentDescription = null,
            tint = cor,
            modifier = Modifier.size(20.dp),
        )""",
    "icone da acao sem repetir o rotulo",
)
gravar(caminho, texto)

# Textos novos nos tres idiomas, um a um pra
# convergir de estado parcial sem duplicar.
TEXTOS = {
    "base": [
        ("ink_a11y_perfil", "Profile"),
        ("ink_a11y_expandir_grupo", "Expand group"),
        ("ink_a11y_recolher_grupo", "Collapse group"),
        (
            "ink_a11y_voltar_segundos",
            "Back %1$d seconds",
        ),
        (
            "ink_a11y_avancar_segundos",
            "Forward %1$d seconds",
        ),
        (
            "ink_a11y_servidor_qualidade",
            "Server and quality",
        ),
    ],
    "pt-rBR": [
        ("ink_a11y_perfil", "Perfil"),
        ("ink_a11y_expandir_grupo", "Expandir grupo"),
        ("ink_a11y_recolher_grupo", "Recolher grupo"),
        (
            "ink_a11y_voltar_segundos",
            "Voltar %1$d segundos",
        ),
        (
            "ink_a11y_avancar_segundos",
            "Avançar %1$d segundos",
        ),
        (
            "ink_a11y_servidor_qualidade",
            "Servidor e qualidade",
        ),
    ],
    "pt": [
        ("ink_a11y_perfil", "Perfil"),
        ("ink_a11y_expandir_grupo", "Expandir grupo"),
        ("ink_a11y_recolher_grupo", "Recolher grupo"),
        (
            "ink_a11y_voltar_segundos",
            "Voltar %1$d segundos",
        ),
        (
            "ink_a11y_avancar_segundos",
            "Avançar %1$d segundos",
        ),
        (
            "ink_a11y_servidor_qualidade",
            "Servidor e qualidade",
        ),
    ],
}
for idioma, itens in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma + "/strings.xml"
    )
    texto = ler(caminho)
    anterior = None
    for nome, valor in itens:
        if f'name="{nome}"' in texto:
            anterior = nome
            continue
        linha = (
            f'    <string name="{nome}">{valor}</string>\n'
        )
        if "</resources>" not in texto:
            print(f"strings.xml inesperado: {idioma}")
            sys.exit(1)
        if anterior is not None:
            marca = f'name="{anterior}">'
            fim = texto.index("\n", texto.index(marca)) + 1
            texto = texto[:fim] + linha + texto[fim:]
        else:
            seguinte = None
            for nome2, _ in itens:
                if f'name="{nome2}"' in texto:
                    seguinte = nome2
                    break
            if seguinte is not None:
                marca = f'name="{seguinte}">'
                inicio = texto.rindex("\n", 0, texto.index(marca)) + 1
                texto = texto[:inicio] + linha + texto[inicio:]
            else:
                texto = texto.replace(
                    "</resources>", linha + "</resources>", 1
                )
        anterior = nome
    gravar(caminho, texto)

criar(
    "docs/architecture/INKVERSE-PLANO-2027-ACESSIBILIDADE-360.md",
    "# INKVERSE pacote 360 - plano 2027\n"
    "\n"
    "Auditoria de acessibilidade das telas\n"
    "principais (Inicio, Biblioteca,\n"
    "Atualizacoes, Historico, Navegar, Mais,\n"
    "detalhes, leitor e player).\n"
    "\n"
    "Conferido: a maioria dos icones sem\n"
    "descricao e decorativa, do lado de texto\n"
    "que ja diz o nome; leitor e Mais ja\n"
    "nomeiam os botoes. Errado de verdade:\n"
    "seta de voltar/avancar do player desenhada\n"
    "em Canvas sem nome; acoes do player e dos\n"
    "detalhes lidas em pedacos, sem papel de\n"
    "botao nem estado; avatar do Inicio de\n"
    "34dp tocavel sem nome; chips de filtro sem\n"
    "estado; expandir grupo das Atualizacoes\n"
    "sem nome nos dois lados; rotulo inativo\n"
    "dos detalhes em alpha 0.38, ilegivel.\n"
    "\n"
    "Entrou nome, papel e estado nessas pecas,\n"
    "alvo minimo de 48dp no avatar e contraste\n"
    "legivel no rotulo inativo, sem mudar o\n"
    "visual de quem nao usa acessibilidade.\n"
    "\n"
    "Fila registrada que ainda falta: itens do\n"
    "plano 2027 (medicoes antes/depois;\n"
    "validacao no aparelho pelo checklist com\n"
    "matriz de estados) e filas das\n"
    "referencias/Hikari.\n",
    "acessibilidade das telas principais (360)",
)

# CHANGELOG: secao propria, com guarda.
texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 360\n" not in texto:
    texto = texto.rstrip() + (
        "\n\n## INKVERSE pacote 360\n"
        "- Plano 2027: auditoria de acessibilidade\n"
        "  das telas principais (nome, papel e\n"
        "  estado nas acoes do player e dos\n"
        "  detalhes, voltar/avancar com segundos,\n"
        "  avatar do Inicio nomeado com alvo de\n"
        "  48dp, chips como aba, expandir grupo\n"
        "  nomeado nas Atualizacoes dos dois lados\n"
        "  e rotulo inativo dos detalhes legivel),\n"
        "  sem mudar o visual de quem nao usa\n"
        "  acessibilidade.\n"
    )
    changelog.write_text(texto, encoding="utf-8")

# NOVIDADES pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Quem usa leitor de tela agora ouve o nome"
if guarda not in texto:
    item = (
        "- " + guarda + " dos botões que faltavam: "
        "voltar e avançar no player dizem os "
        "segundos, as ações do player e dos "
        "detalhes são lidas como um botão só com "
        "o estado, o avatar do Início diz Perfil "
        "e ficou mais fácil de tocar, expandir "
        "grupo nas Atualizações tem nome e o "
        "rótulo apagado dos detalhes ficou "
        "legível. Quem não usa acessibilidade "
        "continua com o visual do mesmo jeito.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Screen reader users now hear the name" not in texto:
    item = (
        "- Screen reader users now hear the name "
        "of the buttons that were missing it: "
        "back and forward in the player say the "
        "seconds, player and details actions are "
        "read as a single button with their "
        "state, the Home avatar says Profile and "
        "is easier to tap, expanding a group in "
        "Updates has a name and the faded label "
        "in details is readable now. If you do "
        "not use accessibility features, the app "
        "looks the same as before.\n"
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

print("Pacote 360 aplicado.")
