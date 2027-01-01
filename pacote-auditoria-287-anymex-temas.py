#!/usr/bin/env python3
# INKVERSE pacote 287: primeira fatia do link
# do AnymeX que o Jefferson mandou em
# 2027-01-01 (github.com/RyanYuuki/AnymeX),
# conferido contra o app atual. AnymeX e um
# cliente Flutter de acompanhamento
# (AniList/MyAnimeList/Simkl) com extensoes,
# temas, downloads e aberturas/encerramentos
# (AnimeThemes). Licenca MIT: adaptar com
# credito. Quase tudo ja existe aqui:
# trackers dos dois lados escrevendo em todos
# os vinculados sem andar pra tras (277),
# continuar assistindo no Inicio, elenco,
# trailer, ordem pra assistir, downloads,
# calendario e estatisticas. Fonte propria
# pra todo o app, logo animada personalizada
# e presenca no Discord ficam na fila.
# O que faltava e entra: aberturas e
# encerramentos nos detalhes do anime
# (musica, artista, episodios; tocar abre o
# video), casando no AniList igual ao elenco
# e buscando na base publica do AnimeThemes.
# Sobre o 286, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — AnymeX conferido, aberturas e
# encerramentos (pacote 287)

Link que o Jefferson mandou em 2027-01-01:
github.com/RyanYuuki/AnymeX. Cliente Flutter
de acompanhamento AniList/MyAnimeList/Simkl
com extensoes, temas e aberturas/
encerramentos via AnimeThemes. Licenca MIT:
adaptar com credito. Nada subiu inteiro.

## O que ja existia (nao refeito)

- Trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl dos dois lados,
  escrevendo em todos os vinculados e nunca
  andando pra tras (277); continuar
  assistindo no Inicio; elenco, trailer e
  ordem pra assistir nos detalhes (99-101);
  downloads, calendario, estatisticas,
  busca por voz (278) e pulo offline (279).

## Fila do AnymeX

1. Fonte propria (arquivo da pessoa) pra
   todo o app, como opcao.
2. Presenca no Discord (junto da fila do
   Zangetsu, depois da conta/Comunidade).
3. Logo animada personalizada na abertura
   (o anel girando segue adiado por ele).

Fora: marca/nome dele, fonte embutida e
scraping especifico.

## O que faltava e entrou

- Aberturas e encerramentos nos detalhes do
  anime: secao com musica, artista e
  episodios de cada abertura/encerramento;
  tocar abre o video no aparelho. O anime e
  casado no AniList pela mesma pontuacao do
  elenco/trailer e as musicas vem da base
  publica do AnimeThemes pelo id do
  MyAnimeList, sem conta nem chave. Cache
  por anime no aparelho; sem musicas a secao
  some e erro mostra aviso com tentar de
  novo. So sai do aparelho o titulo.
"""

CHANGELOG = """
## INKVERSE pacote 287
- Primeira fatia do AnymeX (MIT) conferido:
  trackers em todos os vinculados, continuar
  assistindo, elenco/trailer/ordem, downloads
  e calendario ja existiam; fonte propria e
  presenca no Discord ficam na fila. Entra a
  secao de aberturas e encerramentos nos
  detalhes do anime (musica, artista e
  episodios, tocar abre o video), casando no
  AniList igual ao elenco e buscando na base
  publica do AnimeThemes, com cache no
  aparelho e falha macia.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 286" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 286 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


TEMAS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "TemasAnime.kt"
)
TEMAS_KT = 'package eu.kanade.tachiyomi.ui.browse.anime\n\nimport android.content.Context\nimport android.content.Intent\nimport androidx.compose.foundation.clickable\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.Spacer\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.size\nimport androidx.compose.material3.CircularProgressIndicator\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.text.font.FontWeight\nimport androidx.compose.ui.unit.dp\nimport androidx.core.net.toUri\nimport eu.kanade.tachiyomi.ui.player.AniSkip\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.launch\nimport kotlinx.coroutines.withContext\nimport okhttp3.HttpUrl.Companion.toHttpUrl\nimport okhttp3.MediaType.Companion.toMediaType\nimport okhttp3.OkHttpClient\nimport okhttp3.Request\nimport okhttp3.RequestBody.Companion.toRequestBody\nimport org.json.JSONArray\nimport org.json.JSONObject\nimport tachiyomi.i18n.MR\nimport tachiyomi.presentation.core.i18n.stringResource\nimport java.util.concurrent.TimeUnit\n\n// INKVERSE pacote 287: aberturas e encerramentos\n// nos detalhes do anime, comportamento do AnymeX\n// (MIT) com codigo proprio. O anime e casado no\n// AniList pela mesma pontuacao do elenco/trailer\n// e as musicas vem da base publica do\n// AnimeThemes (sem conta nem chave), pelo id do\n// MyAnimeList que o AniList devolve. Tocar numa\n// musica abre o video dela no navegador/player\n// do aparelho. Cache por anime (30 dias com\n// musicas, 7 sem). So sai do aparelho o titulo.\n\ndata class ItemTemaAnime(\n    val tipo: String,\n    val musica: String,\n    val artista: String?,\n    val episodios: String?,\n    val video: String?,\n)\n\nobject TemasAnime {\n\n    private const val PREFS_CACHE = "inkverse_temas"\n    private const val URL_ANILIST = "https://graphql.anilist.co"\n    private const val URL_TEMAS = "https://api.animethemes.moe/anime"\n    private const val VALIDADE_COM_MS = 30L * 24 * 60 * 60 * 1000\n    private const val VALIDADE_SEM_MS = 7L * 24 * 60 * 60 * 1000\n    private const val PONTOS_MINIMOS = 78.0\n    private const val MAX_ITENS = 30\n\n    private val cliente: OkHttpClient by lazy {\n        OkHttpClient.Builder()\n            .connectTimeout(10, TimeUnit.SECONDS)\n            .readTimeout(10, TimeUnit.SECONDS)\n            .callTimeout(15, TimeUnit.SECONDS)\n            .build()\n    }\n\n    // Bloqueante: chamar em IO. Lista vazia quando\n    // nao ha musicas (ou o titulo nao casou com\n    // seguranca) e null quando a busca falhou sem\n    // cache, pra tela avisar em portugues.\n    fun buscar(\n        context: Context,\n        fonteId: Long,\n        animeUrl: String,\n        titulo: String,\n    ): List<ItemTemaAnime>? {\n        if (titulo.isBlank()) return emptyList()\n        val chave = "f" + fonteId + "|" + animeUrl\n        val prefs = runCatching {\n            context.getSharedPreferences(\n                PREFS_CACHE,\n                Context.MODE_PRIVATE,\n            )\n        }.getOrNull()\n        val guardado = runCatching {\n            prefs?.getString(chave, null)\n        }.getOrNull()\n        var cacheVencido: List<ItemTemaAnime>? = null\n        if (guardado != null) {\n            val partes = guardado.split("|", limit = 2)\n            val quando = partes.getOrNull(0)?.toLongOrNull() ?: 0L\n            val lista = interpretarCache(partes.getOrNull(1).orEmpty())\n            if (lista != null) {\n                val validade = if (lista.isEmpty()) {\n                    VALIDADE_SEM_MS\n                } else {\n                    VALIDADE_COM_MS\n                }\n                if (System.currentTimeMillis() - quando < validade) {\n                    return lista\n                }\n                cacheVencido = lista\n            }\n        }\n        val encontrado = buscarFora(titulo)\n            ?: return cacheVencido?.takeIf { it.isNotEmpty() }\n        runCatching {\n            prefs?.edit()\n                ?.putString(\n                    chave,\n                    System.currentTimeMillis().toString() +\n                        "|" + serializarCache(encontrado),\n                )\n                ?.apply()\n        }\n        return encontrado\n    }\n\n    private fun buscarFora(titulo: String): List<ItemTemaAnime>? {\n        val idMal = idMalDoTitulo(titulo) ?: return null\n        if (idMal <= 0) return emptyList()\n        val endereco = URL_TEMAS.toHttpUrl().newBuilder()\n            .addQueryParameter(\n                "include",\n                "animethemes.song.artists," +\n                    "animethemes.animethemeentries.videos",\n            )\n            .addQueryParameter("filter[has]", "resources")\n            .addQueryParameter("filter[site]", "myanimelist")\n            .addQueryParameter("filter[external_id]", idMal.toString())\n            .build()\n        val requisicao = Request.Builder()\n            .url(endereco)\n            .header("Accept", "application/json")\n            .header("User-Agent", "INKVERSE (Android)")\n            .build()\n        val texto = runCatching {\n            cliente.newCall(requisicao).execute().use { resposta ->\n                if (!resposta.isSuccessful) return@use null\n                resposta.body.string().takeIf { it.isNotBlank() }\n            }\n        }.getOrNull() ?: return null\n        val animes = runCatching {\n            JSONObject(texto).optJSONArray("anime")\n        }.getOrNull() ?: return null\n        val temas = animes.optJSONObject(0)\n            ?.optJSONArray("animethemes") ?: return emptyList()\n        val itens = mutableListOf<ItemTemaAnime>()\n        for (indice in 0 until temas.length()) {\n            val tema = temas.optJSONObject(indice) ?: continue\n            val musica = tema.optJSONObject("song")\n                ?.optString("title").orEmpty()\n            if (musica.isBlank()) continue\n            val artistas = tema.optJSONObject("song")\n                ?.optJSONArray("artists")\n            val nomes = mutableListOf<String>()\n            if (artistas != null) {\n                for (posicao in 0 until artistas.length()) {\n                    val nome = artistas.optJSONObject(posicao)\n                        ?.optString("name").orEmpty()\n                    if (nome.isNotBlank()) nomes.add(nome)\n                }\n            }\n            val entrada = tema.optJSONArray("animethemeentries")\n                ?.optJSONObject(0)\n            val video = entrada?.optJSONArray("videos")\n                ?.optJSONObject(0)?.optString("link")\n                ?.takeIf { it.startsWith("https://") }\n            val tipoBase = tema.optString("type").uppercase()\n            val sequencia = tema.optInt("sequence", 0)\n            itens.add(\n                ItemTemaAnime(\n                    tipo = if (sequencia > 1) {\n                        tipoBase + sequencia\n                    } else {\n                        tipoBase\n                    },\n                    musica = musica,\n                    artista = nomes.joinToString(", ")\n                        .takeIf { it.isNotBlank() },\n                    episodios = entrada?.optString("episodes")\n                        ?.takeIf { it.isNotBlank() && it != "null" },\n                    video = video,\n                ),\n            )\n            if (itens.size >= MAX_ITENS) break\n        }\n        return itens.sortedWith(\n            compareBy({ !it.tipo.startsWith("OP") }, { it.tipo }),\n        )\n    }\n\n    // Casa o titulo no AniList igual ao elenco e\n    // devolve o id do MyAnimeList; 0 quando nao\n    // casou com seguranca, null quando falhou.\n    private fun idMalDoTitulo(titulo: String): Int? {\n        val consulta = "query (\\$busca: String) { " +\n            "Page(page: 1, perPage: 10) { " +\n            "media(search: \\$busca, type: ANIME, " +\n            "sort: SEARCH_MATCH) { " +\n            "idMal title { romaji english native } " +\n            "synonyms } } }"\n        val corpo = JSONObject()\n            .put("query", consulta)\n            .put("variables", JSONObject().put("busca", titulo))\n        val requisicao = Request.Builder()\n            .url(URL_ANILIST)\n            .header("Accept", "application/json")\n            .header("User-Agent", "INKVERSE (Android)")\n            .post(\n                corpo.toString().toRequestBody(\n                    "application/json; charset=utf-8".toMediaType(),\n                ),\n            )\n            .build()\n        val texto = runCatching {\n            cliente.newCall(requisicao).execute().use { resposta ->\n                if (!resposta.isSuccessful) return@use null\n                resposta.body.string().takeIf { it.isNotBlank() }\n            }\n        }.getOrNull() ?: return null\n        val midias = runCatching {\n            JSONObject(texto)\n                .optJSONObject("data")\n                ?.optJSONObject("Page")\n                ?.optJSONArray("media")\n        }.getOrNull() ?: return null\n        val buscado = AniSkip.normalizar(titulo)\n        var melhor: JSONObject? = null\n        var melhorPontos = 0.0\n        for (indice in 0 until midias.length()) {\n            val midia = midias.optJSONObject(indice) ?: continue\n            val pontos = nomesDe(midia).maxOfOrNull { nome ->\n                TrailerAnime.pontuar(buscado, AniSkip.normalizar(nome))\n            } ?: 0.0\n            if (pontos > melhorPontos) {\n                melhorPontos = pontos\n                melhor = midia\n            }\n        }\n        if (melhorPontos < PONTOS_MINIMOS) return 0\n        return melhor?.optInt("idMal", 0) ?: 0\n    }\n\n    private fun nomesDe(midia: JSONObject): List<String> {\n        val nomes = mutableListOf<String>()\n        val titulos = midia.optJSONObject("title")\n        if (titulos != null) {\n            for (campo in listOf("romaji", "english", "native")) {\n                val nome = titulos.optString(campo)\n                if (nome.isNotBlank()) nomes.add(nome)\n            }\n        }\n        val sinonimos = midia.optJSONArray("synonyms")\n        if (sinonimos != null) {\n            for (posicao in 0 until sinonimos.length()) {\n                val nome = sinonimos.optString(posicao)\n                if (nome.isNotBlank()) nomes.add(nome)\n            }\n        }\n        return nomes\n    }\n\n    private fun serializarCache(itens: List<ItemTemaAnime>): String {\n        val lista = JSONArray()\n        itens.forEach { item ->\n            lista.put(\n                JSONObject()\n                    .put("tipo", item.tipo)\n                    .put("musica", item.musica)\n                    .put("artista", item.artista ?: JSONObject.NULL)\n                    .put("episodios", item.episodios ?: JSONObject.NULL)\n                    .put("video", item.video ?: JSONObject.NULL),\n            )\n        }\n        return lista.toString()\n    }\n\n    private fun interpretarCache(texto: String): List<ItemTemaAnime>? {\n        if (texto.isBlank()) return null\n        val lista = runCatching { JSONArray(texto) }.getOrNull()\n            ?: return null\n        val itens = mutableListOf<ItemTemaAnime>()\n        for (indice in 0 until lista.length()) {\n            val objeto = lista.optJSONObject(indice) ?: continue\n            val musica = objeto.optString("musica")\n            if (musica.isBlank()) continue\n            itens.add(\n                ItemTemaAnime(\n                    tipo = objeto.optString("tipo"),\n                    musica = musica,\n                    artista = objeto.optString("artista")\n                        .takeIf { it.isNotBlank() && it != "null" },\n                    episodios = objeto.optString("episodios")\n                        .takeIf { it.isNotBlank() && it != "null" },\n                    video = objeto.optString("video")\n                        .takeIf { it.startsWith("https://") },\n                ),\n            )\n        }\n        return itens\n    }\n}\n\n@Composable\nfun SecaoTemasAnime(\n    fonteId: Long,\n    animeUrl: String,\n    titulo: String,\n) {\n    val context = LocalContext.current\n    val escopo = rememberCoroutineScope()\n    var carregando by remember { mutableStateOf(true) }\n    var itens by remember {\n        mutableStateOf<List<ItemTemaAnime>>(emptyList())\n    }\n    var erro by remember { mutableStateOf(false) }\n\n    fun carregar() {\n        if (titulo.isBlank()) return\n        carregando = true\n        erro = false\n        escopo.launch {\n            val resultado = withContext(Dispatchers.IO) {\n                runCatching {\n                    TemasAnime.buscar(context, fonteId, animeUrl, titulo)\n                }.getOrNull()\n            }\n            carregando = false\n            if (resultado == null) {\n                erro = true\n            } else {\n                itens = resultado\n            }\n        }\n    }\n\n    LaunchedEffect(fonteId, animeUrl, titulo) { carregar() }\n\n    if (titulo.isBlank()) return\n    if (!carregando && !erro && itens.isEmpty()) return\n\n    Column(\n        modifier = Modifier\n            .fillMaxWidth()\n            .padding(horizontal = 16.dp),\n        verticalArrangement = Arrangement.spacedBy(8.dp),\n    ) {\n        Spacer(Modifier.height(8.dp))\n        Text(\n            text = stringResource(MR.strings.ink_temas_titulo),\n            style = MaterialTheme.typography.titleMedium,\n            fontWeight = FontWeight.Bold,\n        )\n        Text(\n            text = stringResource(MR.strings.ink_temas_dica),\n            style = MaterialTheme.typography.bodySmall,\n            color = MaterialTheme.colorScheme.onSurfaceVariant,\n        )\n        when {\n            carregando && itens.isEmpty() -> {\n                Row(\n                    verticalAlignment = Alignment.CenterVertically,\n                    horizontalArrangement = Arrangement.spacedBy(12.dp),\n                    modifier = Modifier.padding(vertical = 8.dp),\n                ) {\n                    CircularProgressIndicator(\n                        modifier = Modifier.size(20.dp),\n                        strokeWidth = 2.dp,\n                    )\n                    Text(\n                        text = stringResource(\n                            MR.strings.ink_temas_buscando,\n                        ),\n                        style = MaterialTheme.typography.bodyMedium,\n                        color = MaterialTheme.colorScheme\n                            .onSurfaceVariant,\n                    )\n                }\n            }\n            erro && itens.isEmpty() -> {\n                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {\n                    Text(\n                        text = stringResource(MR.strings.ink_temas_erro),\n                        style = MaterialTheme.typography.bodyMedium,\n                        color = MaterialTheme.colorScheme\n                            .onSurfaceVariant,\n                    )\n                    TextButton(onClick = { carregar() }) {\n                        Text(stringResource(MR.strings.ink_tentar_de_novo))\n                    }\n                }\n            }\n            else -> {\n                itens.forEach { item ->\n                    LinhaTemaAnime(item = item)\n                }\n            }\n        }\n    }\n}\n\n@Composable\nprivate fun LinhaTemaAnime(item: ItemTemaAnime) {\n    val context = LocalContext.current\n    val rotuloTipo = when {\n        item.tipo.startsWith("OP") -> stringResource(\n            MR.strings.ink_temas_abertura,\n        ) + item.tipo.removePrefix("OP")\n        item.tipo.startsWith("ED") -> stringResource(\n            MR.strings.ink_temas_encerramento,\n        ) + item.tipo.removePrefix("ED")\n        else -> item.tipo\n    }\n    Column(\n        modifier = Modifier\n            .fillMaxWidth()\n            .clickable(enabled = item.video != null) {\n                val endereco = item.video ?: return@clickable\n                runCatching {\n                    context.startActivity(\n                        Intent(Intent.ACTION_VIEW, endereco.toUri()),\n                    )\n                }\n            }\n            .padding(vertical = 4.dp),\n    ) {\n        Text(\n            text = rotuloTipo + " · " + item.musica,\n            style = MaterialTheme.typography.bodyLarge,\n        )\n        val detalhe = listOfNotNull(\n            item.artista,\n            item.episodios?.let { "Ep. " + it },\n        ).joinToString(" · ")\n        if (detalhe.isNotBlank()) {\n            Text(\n                text = detalhe,\n                style = MaterialTheme.typography.bodySmall,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n            )\n        }\n    }\n}\n'
gravar(TEMAS, TEMAS_KT)

# Secao nos detalhes, depois do elenco.
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeDetailsScreen.kt"
)
trocar(
    DETALHES,
    "                    item(key = \"elenco-anime\") {\n"
    "                        SecaoElencoAnime(\n"
    "                            fonteId = fonteId,\n"
    "                            animeUrl = animeUrl,\n"
    "                            titulo = anime?.title.orEmpty(),\n"
    "                        )\n"
    "                    }\n",
    "                    item(key = \"elenco-anime\") {\n"
    "                        SecaoElencoAnime(\n"
    "                            fonteId = fonteId,\n"
    "                            animeUrl = animeUrl,\n"
    "                            titulo = anime?.title.orEmpty(),\n"
    "                        )\n"
    "                    }\n"
    "                    // INKVERSE pacote 287: aberturas e\n"
    "                    // encerramentos (AnimeThemes).\n"
    "                    item(key = \"temas-anime\") {\n"
    "                        SecaoTemasAnime(\n"
    "                            fonteId = fonteId,\n"
    "                            animeUrl = animeUrl,\n"
    "                            titulo = anime?.title.orEmpty(),\n"
    "                        )\n"
    "                    }\n",
    "temas-anime",
)

# Textos novos nos tres idiomas, depois do
# elenco. Guarda e o nome da primeira chave,
# que so esta edicao escreve.
TEXTOS = [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        "    <string name=\"ink_elenco_fundo\">Background</string>\n",
        "    <string name=\"ink_temas_titulo\">Openings and endings</string>\n"
        "    <string name=\"ink_temas_dica\">Songs from AnimeThemes · tap to watch</string>\n"
        "    <string name=\"ink_temas_buscando\">Finding the songs…</string>\n"
        "    <string name=\"ink_temas_erro\">Could not load the songs. Check your connection and try again.</string>\n"
        "    <string name=\"ink_temas_abertura\">Opening </string>\n"
        "    <string name=\"ink_temas_encerramento\">Ending </string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        "    <string name=\"ink_elenco_fundo\">Fundo</string>\n",
        "    <string name=\"ink_temas_titulo\">Aberturas e encerramentos</string>\n"
        "    <string name=\"ink_temas_dica\">Músicas do AnimeThemes · toque pra assistir</string>\n"
        "    <string name=\"ink_temas_buscando\">Buscando as músicas…</string>\n"
        "    <string name=\"ink_temas_erro\">Não consegui carregar as músicas. Confira a internet e tente de novo.</string>\n"
        "    <string name=\"ink_temas_abertura\">Abertura </string>\n"
        "    <string name=\"ink_temas_encerramento\">Encerramento </string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        None,
        "    <string name=\"ink_temas_titulo\">Aberturas e encerramentos</string>\n"
        "    <string name=\"ink_temas_dica\">Músicas do AnimeThemes · toque pra assistir</string>\n"
        "    <string name=\"ink_temas_buscando\">Buscando as músicas…</string>\n"
        "    <string name=\"ink_temas_erro\">Não consegui carregar as músicas. Confira a internet e tente de novo.</string>\n"
        "    <string name=\"ink_temas_abertura\">Abertura </string>\n"
        "    <string name=\"ink_temas_encerramento\">Encerramento </string>\n",
    ),
]
for caminho, ancora, novos in TEXTOS:
    texto = ler(caminho)
    if "ink_temas_titulo" in texto:
        continue
    if ancora is not None and texto.count(ancora) == 1:
        gravar(caminho, texto.replace(ancora, ancora + novos, 1))
    elif "</resources>" in texto:
        gravar(
            caminho,
            texto.replace("</resources>", novos + "</resources>", 1),
        )
    else:
        print("Sem ancora de textos em " + caminho)
        sys.exit(1)

gravar(
    "docs/architecture/INKVERSE-ANYMEX-TEMAS-287.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 287" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "aberturas e encerramentos do anime" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Nos detalhes do anime agora aparecem as\n"
        "  aberturas e encerramentos do anime, com\n"
        "  musica e artista. Toque numa pra\n"
        "  assistir.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Anime details now show the openings and\n"
        "  endings, with song and artist. Tap one\n"
        "  to watch it.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 287 aplicado.")
