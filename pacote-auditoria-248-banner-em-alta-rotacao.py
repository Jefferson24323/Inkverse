# Pacote 248 - banner Em alta com rotacao automatica e
# arrastar pro lado (pedido dele com print do Inicio).
# Ja existia (pacote 185): banner com capa/titulo reais
# do manga que ele esta lendo, pontinhos clicaveis entre
# os 5 recentes e Continuar lendo abrindo o capitulo.
# Faltava: passar o dedo pro lado mudando de item e a
# rotacao sozinha entre os recentes. O mais recente
# continua primeiro e lendo um novo volta pro primeiro.
# Rotacao pausa enquanto ele arrasta e nao roda com
# "Reduzir animacoes" (pacote 217) ligado; o arrastar
# continua valendo. Sem rolagem vertical aninhada: o
# pager e horizontal dentro da pagina que rola na
# vertical, gesto padrao do Compose.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 246" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 246 ainda nao aplicado; abortando sem escrever.")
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


INICIO = "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt"

# 1) Imports do pager horizontal, do escopo pros
# pontinhos e do delay da rotacao, na ordem da casa.
editar(
    INICIO,
    "import androidx.compose.foundation.lazy.items\n",
    "import androidx.compose.foundation.lazy.items\n"
    "import androidx.compose.foundation.pager.HorizontalPager\n"
    "import androidx.compose.foundation.pager.rememberPagerState\n",
)
editar(
    INICIO,
    "import androidx.compose.runtime.remember\n",
    "import androidx.compose.runtime.remember\n"
    "import androidx.compose.runtime.rememberCoroutineScope\n",
)
editar(
    INICIO,
    "import kotlinx.coroutines.flow.collectLatest\n",
    "import kotlinx.coroutines.delay\n"
    "import kotlinx.coroutines.flow.collectLatest\n"
    "import kotlinx.coroutines.launch\n",
)

# 2) Estado do banner vira pager: indice vem da pagina
# atual, pontinhos acompanham sozinhos. Leu um manga
# novo (chave do primeiro item muda), volta pro
# primeiro. Rotacao a cada 5s entre os recentes,
# pulando o tick se ele estiver arrastando ou se ele
# acabou de trocar na mao, e desligada com "Reduzir
# animacoes" ligado.
editar(
    INICIO,
    """    if (itens.isEmpty()) return
    var indice by remember(itens.first().chave) {
        mutableIntStateOf(0)
    }
    val atual = itens[indice.coerceIn(0, itens.lastIndex)]
    Box(
""",
    """    if (itens.isEmpty()) return
    // INKVERSE pacote 248: banner com arrastar pro lado
    // e rotacao automatica entre os recentes, o mais
    // recente primeiro como ja era. Leu um manga novo,
    // volta pro primeiro sozinho. A rotacao pausa
    // enquanto ele arrasta/troca na mao e nao roda com
    // "Reduzir animacoes" ligado; o arrastar continua.
    val contextBanner = LocalContext.current
    val reduzirAnimacoes by remember {
        contextBanner.appGraph.uiPreferences.reduceAnimations
    }.collectAsState()
    val pagerState = rememberPagerState { itens.size }
    val escopoBanner = rememberCoroutineScope()
    val indice = pagerState.currentPage
        .coerceIn(0, itens.lastIndex)
    LaunchedEffect(itens.first().chave) {
        if (pagerState.currentPage != 0) {
            pagerState.scrollToPage(0)
        }
    }
    LaunchedEffect(
        itens.first().chave,
        itens.size,
        reduzirAnimacoes,
    ) {
        if (itens.size > 1 && !reduzirAnimacoes) {
            var paginaEsperada = pagerState.currentPage
            while (true) {
                delay(5000)
                if (pagerState.isScrollInProgress) continue
                if (pagerState.currentPage != paginaEsperada) {
                    // Ele trocou na mao: espera outro ciclo
                    // inteiro antes de rodar sozinho.
                    paginaEsperada = pagerState.currentPage
                    continue
                }
                paginaEsperada =
                    (pagerState.currentPage + 1) % itens.size
                pagerState.animateScrollToPage(paginaEsperada)
            }
        }
    }
    Box(
""",
)

# 3) Conteudo do banner vira pagina do pager: cada
# pagina mostra o seu item, tocar na pagina ou no
# Continuar lendo abre o capitulo daquele item, e o
# arrastar horizontal troca de item sem travar a
# rolagem vertical da pagina.
editar(
    INICIO,
    """            .clickable { onContinuarLendo(atual.mangaId, atual.chapterId) }
            .padding(16.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
""",
    """            .padding(16.dp),
    ) {
        HorizontalPager(
            state = pagerState,
            modifier = Modifier
                .fillMaxWidth()
                .height(196.dp),
        ) { pagina ->
            val atual = itens[pagina.coerceIn(0, itens.lastIndex)]
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxSize()
                    .clickable {
                        onContinuarLendo(
                            atual.mangaId,
                            atual.chapterId,
                        )
                    },
            ) {
""",
)
editar(
    INICIO,
    """            MangaCover.Book(
                data = atual.coverData,
                modifier = Modifier.width(104.dp),
                onClick = { onContinuarLendo(atual.mangaId, atual.chapterId) },
            )
        }
    }
}
""",
    """            MangaCover.Book(
                data = atual.coverData,
                modifier = Modifier.width(104.dp),
                onClick = { onContinuarLendo(atual.mangaId, atual.chapterId) },
            )
            }
        }
    }
}
""",
)

# 4) Pontinhos continuam clicaveis, agora animando o
# pager ate a pagina tocada.
editar(
    INICIO,
    "                                    .clickable { indice = i },\n",
    """                                    .clickable {
                                        escopoBanner.launch {
                                            pagerState
                                                .animateScrollToPage(i)
                                        }
                                    },
""",
)

# 5) Documento da fatia.
novo_arquivo(
    "docs/architecture/INKVERSE-BANNER-EM-ALTA-248.md",
    """# Banner Em alta com rotacao e arrastar (pacote 248)

Pedido do proprietario com print do Inicio: ajeitar o
banner "Em alta" com rotacao automatica e troca de item
passando o dedo pro lado.

## O que ja existia

- Banner do pacote 185 com capa e titulo reais do manga
  que ele esta lendo, pontinhos entre os 5 recentes e
  Continuar lendo abrindo o capitulo de onde parou.
- Banner acompanhando a leitura mais recente: leu um
  manga novo, ele troca sozinho ao voltar pro Inicio.

## O que entrou

- O conteudo do banner virou `HorizontalPager`: arrastar
  pro lado troca de item, com os pontinhos acompanhando
  a pagina atual e continuando clicaveis.
- Rotacao automatica a cada 5 segundos entre os
  recentes, sempre comecando do mais recente; lendo um
  manga novo, volta pro primeiro item.
- A rotacao pausa enquanto ele arrasta e espera um
  ciclo inteiro depois de uma troca manual, pra nao
  puxar o banner da mao dele.
- Com "Reduzir animacoes" (pacote 217) ligado, nao ha
  rotacao automatica; o arrastar continua valendo.
- Tocar na pagina, no Continuar lendo ou na capa abre o
  capitulo do item mostrado naquela pagina.
- Sem rolagem vertical aninhada: o pager e horizontal
  dentro da pagina que rola na vertical, gesto padrao
  do Compose, sem travar a rolagem da tela.
""",
)

# 6) Changelog e novidades (mudanca visivel pra quem
# instala).
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 246\n",
    """## INKVERSE pacote 248

Banner Em alta do Inicio com rotacao automatica e
arrastar pro lado, pedido do proprietario com print: o
conteudo virou pager horizontal entre os 5 recentes (o
mais recente primeiro, lendo um novo volta pro primeiro),
rotacao a cada 5 segundos pausando enquanto ele arrasta
ou troca na mao e desligada com "Reduzir animacoes"
ligado, pontinhos acompanhando e clicaveis, Continuar
lendo abrindo o capitulo do item mostrado. NOVIDADES
anotado pt+en.

## INKVERSE pacote 246
""",
)
editar(
    "NOVIDADES.md",
    "## Português\n",
    """## Português

- O banner "Em alta" do Início agora gira sozinho entre as suas leituras recentes e troca de item arrastando pro lado. Com "Reduzir animações" ligado, ele só troca no arrastar.
""",
)
editar(
    "NOVIDADES.md",
    "## English\n",
    """## English

- The "Trending" banner on Home now rotates on its own through your recent reads and switches items when you swipe sideways. With "Reduce animations" on, it only switches when you swipe.
""",
)

print("Pacote 248 aplicado: banner Em alta com rotacao e arrastar.")
