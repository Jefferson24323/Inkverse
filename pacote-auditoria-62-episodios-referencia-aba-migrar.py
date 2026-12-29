#!/usr/bin/env python3
# INKVERSE - auditoria 62: lista de episodios igual ao
# print de referencia + aba Migrar no Navegar
# (relatos do Jefferson 2026-12-29 02:59/03:00: "Esse
# layout nao e igual a esse", "Ta faltando o botao de
# migrar do lado da extensao" e a correcao "Desse
# jeito", com prints da aba Migrar).
# Episodios (referencia: outro app, tema
# marrom/vermelho): baixar em circulo com seta a
# direita do episodio, data visivel e botao flutuante
# dividido com icone a esquerda e Iniciar a direita na
# mesma pilula. Adaptado a identidade roxo/ciano, sem
# copiar as cores: baixar vira o DownloadCircle que o
# lado manga ja usa, e a metade esquerda do botao
# dividido abre a folha de filtrar/ordenar/visualizar
# episodios (a fonte nao expoe comentarios, entao nada
# de botao morto). Check de assistido, temporadas,
# relacionados, menu de tres pontos e cabecalho igual
# ao manga (pacote 55) intocados.
# Migrar: aba propria em Navegar -> Animes (Fontes |
# Extensoes | Migrar), igual a referencia e ao lado
# manga. "Selecione uma fonte da qual migrar", busca
# de fonte no topo, ordenacao por mais animes ou nome,
# lista com icone, nome, idioma e selo roxo com a
# contagem de animes da biblioteca naquela fonte
# (direto no banco, sem carregar os ~94 mil). Fonte
# nao instalada aparece com aviso e contagem, sem
# toque morto. Tocar numa fonte lista os animes dela
# (busca + teto de 200 na tela) e abre o mesmo fluxo
# de migracao dos detalhes (pacotes 32/50).
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ARQUIVOS = {
    "detalhes": RAIZ / (
        "app/src/main/java/eu/kanade/tachiyomi/"
        "ui/browse/anime/AnimeDetailsScreen.kt"
    ),
    "navegar": RAIZ / (
        "app/src/main/java/eu/kanade/tachiyomi/"
        "ui/browse/anime/AnimeBrowseTab.kt"
    ),
    "browse": RAIZ / (
        "app/src/main/java/eu/kanade/tachiyomi/"
        "ui/browse/BrowseTab.kt"
    ),
}

EDICOES = [
    (
        "detalhes",
        "import do icone baixar em circulo",
        "import mihon.core.navigation.WebViewRoute\n",
        (
            "import mihon.core.navigation.WebViewRoute\n"
            "import mihon.icons.custommaterialsymbols.CustomMaterialSymbols\n"
            "import mihon.icons.custommaterialsymbols.rounded.DownloadCircle\n"
        ),
        "custommaterialsymbols.rounded.DownloadCircle",
    ),
    (
        "detalhes",
        "import do icone lista de episodios",
        "import mihon.icons.materialsymbols.rounded.FilterList\n",
        (
            "import mihon.icons.materialsymbols.rounded.FilterList\n"
            "import mihon.icons.materialsymbols.automirroredrounded.FormatListBulleted\n"
        ),
        "FormatListBulleted",
    ),
    (
        "detalhes",
        "baixar em circulo com seta igual a referencia",
        (
            "            null -> Icon(\n"
            "                imageVector = MaterialSymbols.Rounded.Download,\n"
            "                contentDescription = \"Baixar episódio\",\n"
            "                tint = MaterialTheme.colorScheme.onSurfaceVariant,\n"
            "            )\n"
        ),
        (
            "            // INKVERSE (auditoria 62): baixar em circulo com\n"
            "            // seta, igual ao print de referencia.\n"
            "            null -> Icon(\n"
            "                imageVector = CustomMaterialSymbols.Rounded\n"
            "                    .DownloadCircle,\n"
            "                contentDescription = \"Baixar episódio\",\n"
            "                tint = MaterialTheme.colorScheme.onSurfaceVariant,\n"
            "                modifier = Modifier.size(28.dp),\n"
            "            )\n"
        ),
        "CustomMaterialSymbols.Rounded",
    ),
    (
        "detalhes",
        "botao flutuante dividido episodios mais iniciar",
        (
            "    // Botao flutuante Iniciar/Continuar, igual ao print.\n"
            "    if (proximoEpisodio != null && temporadas.isEmpty()) {\n"
            "        Box(\n"
            "            modifier = Modifier\n"
            "                .fillMaxSize()\n"
            "                .padding(16.dp),\n"
            "            contentAlignment = Alignment.BottomEnd,\n"
            "        ) {\n"
            "            ExtendedFloatingActionButton(\n"
            "                onClick = { proximoEpisodio?.let { abrirEpisodio(it) } },\n"
            "                icon = {\n"
            "                    Icon(\n"
            "                        imageVector = MaterialSymbols.RoundedFilled.PlayArrow,\n"
            "                        contentDescription = null,\n"
            "                    )\n"
            "                },\n"
            "                text = {\n"
            "                    Text(if (temProgresso) \"Continuar\" else \"Iniciar\")\n"
            "                },\n"
            "            )\n"
            "        }\n"
            "    }\n"
        ),
        (
            "    // INKVERSE (auditoria 62): botao flutuante dividido\n"
            "    // igual ao print de referencia, na identidade\n"
            "    // roxo/ciano: metade esquerda abre a folha de\n"
            "    // filtrar/ordenar/visualizar episodios (a fonte nao\n"
            "    // expoe comentarios, entao nada de botao morto) e\n"
            "    // metade direita e o Iniciar/Continuar.\n"
            "    if (proximoEpisodio != null && temporadas.isEmpty()) {\n"
            "        Box(\n"
            "            modifier = Modifier\n"
            "                .fillMaxSize()\n"
            "                .padding(16.dp),\n"
            "            contentAlignment = Alignment.BottomEnd,\n"
            "        ) {\n"
            "            Surface(\n"
            "                shape = RoundedCornerShape(50),\n"
            "                color = MaterialTheme.colorScheme.surfaceContainerHigh,\n"
            "                shadowElevation = 6.dp,\n"
            "            ) {\n"
            "                Row(\n"
            "                    verticalAlignment = Alignment.CenterVertically,\n"
            "                    modifier = Modifier.padding(4.dp),\n"
            "                ) {\n"
            "                    IconButton(\n"
            "                        onClick = { mostrarFolhaEpisodios = true },\n"
            "                    ) {\n"
            "                        Icon(\n"
            "                            imageVector = MaterialSymbols.AutoMirroredRounded\n"
            "                                .FormatListBulleted,\n"
            "                            contentDescription =\n"
            "                            \"Filtrar, ordenar e visualizar episódios\",\n"
            "                            tint = MaterialTheme.colorScheme\n"
            "                                .onSurfaceVariant,\n"
            "                        )\n"
            "                    }\n"
            "                    Surface(\n"
            "                        shape = RoundedCornerShape(50),\n"
            "                        color = MaterialTheme.colorScheme.primary,\n"
            "                        modifier = Modifier.clickable {\n"
            "                            proximoEpisodio?.let { abrirEpisodio(it) }\n"
            "                        },\n"
            "                    ) {\n"
            "                        Row(\n"
            "                            verticalAlignment = Alignment.CenterVertically,\n"
            "                            modifier = Modifier.padding(\n"
            "                                horizontal = 20.dp,\n"
            "                                vertical = 12.dp,\n"
            "                            ),\n"
            "                        ) {\n"
            "                            Icon(\n"
            "                                imageVector = MaterialSymbols\n"
            "                                    .RoundedFilled.PlayArrow,\n"
            "                                contentDescription = null,\n"
            "                                tint = MaterialTheme.colorScheme.onPrimary,\n"
            "                            )\n"
            "                            Spacer(Modifier.width(8.dp))\n"
            "                            Text(\n"
            "                                text = if (temProgresso) {\n"
            "                                    \"Continuar\"\n"
            "                                } else {\n"
            "                                    \"Iniciar\"\n"
            "                                },\n"
            "                                color = MaterialTheme.colorScheme.onPrimary,\n"
            "                                fontWeight = FontWeight.SemiBold,\n"
            "                            )\n"
            "                        }\n"
            "                    }\n"
            "                }\n"
            "            }\n"
            "        }\n"
            "    }\n"
        ),
        "botao flutuante dividido",
    ),
    (
        "navegar",
        "import da rota de detalhes do anime",
        "import mihon.core.navigation.AnimeSourcePreferencesRoute\n",
        (
            "import mihon.core.navigation.AnimeDetailsRoute\n"
            "import mihon.core.navigation.AnimeSourcePreferencesRoute\n"
        ),
        "navigation.AnimeDetailsRoute",
    ),
    (
        "navegar",
        "import do modelo SAnime",
        "import eu.kanade.presentation.components.TabContent\n",
        (
            "import eu.kanade.presentation.components.TabContent\n"
            "import eu.kanade.tachiyomi.animesource.model.SAnime\n"
        ),
        "animesource.model.SAnime",
    ),
    (
        "navegar",
        "import de CancellationException",
        "import kotlinx.coroutines.CoroutineScope\n",
        (
            "import kotlinx.coroutines.CancellationException\n"
            "import kotlinx.coroutines.CoroutineScope\n"
        ),
        "kotlinx.coroutines.CancellationException",
    ),
    (
        "navegar",
        "busca da aba migrar no estado",
        "    var buscaFontes by mutableStateOf<String?>(null)\n",
        (
            "    var buscaFontes by mutableStateOf<String?>(null)\n"
            "    // INKVERSE (auditoria 62): busca da aba Migrar.\n"
            "    var buscaMigrar by mutableStateOf<String?>(null)\n"
        ),
        "var buscaMigrar by mutableStateOf",
    ),
    (
        "navegar",
        "aba migrar no navegar animes",
        "/** Fonte instalada já resolvida pra exibição (nome, idioma, ícone). */\n",
        (
            "// INKVERSE (auditoria 62): aba Migrar no Navegar ->\n"
            "// Animes, igual ao print de referencia (Fontes |\n"
            "// Extensoes | Migrar) e ao lado manga. Lista as fontes\n"
            "// com animes na biblioteca, contagem direto no banco,\n"
            "// selo com a contagem e aviso quando a fonte nao esta\n"
            "// instalada. Tocar numa fonte lista os animes dela e\n"
            "// abre o mesmo fluxo de migracao dos detalhes.\n"
            "@Composable\n"
            "fun animeMigrateTab(estado: AnimeCatalogoState): TabContent {\n"
            "    return TabContent(\n"
            "        titleRes = MR.strings.label_migration,\n"
            "        searchEnabled = true,\n"
            "        content = { contentPadding, _ ->\n"
            "            AnimeMigrarContent(estado = estado, contentPadding = contentPadding)\n"
            "        },\n"
            "    )\n"
            "}\n"
            "\n"
            "@Composable\n"
            "private fun AnimeMigrarContent(\n"
            "    estado: AnimeCatalogoState,\n"
            "    contentPadding: PaddingValues,\n"
            ") {\n"
            "    val context = LocalContext.current\n"
            "    val escopo = rememberCoroutineScope()\n"
            "    val navigator = LocalNavigator.current\n"
            "    var carregando by remember { mutableStateOf(true) }\n"
            "    var contagens by remember {\n"
            "        mutableStateOf<Map<Long, Long>>(emptyMap())\n"
            "    }\n"
            "    var ordenacao by remember { mutableStateOf(0) }\n"
            "    var fonteEscolhida by remember {\n"
            "        mutableStateOf<FonteAnimeCarregada?>(null)\n"
            "    }\n"
            "    var animes by remember { mutableStateOf<List<AnimeSalvo>>(emptyList()) }\n"
            "    var carregandoAnimes by remember { mutableStateOf(false) }\n"
            "    var buscaAnime by remember { mutableStateOf(\"\") }\n"
            "    var escolhido by remember { mutableStateOf<AnimeSalvo?>(null) }\n"
            "\n"
            "    LaunchedEffect(Unit) {\n"
            "        if (!estado.iniciou) estado.atualizar(context, escopo)\n"
            "        try {\n"
            "            contagens = withContext(Dispatchers.IO) {\n"
            "                AnimeBanco.contagemBibliotecaPorFonte(context)\n"
            "            }\n"
            "        } catch (e: CancellationException) {\n"
            "            throw e\n"
            "        } catch (e: Exception) {\n"
            "            contagens = emptyMap()\n"
            "        }\n"
            "        carregando = false\n"
            "    }\n"
            "    ObservarInstalacoesAnime(estado)\n"
            "\n"
            "    val busca = estado.buscaMigrar.orEmpty()\n"
            "    val linhas = contagens.entries\n"
            "        .filter { it.value > 0 }\n"
            "        .map { (fonteId, total) ->\n"
            "            val carregada = estado.fontesCarregadas\n"
            "                .firstOrNull { it.id == fonteId }\n"
            "            Triple(fonteId, total, carregada)\n"
            "        }\n"
            "        .filter { (_, _, carregada) ->\n"
            "            busca.isBlank() ||\n"
            "                (carregada?.nome ?: \"Fonte não instalada\")\n"
            "                    .contains(busca, ignoreCase = true)\n"
            "        }\n"
            "        .let { lista ->\n"
            "            when (ordenacao) {\n"
            "                1 -> lista.sortedBy {\n"
            "                    (it.third?.nome ?: \"Fonte não instalada\")\n"
            "                        .lowercase()\n"
            "                }\n"
            "                else -> lista.sortedByDescending { it.second }\n"
            "            }\n"
            "        }\n"
            "\n"
            "    Column(modifier = Modifier.fillMaxSize()) {\n"
            "        Text(\n"
            "            text = \"Selecione uma fonte da qual migrar\",\n"
            "            style = MaterialTheme.typography.titleMedium,\n"
            "            modifier = Modifier.padding(\n"
            "                horizontal = 16.dp,\n"
            "                vertical = 12.dp,\n"
            "            ),\n"
            "        )\n"
            "        Row(\n"
            "            modifier = Modifier.padding(horizontal = 16.dp),\n"
            "            horizontalArrangement = Arrangement.spacedBy(8.dp),\n"
            "        ) {\n"
            "            FilterChip(\n"
            "                selected = ordenacao == 0,\n"
            "                onClick = { ordenacao = 0 },\n"
            "                label = { Text(\"Mais animes\") },\n"
            "            )\n"
            "            FilterChip(\n"
            "                selected = ordenacao == 1,\n"
            "                onClick = { ordenacao = 1 },\n"
            "                label = { Text(\"Nome (A-Z)\") },\n"
            "            )\n"
            "        }\n"
            "        Spacer(Modifier.height(8.dp))\n"
            "        when {\n"
            "            carregando || estado.carregandoFontes -> {\n"
            "                Box(\n"
            "                    modifier = Modifier.fillMaxSize(),\n"
            "                    contentAlignment = Alignment.Center,\n"
            "                ) {\n"
            "                    CircularProgressIndicator()\n"
            "                }\n"
            "            }\n"
            "            linhas.isEmpty() -> {\n"
            "                Text(\n"
            "                    text = \"Nenhuma fonte com animes na \" +\n"
            "                        \"biblioteca ainda. Salve animes na \" +\n"
            "                        \"biblioteca pra poder migrar.\",\n"
            "                    style = MaterialTheme.typography.bodyMedium,\n"
            "                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n"
            "                    modifier = Modifier.padding(horizontal = 16.dp),\n"
            "                )\n"
            "            }\n"
            "            else -> {\n"
            "                LazyColumn(\n"
            "                    modifier = Modifier.fillMaxSize(),\n"
            "                    contentPadding = PaddingValues(\n"
            "                        bottom = contentPadding\n"
            "                            .calculateBottomPadding() + 16.dp,\n"
            "                    ),\n"
            "                ) {\n"
            "                    items(linhas, key = { it.first }) { linha ->\n"
            "                        val fonteId = linha.first\n"
            "                        val total = linha.second\n"
            "                        val carregada = linha.third\n"
            "                        Row(\n"
            "                            verticalAlignment = Alignment.CenterVertically,\n"
            "                            modifier = Modifier\n"
            "                                .fillMaxWidth()\n"
            "                                .clickable(enabled = carregada != null) {\n"
            "                                    fonteEscolhida = carregada\n"
            "                                    buscaAnime = \"\"\n"
            "                                    animes = emptyList()\n"
            "                                    carregandoAnimes = true\n"
            "                                    escopo.launch {\n"
            "                                        try {\n"
            "                                            animes = withContext(\n"
            "                                                Dispatchers.IO,\n"
            "                                            ) {\n"
            "                                                AnimeBanco\n"
            "                                                    .biblioteca(context)\n"
            "                                                    .filter {\n"
            "                                                        it.fonteId ==\n"
            "                                                            fonteId\n"
            "                                                    }\n"
            "                                                    .sortedBy {\n"
            "                                                        it.titulo\n"
            "                                                            .lowercase()\n"
            "                                                    }\n"
            "                                            }\n"
            "                                        } catch (\n"
            "                                            e: CancellationException\n"
            "                                        ) {\n"
            "                                            throw e\n"
            "                                        } catch (e: Exception) {\n"
            "                                            animes = emptyList()\n"
            "                                        }\n"
            "                                        carregandoAnimes = false\n"
            "                                    }\n"
            "                                }\n"
            "                                .padding(\n"
            "                                    horizontal = 16.dp,\n"
            "                                    vertical = 8.dp,\n"
            "                                ),\n"
            "                        ) {\n"
            "                            IconeExtensao(\n"
            "                                nome = carregada?.nome ?: \"?\",\n"
            "                                iconeUrl = null,\n"
            "                                pacoteInstalado = carregada?.pacote,\n"
            "                            )\n"
            "                            Column(\n"
            "                                modifier = Modifier\n"
            "                                    .padding(horizontal = 16.dp)\n"
            "                                    .weight(1f),\n"
            "                            ) {\n"
            "                                Text(\n"
            "                                    text = carregada?.nome\n"
            "                                        ?: \"Fonte não instalada\",\n"
            "                                    style = MaterialTheme.typography\n"
            "                                        .bodyMedium,\n"
            "                                    maxLines = 1,\n"
            "                                    overflow = TextOverflow.Ellipsis,\n"
            "                                )\n"
            "                                Text(\n"
            "                                    text = if (carregada != null) {\n"
            "                                        rotuloIdioma(carregada.idioma)\n"
            "                                    } else {\n"
            "                                        \"Instale a extensão pra \" +\n"
            "                                            \"migrar estes animes\"\n"
            "                                    },\n"
            "                                    style = MaterialTheme.typography\n"
            "                                        .bodySmall,\n"
            "                                    color = if (carregada != null) {\n"
            "                                        MaterialTheme.colorScheme\n"
            "                                            .onSurfaceVariant\n"
            "                                    } else {\n"
            "                                        MaterialTheme.colorScheme.error\n"
            "                                    },\n"
            "                                    maxLines = 1,\n"
            "                                    overflow = TextOverflow.Ellipsis,\n"
            "                                )\n"
            "                            }\n"
            "                            Surface(\n"
            "                                shape = RoundedCornerShape(50),\n"
            "                                color = MaterialTheme.colorScheme\n"
            "                                    .primaryContainer,\n"
            "                            ) {\n"
            "                                Text(\n"
            "                                    text = total.toString(),\n"
            "                                    style = MaterialTheme.typography\n"
            "                                        .labelMedium,\n"
            "                                    fontWeight = FontWeight.Bold,\n"
            "                                    color = MaterialTheme.colorScheme\n"
            "                                        .onPrimaryContainer,\n"
            "                                    modifier = Modifier.padding(\n"
            "                                        horizontal = 10.dp,\n"
            "                                        vertical = 4.dp,\n"
            "                                    ),\n"
            "                                )\n"
            "                            }\n"
            "                        }\n"
            "                    }\n"
            "                }\n"
            "            }\n"
            "        }\n"
            "    }\n"
            "\n"
            "    fonteEscolhida?.let { fonte ->\n"
            "        val visiveis = if (buscaAnime.isBlank()) {\n"
            "            animes\n"
            "        } else {\n"
            "            animes.filter {\n"
            "                it.titulo.contains(buscaAnime, ignoreCase = true)\n"
            "            }\n"
            "        }\n"
            "        AlertDialog(\n"
            "            onDismissRequest = { fonteEscolhida = null },\n"
            "            title = { Text(\"Migrar de \" + fonte.nome) },\n"
            "            text = {\n"
            "                Column {\n"
            "                    when {\n"
            "                        carregandoAnimes -> {\n"
            "                            Row(\n"
            "                                verticalAlignment =\n"
            "                                Alignment.CenterVertically,\n"
            "                            ) {\n"
            "                                CircularProgressIndicator(\n"
            "                                    modifier = Modifier.size(20.dp),\n"
            "                                )\n"
            "                                Spacer(Modifier.width(12.dp))\n"
            "                                Text(\"Lendo sua biblioteca...\")\n"
            "                            }\n"
            "                        }\n"
            "                        animes.isEmpty() -> {\n"
            "                            Text(\n"
            "                                text = \"Nenhum anime da biblioteca \" +\n"
            "                                    \"esta nesta fonte.\",\n"
            "                            )\n"
            "                        }\n"
            "                        else -> {\n"
            "                            Text(\n"
            "                                text = animes.size.toString() +\n"
            "                                    \" anime(s) na biblioteca \" +\n"
            "                                    \"nesta fonte. Toque no que \" +\n"
            "                                    \"quer migrar pra outra fonte.\",\n"
            "                                style = MaterialTheme.typography.bodySmall,\n"
            "                                color = MaterialTheme.colorScheme\n"
            "                                    .onSurfaceVariant,\n"
            "                            )\n"
            "                            Spacer(Modifier.height(8.dp))\n"
            "                            OutlinedTextField(\n"
            "                                value = buscaAnime,\n"
            "                                onValueChange = { buscaAnime = it },\n"
            "                                label = { Text(\"Buscar pelo titulo\") },\n"
            "                                singleLine = true,\n"
            "                                modifier = Modifier.fillMaxWidth(),\n"
            "                            )\n"
            "                            Spacer(Modifier.height(8.dp))\n"
            "                            LazyColumn(\n"
            "                                modifier = Modifier.height(320.dp),\n"
            "                            ) {\n"
            "                                items(\n"
            "                                    visiveis.take(200),\n"
            "                                    key = { it.id },\n"
            "                                ) { anime ->\n"
            "                                    Row(\n"
            "                                        verticalAlignment =\n"
            "                                        Alignment.CenterVertically,\n"
            "                                        modifier = Modifier\n"
            "                                            .fillMaxWidth()\n"
            "                                            .clickable {\n"
            "                                                escolhido = anime\n"
            "                                                fonteEscolhida = null\n"
            "                                            }\n"
            "                                            .padding(vertical = 10.dp),\n"
            "                                    ) {\n"
            "                                        Text(\n"
            "                                            text = anime.titulo,\n"
            "                                            style = MaterialTheme\n"
            "                                                .typography.bodyMedium,\n"
            "                                            maxLines = 2,\n"
            "                                            overflow = TextOverflow.Ellipsis,\n"
            "                                            modifier = Modifier.weight(1f),\n"
            "                                        )\n"
            "                                    }\n"
            "                                }\n"
            "                            }\n"
            "                            if (visiveis.size > 200) {\n"
            "                                Text(\n"
            "                                    text = \"Mostrando os primeiros \" +\n"
            "                                        \"200. Use a busca pra achar \" +\n"
            "                                        \"o anime.\",\n"
            "                                    style = MaterialTheme.typography\n"
            "                                        .bodySmall,\n"
            "                                    color = MaterialTheme.colorScheme\n"
            "                                        .onSurfaceVariant,\n"
            "                                )\n"
            "                            }\n"
            "                        }\n"
            "                    }\n"
            "                }\n"
            "            },\n"
            "            confirmButton = {\n"
            "                TextButton(onClick = { fonteEscolhida = null }) {\n"
            "                    Text(\"Fechar\")\n"
            "                }\n"
            "            },\n"
            "        )\n"
            "    }\n"
            "    escolhido?.let { anime ->\n"
            "        DialogoMigracaoAnime(\n"
            "            fonteAtualId = anime.fonteId,\n"
            "            fonteAtualNome = estado.fontesCarregadas\n"
            "                .firstOrNull { it.id == anime.fonteId }?.nome\n"
            "                ?: \"fonte atual\",\n"
            "            animeAtual = SAnime.create().apply {\n"
            "                url = anime.url\n"
            "                title = anime.titulo\n"
            "                thumbnail_url = anime.capa\n"
            "            },\n"
            "            animeAtualId = anime.id,\n"
            "            onFechar = { escolhido = null },\n"
            "            onConcluido = { _, _ ->\n"
            "                contagens = contagens.mapValues { (id, total) ->\n"
            "                    if (id == anime.fonteId && total > 0) {\n"
            "                        total - 1\n"
            "                    } else {\n"
            "                        total\n"
            "                    }\n"
            "                }\n"
            "            },\n"
            "            onAbrirDestino = { fonteDestinoId, urlDestino ->\n"
            "                escolhido = null\n"
            "                navigator.push(\n"
            "                    AnimeDetailsRoute(fonteDestinoId, urlDestino),\n"
            "                )\n"
            "            },\n"
            "        )\n"
            "    }\n"
            "}\n"
            "\n"
            "/** Fonte instalada já resolvida pra exibição (nome, idioma, ícone). */\n"
        ),
        "fun animeMigrateTab(",
    ),
    (
        "browse",
        "import da aba migrar de anime",
        "import eu.kanade.tachiyomi.ui.browse.anime.animeExtensionsTab\n",
        (
            "import eu.kanade.tachiyomi.ui.browse.anime.animeExtensionsTab\n"
            "import eu.kanade.tachiyomi.ui.browse.anime.animeMigrateTab\n"
        ),
        "anime.animeMigrateTab",
    ),
    (
        "browse",
        "terceira aba migrar nos animes",
        (
            "    val animeTabs = listOf(\n"
            "        animeSourcesTab(animeEstado),\n"
            "        animeExtensionsTab(animeEstado),\n"
            "    )\n"
        ),
        (
            "    // INKVERSE (auditoria 62): Animes ganha a aba\n"
            "    // Migrar, igual ao lado manga e ao print de\n"
            "    // referencia (Fontes | Extensoes | Migrar).\n"
            "    val animeTabs = listOf(\n"
            "        animeSourcesTab(animeEstado),\n"
            "        animeExtensionsTab(animeEstado),\n"
            "        animeMigrateTab(animeEstado),\n"
            "    )\n"
        ),
        "animeMigrateTab(animeEstado),",
    ),
    (
        "browse",
        "busca por aba incluindo migrar",
        (
            "            midia == 0 -> extensionsSearchQuery\n"
            "            animeState.currentPage == 0 -> animeEstado.buscaFontes\n"
            "            else -> animeEstado.busca\n"
        ),
        (
            "            midia == 0 -> extensionsSearchQuery\n"
            "            animeState.currentPage == 0 -> animeEstado.buscaFontes\n"
            "            animeState.currentPage == 2 -> animeEstado.buscaMigrar\n"
            "            else -> animeEstado.busca\n"
        ),
        "animeEstado.buscaMigrar\n            else",
    ),
    (
        "browse",
        "mudanca de busca incluindo migrar",
        (
            "                animeState.currentPage == 0 -> animeEstado.buscaFontes = consulta\n"
            "                else -> animeEstado.busca = consulta\n"
        ),
        (
            "                animeState.currentPage == 0 -> animeEstado.buscaFontes = consulta\n"
            "                animeState.currentPage == 2 -> animeEstado.buscaMigrar = consulta\n"
            "                else -> animeEstado.busca = consulta\n"
        ),
        "animeEstado.buscaMigrar = consulta",
    ),
    (
        "detalhes",
        "remove import do botao flutuante antigo",
        (
            "import androidx.compose.material3.ExtendedFloatingActionButton\n"
            "import androidx.compose.material3.FilterChip\n"
        ),
        "import androidx.compose.material3.FilterChip\n",
        "import androidx.compose.material3.ExperimentalMaterial3Api\nimport androidx.compose.material3.FilterChip",
    ),
]


def main() -> int:
    textos = {}
    for chave, caminho in ARQUIVOS.items():
        if not caminho.exists():
            print("erro: arquivo nao encontrado: " + chave, file=sys.stderr)
            return 1
        textos[chave] = caminho.read_text(encoding="utf-8")
    for chave, nome, antes, depois, marca in EDICOES:
        texto = textos[chave]
        if marca in texto:
            print("ja aplicado: " + nome)
        elif antes in texto:
            textos[chave] = texto.replace(antes, depois, 1)
            print("aplicado: " + nome)
        else:
            print("erro: trecho nao encontrado: " + nome, file=sys.stderr)
            return 1
    for chave, caminho in ARQUIVOS.items():
        caminho.write_text(textos[chave], encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
