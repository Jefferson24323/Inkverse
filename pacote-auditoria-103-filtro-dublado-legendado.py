# Pacote 103 - filtro dublado/legendado
# (item 32 do PDF de sugestoes que o Jefferson
# mandou em 2026-12-29). Filtrar animes por
# dublado ou legendado pelo nome que a fonte da:
# marcador no titulo (Dublado, Legendado, Dub,
# Sub...) e, na busca global, tambem nos generos.
# Vale na folha Filtrar da Biblioteca de animes e
# na busca global, com a mesma escolha guardada
# nas duas telas. A tela avisa que e pelo nome:
# fonte que nao marca nao entra em nenhum dos
# dois. Texto novo como recurso de idioma (ingles
# na base, portugues em pt-rBR e pt); layouts
# (74) e temas (72) valem. Idempotente: rodar de
# novo nao duplica.

import os
import sys

RAIZ = os.getcwd()


def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()


def gravar(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(conteudo)


def editar(caminho, edicoes):
    t = ler(caminho)
    for edicao in edicoes:
        ancora, novo = edicao[0], edicao[1]
        marcador = edicao[2] if len(edicao) > 2 else None
        if novo in t or (marcador and marcador in t):
            print("ja aplicado:", caminho)
            continue
        if t.count(ancora) != 1:
            sys.exit("ancora nao unica em " + caminho + ": " + ancora[:70])
        t = t.replace(ancora, novo, 1)
        print("editado:", caminho)
    gravar(caminho, t)


def acrescentar_strings(caminho, bloco):
    t = ler(caminho)
    if "ink_dublado" in t:
        print("ja aplicado:", caminho)
        return
    if not t.rstrip().endswith("</resources>"):
        sys.exit("strings sem fechamento em " + caminho)
    t = t.rstrip()[:-len("</resources>")] + bloco + "</resources>\n"
    gravar(caminho, t)
    print("editado:", caminho)


FILTRO_AUDIO = r'''package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import java.text.Normalizer

// INKVERSE pacote 103 (item 32 do PDF): filtro
// dublado/legendado pelo nome que a fonte da.
// A fonte nao entrega um campo de audio, entao o
// que da pra saber e o marcador no titulo (e nos
// generos, quando a fonte manda): "Dublado",
// "Legendado", "Dub", "Sub" e variacoes, como
// palavra inteira - "Subaru" nao conta como
// legendado. Anime marcado dos dois jeitos entra
// nos dois filtros; fonte que nao marca nao entra
// em nenhum. A escolha e a mesma na Biblioteca e
// na busca global, guardada no aparelho.
object FiltroAudioAnime {

    const val TODOS = 0
    const val DUBLADO = 1
    const val LEGENDADO = 2

    private const val PREFS = "inkverse_anime"
    private const val CHAVE = "bib_audio"

    private val marcadoresDublado = setOf(
        "dublado",
        "dublada",
        "dublados",
        "dubladas",
        "dub",
        "dubbed",
        "doblado",
        "doblada",
    )

    private val marcadoresLegendado = setOf(
        "legendado",
        "legendada",
        "legendados",
        "legendadas",
        "leg",
        "sub",
        "subbed",
        "subtitled",
        "subtitulado",
        "subtitulada",
    )

    fun ler(context: Context): Int {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getInt(CHAVE, TODOS)
            .coerceIn(TODOS, LEGENDADO)
    }

    fun salvar(context: Context, escolha: Int) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit()
            .putInt(CHAVE, escolha.coerceIn(TODOS, LEGENDADO))
            .apply()
    }

    fun corresponde(
        escolha: Int,
        titulo: String,
        generos: String? = null,
    ): Boolean {
        if (escolha == TODOS) return true
        val marcadores = if (escolha == DUBLADO) {
            marcadoresDublado
        } else {
            marcadoresLegendado
        }
        val palavras = palavras(titulo) + palavras(generos.orEmpty())
        return palavras.any { it in marcadores }
    }

    // Palavras inteiras, sem acento nem caixa:
    // "(Dublado)" e "dublado/legendado" viram as
    // palavras certas, e "Subaru" continua uma
    // palavra so, fora dos marcadores.
    private fun palavras(texto: String): Set<String> {
        val semAcento = Normalizer.normalize(texto, Normalizer.Form.NFD)
            .replace(Regex("\\p{Mn}+"), "")
        return semAcento.lowercase()
            .split(Regex("[^a-z0-9]+"))
            .filter { it.isNotEmpty() }
            .toSet()
    }
}
'''

caminho_filtro = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "FiltroAudioAnime.kt"
)
if os.path.exists(os.path.join(RAIZ, caminho_filtro)) and \
        ler(caminho_filtro) == FILTRO_AUDIO:
    print("ja aplicado:", caminho_filtro)
else:
    gravar(caminho_filtro, FILTRO_AUDIO)
    print("editado:", caminho_filtro)

BIBLIOTECA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBiblioteca.kt"
)
editar(BIBLIOTECA, [
    (
        "    val soBaixados: Boolean = false,\n"
        "    val fonteId: Long = -1L,\n",
        "    val soBaixados: Boolean = false,\n"
        "    val audio: Int = 0,\n"
        "    val fonteId: Long = -1L,\n",
        "val audio: Int",
    ),
    (
        "        soBaixados = prefs.getBoolean(\"bib_so_baixados\", false),\n",
        "        soBaixados = prefs.getBoolean(\"bib_so_baixados\", false),\n"
        "        audio = prefs.getInt(\"bib_audio\", 0).coerceIn(0, 2),\n",
        "\"bib_audio\"",
    ),
    (
        "        .putBoolean(\"bib_so_baixados\", config.soBaixados)\n",
        "        .putBoolean(\"bib_so_baixados\", config.soBaixados)\n"
        "        .putInt(\"bib_audio\", config.audio)\n",
        "putInt(\"bib_audio\"",
    ),
    (
        "                soBaixados = false,\n"
        "                fonteId = -1L,\n",
        "                soBaixados = false,\n"
        "                audio = 0,\n"
        "                fonteId = -1L,\n",
        "audio = 0,",
    ),
    (
        """        if (config.soBaixados) {
            lista = lista.filter {
                (it.fonteId to it.url) in animesBaixados
            }
        }
""",
        """        if (config.soBaixados) {
            lista = lista.filter {
                (it.fonteId to it.url) in animesBaixados
            }
        }
        // INKVERSE pacote 103: dublado/legendado pelo
        // marcador no titulo que a fonte da. Sem
        // marcador, o anime nao entra em nenhum dos
        // dois filtros.
        if (config.audio != FiltroAudioAnime.TODOS) {
            lista = lista.filter {
                FiltroAudioAnime.corresponde(config.audio, it.titulo)
            }
        }
""",
        "FiltroAudioAnime.corresponde(config.audio",
    ),
    (
        "        config.concluidos || config.emAndamento || config.soBaixados ||\n",
        "        config.concluidos || config.emAndamento || config.soBaixados ||\n"
        "        config.audio != FiltroAudioAnime.TODOS ||\n",
        "config.audio != FiltroAudioAnime.TODOS ||\n"
        "        config.fonteId >= 0",
    ),
    (
        """                    LinhaAlternar(stringResource(MR.strings.ink_so_baixados), config.soBaixados) {
                        onMudar(config.copy(soBaixados = it))
                    }
                    if (fontes.size > 1) {
""",
        """                    LinhaAlternar(stringResource(MR.strings.ink_so_baixados), config.soBaixados) {
                        onMudar(config.copy(soBaixados = it))
                    }
                    Spacer(Modifier.height(12.dp))
                    Text(
                        text = stringResource(MR.strings.ink_audio),
                        style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.Bold,
                    )
                    Spacer(Modifier.height(8.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        listOf(
                            MR.strings.ink_todos,
                            MR.strings.ink_dublado,
                            MR.strings.ink_legendado,
                        ).forEachIndexed { indice, rotulo ->
                            FilterChip(
                                selected = config.audio == indice,
                                onClick = {
                                    onMudar(config.copy(audio = indice))
                                },
                                label = { Text(stringResource(rotulo)) },
                            )
                        }
                    }
                    Spacer(Modifier.height(8.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_filtro_audio_explicacao,
                        ),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    if (fontes.size > 1) {
""",
        "ink_filtro_audio_explicacao",
    ),
])

BUSCA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBuscaGlobal.kt"
)
editar(BUSCA, [
    (
        "import androidx.compose.material3.CircularProgressIndicator\n"
        "import androidx.compose.material3.Icon\n",
        "import androidx.compose.material3.CircularProgressIndicator\n"
        "import androidx.compose.material3.FilterChip\n"
        "import androidx.compose.material3.Icon\n",
        "import androidx.compose.material3.FilterChip",
    ),
    (
        """private data class ResultadoBuscaGlobal(
    val fonte: FonteAnimeCarregada,
    val animes: List<SAnime> = emptyList(),
    val erro: String? = null,
    val carregando: Boolean = true,
)
""",
        """private data class ResultadoBuscaGlobal(
    val fonte: FonteAnimeCarregada,
    val animes: List<SAnime> = emptyList(),
    val erro: String? = null,
    val carregando: Boolean = true,
    // INKVERSE pacote 103: quantos o filtro
    // dublado/legendado escondeu nesta fonte, pra
    // tela nao dizer que a fonte nao achou nada.
    val ocultosAudio: Int = 0,
)
""",
        "ocultosAudio",
    ),
    (
        """    var incluirAdultas by remember {
        mutableStateOf(estado.soAdultasFontes)
    }
""",
        """    var incluirAdultas by remember {
        mutableStateOf(estado.soAdultasFontes)
    }
    // INKVERSE pacote 103: mesma escolha guardada
    // da Biblioteca de animes.
    var filtroAudio by remember {
        mutableStateOf(FiltroAudioAnime.ler(context))
    }
""",
        "FiltroAudioAnime.ler(context)",
    ),
    (
        """    val prontas = resultados.count { !it.carregando }
    val comResultado = resultados.count { it.animes.isNotEmpty() }
""",
        """    val prontas = resultados.count { !it.carregando }
    // INKVERSE pacote 103: o filtro dublado/
    // legendado vale na tela, sem buscar de novo:
    // trocar a escolha mostra e esconde na hora,
    // pelo marcador no titulo e nos generos.
    val resultadosFiltrados = remember(resultados, filtroAudio) {
        if (filtroAudio == FiltroAudioAnime.TODOS) {
            resultados
        } else {
            resultados.map { resultado ->
                val visiveis = resultado.animes.filter { anime ->
                    FiltroAudioAnime.corresponde(
                        filtroAudio,
                        anime.title,
                        anime.genre,
                    )
                }
                resultado.copy(
                    animes = visiveis,
                    ocultosAudio = resultado.animes.size - visiveis.size,
                )
            }
        }
    }
    val comResultado = resultadosFiltrados.count { it.animes.isNotEmpty() }
""",
        "resultadosFiltrados",
    ),
    (
        """            Switch(
                checked = incluirAdultas,
                onCheckedChange = { novo ->
                    incluirAdultas = novo
                    if (termoBuscado.isNotBlank()) {
                        executarBusca(termoBuscado, novo)
                    }
                },
            )
        }
        when {
""",
        """            Switch(
                checked = incluirAdultas,
                onCheckedChange = { novo ->
                    incluirAdultas = novo
                    if (termoBuscado.isNotBlank()) {
                        executarBusca(termoBuscado, novo)
                    }
                },
            )
        }
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier.padding(top = 4.dp),
        ) {
            listOf(
                MR.strings.ink_todos,
                MR.strings.ink_dublado,
                MR.strings.ink_legendado,
            ).forEachIndexed { indice, rotulo ->
                FilterChip(
                    selected = filtroAudio == indice,
                    onClick = {
                        filtroAudio = indice
                        FiltroAudioAnime.salvar(context, indice)
                    },
                    label = { Text(stringResource(rotulo)) },
                )
            }
        }
        Text(
            text = stringResource(
                MR.strings.ink_filtro_audio_explicacao,
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(top = 4.dp),
        )
        when {
""",
        "FiltroAudioAnime.salvar(context, indice)",
    ),
    (
        """                    items(
                        resultados,
                        key = { it.fonte.id },
                    ) { resultado ->
""",
        """                    items(
                        resultadosFiltrados,
                        key = { it.fonte.id },
                    ) { resultado ->
""",
        "resultadosFiltrados,\n                        key",
    ),
    (
        """            resultado.animes.isEmpty() -> {
                Text(
                    text = stringResource(MR.strings.ink_nenhum_resultado_nesta_fonte),
""",
        """            resultado.animes.isEmpty() -> {
                Text(
                    text = stringResource(
                        if (resultado.ocultosAudio > 0) {
                            MR.strings.ink_nada_audio_nesta_fonte
                        } else {
                            MR.strings.ink_nenhum_resultado_nesta_fonte
                        },
                    ),
""",
        "ink_nada_audio_nesta_fonte",
    ),
])

acrescentar_strings(
    "i18n/src/commonMain/moko-resources/base/strings.xml",
    '    <string name="ink_dublado">Dubbed</string>\n'
    '    <string name="ink_legendado">Subtitled</string>\n'
    '    <string name="ink_filtro_audio_explicacao">By the name the '
    "source gives it: a source that does not mark Dubbed or "
    "Subtitled in the title appears in neither.</string>\n"
    '    <string name="ink_nada_audio_nesta_fonte">Nothing dubbed or '
    "subtitled in this source by name.</string>\n",
)
for idioma in ("pt-rBR", "pt"):
    acrescentar_strings(
        "i18n/src/commonMain/moko-resources/" + idioma + "/strings.xml",
        '    <string name="ink_dublado">Dublado</string>\n'
        '    <string name="ink_legendado">Legendado</string>\n'
        '    <string name="ink_filtro_audio_explicacao">Pelo nome que a '
        "fonte dá: fonte que não marca Dublado ou Legendado no título "
        "não entra em nenhum dos dois.</string>\n"
        '    <string name="ink_nada_audio_nesta_fonte">Nada dublado ou '
        "legendado nesta fonte pelo nome.</string>\n",
    )

print("Pacote 103 aplicado.")
