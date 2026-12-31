# Pacote 249 - selo "Sem repositorio" so quando a
# extensao instalada nao esta em nenhuma loja mesmo
# (prints dele: AniBunker, Anikyuu e Rede Canais com o
# selo). Conferido nos indices reais das lojas dele:
# as tres existem no catalogo do Project Nox, com o
# mesmo pacote. O selo aparecia porque a instalada nao
# casava com o catalogo montado, e havia tres caminhos
# pra isso sem a loja sumir de verdade:
# 1) loja oculta era pulada na leitura, entao instalada
#    dela ficava fora do catalogo e sem atualizacao;
# 2) loja cadastrada que falhava ao ler virava selo
#    nas instaladas dela, como se nao existisse;
# 3) duas instaladas com mesmo nome e idioma, de
#    pacotes diferentes, uma era descartada na
#    deduplicacao e ganhava o selo.
# Correcao: loja oculta continua valendo pras ja
# instaladas (selo fora, atualizacao volta) sem mostrar
# o resto do catalogo dela; com loja falhando, o selo
# nao aparece (o aviso de erro ja explica); instalada
# nunca e descartada na deduplicacao. Se a loja de
# origem realmente nao estiver cadastrada, o selo
# fica, agora tocavel, explicando e levando pra tela
# de lojas pra ele cadastrar. Nada e apagado.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 248" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 248 ainda nao aplicado; abortando sem escrever.")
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


BROWSE = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt"
EXTENSOES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt"

# 1) Estado: quantas lojas cadastradas falharam ao ler.
# Com falha, instalada fora do catalogo pode ser da
# loja que nao leu, entao o selo nao pode afirmar que
# ela nao tem repositorio.
editar(
    BROWSE,
    "    var ocultos by mutableStateOf<Set<String>>(emptySet())\n",
    "    var ocultos by mutableStateOf<Set<String>>(emptySet())\n"
    "    // INKVERSE pacote 249: lojas que falharam ao ler\n"
    "    // na ultima atualizacao do catalogo.\n"
    "    var lojasComFalha by mutableStateOf(0)\n",
)

# 2) Loja oculta e lida numa lista separada, em vez de
# pulada: ela nao entra na lista de disponiveis, mas
# volta a valer pras extensoes ja instaladas dela.
editar(
    BROWSE,
    """            val todas = withContext(Dispatchers.IO) {
                val lista = mutableListOf<ExtensaoAnime>()
""",
    """            var falhasOcultas = 0
            val (todas, listaOcultas) = withContext(Dispatchers.IO) {
                val lista = mutableListOf<ExtensaoAnime>()
                val listaOcultas = mutableListOf<ExtensaoAnime>()
""",
)
editar(
    BROWSE,
    """                for (repositorio in cadastrados) {
                    if (repositorio.indiceUrl in escondidos) {
                        metasLidas[repositorio.indiceUrl] =
                            lerMetaRepositorio(repositorio)
                        continue
                    }
                    try {
                        val resultado = lerIndiceRepositorio(repositorio)
                        val meta = resultado.meta
                            ?: lerMetaRepositorio(repositorio)
                        metasLidas[repositorio.indiceUrl] = meta
                        contagem[repositorio.indiceUrl] = resultado.extensoes.size
                        lista += resultado.extensoes
                    } catch (e: Exception) {
                        val meta = lerMetaRepositorio(repositorio)
                        metasLidas[repositorio.indiceUrl] = meta
                        falhas += meta.nome + " (" + motivoErroLeitura(e) + ")"
                    }
                }
                lista
""",
    """                for (repositorio in cadastrados) {
                    // INKVERSE pacote 249: loja oculta tambem
                    // e lida, numa lista separada. Ela nao
                    // mostra o catalogo na lista, mas volta
                    // a valer pras extensoes ja instaladas
                    // dela, que antes ganhavam o selo "Sem
                    // repositorio" e ficavam sem atualizacao.
                    val oculta = repositorio.indiceUrl in escondidos
                    try {
                        val resultado = lerIndiceRepositorio(repositorio)
                        val meta = resultado.meta
                            ?: lerMetaRepositorio(repositorio)
                        metasLidas[repositorio.indiceUrl] = meta
                        contagem[repositorio.indiceUrl] = resultado.extensoes.size
                        if (oculta) {
                            listaOcultas += resultado.extensoes
                        } else {
                            lista += resultado.extensoes
                        }
                    } catch (e: Exception) {
                        val meta = lerMetaRepositorio(repositorio)
                        metasLidas[repositorio.indiceUrl] = meta
                        if (oculta) {
                            falhasOcultas++
                        } else {
                            falhas += meta.nome + " (" + motivoErroLeitura(e) + ")"
                        }
                    }
                }
                lista to listaOcultas
""",
)
editar(
    BROWSE,
    "            metas = metasLidas\n            contagens = contagem\n",
    "            metas = metasLidas\n"
    "            contagens = contagem\n"
    "            lojasComFalha = falhas.size + falhasOcultas\n",
)

# 3) Deduplicacao por nome+idioma nunca descarta uma
# instalada: duas instaladas com mesmo nome e idioma,
# de pacotes diferentes, ficam as duas.
editar(
    BROWSE,
    """                .groupBy { it.nome.trim().lowercase() + "|" + it.idioma }
                .values
                .map { iguais ->
                    val instaladasDoGrupo = iguais.filter {
                        it.pacote in instaladasLidas
                    }
                    if (instaladasDoGrupo.isNotEmpty()) {
                        maiorVersao(instaladasDoGrupo)
                    } else {
                        maiorVersao(iguais)
                    }
                }
""",
    """                .groupBy { it.nome.trim().lowercase() + "|" + it.idioma }
                .values
                .flatMap { iguais ->
                    // INKVERSE pacote 249: instalada nunca
                    // e descartada aqui. Duas instaladas
                    // com mesmo nome e idioma, de pacotes
                    // diferentes, ficam as duas; descartar
                    // uma fazia ela ganhar o selo "Sem
                    // repositorio" estando na loja.
                    val instaladasDoGrupo = iguais.filter {
                        it.pacote in instaladasLidas
                    }
                    instaladasDoGrupo.ifEmpty {
                        listOf(maiorVersao(iguais))
                    }
                }
""",
)

# 4) Catalogo visivel vira variavel e as instaladas de
# loja oculta entram nele, com a mesma escolha de
# assinatura da loja visivel.
editar(
    BROWSE,
    "            extensoes = todas\n",
    "            val catalogoVisivel = todas\n",
)
editar(
    BROWSE,
    """                .sortedWith(
                    compareBy<ExtensaoAnime> { prioridadeIdioma(it.idioma) }
                        .thenBy { it.nome.lowercase() },
                )
""",
    """                .sortedWith(
                    compareBy<ExtensaoAnime> { prioridadeIdioma(it.idioma) }
                        .thenBy { it.nome.lowercase() },
                )
            // INKVERSE pacote 249: instalada de loja
            // oculta entra no catalogo (selo fora e
            // atualizacao de volta); o resto do catalogo
            // da loja oculta segue fora da lista.
            val pacotesVisiveis = catalogoVisivel
                .map { it.pacote }
                .toSet()
            val deLojaOculta = listaOcultas
                .filter {
                    it.pacote in instaladasLidas &&
                        it.pacote !in pacotesVisiveis
                }
                .groupBy { it.pacote }
                .values
                .map { versoes ->
                    val assinaturas = assinaturasLidas[
                        versoes.first().pacote
                    ].orEmpty()
                    val mesmaAssinatura = versoes.filter {
                        it.assinaturaRepositorio != null &&
                            it.assinaturaRepositorio in assinaturas
                    }
                    val escolhida = if (mesmaAssinatura.isNotEmpty()) {
                        maiorVersao(mesmaAssinatura)
                    } else {
                        maiorVersao(versoes)
                    }
                    val conflito =
                        escolhida.assinaturaRepositorio != null &&
                            escolhida.assinaturaRepositorio !in assinaturas
                    escolhida.copy(conflitoAssinatura = conflito)
                }
            extensoes = (catalogoVisivel + deLojaOculta).sortedWith(
                compareBy<ExtensaoAnime> { prioridadeIdioma(it.idioma) }
                    .thenBy { it.nome.lowercase() },
            )
""",
)

# 5) Selo so sem loja falhando, e tocavel: explica o
# que significa e leva pra tela de lojas, pra ele
# cadastrar a loja de origem se ela nao estiver la.
editar(
    EXTENSOES,
    "import androidx.compose.foundation.combinedClickable\n",
    "import androidx.compose.foundation.clickable\n"
    "import androidx.compose.foundation.combinedClickable\n",
)
editar(
    EXTENSOES,
    "    var mostrarConflito by remember { mutableStateOf(false) }\n",
    "    var mostrarConflito by remember { mutableStateOf(false) }\n"
    "    var mostrarSemRepositorio by remember { mutableStateOf(false) }\n",
)
editar(
    EXTENSOES,
    """    if (mostrarConflito) {
""",
    """    if (mostrarSemRepositorio) {
        // INKVERSE pacote 249: selo com caminho pra
        // resolver, em vez de so marcar a extensao.
        AlertDialog(
            onDismissRequest = { mostrarSemRepositorio = false },
            title = {
                Text(stringResource(MR.strings.ink_sem_repositorio))
            },
            text = {
                Text(
                    text = stringResource(
                        MR.strings.ink_sem_repositorio_texto,
                        extensao.nome,
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        mostrarSemRepositorio = false
                        estado.mostrarRepositorios = true
                    },
                ) {
                    Text(
                        stringResource(
                            MR.strings.ink_lojas_de_extensoes,
                        ),
                    )
                }
            },
            dismissButton = {
                TextButton(
                    onClick = { mostrarSemRepositorio = false },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
    if (mostrarConflito) {
""",
)
editar(
    EXTENSOES,
    """                if (secaoInstalada &&
                    versaoInstalada != null &&
                    extensao.apkUrl.isBlank()
                ) {
                    Spacer(Modifier.width(6.dp))
                    SeloSemRepositorioAnime()
                }
""",
    """                if (secaoInstalada &&
                    versaoInstalada != null &&
                    extensao.apkUrl.isBlank() &&
                    estado.lojasComFalha == 0
                ) {
                    Spacer(Modifier.width(6.dp))
                    Box(
                        modifier = Modifier.clickable {
                            mostrarSemRepositorio = true
                        },
                    ) {
                        SeloSemRepositorioAnime()
                    }
                }
""",
)

# 6) Texto novo nos tres idiomas.
editar(
    "i18n/src/commonMain/moko-resources/base/strings.xml",
    '    <string name="ink_sem_repositorio">No repository</string>\n',
    '    <string name="ink_sem_repositorio">No repository</string>\n'
    '    <string name="ink_sem_repositorio_texto">%1$s is not in any registered store, so it does not receive updates. Register its store in Extension stores and it will be matched again. Nothing is deleted.</string>\n',
)
for idioma in ("pt", "pt-rBR"):
    editar(
        f"i18n/src/commonMain/moko-resources/{idioma}/strings.xml",
        '    <string name="ink_sem_repositorio">Sem repositório</string>\n',
        '    <string name="ink_sem_repositorio">Sem repositório</string>\n'
        '    <string name="ink_sem_repositorio_texto">%1$s não está em nenhuma loja cadastrada, então não recebe atualização. Cadastre a loja dela em Lojas de extensões que ela volta a casar. Nada é apagado.</string>\n',
    )

# 7) Documento da fatia.
novo_arquivo(
    "docs/architecture/INKVERSE-SEM-REPOSITORIO-249.md",
    """# Selo "Sem repositorio" (pacote 249)

Pedido do proprietario com prints de Navegar > Animes >
Extensoes: AniBunker, Anikyuu e Rede Canais instaladas
com o selo "Sem repositorio".

## Conferencia

Nos indices reais das lojas cadastradas dele, as tres
existem no catalogo do Project Nox, com o mesmo pacote
da instalada. O selo aparecia porque a instalada nao
casava com o catalogo montado no aparelho, e havia tres
caminhos pra isso sem a loja sumir de verdade:

- Loja oculta era pulada na leitura do catalogo:
  instalada dela ficava fora do catalogo, com o selo e
  sem atualizacao.
- Loja cadastrada que falhava ao ler virava selo nas
  instaladas dela, como se a loja nao existisse.
- Duas instaladas com mesmo nome e idioma, de pacotes
  diferentes, uma era descartada na deduplicacao por
  nome e ganhava o selo estando na loja.

## O que entrou

- Loja oculta e lida numa lista separada e volta a
  valer pras extensoes ja instaladas dela (selo fora,
  atualizacao de volta, mesma escolha de assinatura);
  o resto do catalogo dela segue fora da lista.
- Com alguma loja falhando ao ler, o selo nao aparece;
  o aviso de erro da tela ja explica o motivo.
- A deduplicacao por nome e idioma nunca descarta uma
  instalada.
- Se a loja de origem realmente nao estiver
  cadastrada, o selo fica, agora tocavel: explica o
  que significa e leva pra tela de lojas pra cadastrar.
- Nenhuma extensao nem loja e apagada.
""",
)

# 8) Changelog e novidades (mudanca visivel pra quem
# instala).
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 247\n",
    """## INKVERSE pacote 249

Selo "Sem repositorio" so quando a extensao instalada
nao esta em nenhuma loja mesmo (prints dele: AniBunker,
Anikyuu e Rede Canais, que existem no catalogo do
Project Nox). Loja oculta volta a valer pras ja
instaladas dela (selo fora, atualizacao de volta) sem
mostrar o resto do catalogo; com loja falhando ao ler,
o selo nao aparece; deduplicacao por nome e idioma
nunca descarta instalada. Selo que sobra e tocavel,
explicando e levando pra tela de lojas. Texto novo
ink_sem_repositorio_texto nos tres idiomas. NOVIDADES
anotado pt+en.

## INKVERSE pacote 247
""",
)
editar(
    "NOVIDADES.md",
    "## Português\n",
    """## Português

- Extensão de anime instalada não ganha mais o selo "Sem repositório" por engano: loja oculta continua valendo pras suas extensões instaladas, com atualização, e o selo só aparece quando a extensão não está em nenhuma loja cadastrada. Tocando nele, o app explica e leva pra tela de lojas.
""",
)
editar(
    "NOVIDADES.md",
    "## English\n",
    """## English

- An installed anime extension no longer gets the "No repository" badge by mistake: a hidden store still counts for your installed extensions, with updates, and the badge only shows when the extension is in no registered store. Tapping it explains and opens the stores screen.
""",
)

print("Pacote 249 aplicado: selo Sem repositorio so sem loja mesmo.")
