#!/usr/bin/env python3
# INKVERSE pacote 296: relato do Jefferson em
# 2027-01-01 14:05: "Quando pesquiso a fonte
# pra instalar que eu sei que tem ele nao acha
# so mostra a que eu ja tenho", mais o print
# da folha Filtrar as 14:07 pedindo mostrar
# quais fontes tem em cada idioma e sentindo
# falta de outros idiomas.
# Causas conferidas no codigo:
# 1) Anime: o catalogo juntava extensoes de
#    mesmo nome e idioma de pacotes/lojas
#    diferentes e, se uma ja estava instalada,
#    descartava as outras copias antes da
#    busca. Pesquisar achava so a instalada.
#    Sem instalada, tambem ficava so a de
#    maior versao; a copia da outra loja
#    sumia sem aviso.
# 2) Manga: se o catalogo das lojas nao
#    carregava, a lista ficava so com as
#    instaladas e o unico aviso era um toast
#    passageiro; a pesquisa parecia nao achar
#    fonte pra instalar.
# 3) Folha Filtrar: os idiomas vinham so do
#    catalogo visivel ja deduplicado (anime)
#    ou so do catalogo pra instalar (manga).
#    Idioma so em loja oculta, so dentro de
#    extensao multi-idioma, so em fonte ja
#    instalada ou com codigo vazio nao
#    aparecia, ou aparecia sem nome.
# Correcao: busca do anime usa o catalogo
# inteiro por pacote; catalogo que nao
# carregou ganha aviso fixo com Tentar de
# novo nos dois lados; folha Filtrar lista
# todo idioma das lojas cadastradas (com
# contagem), cada um expansivel mostrando
# as fontes daquele idioma, instaladas e
# pra instalar. Sobre o 295, sem desfazer
# pacote anterior. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Pesquisa de extensoes e
# idiomas da folha Filtrar (pacote 296)

Relatos do Jefferson em 2027-01-01: as
14:05, pesquisando fonte pra instalar que
ele sabe que existe, so aparecia a que ele
ja tinha; as 14:07, com print da folha
Filtrar, pediu mostrar quais fontes tem em
cada idioma e disse sentir falta de outros
idiomas.

## Causas conferidas no codigo

- Anime: ao montar o catalogo, extensoes
  de mesmo nome e idioma vindas de pacotes
  ou lojas diferentes eram juntadas numa
  so. Se uma ja estava instalada, as
  outras copias eram descartadas ali,
  antes da busca; sem instalada, ficava
  so a de maior versao. A copia da outra
  loja sumia sem aviso, e pesquisar o
  nome achava so a instalada.
- Manga: a copia de outra loja ja ficava
  (pacote 263 atravessa idioma, 18+ e
  loja oculta na busca). O buraco era o
  catalogo nao carregar: a lista ficava
  so com as instaladas e o aviso era um
  toast passageiro, entao a pesquisa
  parecia nao achar fonte pra instalar.
- Folha Filtrar do anime: os idiomas e as
  contagens vinham so do catalogo visivel
  ja deduplicado. Idioma presente so em
  loja oculta, so dentro de extensao
  multi-idioma, so em fonte instalada
  fora do catalogo, ou com codigo vazio,
  nao aparecia; codigo vazio aparecia sem
  nome nenhum.
- Folha Filtrar do manga: os idiomas
  vinham so do catalogo pra instalar, sem
  contagem e sem as fontes de cada um;
  idioma so de fonte instalada nao
  aparecia, e catalogo vazio virava tela
  vazia sem motivo.

## O que entrou

- Anime: o catalogo inteiro por pacote
  fica guardado a parte pra busca
  explicita. Pesquisar mostra tambem a
  copia nao instalada de mesmo nome de
  outra loja, com o selo da loja; sem
  busca, a lista continua como antes, uma
  vez so por nome e idioma.
- Anime: o filtro de idiomas passa a
  valer tambem pelo idioma das fontes de
  dentro da extensao multi-idioma, nao
  so pelo idioma geral dela.
- Anime: o aviso de loja que nao leu
  ganha botao Tentar de novo ao lado.
- Manga: catalogo das lojas vazio (nao
  carregou ou nenhuma loja cadastrada)
  ganha aviso fixo no topo da lista
  dizendo o motivo provavel, com Tentar
  de novo, em vez de so mostrar as
  instaladas em silencio.
- Folha Filtrar dos dois lados: todo
  idioma presente nas lojas cadastradas
  aparece, com contagem de extensoes,
  incluindo loja oculta, fonte instalada
  e idioma de dentro de extensao
  multi-idioma; codigo sem traducao
  mostra nome legivel, e codigo vazio
  vira "Idioma da fonte". Tocar em
  Mostrar num idioma expande a lista das
  fontes daquele idioma, instaladas
  marcadas, sem sair da folha. O
  interruptor de cada idioma continua o
  mesmo.

Nada esconde por padrao: o que ficar fora
da lista sem busca continua avisado com
Mostrar (pacote 250), e a busca explicita
continua atravessando idioma, 18+ e loja
oculta (pacote 263).
"""

CHANGELOG = """
## INKVERSE pacote 296
- Relato do Jefferson: pesquisar fonte pra
  instalar so achava a que ele ja tinha, e
  a folha Filtrar nao mostrava as fontes
  de cada idioma nem todos os idiomas.
  Causa no anime: copias de mesmo nome e
  idioma de outra loja eram descartadas
  ao montar o catalogo quando uma ja
  estava instalada. Agora a busca usa o
  catalogo inteiro por pacote; catalogo
  que nao carregou ganha aviso fixo com
  Tentar de novo nos dois lados; a folha
  Filtrar lista todo idioma das lojas
  cadastradas com contagem e expansivel
  mostrando as fontes do idioma,
  instaladas marcadas.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 295" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 295 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, guarda):
    texto = ler(caminho)
    if guarda in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica em " + caminho + ": " + antigo[:60])
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


# 1) Anime: catalogo inteiro por pacote
# guardado pra busca, sem descartar copia
# de mesmo nome de outra loja.
BROWSE_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeBrowseTab.kt"
)
trocar(
    BROWSE_ANIME,
    "    var extensoesLojaOculta by mutableStateOf<List<ExtensaoAnime>>(\n"
    "        emptyList(),\n"
    "    )\n",
    "    var extensoesLojaOculta by mutableStateOf<List<ExtensaoAnime>>(\n"
    "        emptyList(),\n"
    "    )\n"
    "\n"
    "    // INKVERSE pacote 296: catalogo inteiro por\n"
    "    // pacote, antes de juntar mesmo nome e\n"
    "    // idioma numa linha so. A busca explicita\n"
    "    // usa ele, pra copia nao instalada de\n"
    "    // outra loja nao sumir atras da instalada.\n"
    "    var extensoesBusca by mutableStateOf<List<ExtensaoAnime>>(\n"
    "        emptyList(),\n"
    "    )\n",
    "var extensoesBusca by mutableStateOf",
)
trocar(
    BROWSE_ANIME,
    "            val catalogoVisivel = todas\n",
    "            val porPacote = todas\n",
    "val porPacote = todas",
)
trocar(
    BROWSE_ANIME,
    '                .groupBy { it.nome.trim().lowercase() + "|" + it.idioma }\n',
    "            val catalogoVisivel = porPacote\n"
    '                .groupBy { it.nome.trim().lowercase() + "|" + it.idioma }\n',
    "val catalogoVisivel = porPacote",
)
trocar(
    BROWSE_ANIME,
    "            // INKVERSE pacote 250: quantas extensoes de\n",
    "            // INKVERSE pacote 296: busca e folha\n"
    "            // Filtrar enxergam o catalogo inteiro.\n"
    "            extensoesBusca = porPacote\n"
    "            // INKVERSE pacote 250: quantas extensoes de\n",
    "extensoesBusca = porPacote",
)

# 2) Anime: rotulo de idioma vazio com nome.
REPOS_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeRepositorios.kt"
)
trocar(
    REPOS_ANIME,
    'internal fun rotuloIdioma(idioma: String): String = when (idioma) {\n'
    '    "all" -> "Múltiplos"\n',
    'internal fun rotuloIdioma(idioma: String): String = when (idioma) {\n'
    '    // INKVERSE pacote 296: codigo vazio tinha\n'
    "    // nome vazio e o idioma sumia da folha.\n"
    '    "" -> "Idioma da fonte"\n'
    '    "all" -> "Múltiplos"\n',
    '"" -> "Idioma da fonte"',
)


# 3) Anime: busca no catalogo inteiro, filtro
# de idioma tambem pelas fontes de dentro,
# folha Filtrar com todo idioma e fontes
# expansíveis, erro com Tentar de novo.
EXT_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeExtensoesTab.kt"
)
trocar(
    EXT_ANIME,
    "            (estado.extensoes + estado.extensoesLojaOculta)\n",
    "            // INKVERSE pacote 296: buscando, vale o\n"
    "            // catalogo inteiro por pacote, nao so o\n"
    "            // deduplicado da lista.\n"
    "            (\n"
    "                estado.extensoesBusca.ifEmpty {\n"
    "                    estado.extensoes\n"
    "                } + estado.extensoesLojaOculta\n"
    "                )\n",
    "estado.extensoesBusca.ifEmpty",
)
trocar(
    EXT_ANIME,
    "            (buscando || extensao.idioma in estado.idiomasAtivos) &&\n",
    "            (\n"
    "                buscando ||\n"
    "                    extensao.idioma in estado.idiomasAtivos ||\n"
    "                    extensao.fontesDoCatalogo.any {\n"
    "                        it.idioma in estado.idiomasAtivos\n"
    "                    }\n"
    "                ) &&\n",
    "it.idioma in estado.idiomasAtivos",
)
trocar(
    EXT_ANIME,
    "                        val idiomasExistentes = remember(\n"
    "                            estado.extensoes,\n"
    "                        ) {\n"
    "                            estado.extensoes\n"
    "                                .groupingBy { it.idioma }\n"
    "                                .eachCount()\n"
    "                        }\n",
    "                        // INKVERSE pacote 296: todo idioma\n"
    "                        // das lojas cadastradas, nao so o\n"
    "                        // do catalogo visivel deduplicado:\n"
    "                        // entra loja oculta, instalada fora\n"
    "                        // do catalogo e idioma de dentro de\n"
    "                        // extensao multi-idioma, com as\n"
    "                        // fontes de cada idioma pra expandir.\n"
    "                        val catalogoIdiomas = (\n"
    "                            estado.extensoesBusca.ifEmpty {\n"
    "                                estado.extensoes\n"
    "                            } + estado.extensoesLojaOculta +\n"
    "                                instaladasForaDoCatalogo\n"
    "                            ).distinctBy {\n"
    "                            it.repositorio + \"|\" + it.pacote\n"
    "                        }\n"
    "                        val fontesPorIdioma = remember(\n"
    "                            catalogoIdiomas,\n"
    "                            estado.instaladas,\n"
    "                        ) {\n"
    "                            val mapa = mutableMapOf<\n"
    "                                String,\n"
    "                                MutableSet<String>,\n"
    "                                >()\n"
    "                            for (extensao in catalogoIdiomas) {\n"
    "                                val instalada =\n"
    "                                    extensao.pacote in\n"
    "                                        estado.instaladas\n"
    "                                val idiomas = buildSet {\n"
    "                                    add(extensao.idioma)\n"
    "                                    extensao.fontesDoCatalogo\n"
    "                                        .forEach { add(it.idioma) }\n"
    "                                }\n"
    "                                for (idioma in idiomas) {\n"
    "                                    val nomes = mapa.getOrPut(\n"
    "                                        idioma,\n"
    "                                    ) { mutableSetOf() }\n"
    "                                    if (extensao.idioma == idioma) {\n"
    "                                        nomes += extensao.nome +\n"
    "                                            if (instalada) {\n"
    "                                                \" (\" +\n"
    "                                                    \"instalada)\"\n"
    "                                            } else {\n"
    "                                                \"\"\n"
    "                                            }\n"
    "                                    }\n"
    "                                    extensao.fontesDoCatalogo\n"
    "                                        .filter {\n"
    "                                            it.idioma == idioma\n"
    "                                        }\n"
    "                                        .forEach { fonte ->\n"
    "                                            nomes += fonte.nome +\n"
    "                                                if (instalada) {\n"
    "                                                    \" (\" +\n"
    "                                                        \"instalada)\"\n"
    "                                                } else {\n"
    "                                                    \"\"\n"
    "                                                }\n"
    "                                        }\n"
    "                                }\n"
    "                            }\n"
    "                            mapa.mapValues { (_, nomes) ->\n"
    "                                nomes.sortedBy {\n"
    "                                    it.lowercase()\n"
    "                                }\n"
    "                            }\n"
    "                        }\n"
    "                        val idiomasExistentes = remember(\n"
    "                            catalogoIdiomas,\n"
    "                        ) {\n"
    "                            val pacotesPorIdioma = mutableMapOf<\n"
    "                                String,\n"
    "                                MutableSet<String>,\n"
    "                                >()\n"
    "                            for (extensao in catalogoIdiomas) {\n"
    "                                val idiomas = buildSet {\n"
    "                                    add(extensao.idioma)\n"
    "                                    extensao.fontesDoCatalogo\n"
    "                                        .forEach { add(it.idioma) }\n"
    "                                }\n"
    "                                for (idioma in idiomas) {\n"
    "                                    pacotesPorIdioma.getOrPut(\n"
    "                                        idioma,\n"
    "                                    ) { mutableSetOf() } +=\n"
    "                                        extensao.pacote\n"
    "                                }\n"
    "                            }\n"
    "                            pacotesPorIdioma.mapValues {\n"
    "                                it.value.size\n"
    "                            }\n"
    "                        }\n"
    "                        var idiomasExpandidos by remember {\n"
    "                            mutableStateOf<Set<String>>(emptySet())\n"
    "                        }\n",
    "val fontesPorIdioma = remember(",
)
trocar(
    EXT_ANIME,
    "                            ) { (idioma, total) ->\n"
    "                                Row(\n",
    "                            ) { (idioma, total) ->\n"
    "                                Column {\n"
    "                                Row(\n",
    "                                Column {\n"
    "                                Row(\n",
)
trocar(
    EXT_ANIME,
    "                                }\n"
    "                            }\n"
    "                        }\n"
    "                        Spacer(Modifier.height(12.dp))\n",
    "                                    TextButton(\n"
    "                                        onClick = {\n"
    "                                            idiomasExpandidos =\n"
    "                                                if (\n"
    "                                                    idioma in\n"
    "                                                        idiomasExpandidos\n"
    "                                                ) {\n"
    "                                                    idiomasExpandidos -\n"
    "                                                        idioma\n"
    "                                                } else {\n"
    "                                                    idiomasExpandidos +\n"
    "                                                        idioma\n"
    "                                                }\n"
    "                                        },\n"
    "                                    ) {\n"
    "                                        Text(\n"
    "                                            stringResource(\n"
    "                                                MR.strings.ink_fontes,\n"
    "                                            ),\n"
    "                                        )\n"
    "                                    }\n"
    "                                }\n"
    "                                if (idioma in idiomasExpandidos) {\n"
    "                                    fontesPorIdioma[idioma]\n"
    "                                        .orEmpty()\n"
    "                                        .forEach { fonte ->\n"
    "                                            Text(\n"
    "                                                text = fonte,\n"
    "                                                style = MaterialTheme\n"
    "                                                    .typography\n"
    "                                                    .bodySmall,\n"
    "                                                color = MaterialTheme\n"
    "                                                    .colorScheme\n"
    "                                                    .onSurfaceVariant,\n"
    "                                                modifier = Modifier\n"
    "                                                    .padding(\n"
    "                                                        start = 16.dp,\n"
    "                                                        top = 2.dp,\n"
    "                                                        bottom = 2.dp,\n"
    "                                                    ),\n"
    "                                            )\n"
    "                                        }\n"
    "                                }\n"
    "                                }\n"
    "                            }\n"
    "                        }\n"
    "                        Spacer(Modifier.height(12.dp))\n",
    "idiomasExpandidos -",
)
trocar(
    EXT_ANIME,
    "        estado.erro?.let { erro ->\n"
    "            Text(\n"
    "                text = erro,\n"
    "                color = MaterialTheme.colorScheme.error,\n"
    "                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),\n"
    "            )\n"
    "        }\n",
    "        estado.erro?.let { erro ->\n"
    "            // INKVERSE pacote 296: loja que nao leu\n"
    "            // nao some em silencio atras das\n"
    "            // instaladas; aviso com tentar de novo.\n"
    "            Row(\n"
    "                verticalAlignment = Alignment.CenterVertically,\n"
    "                modifier = Modifier.padding(horizontal = 16.dp),\n"
    "            ) {\n"
    "                Text(\n"
    "                    text = erro,\n"
    "                    color = MaterialTheme.colorScheme.error,\n"
    "                    modifier = Modifier\n"
    "                        .weight(1f)\n"
    "                        .padding(vertical = 8.dp),\n"
    "                )\n"
    "                TextButton(\n"
    "                    onClick = { estado.atualizar(context, escopo) },\n"
    "                ) {\n"
    "                    Text(\n"
    "                        stringResource(MR.strings.ink_tentar_de_novo),\n"
    "                    )\n"
    "                }\n"
    "            }\n"
    "        }\n",
    "loja que nao leu",
)


# 4) Manga: catalogo vazio nao some em
# silencio atras das instaladas.
MODELO_EXT = (
    "app/src/main/java/eu/kanade/domain/"
    "extension/model/Extensions.kt"
)
trocar(
    MODELO_EXT,
    "    val hiddenAvailable: List<Extension.Available> = emptyList(),\n"
    ")\n",
    "    val hiddenAvailable: List<Extension.Available> = emptyList(),\n"
    "    // INKVERSE pacote 296: tamanho bruto do\n"
    "    // catalogo das lojas, antes de tirar as ja\n"
    "    // instaladas. Zero e catalogo que nao\n"
    "    // carregou, nao \"tudo ja instalado\".\n"
    "    val catalogoTotal: Int = 0,\n"
    ")\n",
    "val catalogoTotal: Int = 0",
)
GET_EXT = (
    "app/src/main/java/eu/kanade/domain/"
    "extension/interactor/GetExtensionsByType.kt"
)
trocar(
    GET_EXT,
    "                hiddenAvailable = hiddenAvailable,\n"
    "            )\n",
    "                hiddenAvailable = hiddenAvailable,\n"
    "                catalogoTotal = _available.size,\n"
    "            )\n",
    "catalogoTotal = _available.size",
)
VM_EXT = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/extension/ExtensionsViewModel.kt"
)
trocar(
    VM_EXT,
    "            if (buscando) 0 else extensions.hiddenByContentWarning,\n"
    "        )\n",
    "            if (buscando) 0 else extensions.hiddenByContentWarning,\n"
    "        ) to (extensions.catalogoTotal == 0)\n",
    "extensions.catalogoTotal == 0",
)
trocar(
    VM_EXT,
    "            hiddenByContentWarning = items?.third ?: 0,\n",
    "            hiddenByContentWarning = items?.first?.third ?: 0,\n"
    "            semCatalogo = items?.second ?: false,\n",
    "semCatalogo = items?.second ?: false",
)
trocar(
    VM_EXT,
    "        val hiddenByContentWarning: Int = 0,\n"
    "    ) {\n",
    "        val hiddenByContentWarning: Int = 0,\n"
    "        // INKVERSE pacote 296: catalogo das lojas\n"
    "        // nao carregou; a tela avisa com tentar\n"
    "        // de novo em vez de so mostrar instalada.\n"
    "        val semCatalogo: Boolean = false,\n"
    "    ) {\n",
    "val semCatalogo: Boolean = false",
)
# O Triple virou Pair<Triple, Boolean>: ajusta
# as leituras de first/second do estado.
trocar(
    VM_EXT,
    "            items = items?.first.orEmpty(),\n",
    "            items = items?.first?.first.orEmpty(),\n",
    "items = items?.first?.first",
)
trocar(
    VM_EXT,
    "            hiddenByLanguage = items?.second?.first ?: 0,\n"
    "            hiddenLanguages = items?.second?.second.orEmpty(),\n",
    "            hiddenByLanguage = items?.first?.second?.first ?: 0,\n"
    "            hiddenLanguages = items?.first?.second?.second.orEmpty(),\n",
    "hiddenByLanguage = items?.first?.second?.first",
)


TELA_EXT = (
    "app/src/main/java/eu/kanade/presentation/"
    "browse/ExtensionsScreen.kt"
)
trocar(
    TELA_EXT,
    "                    onShowHiddenByLanguage = onShowHiddenByLanguage,\n"
    "                    onShowHiddenByContentWarning = onShowHiddenByContentWarning,\n"
    "                )\n",
    "                    onShowHiddenByLanguage = onShowHiddenByLanguage,\n"
    "                    onShowHiddenByContentWarning = onShowHiddenByContentWarning,\n"
    "                    onRefresh = onRefresh,\n"
    "                )\n",
    "                    onRefresh = onRefresh,\n"
    "                )",
)
trocar(
    TELA_EXT,
    "    onShowHiddenByLanguage: () -> Unit,\n"
    "    onShowHiddenByContentWarning: () -> Unit,\n"
    ") {\n"
    "    val context = LocalContext.current\n",
    "    onShowHiddenByLanguage: () -> Unit,\n"
    "    onShowHiddenByContentWarning: () -> Unit,\n"
    "    onRefresh: () -> Unit,\n"
    ") {\n"
    "    val context = LocalContext.current\n",
    "    onRefresh: () -> Unit,\n"
    ") {\n"
    "    val context = LocalContext.current",
)
trocar(
    TELA_EXT,
    "        if (state.hiddenByLanguage > 0) {\n",
    "        // INKVERSE pacote 296: catalogo das lojas\n"
    "        // nao carregou; avisa com tentar de novo\n"
    "        // em vez de so mostrar as instaladas.\n"
    "        if (state.semCatalogo) {\n"
    "            item(key = \"sem-catalogo\") {\n"
    "                Row(\n"
    "                    verticalAlignment = Alignment.CenterVertically,\n"
    "                    modifier = Modifier.padding(horizontal = 16.dp),\n"
    "                ) {\n"
    "                    Text(\n"
    "                        text = stringResource(\n"
    "                            MR.strings.ink_catalogo_lojas_vazio,\n"
    "                        ),\n"
    "                        style = MaterialTheme.typography.bodySmall,\n"
    "                        color = MaterialTheme.colorScheme.error,\n"
    "                        modifier = Modifier.weight(1f),\n"
    "                    )\n"
    "                    TextButton(onClick = onRefresh) {\n"
    "                        Text(\n"
    "                            stringResource(\n"
    "                                MR.strings.ink_tentar_de_novo,\n"
    "                            ),\n"
    "                        )\n"
    "                    }\n"
    "                }\n"
    "            }\n"
    "        }\n"
    "        if (state.hiddenByLanguage > 0) {\n",
    "ink_catalogo_lojas_vazio",
)


# 5) Manga: folha Filtrar com todo idioma,
# contagem e fontes de cada idioma.
gravar(
    "app/src/main/java/eu/kanade/domain/"
    "extension/interactor/GetExtensionLanguages.kt",
    """package eu.kanade.domain.extension.interactor

import dev.zacsweers.metro.Inject
import eu.kanade.domain.source.service.SourcePreferences
import eu.kanade.tachiyomi.extension.ExtensionManager
import eu.kanade.tachiyomi.util.system.LocaleHelper
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.combine

// INKVERSE pacote 296: idioma da folha Filtrar
// com as fontes dele, instaladas marcadas, pra
// expandir na propria folha.
data class IdiomaExtensoesFontes(
    val idioma: String,
    val fontes: List<FonteIdiomaExtensao>,
) {
    val total: Int get() = fontes.size
}

data class FonteIdiomaExtensao(
    val nome: String,
    val instalada: Boolean,
)

@Inject
class GetExtensionLanguages(
    private val preferences: SourcePreferences,
    private val extensionManager: ExtensionManager,
) {
    fun subscribe(): Flow<List<IdiomaExtensoesFontes>> {
        return combine(
            preferences.enabledLanguages.changes(),
            extensionManager.availableExtensionsFlow,
            extensionManager.loadedExtensionsFlow,
            extensionManager.notLoadedExtensionsFlow,
        ) { enabledLanguage, available, loaded, notLoaded ->
            // INKVERSE pacote 296: todo idioma das
            // lojas cadastradas, nao so o do
            // catalogo pra instalar: entra fonte ja
            // instalada e idioma de dentro de
            // extensao multi-idioma.
            val mapa = mutableMapOf<
                String,
                MutableMap<String, Boolean>,
                >()
            fun registrar(
                idioma: String,
                nome: String,
                instalada: Boolean,
            ) {
                val fontes = mapa.getOrPut(idioma) {
                    mutableMapOf()
                }
                fontes[nome] =
                    (fontes[nome] ?: false) || instalada
            }
            available.forEach { extensao ->
                registrar(extensao.lang, extensao.name, false)
                extensao.sources.forEach { fonte ->
                    registrar(fonte.lang, fonte.name, false)
                }
            }
            loaded.forEach { extensao ->
                registrar(extensao.lang, extensao.name, true)
                extensao.sources.forEach { fonte ->
                    registrar(fonte.lang, fonte.name, true)
                }
            }
            notLoaded.forEach { extensao ->
                registrar(
                    extensao.lang.orEmpty(),
                    extensao.name,
                    true,
                )
            }
            mapa.entries
                .sortedWith(
                    compareBy<Map.Entry<String, *>> {
                        it.key !in enabledLanguage
                    }.thenComparator { a, b ->
                        LocaleHelper.comparator(a.key, b.key)
                    },
                )
                .map { (idioma, fontes) ->
                    IdiomaExtensoesFontes(
                        idioma = idioma,
                        fontes = fontes.entries
                            .sortedBy { it.key.lowercase() }
                            .map { (nome, instalada) ->
                                FonteIdiomaExtensao(
                                    nome = nome,
                                    instalada = instalada,
                                )
                            },
                    )
                }
        }
    }
}
""",
)
VM_FILTRO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/extension/ExtensionFilterViewModel.kt"
)
trocar(
    VM_FILTRO,
    "import eu.kanade.domain.extension.interactor.GetExtensionLanguages\n",
    "import eu.kanade.domain.extension.interactor.GetExtensionLanguages\n"
    "import eu.kanade.domain.extension.interactor.IdiomaExtensoesFontes\n",
    "import eu.kanade.domain.extension.interactor.IdiomaExtensoesFontes",
)
trocar(
    VM_FILTRO,
    "        val languages: List<String>,\n",
    "        val languages: List<IdiomaExtensoesFontes>,\n",
    "val languages: List<IdiomaExtensoesFontes>",
)
gravar(
    "app/src/main/java/eu/kanade/presentation/"
    "browse/ExtensionFilterScreen.kt",
    """package eu.kanade.presentation.browse

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import eu.kanade.presentation.components.AppBar
import eu.kanade.tachiyomi.ui.browse.extension.ExtensionFilterState
import eu.kanade.tachiyomi.util.system.LocaleHelper
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.screens.EmptyScreen

@Composable
fun ExtensionFilterScreen(
    navigateUp: () -> Unit,
    state: ExtensionFilterState.Success,
    onClickToggle: (String) -> Unit,
) {
    Scaffold(
        topBar = { scrollBehavior ->
            AppBar(
                title = stringResource(MR.strings.label_extensions),
                navigateUp = navigateUp,
                scrollBehavior = scrollBehavior,
            )
        },
    ) { contentPadding ->
        if (state.isEmpty) {
            EmptyScreen(
                stringRes = MR.strings.empty_screen,
                modifier = Modifier.padding(contentPadding),
            )
            return@Scaffold
        }
        ExtensionFilterContent(
            contentPadding = contentPadding,
            state = state,
            onClickLang = onClickToggle,
        )
    }
}

@Composable
private fun ExtensionFilterContent(
    contentPadding: PaddingValues,
    state: ExtensionFilterState.Success,
    onClickLang: (String) -> Unit,
) {
    val context = LocalContext.current
    // INKVERSE pacote 296: cada idioma expande
    // mostrando as fontes dele, instaladas
    // marcadas, igual a folha do anime.
    var expandidos by remember {
        mutableStateOf<Set<String>>(emptySet())
    }
    LazyColumn(
        contentPadding = contentPadding,
    ) {
        items(state.languages, key = { it.idioma }) { item ->
            Column(modifier = Modifier.animateItem()) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 4.dp),
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = if (item.idioma.isBlank()) {
                                stringResource(
                                    MR.strings.ink_idioma_da_fonte,
                                )
                            } else {
                                LocaleHelper.getSourceDisplayName(
                                    item.idioma,
                                    context,
                                )
                            },
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        Text(
                            text = stringResource(
                                MR.strings.ink_extensoes_qtd,
                                item.total.toString(),
                            ),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                    TextButton(
                        onClick = {
                            expandidos = if (
                                item.idioma in expandidos
                            ) {
                                expandidos - item.idioma
                            } else {
                                expandidos + item.idioma
                            }
                        },
                    ) {
                        Text(stringResource(MR.strings.ink_fontes))
                    }
                    Switch(
                        checked = item.idioma in state.enabledLanguages,
                        onCheckedChange = { onClickLang(item.idioma) },
                    )
                }
                if (item.idioma in expandidos) {
                    item.fontes.forEach { fonte ->
                        Text(
                            text = fonte.nome + if (fonte.instalada) {
                                " (" + stringResource(
                                    MR.strings.ext_installed,
                                ) + ")"
                            } else {
                                ""
                            },
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                            modifier = Modifier.padding(
                                start = 32.dp,
                                top = 2.dp,
                                bottom = 2.dp,
                            ),
                        )
                    }
                }
            }
        }
    }
}
""",
)

# 6) Textos novos nos tres idiomas.
for idioma, catalogo, idioma_fonte in [
    (
        "base",
        "The store catalog did not load, so only installed "
        "extensions are showing. Check your connection "
        "and stores, then try again.",
        "Source language",
    ),
    (
        "pt-rBR",
        "O catálogo das lojas não carregou, então só "
        "estão aparecendo as extensões instaladas. "
        "Confira a internet e as lojas e tente de novo.",
        "Idioma da fonte",
    ),
    (
        "pt",
        "O catálogo das lojas não carregou, então só "
        "estão aparecendo as extensões instaladas. "
        "Confira a internet e as lojas e tente de novo.",
        "Idioma da fonte",
    ),
]:
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    texto = ler(caminho)
    if texto.count('name="ink_tentar_de_novo"') != 1:
        print("Ancora nao unica em " + caminho)
        sys.exit(1)
    linhas = texto.splitlines(keepends=True)
    saida = []
    for linha in linhas:
        saida.append(linha)
        if 'name="ink_tentar_de_novo"' in linha:
            if 'name="ink_catalogo_lojas_vazio"' not in texto:
                saida.append(
                    '    <string name="ink_catalogo_lojas_vazio">'
                    + catalogo
                    + "</string>\n"
                )
            if 'name="ink_idioma_da_fonte"' not in texto:
                saida.append(
                    '    <string name="ink_idioma_da_fonte">'
                    + idioma_fonte
                    + "</string>\n"
                )
    gravar(caminho, "".join(saida))

# 7) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/"
    "INKVERSE-PESQUISA-EXTENSOES-IDIOMAS-296.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 296" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "Pesquisar fonte pra instalar agora acha" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Pesquisar fonte pra instalar agora acha "
        "tambem a copia de outra loja, mesmo ja "
        "tendo uma instalada com o mesmo nome. "
        "Se o catalogo das lojas nao carregar, a "
        "tela avisa e oferece tentar de novo. Na "
        "folha Filtrar, todo idioma das suas lojas "
        "aparece com a quantidade, e tocando em "
        "Fontes voce ve quais sao as fontes "
        "daquele idioma.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Searching for a source to install now "
        "also finds the copy from another store, "
        "even if you already have one installed "
        "with the same name. If the store catalog "
        "fails to load, the screen says so and "
        "offers a retry. In the Filter sheet, "
        "every language from your stores shows "
        "with its count, and tapping Sources "
        "lists that language's sources.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 296 aplicado.")
