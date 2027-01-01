# Pacote 254 - selo "Sem repositorio": oferecer
# cadastrar a loja conhecida que tem a extensao.
# Prints dele de 2026-12-31 17:10 e 21:21: AniBunker,
# Anikyuu e Rede Canais instaladas com o selo, ja depois
# da 0.6.6 publicada com a correcao do pacote 249.
# Conferencia: o 249 esta no codigo da 0.6.6
# (versionName conferido no main, raiz limpa) e cobre
# loja oculta, loja com falha de leitura e deduplicacao.
# O caminho que sobra e a loja de origem nao estar
# cadastrada no aparelho (nos prints so aparece o selo
# Yu das outras extensoes): ai o selo fica de proposito
# e o dialogo do 249 so mandava pra tela de lojas, sem
# dizer qual loja cadastrar nem o endereco dela.
# Correcao: tocando no selo, o app procura a extensao
# nas lojas conhecidas que ele mesmo escolheu no comeco
# (Project Nox, Yuzono e SalmanBappi) que ainda nao
# estao cadastradas; achando, o dialogo oferece
# "Cadastrar loja" e so cadastra se ele tocar, com a
# mesma validacao de sempre (le o indice antes de
# salvar). Cadastrada, o catalogo recarrega, a instalada
# casa, o selo some e a atualizacao volta. Nao achando
# (ou sem internet), fica o caminho do 249 pra tela de
# lojas. Nenhuma loja e cadastrada sozinha e nada e
# apagado. De quebra, o selo nao aparece mais durante o
# carregamento do catalogo, quando a instalada ainda
# nao casou so porque a leitura nao terminou.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 253" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 253 ainda nao aplicado; abortando sem escrever.")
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


def editar_com_guarda(caminho, guarda, antigo, novo):
    # Licao da correcao 253: ancora de CHANGELOG e
    # NOVIDADES nao pode depender de qual item esta no
    # topo nem da contiguidade depois de outro pacote
    # inserir no meio. A guarda e o que diz se ja entrou.
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if guarda in texto:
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


REPOSITORIOS = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeRepositorios.kt"
EXTENSOES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt"

# 1) Lojas conhecidas e procura da extensao nelas. Sao
# as tres que ele escolheu no comeco; a lista so serve
# pra oferecer o cadastro no dialogo do selo, nunca pra
# cadastrar sozinha nem pra mostrar catalogo sem ele
# cadastrar. Loja ja cadastrada (por qualquer endereco
# da mesma pasta) fica fora da procura.
editar(
    REPOSITORIOS,
    """internal fun copiarTexto(context: Context, texto: String) {
    val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as? ClipboardManager
    clipboard?.setPrimaryClip(ClipData.newPlainText("INKVERSE", texto))
}
""",
    """internal fun copiarTexto(context: Context, texto: String) {
    val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as? ClipboardManager
    clipboard?.setPrimaryClip(ClipData.newPlainText("INKVERSE", texto))
}

// INKVERSE pacote 254: lojas conhecidas de anime, as
// tres que o proprietario escolheu no comeco. A lista
// so serve pra oferecer o cadastro quando uma extensao
// instalada esta sem repositorio: nada e cadastrado
// sozinho e nenhum catalogo aparece sem ele tocar em
// cadastrar, com a mesma validacao de sempre.
internal val LOJAS_CONHECIDAS_ANIME = listOf(
    RepositorioAnime(
        nome = "Project Nox",
        indiceUrl = "https://raw.githubusercontent.com/" +
            "ProjectNox-org/anime-extensoes/repo/index.min.json",
    ),
    RepositorioAnime(
        nome = "Yuzono",
        indiceUrl = "https://raw.githubusercontent.com/" +
            "yuzono/anime-repo/repo/index.min.json",
    ),
    RepositorioAnime(
        nome = "SalmanBappi",
        indiceUrl = "https://raw.githubusercontent.com/" +
            "salmanbappi/extensions-repo/main/index.min.json",
    ),
)

// Procura o pacote nas lojas conhecidas que ainda nao
// estao cadastradas (mesma pasta conta como cadastrada,
// qualquer que seja o formato do indice). Leitura que
// falha so pula a loja: sem internet, o dialogo fica
// com o caminho manual pra tela de lojas.
internal fun procurarLojaConhecidaAnime(
    pacote: String,
    cadastradas: List<RepositorioAnime>,
): RepositorioAnime? {
    val basesCadastradas = cadastradas.map { it.baseUrl }.toSet()
    for (loja in LOJAS_CONHECIDAS_ANIME) {
        if (loja.baseUrl in basesCadastradas) continue
        val achou = try {
            lerIndiceRepositorio(loja).extensoes.any {
                it.pacote == pacote
            }
        } catch (e: Exception) {
            false
        }
        if (achou) return loja
    }
    return null
}
""",
)

# 2) Dialogo do selo procura a loja conhecida e oferece
# cadastrar com um toque.
editar(
    EXTENSOES,
    "import eu.kanade.tachiyomi.util.BuscaAnimePreferencias\n",
    "import eu.kanade.tachiyomi.util.BuscaAnimePreferencias\n"
    "import kotlinx.coroutines.Dispatchers\n"
    "import kotlinx.coroutines.withContext\n",
)
editar(
    EXTENSOES,
    "    var mostrarSemRepositorio by remember { mutableStateOf(false) }\n",
    "    var mostrarSemRepositorio by remember { mutableStateOf(false) }\n"
    "    // INKVERSE pacote 254: loja conhecida achada pro\n"
    "    // selo, e a procura em andamento.\n"
    "    var lojaConhecida by remember {\n"
    "        mutableStateOf<RepositorioAnime?>(null)\n"
    "    }\n"
    "    var verificandoLojaConhecida by remember {\n"
    "        mutableStateOf(false)\n"
    "    }\n",
)
editar(
    EXTENSOES,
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
""",
    """    LaunchedEffect(mostrarSemRepositorio) {
        if (mostrarSemRepositorio) {
            // INKVERSE pacote 254: procura a extensao
            // nas lojas conhecidas nao cadastradas, fora
            // da thread principal, pra oferecer o
            // cadastro com um toque. Nada e cadastrado
            // sem ele tocar.
            verificandoLojaConhecida = true
            lojaConhecida = null
            lojaConhecida = withContext(Dispatchers.IO) {
                procurarLojaConhecidaAnime(
                    extensao.pacote,
                    estado.repositorios,
                )
            }
            verificandoLojaConhecida = false
        }
    }
    if (mostrarSemRepositorio) {
        // INKVERSE pacote 249: selo com caminho pra
        // resolver, em vez de so marcar a extensao.
        // Pacote 254: achando a loja conhecida, o
        // botao cadastra ela (validando o indice antes
        // de salvar, igual ao cadastro manual) e o
        // catalogo recarrega com a instalada casando.
        val lojaEncontrada = lojaConhecida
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
                    ) + when {
                        verificandoLojaConhecida ->
                            "\\n\\n" + stringResource(
                                MR.strings.ink_sem_repositorio_procurando,
                            )
                        lojaEncontrada != null ->
                            "\\n\\n" + stringResource(
                                MR.strings.ink_sem_repositorio_encontrada,
                                lojaEncontrada.nome,
                            )
                        else -> ""
                    },
                )
            },
            confirmButton = {
                if (lojaEncontrada != null) {
                    TextButton(
                        onClick = {
                            mostrarSemRepositorio = false
                            estado.adicionarRepositorio(
                                context,
                                escopo,
                                lojaEncontrada.indiceUrl,
                            )
                        },
                    ) {
                        Text(
                            stringResource(
                                MR.strings.ink_cadastrar_loja,
                            ),
                        )
                    }
                } else {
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
""",
)

# 3) Selo nao aparece enquanto o catalogo ainda esta
# carregando: instalada fora do catalogo nesse instante
# pode ser so leitura nao terminada.
editar(
    EXTENSOES,
    """                if (secaoInstalada &&
                    versaoInstalada != null &&
                    extensao.apkUrl.isBlank() &&
                    estado.lojasComFalha == 0
                ) {
""",
    """                if (secaoInstalada &&
                    versaoInstalada != null &&
                    extensao.apkUrl.isBlank() &&
                    estado.lojasComFalha == 0 &&
                    !estado.carregando &&
                    !estado.atualizandoCatalogo
                ) {
""",
)

# 4) Textos novos nos tres idiomas.
editar(
    "i18n/src/commonMain/moko-resources/base/strings.xml",
    '    <string name="ink_sem_repositorio_texto">%1$s is not in any registered store, so it does not receive updates. Register its store in Extension stores and it will be matched again. Nothing is deleted.</string>\n',
    '    <string name="ink_sem_repositorio_texto">%1$s is not in any registered store, so it does not receive updates. Register its store in Extension stores and it will be matched again. Nothing is deleted.</string>\n'
    '    <string name="ink_sem_repositorio_procurando">Looking for it in the known stores…</string>\n'
    '    <string name="ink_sem_repositorio_encontrada">It is in the %1$s store. Tap Register store and it will be matched again, with updates.</string>\n'
    '    <string name="ink_cadastrar_loja">Register store</string>\n',
)
for idioma in ("pt", "pt-rBR"):
    editar(
        f"i18n/src/commonMain/moko-resources/{idioma}/strings.xml",
        '    <string name="ink_sem_repositorio_texto">%1$s não está em nenhuma loja cadastrada, então não recebe atualização. Cadastre a loja dela em Lojas de extensões que ela volta a casar. Nada é apagado.</string>\n',
        '    <string name="ink_sem_repositorio_texto">%1$s não está em nenhuma loja cadastrada, então não recebe atualização. Cadastre a loja dela em Lojas de extensões que ela volta a casar. Nada é apagado.</string>\n'
        '    <string name="ink_sem_repositorio_procurando">Procurando nas lojas conhecidas…</string>\n'
        '    <string name="ink_sem_repositorio_encontrada">Ela está na loja %1$s. Toque em Cadastrar loja que ela volta a casar, com atualização.</string>\n'
        '    <string name="ink_cadastrar_loja">Cadastrar loja</string>\n',
    )

# 5) Documento da fatia.
novo_arquivo(
    "docs/architecture/INKVERSE-LOJA-CONHECIDA-254.md",
    """# Selo "Sem repositorio": cadastrar a loja conhecida (pacote 254)

Prints do proprietario de 2026-12-31 17:10 e 21:21:
AniBunker, Anikyuu e Rede Canais instaladas com o selo
"Sem repositorio", ja depois da 0.6.6 publicada.

## Conferencia

O pacote 249 esta no codigo da 0.6.6 (versionName
conferido no main, raiz limpa) e cobre loja oculta,
loja com falha de leitura e deduplicacao por nome. O
caminho que sobra e a loja de origem nao estar
cadastrada no aparelho: nos prints so aparece o selo
Yu das outras extensoes, nenhuma do Project Nox, que e
a loja das tres. Nesse caso o selo fica de proposito,
mas o dialogo do 249 so mandava pra tela de lojas, sem
dizer qual loja cadastrar nem o endereco dela.

## O que entrou

- Tocando no selo, o app procura a extensao nas lojas
  conhecidas que o proprietario escolheu no comeco
  (Project Nox, Yuzono e SalmanBappi) que ainda nao
  estao cadastradas, fora da thread principal.
- Achando, o dialogo diz em qual loja ela esta e o
  botao vira "Cadastrar loja". So cadastra se ele
  tocar, com a mesma validacao do cadastro manual
  (le o indice antes de salvar). Cadastrada, o
  catalogo recarrega, a instalada casa, o selo some
  e a atualizacao volta.
- Nao achando, ou sem internet, fica o caminho do
  249 pra tela de lojas.
- Nenhuma loja e cadastrada sozinha, nenhum catalogo
  aparece sem cadastro e nada e apagado.
- O selo nao aparece mais durante o carregamento do
  catalogo, quando a instalada ainda nao casou so
  porque a leitura nao terminou.
""",
)

# 6) Changelog e novidades (mudanca visivel pra quem
# instala), com guarda em vez de depender do topo.
editar_com_guarda(
    "CHANGELOG.md",
    "## INKVERSE pacote 254",
    "## INKVERSE pacote 253\n",
    """## INKVERSE pacote 254

Selo "Sem repositorio" oferecendo cadastrar a loja
conhecida (prints dele de 2026-12-31 17:10 e 21:21,
ja depois da 0.6.6 com o 249). O caminho que o 249
nao cobria e a loja de origem nao cadastrada no
aparelho: tocando no selo, o app procura a extensao
nas lojas conhecidas nao cadastradas (Project Nox,
Yuzono, SalmanBappi) e, achando, oferece "Cadastrar
loja" com um toque, validando o indice antes de
salvar; nada e cadastrado sozinho. Selo tambem nao
aparece durante o carregamento do catalogo. Textos
novos nos tres idiomas. NOVIDADES anotado pt+en.

## INKVERSE pacote 253
""",
)
editar_com_guarda(
    "NOVIDADES.md",
    "loja conhecida que tem ela",
    "## Português\n",
    """## Português

- Extensão instalada com o selo "Sem repositório" agora se resolve com um toque: tocando no selo, o app procura a loja conhecida que tem ela e oferece cadastrar. Cadastrada, o selo some e a atualização volta. Nada é cadastrado sem você tocar.
""",
)
editar_com_guarda(
    "NOVIDADES.md",
    "known store that has it",
    "## English\n",
    """## English

- An installed extension with the "No repository" badge can now be fixed with one tap: tapping the badge, the app looks for the known store that has it and offers to register it. Once registered, the badge goes away and updates come back. Nothing is registered without your tap.
""",
)

print("Pacote 254 aplicado: selo oferece cadastrar a loja conhecida.")
