#!/usr/bin/env python3
# INKVERSE pacote 161 - item 40 do PDF de sugestoes:
# exportar episodio baixado. Botao "Exportar episodio"
# no download concluido da tela de Downloads de anime:
# abre o seletor de arquivos do Android e copia o
# episodio pra onde ele escolher, com progresso e
# cancelar, sem apagar o download original. Arquivo
# direto copia como esta; HLS em trechos sem protecao
# e sem audio separado junta os trechos num arquivo so
# (.ts ou .mp4); protegido ou com audio separado avisa
# com clareza em vez de exportar algo que nao toca.
# Construido sobre o main com 11-160, sem desfazer
# nada. Idempotente e de estado parcial: confere tudo
# antes de escrever; ancora ausente ou repetida e
# arquivo novo diferente abortam sem escrever nada.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

TELA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDownloadsScreen.kt"
)
NOVO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/ExportarEpisodioAnime.kt"
)

EDITS = [
    # imports
    (
        "import android.content.Intent\nimport android.net.Uri\n",
        "import android.content.Intent\nimport android.net.Uri\n"
        "import androidx.activity.compose.rememberLauncherForActivityResult\n"
        "import androidx.activity.result.contract.ActivityResultContracts\n",
    ),
    (
        "import kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.launch\n",
        "import kotlinx.coroutines.CancellationException\n"
        "import kotlinx.coroutines.Dispatchers\n"
        "import kotlinx.coroutines.Job\n"
        "import kotlinx.coroutines.launch\n",
    ),
    (
        "import mihon.icons.materialsymbols.rounded.Refresh\n",
        "import mihon.icons.materialsymbols.rounded.Refresh\n"
        "import mihon.icons.materialsymbols.rounded.Share\n",
    ),
    # estado da exportacao
    (
        "    var aviso by remember { mutableStateOf<String?>(null) }\n",
        "    var aviso by remember { mutableStateOf<String?>(null) }\n"
        "    // INKVERSE pacote 161 (item 40 do PDF): exportar\n"
        "    // o episodio baixado pelo seletor de arquivos.\n"
        "    var planoExportacao by remember {\n"
        "        mutableStateOf<ExportacaoEpisodio?>(null)\n"
        "    }\n"
        "    var exportando by remember { mutableStateOf(false) }\n"
        "    var progressoExportacao by remember {\n"
        "        mutableStateOf(0f)\n"
        "    }\n"
        "    var trabalhoExportacao by remember {\n"
        "        mutableStateOf<Job?>(null)\n"
        "    }\n",
    ),
    # launcher + funcao exportar, antes dos dialogos
    (
        "    paraApagar?.let { item ->\n",
        """    val seletorExportacao = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.CreateDocument("*/*"),
    ) { destino ->
        val plano = planoExportacao
        if (destino == null || plano == null) {
            planoExportacao = null
        } else {
            exportando = true
            progressoExportacao = 0f
            trabalhoExportacao = escopo.launch {
                try {
                    ExportarEpisodioAnime.exportar(
                        context,
                        plano,
                        destino,
                    ) { progresso ->
                        progressoExportacao = progresso
                    }
                    aviso = "Episódio exportado. O download " +
                        "original continua no app, sem apagar nada."
                } catch (e: CancellationException) {
                    aviso = "Exportação cancelada. O download " +
                        "original continua no app."
                } catch (e: Exception) {
                    aviso = e.message
                        ?: "Não consegui exportar o episódio. " +
                        "Tente de novo."
                } finally {
                    exportando = false
                    planoExportacao = null
                    trabalhoExportacao = null
                }
            }
        }
    }

    fun exportar(item: DownloadAnimeItem) {
        if (exportando) return
        escopo.launch {
            val plano = try {
                withContext(Dispatchers.IO) {
                    ExportarEpisodioAnime.preparar(item)
                }
            } catch (e: Exception) {
                aviso = e.message
                    ?: "Não consegui exportar o episódio. " +
                    "Tente de novo."
                return@launch
            }
            planoExportacao = plano
            runCatching {
                seletorExportacao.launch(plano.nomeArquivo)
            }.onFailure {
                planoExportacao = null
                aviso = "Não consegui abrir o seletor de " +
                    "arquivos agora. Tente de novo."
            }
        }
    }

    if (exportando) {
        AlertDialog(
            onDismissRequest = {},
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_exportando_episodio,
                    ),
                )
            },
            text = {
                Column {
                    LinearProgressIndicator(
                        progress = {
                            progressoExportacao.coerceIn(0f, 1f)
                        },
                        modifier = Modifier.fillMaxWidth(),
                    )
                    Spacer(Modifier.height(8.dp))
                    Text(
                        text = (progressoExportacao * 100)
                            .toInt().toString() + "%",
                    )
                }
            },
            confirmButton = {
                TextButton(
                    onClick = { trabalhoExportacao?.cancel() },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
    paraApagar?.let { item ->
""",
    ),
    # chamada na lista
    (
        "                            onAssistir = { assistir(item) },\n"
        "                            onApagar = { paraApagar = item },\n",
        "                            onAssistir = { assistir(item) },\n"
        "                            onExportar = { exportar(item) },\n"
        "                            onApagar = { paraApagar = item },\n",
    ),
    # assinatura da linha
    (
        "    onAssistir: () -> Unit,\n    onApagar: () -> Unit,\n) {\n",
        "    onAssistir: () -> Unit,\n"
        "    onExportar: () -> Unit,\n"
        "    onApagar: () -> Unit,\n) {\n",
    ),
    # botao exportar no concluido, abaixo da linha principal
    (
        """        if (item.estado == EstadoDownloadAnime.BAIXANDO ||
            item.estado == EstadoDownloadAnime.PAUSADO
        ) {""",
        """        if (item.estado == EstadoDownloadAnime.CONCLUIDO) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.End,
            ) {
                TextButton(onClick = onExportar) {
                    Icon(
                        MaterialSymbols.Rounded.Share,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp),
                    )
                    Spacer(Modifier.width(6.dp))
                    Text(
                        stringResource(
                            MR.strings.ink_exportar_episodio,
                        ),
                    )
                }
            }
        }
        if (item.estado == EstadoDownloadAnime.BAIXANDO ||
            item.estado == EstadoDownloadAnime.PAUSADO
        ) {""",
    ),
]

NOVO_CONTEUDO = 'package eu.kanade.tachiyomi.ui.browse.anime\n\nimport android.content.Context\nimport android.net.Uri\nimport android.provider.DocumentsContract\nimport kotlinx.coroutines.CancellationException\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.currentCoroutineContext\nimport kotlinx.coroutines.ensureActive\nimport kotlinx.coroutines.withContext\nimport java.io.File\nimport java.io.IOException\n\n// INKVERSE pacote 161 (item 40 do PDF de sugestoes):\n// exportar o episodio ja baixado pra onde ele escolher\n// pelo seletor de arquivos do Android, copiando sem\n// apagar o download original. Arquivo direto (mp4, mkv,\n// webm...) copia como esta. HLS guardado em trechos:\n// sem protecao e sem audio separado, os trechos sao\n// juntados na ordem da playlist num arquivo so (.ts ou\n// .mp4); protegido ou com audio separado nao vira\n// arquivo unico sem remontar o video, entao avisa com\n// clareza em vez de exportar algo que nao toca.\n\n// Plano pronto pra exportar: nome sugerido no seletor,\n// tamanho total e as partes locais na ordem de copia.\ndata class ExportacaoEpisodio(\n    val nomeArquivo: String,\n    val totalBytes: Long,\n    val partes: List<File>,\n)\n\n// Erro ja com mensagem pronta em portugues pra tela.\nclass ExportacaoNaoPossivelException(\n    mensagem: String,\n) : IOException(mensagem)\n\nobject ExportarEpisodioAnime {\n\n    // Confere o download e monta o plano. Le a playlist\n    // local no caso HLS: chamar fora da thread da tela.\n    fun preparar(item: DownloadAnimeItem): ExportacaoEpisodio {\n        val caminho = item.arquivo\n        if (caminho.isNullOrBlank()) {\n            throw ExportacaoNaoPossivelException(\n                "Este episódio ainda não terminou de baixar. " +\n                    "Exportar só funciona com o download concluído.",\n            )\n        }\n        val arquivo = File(caminho)\n        if (!arquivo.isFile || arquivo.length() == 0L) {\n            throw ExportacaoNaoPossivelException(\n                "O arquivo deste episódio não foi encontrado " +\n                    "no aparelho. Apague o download e baixe de novo.",\n            )\n        }\n        val base = nomeBase(item)\n        if (!arquivo.name.endsWith(".m3u8", ignoreCase = true)) {\n            val extensao = arquivo.extension.lowercase()\n                .ifBlank { "mp4" }\n            return ExportacaoEpisodio(\n                nomeArquivo = base + "." + extensao,\n                totalBytes = arquivo.length(),\n                partes = listOf(arquivo),\n            )\n        }\n        return prepararHls(arquivo, base)\n    }\n\n    private fun prepararHls(\n        playlist: File,\n        base: String,\n    ): ExportacaoEpisodio {\n        val pasta = playlist.parentFile\n            ?: throw ExportacaoNaoPossivelException(\n                "Não consegui ler os trechos deste episódio. " +\n                    "Apague o download e baixe de novo.",\n            )\n        val linhas = try {\n            playlist.readLines()\n        } catch (e: IOException) {\n            throw ExportacaoNaoPossivelException(\n                "Não consegui ler os trechos deste episódio. " +\n                    "Apague o download e baixe de novo.",\n            )\n        }\n        var inicializacao: File? = null\n        val trechos = mutableListOf<File>()\n        for (linhaBruta in linhas) {\n            val linha = linhaBruta.trim()\n            when {\n                linha.isBlank() -> Unit\n                linha.startsWith("#EXT-X-STREAM-INF") ||\n                    (\n                        linha.startsWith("#EXT-X-MEDIA") &&\n                            linha.contains("TYPE=AUDIO")\n                        ) -> throw ExportacaoNaoPossivelException(\n                    "Este episódio foi baixado com o áudio " +\n                        "separado do vídeo, então não dá pra " +\n                        "juntar num arquivo só. Ele continua " +\n                        "tocando offline dentro do INKVERSE.",\n                )\n                linha.startsWith("#EXT-X-KEY") -> {\n                    val metodo = atributo(linha, "METHOD")\n                    if (metodo != null && metodo != "NONE") {\n                        throw ExportacaoNaoPossivelException(\n                            "Este episódio foi baixado protegido " +\n                                "pelo servidor, então não dá pra " +\n                                "exportar como arquivo. Ele " +\n                                "continua tocando offline dentro " +\n                                "do INKVERSE.",\n                        )\n                    }\n                }\n                linha.startsWith("#EXT-X-MAP") -> {\n                    val uri = atributo(linha, "URI")\n                    if (uri != null) {\n                        val arquivoInit = File(pasta, uri)\n                        if (inicializacao != null &&\n                            inicializacao != arquivoInit\n                        ) {\n                            throw ExportacaoNaoPossivelException(\n                                "Este episódio muda de formato no " +\n                                    "meio, então não dá pra juntar " +\n                                    "num arquivo só. Ele continua " +\n                                    "tocando offline dentro do " +\n                                    "INKVERSE.",\n                            )\n                        }\n                        inicializacao = arquivoInit\n                    }\n                }\n                linha.startsWith("#") -> Unit\n                else -> trechos += File(pasta, linha)\n            }\n        }\n        if (trechos.isEmpty() ||\n            trechos.any { !it.isFile || it.length() == 0L } ||\n            (\n                inicializacao != null &&\n                    (!inicializacao.isFile ||\n                        inicializacao.length() == 0L)\n                )\n        ) {\n            throw ExportacaoNaoPossivelException(\n                "Faltam trechos deste episódio no aparelho. " +\n                    "Apague o download e baixe de novo.",\n            )\n        }\n        val extensoes = trechos\n            .map { it.extension.lowercase() }\n            .toSet()\n        val extensaoFinal = when {\n            extensoes.all { it in setOf("ts", "m2ts", "mts") } ->\n                "ts"\n            extensoes.all { it in setOf("m4s", "mp4", "m4v") } ->\n                "mp4"\n            else -> throw ExportacaoNaoPossivelException(\n                "Os trechos deste episódio estão num formato " +\n                    "que não dá pra juntar num arquivo só. Ele " +\n                    "continua tocando offline dentro do INKVERSE.",\n            )\n        }\n        if (extensaoFinal == "mp4" &&\n            extensoes.contains("m4s") &&\n            inicializacao == null\n        ) {\n            throw ExportacaoNaoPossivelException(\n                "Falta o começo deste episódio no aparelho. " +\n                    "Apague o download e baixe de novo.",\n            )\n        }\n        val partes = listOfNotNull(inicializacao) + trechos\n        return ExportacaoEpisodio(\n            nomeArquivo = base + "." + extensaoFinal,\n            totalBytes = partes.sumOf { it.length() },\n            partes = partes,\n        )\n    }\n\n    // Copia as partes na ordem pro destino escolhido,\n    // fora da thread da tela e com progresso de 0 a 1.\n    // O download original nao e tocado. Se falhar ou\n    // cancelar no meio, tenta apagar o arquivo parcial\n    // do destino pra nao deixar lixo pra tras.\n    suspend fun exportar(\n        context: Context,\n        plano: ExportacaoEpisodio,\n        destino: Uri,\n        onProgresso: (Float) -> Unit,\n    ) {\n        val app = context.applicationContext\n        try {\n            withContext(Dispatchers.IO) {\n                val saida = app.contentResolver\n                    .openOutputStream(destino, "wt")\n                    ?: throw ExportacaoNaoPossivelException(\n                        "Não consegui abrir o lugar escolhido " +\n                            "pra salvar. Tente outro lugar.",\n                    )\n                saida.use { fluxo ->\n                    val buffer = ByteArray(256 * 1024)\n                    var copiados = 0L\n                    var ultimoPercentual = -1\n                    for (parte in plano.partes) {\n                        parte.inputStream().use { entrada ->\n                            while (true) {\n                                currentCoroutineContext()\n                                    .ensureActive()\n                                val lidos = entrada.read(buffer)\n                                if (lidos < 0) break\n                                fluxo.write(buffer, 0, lidos)\n                                copiados += lidos\n                                if (plano.totalBytes > 0) {\n                                    val percentual = (\n                                        copiados * 100 /\n                                            plano.totalBytes\n                                        ).toInt()\n                                    if (percentual !=\n                                        ultimoPercentual\n                                    ) {\n                                        ultimoPercentual =\n                                            percentual\n                                        onProgresso(\n                                            percentual / 100f,\n                                        )\n                                    }\n                                }\n                            }\n                        }\n                    }\n                    fluxo.flush()\n                }\n            }\n            onProgresso(1f)\n        } catch (e: CancellationException) {\n            apagarParcial(app, destino)\n            throw e\n        } catch (e: ExportacaoNaoPossivelException) {\n            apagarParcial(app, destino)\n            throw e\n        } catch (e: Exception) {\n            apagarParcial(app, destino)\n            throw ExportacaoNaoPossivelException(\n                "Não consegui exportar o episódio. Confira " +\n                    "se há espaço livre no lugar escolhido e " +\n                    "tente de novo.",\n            )\n        }\n    }\n\n    private fun apagarParcial(context: Context, destino: Uri) {\n        runCatching {\n            DocumentsContract.deleteDocument(\n                context.contentResolver,\n                destino,\n            )\n        }\n    }\n\n    private fun atributo(linha: String, nome: String): String? {\n        val trecho = linha.substringAfter(\':\', "")\n        val achado = Regex(\n            nome + "=\\"([^\\"]*)\\"|" + nome + "=([^,]+)",\n        ).find(trecho) ?: return null\n        return (achado.groupValues[1].ifBlank {\n            achado.groupValues[2]\n        }).trim().ifBlank { null }\n    }\n\n    private fun nomeBase(item: DownloadAnimeItem): String {\n        val episodio = item.episodioNome.ifBlank {\n            if (item.episodioNumero > 0) {\n                val numero = if (item.episodioNumero % 1.0 == 0.0) {\n                    item.episodioNumero.toInt().toString()\n                } else {\n                    item.episodioNumero.toString()\n                }\n                "Episódio " + numero\n            } else {\n                "Episódio"\n            }\n        }\n        val bruto = listOf(item.animeTitulo, episodio)\n            .filter { it.isNotBlank() }\n            .joinToString(" - ")\n            .ifBlank { "Episódio" }\n        val limpo = bruto\n            .replace(Regex("[\\\\\\\\/:*?\\"<>|\\\\p{Cntrl}]"), " ")\n            .replace(Regex("\\\\s+"), " ")\n            .trim()\n            .trim(\'.\')\n            .ifBlank { "Episódio" }\n        return limpo.take(120).trim().trim(\'.\')\n            .ifBlank { "Episódio" }\n    }\n}\n'

STRINGS = {
    "i18n/src/commonMain/moko-resources/base/strings.xml": [
        '    <string name="ink_exportar_episodio">'
        "Export episode</string>",
        '    <string name="ink_exportando_episodio">'
        "Exporting episode</string>",
    ],
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": [
        '    <string name="ink_exportar_episodio">'
        "Exportar episódio</string>",
        '    <string name="ink_exportando_episodio">'
        "Exportando episódio</string>",
    ],
    "i18n/src/commonMain/moko-resources/pt/strings.xml": [
        '    <string name="ink_exportar_episodio">'
        "Exportar episódio</string>",
        '    <string name="ink_exportando_episodio">'
        "Exportando episódio</string>",
    ],
}

CHANGELOG_SECTION = """
## INKVERSE pacote 161 — exportar episódio (item 40 do PDF)

- Botão "Exportar episódio" no download concluído, em Mais -> Downloads de anime: abre o seletor de arquivos do Android e copia o episódio pra onde você escolher, com progresso e botão de cancelar, sem apagar o download original. Arquivo direto (mp4, mkv, webm) copia como está; episódio baixado em trechos (HLS) sem proteção e sem áudio separado é juntado num arquivo só (.ts ou .mp4). Episódio protegido pelo servidor ou com áudio separado não vira arquivo único: o app avisa com clareza e ele continua tocando offline dentro do INKVERSE.
"""


def abortar(mensagem):
    print("ABORTADO sem escrever nada: " + mensagem)
    sys.exit(1)


def ler(relativo):
    caminho = ROOT / relativo
    if not caminho.exists():
        abortar("arquivo nao encontrado: " + relativo)
    return caminho.read_text(encoding="utf-8")


def main():
    changelog = ler("CHANGELOG.md")
    if "INKVERSE pacote 160" not in changelog:
        abortar("pacote 160 ainda nao aplicado")
    planejados = {}
    texto = ler(TELA)
    for antigo, novo in EDITS:
        if novo in texto:
            continue
        if texto.count(antigo) != 1:
            abortar(
                "ancora ausente ou repetida em "
                + TELA
                + ": "
                + antigo[:80].replace("\n", " / "),
            )
        texto = texto.replace(antigo, novo, 1)
    planejados[TELA] = texto
    caminho_novo = ROOT / NOVO
    if caminho_novo.exists():
        if caminho_novo.read_text(encoding="utf-8") != NOVO_CONTEUDO:
            abortar("arquivo novo ja existe diferente: " + NOVO)
    else:
        planejados[NOVO] = NOVO_CONTEUDO
    for relativo, linhas in STRINGS.items():
        texto = ler(relativo)
        if "ink_exportar_episodio" not in texto:
            marcador = 'name="ink_a_fila_so_baixa_carregando"'
            posicao = texto.find(marcador)
            if posicao < 0:
                abortar("ancora de strings ausente em " + relativo)
            fim_linha = texto.find("\n", posicao)
            if fim_linha < 0:
                abortar("linha de strings sem fim em " + relativo)
            texto = (
                texto[: fim_linha + 1]
                + "\n".join(linhas)
                + "\n"
                + texto[fim_linha + 1 :]
            )
        planejados[relativo] = texto
    if "INKVERSE pacote 161" not in changelog:
        if not changelog.endswith("\n"):
            changelog += "\n"
        changelog += CHANGELOG_SECTION
    planejados["CHANGELOG.md"] = changelog
    for relativo, texto in planejados.items():
        (ROOT / relativo).write_text(texto, encoding="utf-8")
        print("aplicado: " + relativo)
    print("Pacote 161 aplicado (exportar episodio).")


if __name__ == "__main__":
    main()
