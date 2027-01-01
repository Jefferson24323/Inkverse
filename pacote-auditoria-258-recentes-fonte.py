# Pacote 258 - Recentes da fonte de anime vazio com
# motivo claro e pagina toda oculta com Mostrar.
# Print dele de 2027-01-01 02:45: AniBunker aberta,
# aba Recentes mostrando "A fonte nao devolveu nenhum
# anime."; ele confirmou "So Recentes vem vazio" -
# Popular e busca funcionam.
# Conferencia do caminho: o chip Recentes so aparece
# quando fonte.supportsLatest e verdadeiro (lido na
# carga, FonteAnimeCarregada.suportaRecentes) e a tela
# chama fonte.getLatestUpdates(pagina) com pagina 1,
# igual ao Popular com getPopularAnime - metodo e
# pagina certos da API (lib 12-17). Ou seja: quem
# devolveu vazio foi a propria extensao/site da fonte
# (seletor de recentes dela), nao um caminho errado do
# INKVERSE; e "Ocultar titulos que ja estao na
# biblioteca" nao era a causa deste print, porque
# pagina toda oculta ja cai no aviso do pacote 192 -
# o vazio generico so aparece quando a fonte devolve
# lista vazia mesmo.
# Correcao: Recentes vazio mostra motivo claro (site
# da fonte ou extensao desatualizada) com Tentar de
# novo e Ver Popular; fonte sem suporte a recentes
# mostra mensagem propria em vez do vazio generico; e
# pagina toda oculta ganha botao Mostrar (mostra os
# ocultos so nesta listagem, sem desligar a opcao),
# ao lado do Carregar mais do pacote 192. Paridade
# manga x anime: mesmo aviso e mesmos botoes que os
# outros caminhos da tela.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 257" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 257 ainda nao aplicado; abortando sem escrever.")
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
    # topo. A guarda e o que diz se ja entrou.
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


TELA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeSourceScreen.kt"
)

# 1) Estado do Mostrar: vale so nesta listagem, sem
# desligar a opcao de ocultar nas configuracoes.
editar(
    TELA,
    "    var versaoSelo by remember { mutableStateOf(0) }\n",
    """    var versaoSelo by remember { mutableStateOf(0) }
    // INKVERSE pacote 258: Mostrar da pagina toda
    // oculta vale so nesta listagem; listagem nova
    // volta a ocultar, sem desligar a opcao.
    var mostrarOcultosBiblioteca by remember {
        mutableStateOf(false)
    }
""",
)

# 2) Listagem visivel respeita o Mostrar.
editar(
    TELA,
    """    val animesVisiveis = remember(
        animes,
        urlsBiblioteca,
        ocultarNaBiblioteca,
    ) {
        if (ocultarNaBiblioteca) {
            animes.filter { it.url !in urlsBiblioteca }
        } else {
            animes
        }
    }
""",
    """    val animesVisiveis = remember(
        animes,
        urlsBiblioteca,
        ocultarNaBiblioteca,
        mostrarOcultosBiblioteca,
    ) {
        if (ocultarNaBiblioteca && !mostrarOcultosBiblioteca) {
            animes.filter { it.url !in urlsBiblioteca }
        } else {
            animes
        }
    }
""",
)

# 3) Listagem nova zera o Mostrar.
editar(
    TELA,
    """            geracao++
            tarefa?.cancel()
            selecionados = emptySet()
            carregando = true
""",
    """            geracao++
            tarefa?.cancel()
            selecionados = emptySet()
            mostrarOcultosBiblioteca = false
            carregando = true
""",
)

# 4) Vazio com motivo claro e caminho: Recentes sem
# suporte, Recentes devolvido vazio pela fonte e
# Popular vazio ganham Tentar de novo; Recentes ganha
# tambem Ver Popular. Busca vazia continua igual.
editar(
    TELA,
    """            animes.isEmpty() -> {
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth(),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        text = if (listagem == ListagemAnime.BUSCA) {
                            stringResource(MR.strings.ink_nenhum_anime_encontrado_com_essa)
                        } else {
                            stringResource(MR.strings.ink_a_fonte_nao_devolveu_nenhum)
                        },
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(24.dp),
                    )
                }
            }
""",
    """            animes.isEmpty() -> {
                Column(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth()
                        .padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    Text(
                        text = stringResource(
                            when {
                                listagem == ListagemAnime.BUSCA ->
                                    MR.strings.ink_nenhum_anime_encontrado_com_essa
                                listagem == ListagemAnime.RECENTES &&
                                    carregada?.suportaRecentes != true ->
                                    MR.strings.ink_fonte_sem_recentes
                                listagem == ListagemAnime.RECENTES ->
                                    MR.strings.ink_recentes_vazio_fonte
                                else ->
                                    MR.strings.ink_a_fonte_nao_devolveu_nenhum
                            },
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    if (listagem != ListagemAnime.BUSCA) {
                        Spacer(Modifier.height(16.dp))
                        Button(
                            onClick = { carregarPagina(proxima = false) },
                        ) {
                            Text(
                                stringResource(
                                    MR.strings.ink_tentar_de_novo,
                                ),
                            )
                        }
                    }
                    if (listagem == ListagemAnime.RECENTES) {
                        Spacer(Modifier.height(8.dp))
                        TextButton(
                            onClick = {
                                listagem = ListagemAnime.POPULARES
                                carregarPagina(proxima = false)
                            },
                        ) {
                            Text(stringResource(MR.strings.ink_popular))
                        }
                    }
                }
            }
""",
)

# 5) Pagina toda oculta: Mostrar ao lado do Carregar
# mais que o pacote 192 ja tinha posto.
editar(
    TELA,
    """                    Text(
                        text = stringResource(
                            MR.strings.ink_todos_ocultos_na_biblioteca,
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    if (temProxima) {
""",
    """                    Text(
                        text = stringResource(
                            MR.strings.ink_todos_ocultos_na_biblioteca,
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(16.dp))
                    Button(
                        onClick = { mostrarOcultosBiblioteca = true },
                    ) {
                        Text(stringResource(MR.strings.ink_mostrar))
                    }
                    if (temProxima) {
""",
)

# 6) Textos novos nos tres idiomas, ancorados na
# linha do vazio generico que ja existe nos tres.
editar(
    "i18n/src/commonMain/moko-resources/base/strings.xml",
    '    <string name="ink_a_fonte_nao_devolveu_nenhum">'
    "The source returned no anime.</string>\n",
    '    <string name="ink_a_fonte_nao_devolveu_nenhum">'
    "The source returned no anime.</string>\n"
    '    <string name="ink_fonte_sem_recentes">'
    "This source does not offer a Recent list. "
    "Use Popular or search.</string>\n"
    '    <string name="ink_recentes_vazio_fonte">'
    "This source returned no recent titles right now. "
    "It may be its website or an outdated extension. "
    "Try again, update the extension or check "
    "Popular.</string>\n",
)
for idioma in ("pt", "pt-rBR"):
    editar(
        f"i18n/src/commonMain/moko-resources/{idioma}/strings.xml",
        '    <string name="ink_a_fonte_nao_devolveu_nenhum">'
        "A fonte não devolveu nenhum anime.</string>\n",
        '    <string name="ink_a_fonte_nao_devolveu_nenhum">'
        "A fonte não devolveu nenhum anime.</string>\n"
        '    <string name="ink_fonte_sem_recentes">'
        "Esta fonte não oferece lista de Recentes. "
        "Use o Popular ou a busca.</string>\n"
        '    <string name="ink_recentes_vazio_fonte">'
        "Esta fonte não devolveu nenhum recente agora. "
        "Pode ser o site dela ou a extensão "
        "desatualizada. Tente de novo, atualize a "
        "extensão ou veja o Popular.</string>\n",
    )

# 7) Doc da fatia.
novo_arquivo(
    "docs/architecture/INKVERSE-RECENTES-FONTE-258.md",
    """# INKVERSE pacote 258 — Recentes da fonte vazio

Print do Jefferson (2027-01-01 02:45): AniBunker
aberta, aba Recentes mostrando "A fonte nao devolveu
nenhum anime."; ele confirmou "So Recentes vem
vazio" — Popular e busca funcionam.

## Conferencia

- O chip Recentes so aparece quando
  `fonte.supportsLatest` e verdadeiro (lido na carga
  em `FonteAnimeCarregada.suportaRecentes`, com rede
  de seguranca).
- A tela chama `fonte.getLatestUpdates(pagina)` com
  pagina 1, o mesmo desenho do Popular com
  `getPopularAnime` — metodo e pagina certos da API
  da fonte (lib 12-17, `AnimeCatalogueSource` /
  `AnimeHttpSource.latestUpdatesRequest/Parse`).
- "Ocultar titulos que ja estao na biblioteca" nao
  era a causa deste print: pagina toda oculta ja cai
  no aviso do pacote 192; o vazio generico so aparece
  quando a fonte devolve lista vazia mesmo (depois da
  sanitizacao de url/titulo).
- Conclusao: quem devolveu vazio foi a extensao/site
  da fonte no caminho de recentes dela. Isso nao tem
  conserto generico no app sem inventar resultado; o
  que faltava era a tela dizer isso com caminho.

## O que muda

- Recentes vazio: mensagem propria (site da fonte ou
  extensao desatualizada) com **Tentar de novo** e
  **Ver Popular**; Popular vazio ganha Tentar de
  novo; busca vazia continua igual.
- Fonte sem suporte a recentes: mensagem propria em
  vez do vazio generico, se a tela cair nesse modo.
- Pagina toda oculta pela biblioteca: botao
  **Mostrar** ao lado do Carregar mais do pacote 192;
  mostrar vale so nesta listagem e listagem nova
  volta a ocultar, sem desligar a opcao.
- Textos novos `ink_fonte_sem_recentes` e
  `ink_recentes_vazio_fonte` nos tres idiomas;
  Mostrar, Tentar de novo e Popular reusam os que ja
  existem. Sem migracao, nada apagado.

## Limite honesto

Se a extensao continua devolvendo recentes vazio
depois de atualizar, o conserto e na extensao/site
dela; o app mostra o que a fonte devolve, sem
inventar titulo.
""",
)

# 8) Changelog e novidades com guarda, sem depender
# do topo (licao da correcao 253).
editar_com_guarda(
    "CHANGELOG.md",
    "## INKVERSE pacote 258",
    "## INKVERSE pacote 257\n",
    """## INKVERSE pacote 258

Recentes da fonte de anime vazio com motivo claro
(print dele de 2027-01-01 02:45, AniBunker em
Recentes vazia; "So Recentes vem vazio", Popular e
busca funcionando). Conferencia: chip so com
supportsLatest e chamada getLatestUpdates(1) certa;
quem devolveu vazio foi a extensao/site da fonte, e
pagina toda oculta ja tinha aviso do pacote 192.
Agora Recentes vazio diz o motivo provavel com
Tentar de novo e Ver Popular, fonte sem suporte a
recentes tem mensagem propria e pagina toda oculta
ganha Mostrar so nesta listagem, ao lado do
Carregar mais. Textos novos nos tres idiomas, doc
novo INKVERSE-RECENTES-FONTE-258.md, NOVIDADES
anotado pt+en. Sem migracao, nada apagado.

## INKVERSE pacote 257
""",
)
editar_com_guarda(
    "NOVIDADES.md",
    "Recentes de uma fonte vier vazio",
    "## Português\n",
    """## Português

- Se o Recentes de uma fonte vier vazio, o app agora
  explica o motivo provável e oferece tentar de novo
  ou ver o Popular; e página toda oculta pela sua
  biblioteca ganhou botão Mostrar.
""",
)
editar_com_guarda(
    "NOVIDADES.md",
    "Recent list comes back empty",
    "## English\n",
    """## English

- If a source's Recent list comes back empty, the app
  now explains the likely reason and offers to try
  again or check Popular; and a page fully hidden by
  your library got a Show button.
""",
)

print("Pacote 258 aplicado.")
