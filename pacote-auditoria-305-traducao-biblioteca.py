# Pacote 305 - traducao automatica da Biblioteca
# Pedido dele de 2027-01-01 17:14: "Tbm pode
# deixar traducao automatico da biblioteca" e
# "So tem em outras coisas".
# Conferido no codigo: a traducao do pacote 24
# ja existia e ja era chamada nos itens da
# Biblioteca dos dois lados (grade/lista de
# manga em CommonMangaItem, grade/lista de
# anime em AnimeBiblioteca), com o mesmo
# interruptor ligado por padrao em
# Configuracoes -> Navegar, mesmo servico
# gratuito sem chave e mesmo cache no aparelho.
# O que faltava na Biblioteca: cada item pedia
# a traducao sozinho ao aparecer na tela, entao
# rolando a biblioteca enorme dele o pedido era
# cancelado ao sair da tela e o titulo ficava
# no original; nome de categoria, genero sob o
# titulo e titulo de grupo nao traduziam.
# Correcao reusando o mesmo caminho, sem
# traducao nova nem configuracao nova: ao abrir
# a Biblioteca (categoria aberta no manga, lista
# filtrada no anime), os primeiros 160 titulos
# traduzem em lote em segundo plano pelo
# traduzirVarios que ja existia (um pedido por
# lote de 40), guardando no mesmo cache; rolar
# mostra traduzido na hora, sem esperar item a
# item e sem traduzir a biblioteca inteira de
# uma vez. Interruptor desligado = nenhum
# pedido, igual as outras telas. Categoria,
# genero e grupo passam pelo mesmo
# textoTraduzido. Titulo original nao e apagado:
# continua no banco, na busca/ordenacao e como
# descricao acessivel do titulo traduzido.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 304" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 304 ainda nao aplicado; abortando sem escrever.")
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


TRADUCAO = (
    "app/src/main/java/eu/kanade/tachiyomi/util/"
    "TraducaoAutomatica.kt"
)
BIBLIOTECA_MANGA = (
    "app/src/main/java/eu/kanade/presentation/library/"
    "components/LibraryContent.kt"
)
ABAS_MANGA = (
    "app/src/main/java/eu/kanade/presentation/library/"
    "components/LibraryTabs.kt"
)
ITEM_MANGA = (
    "app/src/main/java/eu/kanade/presentation/library/"
    "components/CommonMangaItem.kt"
)
BIBLIOTECA_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBiblioteca.kt"
)
CONFIG_NAVEGAR = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsBrowseScreen.kt"
)

# 1) Lote da Biblioteca no mesmo tradutor: mesmo
#    interruptor, mesmo idioma, mesmo cache e
#    mesmo traduzirVarios dos filtros. Teto de
#    160 titulos por abertura/categoria pra nao
#    traduzir a biblioteca inteira de uma vez
#    nem travar a tela; o resto traduz ao rolar
#    e ao trocar de categoria, como antes.
editar(
    TRADUCAO,
    """        return if (ligada) exibido else original
    }

    // Preferencia simples sobre o SharedPreferences proprio, no
""",
    """        return if (ligada) exibido else original
    }

    // INKVERSE pacote 305: titulos da Biblioteca
    // traduzem em lote em segundo plano, pelo
    // mesmo caminho das outras telas. Antes cada
    // item pedia sozinho ao aparecer e rolando a
    // biblioteca o pedido era cancelado ao sair
    // da tela. Teto de 160 por abertura/categoria:
    // biblioteca enorme nao traduz tudo de uma
    // vez nem trava a tela, e o cache guarda pra
    // nao traduzir de novo a cada abertura.
    // Interruptor desligado = nenhum pedido.
    @Composable
    fun TraduzirTitulosDaBiblioteca(titulos: List<String>) {
        val context = LocalContext.current
        val ligada = ativa(context)
        val destino = idioma(context)
        val lote = remember(titulos, destino) {
            titulos.distinct().take(160)
        }
        LaunchedEffect(lote, ligada, destino) {
            if (ligada && lote.isNotEmpty()) {
                traduzirVarios(context, lote)
            }
        }
    }

    // Preferencia simples sobre o SharedPreferences proprio, no
""",
)

# 2) Biblioteca de mangas: lote da categoria
#    aberta, sem mexer em busca/ordenacao (que
#    continuam pelo titulo original).
editar(
    BIBLIOTECA_MANGA,
    """import eu.kanade.presentation.theme.LocalAppLayout
""",
    """import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.tachiyomi.util.TraducaoAutomatica
""",
)
editar(
    BIBLIOTECA_MANGA,
    """            val entries = remember(currentCategoryItems.size, currentCategoryItems.hashCode()) {
                currentCategoryItems.map {
                    it.libraryManga.toInkverseReadLibraryEntry(ultimoCapitulo = it.ultimoCapitulo)
                }
            }
""",
    """            val entries = remember(currentCategoryItems.size, currentCategoryItems.hashCode()) {
                currentCategoryItems.map {
                    it.libraryManga.toInkverseReadLibraryEntry(ultimoCapitulo = it.ultimoCapitulo)
                }
            }
            // INKVERSE pacote 305: primeiros titulos
            // da categoria aberta traduzem em lote
            // em segundo plano, pelo mesmo tradutor
            // das outras telas.
            TraducaoAutomatica.TraduzirTitulosDaBiblioteca(
                currentCategoryItems.take(160).map {
                    it.libraryManga.manga.title
                },
            )
""",
)

# 3) Nome da categoria na aba da Biblioteca de
#    mangas pelo mesmo textoTraduzido.
editar(
    ABAS_MANGA,
    """import eu.kanade.presentation.category.visualName
""",
    """import eu.kanade.presentation.category.visualName
import eu.kanade.tachiyomi.util.TraducaoAutomatica
""",
)
editar(
    ABAS_MANGA,
    """                    TabText(
                        text = category.visualName,
""",
    """                    TabText(
                        text = TraducaoAutomatica
                            .textoTraduzido(category.visualName),
""",
)

# 4) Item de manga: genero sob o titulo traduzido
#    e titulo original como descricao acessivel
#    do titulo traduzido (original nao apaga).
editar(
    ITEM_MANGA,
    """import androidx.compose.ui.graphics.Shadow
import androidx.compose.ui.text.TextStyle
""",
    """import androidx.compose.ui.graphics.Shadow
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
""",
)
editar(
    ITEM_MANGA,
    """                Text(
                    text = generos.take(2).joinToString(" • "),
""",
    """                Text(
                    text = generos.take(2)
                        .map {
                            TraducaoAutomatica.textoTraduzido(it)
                        }
                        .joinToString(" • "),
""",
)
editar(
    ITEM_MANGA,
    """    Text(
        modifier = modifier,
        text = TraducaoAutomatica.textoTraduzido(title),
""",
    """    Text(
        modifier = modifier.semantics {
            contentDescription = title
        },
        text = TraducaoAutomatica.textoTraduzido(title),
""",
)
editar(
    ITEM_MANGA,
    """            Text(
                text = TraducaoAutomatica.textoTraduzido(title),
                maxLines = if (ultimoCapitulo != null) 1 else 2,
""",
    """            Text(
                text = TraducaoAutomatica.textoTraduzido(title),
                modifier = Modifier.semantics {
                    contentDescription = title
                },
                maxLines = if (ultimoCapitulo != null) 1 else 2,
""",
)

# 5) Biblioteca de animes: lote da lista filtrada
#    (categoria/busca/filtro atuais), categoria,
#    grupo e titulo original acessivel, tudo pelo
#    mesmo caminho.
editar(
    BIBLIOTECA_ANIME,
    """import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
""",
    """import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
""",
)
editar(
    BIBLIOTECA_ANIME,
    """        filtroPronto = true
    }
""",
    """        filtroPronto = true
    }
    // INKVERSE pacote 305: primeiros titulos da
    // lista filtrada traduzem em lote em segundo
    // plano, pelo mesmo tradutor das outras
    // telas; rolar mostra do cache, sem esperar
    // item a item.
    TraducaoAutomatica.TraduzirTitulosDaBiblioteca(
        filtrados.take(160).map { it.titulo },
    )
""",
)
editar(
    BIBLIOTECA_ANIME,
    """                        PilulaNeonBiblioteca(
                            rotulo = if (fechada) {
                                categoria.nome
                            } else {
                                "${categoria.nome} " +
                                    "(${categoria.total})"
                            },
""",
    """                        PilulaNeonBiblioteca(
                            rotulo = if (fechada) {
                                TraducaoAutomatica
                                    .textoTraduzido(categoria.nome)
                            } else {
                                TraducaoAutomatica
                                    .textoTraduzido(categoria.nome) +
                                    " (${categoria.total})"
                            },
""",
)
editar(
    BIBLIOTECA_ANIME,
    """                            label = {
                                Text(
                                    if (fechada) {
                                        categoria.nome
                                    } else {
                                        "${categoria.nome} " +
                                            "(${categoria.total})"
                                    },
                                )
                            },
""",
    """                            label = {
                                Text(
                                    if (fechada) {
                                        TraducaoAutomatica
                                            .textoTraduzido(
                                                categoria.nome,
                                            )
                                    } else {
                                        TraducaoAutomatica
                                            .textoTraduzido(
                                                categoria.nome,
                                            ) +
                                            " (${categoria.total})"
                                    },
                                )
                            },
""",
)
editar(
    BIBLIOTECA_ANIME,
    """                                    label = { Text(categoria.nome) },
""",
    """                                    label = {
                                        Text(
                                            TraducaoAutomatica
                                                .textoTraduzido(
                                                    categoria.nome,
                                                ),
                                        )
                                    },
""",
)
editar(
    BIBLIOTECA_ANIME,
    """private fun TituloGrupo(rotulo: String) {
    Text(
        text = rotulo,
""",
    """private fun TituloGrupo(rotulo: String) {
    Text(
        text = TraducaoAutomatica.textoTraduzido(rotulo),
""",
)
editar(
    BIBLIOTECA_ANIME,
    """                    Text(
                        text = TraducaoAutomatica.textoTraduzido(anime.titulo),
                        style = MaterialTheme.typography.bodySmall,
                        fontWeight = FontWeight.SemiBold,
                        color = Color.White,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                    )
""",
    """                    Text(
                        text = TraducaoAutomatica.textoTraduzido(anime.titulo),
                        modifier = Modifier.semantics {
                            contentDescription = anime.titulo
                        },
                        style = MaterialTheme.typography.bodySmall,
                        fontWeight = FontWeight.SemiBold,
                        color = Color.White,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                    )
""",
)
editar(
    BIBLIOTECA_ANIME,
    """            Text(
                text = TraducaoAutomatica.textoTraduzido(anime.titulo),
                style = MaterialTheme.typography.bodySmall,
                fontWeight = FontWeight.SemiBold,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.padding(top = 6.dp),
            )
""",
    """            Text(
                text = TraducaoAutomatica.textoTraduzido(anime.titulo),
                style = MaterialTheme.typography.bodySmall,
                fontWeight = FontWeight.SemiBold,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier
                    .padding(top = 6.dp)
                    .semantics {
                        contentDescription = anime.titulo
                    },
            )
""",
)
editar(
    BIBLIOTECA_ANIME,
    """            Text(
                text = TraducaoAutomatica.textoTraduzido(anime.titulo),
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
""",
    """            Text(
                text = TraducaoAutomatica.textoTraduzido(anime.titulo),
                modifier = Modifier.semantics {
                    contentDescription = anime.titulo
                },
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
""",
)

# 6) A tela do interruptor diz em portugues o
#    que acontece na Biblioteca. Sem interruptor
#    novo: e o mesmo de sempre.
editar(
    CONFIG_NAVEGAR,
    """                        subtitle = "Títulos da biblioteca e textos das fontes " +
                            "traduzidos automaticamente. Só o título/rótulo " +
                            "é enviado ao serviço de tradução; desligado, " +
                            "nada sai do aparelho.",
""",
    """                        subtitle = "Títulos da biblioteca (mangás e animes, " +
                            "em lote ao abrir) e textos das fontes " +
                            "traduzidos automaticamente, com o título " +
                            "original guardado. Só o título/rótulo é " +
                            "enviado ao serviço de tradução; desligado, " +
                            "nada sai do aparelho.",
""",
)

doc = raiz / "docs/architecture/INKVERSE-TRADUCAO-BIBLIOTECA-305.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 305 - traducao da Biblioteca\n\n"
        "Pedido de 2027-01-01 17:14: traducao\n"
        "automatica da Biblioteca; \"so tem em\n"
        "outras coisas\".\n\n"
        "Ja existia (pacote 24): tradutor gratuito\n"
        "sem chave, cache no aparelho, interruptor\n"
        "ligado por padrao em Configuracoes ->\n"
        "Navegar, e chamada nos itens da Biblioteca\n"
        "dos dois lados, filtros e sinopse (102).\n"
        "Faltava na Biblioteca: cada item pedia\n"
        "sozinho ao aparecer, rolando o pedido era\n"
        "cancelado ao sair da tela; categoria,\n"
        "genero sob o titulo e titulo de grupo nao\n"
        "traduziam.\n\n"
        "Agora, pelo mesmo caminho e sem\n"
        "configuracao nova: ao abrir a Biblioteca,\n"
        "os primeiros 160 titulos da categoria/\n"
        "lista filtrada traduzem em lote em segundo\n"
        "plano (traduzirVarios, um pedido por lote\n"
        "de 40) e ficam no mesmo cache; rolar\n"
        "mostra traduzido na hora. Teto por\n"
        "abertura pra biblioteca enorme nao\n"
        "traduzir tudo de uma vez nem travar a\n"
        "tela. Categoria, genero e grupo passam\n"
        "pelo mesmo textoTraduzido. Titulo original\n"
        "continua no banco, na busca/ordenacao e\n"
        "como descricao acessivel do traduzido.\n"
        "Interruptor desligado = nenhum pedido.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "A Biblioteca agora traduz os títulos em lote"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + " ao abrir, nos mangás e nos animes: rolar a "
        "biblioteca mostra o título já traduzido, sem esperar um por um, "
        "e nome de categoria e gênero também traduzem. O título original "
        "continua guardado e a busca continua achando por ele. Dá pra "
        "desligar em Configurações, em Navegar.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- The Library now translates titles in batches when it opens, "
        "for both manga and anime: scrolling shows titles already "
        "translated instead of waiting one by one, and category and "
        "genre names translate too. The original title stays saved and "
        "search still finds it. It can be turned off in Settings, under "
        "Browse.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 305" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 305\n"
        "- Traducao automatica da Biblioteca, pedido\n"
        "  dele de 2027-01-01 17:14 (\"so tem em\n"
        "  outras coisas\"). Ja existia o tradutor\n"
        "  do pacote 24 chamado nos itens dos dois\n"
        "  lados, mas cada item pedia sozinho ao\n"
        "  aparecer e rolando o pedido era cancelado\n"
        "  ao sair da tela; categoria, genero e\n"
        "  grupo nao traduziam. Agora os primeiros\n"
        "  160 titulos da categoria/lista filtrada\n"
        "  traduzem em lote em segundo plano pelo\n"
        "  mesmo traduzirVarios/cache/interruptor\n"
        "  (sem traducao nem configuracao nova),\n"
        "  categoria/genero/grupo pelo mesmo\n"
        "  textoTraduzido e titulo original como\n"
        "  descricao acessivel do traduzido.\n",
        encoding="utf-8",
    )

print("Pacote 305 aplicado.")
