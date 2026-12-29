#!/usr/bin/env python3
# INKVERSE - auditoria 53: Biblioteca de animes mostrando
# 0 itens mesmo com animes salvos (print dele 2026-12-28
# 23:21, depois de instalar a versao nova; de manha a
# mesma biblioteca mostrava 94.006 itens).
# Causa: a leitura da biblioteca era feita com runCatching
# devolvendo lista vazia em qualquer falha - inclusive
# cancelamento da leitura pesada (94 mil itens) quando a
# tela retomava e pedia recarregar de novo. Falha ou
# cancelamento virava "Biblioteca 0 / Nenhum anime salvo
# ainda", como se nao houvesse nada salvo. E filtro, busca
# ou categoria persistidos escondendo tudo mostravam o
# mesmo estado vazio, sem botao pra limpar.
# Correcao: enquanto carrega, mostra carregando (nunca 0);
# erro de leitura mostra o motivo em portugues com
# "Tentar de novo" e mantem a lista anterior; cancelamento
# nao e mais engolido; a primeira retomada da tela nao
# cancela a leitura inicial; filtro/busca/categoria sem
# resultado mostra que e o filtro, com botao "Limpar
# filtros e busca"; a contagem mostra "X de Y" quando ha
# filtro; e se a consulta completa da biblioteca falhar,
# cai pra uma leitura simples dos favoritos, pra biblioteca
# nunca sumir por causa das contagens de episodios.
# Aplicar SO DEPOIS do pacote 52b, na ordem da leva.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
BIBLIOTECA = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt"
BANCO = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt"
SQL = "data/src/main/sqldelight/tachiyomi/data/anime.sq"

EDICOES = [
    (
        BIBLIOTECA,
        "imports botao e carregando",
        r"""import androidx.compose.material3.Checkbox
import androidx.compose.material3.DropdownMenu
""",
        r"""import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
""",
    ),
    (
        BIBLIOTECA,
        "import cancelamento",
        r"""import kotlinx.coroutines.launch
""",
        r"""import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
""",
    ),
    (
        BIBLIOTECA,
        "estado de erro da biblioteca",
        r"""    var carregou by remember { mutableStateOf(false) }
""",
        r"""    var carregou by remember { mutableStateOf(false) }
    // INKVERSE (auditoria 53): erro de leitura nao vira
    // biblioteca vazia; fica guardado pra tela mostrar o
    // motivo com "Tentar de novo".
    var erroCarregar by remember { mutableStateOf<String?>(null) }
""",
    ),
    (
        BIBLIOTECA,
        "limpar filtros e busca",
        r"""    fun atualizar(nova: ConfigBibliotecaAnimes) {
        config = nova
        salvarConfig(context, nova)
    }
""",
        r"""    fun atualizar(nova: ConfigBibliotecaAnimes) {
        config = nova
        salvarConfig(context, nova)
    }

    // INKVERSE (auditoria 53): nenhum filtro, busca ou
    // categoria persistidos escondem a biblioteca inteira
    // sem saida; o estado vazio oferece limpar tudo.
    fun limparFiltros() {
        busca = ""
        selecionarCategoria(null)
        atualizar(
            config.copy(
                naoVisto = false,
                iniciados = false,
                continuar = false,
                concluidos = false,
                emAndamento = false,
                soBaixados = false,
                fonteId = -1L,
            ),
        )
    }
""",
    ),
    (
        BIBLIOTECA,
        "leitura sem engolir erro nem cancelamento",
        r"""    LaunchedEffect(recarregar) {
        animes = runCatching { AnimeBanco.biblioteca(context) }
            .getOrDefault(emptyList())
        categorias = runCatching { AnimeBanco.categorias(context) }
            .getOrDefault(emptyList())
        atribuicoes = runCatching {
            AnimeBanco.atribuicoesBiblioteca(context)
        }.getOrDefault(emptyMap())
        // Categoria excluida nao deixa a aba presa numa que sumiu.
        val selecionada = categoriaSelecionada
        if (selecionada != null &&
            categorias.none { it.id == selecionada }
        ) {
            selecionarCategoria(null)
        }
        carregou = true
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }
""",
        r"""    LaunchedEffect(recarregar) {
        // INKVERSE (auditoria 53): antes era runCatching
        // devolvendo lista vazia em qualquer falha, inclusive
        // cancelamento da leitura pesada (94 mil itens) -
        // a tela mostrava "Biblioteca 0" como se nao houvesse
        // nada salvo. Agora cancelamento propaga, erro vira
        // mensagem com tentar de novo e a lista anterior
        // fica na tela.
        try {
            val lidos = AnimeBanco.biblioteca(context)
            animes = lidos
            erroCarregar = null
            carregou = true
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            erroCarregar = e.message ?: e.javaClass.simpleName
            carregou = true
        }
        try {
            categorias = AnimeBanco.categorias(context)
            atribuicoes = AnimeBanco.atribuicoesBiblioteca(context)
            // Categoria excluida nao deixa a aba presa numa
            // que sumiu.
            val selecionada = categoriaSelecionada
            if (selecionada != null &&
                categorias.none { it.id == selecionada }
            ) {
                selecionarCategoria(null)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            // Categoria nao esconde a biblioteca: sem elas a
            // lista continua aparecendo na aba Todas.
        }
    }
    var retomouUmaVez by remember { mutableStateOf(false) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        // A primeira retomada e a abertura da tela: nao
        // cancela a leitura inicial pedindo outra. Voltar
        // de detalhes/fonte continua recarregando.
        if (retomouUmaVez) {
            recarregar++
        } else {
            retomouUmaVez = true
        }
    }
""",
    ),
    (
        BIBLIOTECA,
        "filtro ativo inclui busca e categoria",
        r"""    val filtroAtivo = config.naoVisto || config.iniciados || config.continuar ||
        config.concluidos || config.emAndamento || config.soBaixados ||
        config.fonteId >= 0
""",
        r"""    val filtroAtivo = config.naoVisto || config.iniciados || config.continuar ||
        config.concluidos || config.emAndamento || config.soBaixados ||
        config.fonteId >= 0 || busca.isNotBlank() ||
        categoriaSelecionada != null
""",
    ),
    (
        BIBLIOTECA,
        "contagem bate com a lista",
        r"""            Text(
                text = filtrados.size.toString(),
""",
        r"""            Text(
                // INKVERSE (auditoria 53): com filtro a
                // contagem mostra "X de Y", pra nunca parecer
                // que a biblioteca esvaziou.
                text = if (filtrados.size == animes.size) {
                    animes.size.toString()
                } else {
                    filtrados.size.toString() + " de " +
                        animes.size.toString()
                },
""",
    ),
    (
        BIBLIOTECA,
        "carregando erro e vazio separados",
        r"""        if (carregou && filtrados.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = if (animes.isEmpty()) {
                        "Nenhum anime salvo ainda.\n\nAbra um anime numa fonte e " +
                            "toque em \"Salvar na biblioteca\" pra ele aparecer aqui."
                    } else if (config.soBaixados) {
                        "Nenhum anime com episódio baixado offline.\n\n" +
                            "Baixe um episódio nos detalhes do anime ou " +
                            "desligue \"Só baixados\" no filtro acima."
                    } else {
                        "Nenhum anime com esses filtros.\n\n" +
                            "Limpe a busca ou ajuste o filtro no ícone acima."
                    },
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        } else if (config.modo == 2) {
""",
        r"""        if (!carregou && erroCarregar == null) {
            // INKVERSE (auditoria 53): carregando nao e
            // biblioteca vazia; com 94 mil itens a leitura
            // leva um tempo e a tela diz isso.
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    CircularProgressIndicator()
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = "Carregando sua biblioteca...",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        } else if (erroCarregar != null && animes.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(
                        text = "Não consegui ler sua biblioteca.\n\n" +
                            "Seus animes salvos não foram apagados. " +
                            "Toque em tentar de novo.\n\n" +
                            "Detalhe: " + (erroCarregar ?: ""),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(16.dp))
                    Button(onClick = { recarregar++ }) {
                        Text("Tentar de novo")
                    }
                }
            }
        } else if (filtrados.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(
                        text = if (animes.isEmpty()) {
                            "Nenhum anime salvo ainda.\n\nAbra um anime numa fonte e " +
                                "toque em \"Salvar na biblioteca\" pra ele aparecer aqui."
                        } else if (config.soBaixados) {
                            "Nenhum anime com episódio baixado offline.\n\n" +
                                "Baixe um episódio nos detalhes do anime ou " +
                                "desligue \"Só baixados\" no filtro acima."
                        } else {
                            "Nenhum anime com esses filtros.\n\n" +
                                "Sua biblioteca continua salva; é o " +
                                "filtro, a busca ou a categoria que " +
                                "não achou nada."
                        },
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    if (animes.isNotEmpty()) {
                        Spacer(Modifier.height(16.dp))
                        Button(onClick = { limparFiltros() }) {
                            Text("Limpar filtros e busca")
                        }
                    }
                }
            }
        } else if (config.modo == 2) {
""",
    ),
    (
        BANCO,
        "import cancelamento banco",
        r"""import mihon.app.di.appGraph
""",
        r"""import kotlinx.coroutines.CancellationException
import mihon.app.di.appGraph
""",
    ),
    (
        BANCO,
        "biblioteca com leitura simples de reserva",
        r"""    suspend fun biblioteca(context: Context): List<AnimeSalvo> {
        return banco(context).animeQueries.getAnimeLibrary {
""",
        r"""    suspend fun biblioteca(context: Context): List<AnimeSalvo> {
        // INKVERSE (auditoria 53): se a consulta completa
        // (com contagens de episodios) falhar, cai pra
        // leitura simples dos favoritos. A biblioteca nunca
        // some por causa das contagens.
        return try {
            bibliotecaCompleta(context)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            bibliotecaSimples(context)
        }
    }

    private suspend fun bibliotecaSimples(
        context: Context,
    ): List<AnimeSalvo> {
        return banco(context).animeQueries.getAnimeLibrarySimple {
                id,
                fonteId,
                url,
                titulo,
                capa,
                status,
                incluidoEm,
                atualizadoEm,
            ->
            AnimeSalvo(
                id = id,
                fonteId = fonteId,
                url = url,
                titulo = titulo,
                capa = capa,
                totalEpisodios = 0,
                naoAssistidos = 0,
                status = status,
                incluidoEm = incluidoEm ?: atualizadoEm,
            )
        }.awaitAsList()
    }

    private suspend fun bibliotecaCompleta(
        context: Context,
    ): List<AnimeSalvo> {
        return banco(context).animeQueries.getAnimeLibrary {
""",
    ),
    (
        SQL,
        "consulta simples da biblioteca",
        r"""FROM anime a
WHERE a.favorite = 1
ORDER BY a.title COLLATE NOCASE;
""",
        r"""FROM anime a
WHERE a.favorite = 1
ORDER BY a.title COLLATE NOCASE;

-- INKVERSE (auditoria 53): leitura simples dos favoritos,
-- reserva pra biblioteca nunca sumir se a consulta com
-- contagens de episodios falhar.
getAnimeLibrarySimple:
SELECT
    id, source_id, url, title, thumbnail_url, status,
    favorite_at, last_update
FROM anime
WHERE favorite = 1
ORDER BY title COLLATE NOCASE;
""",
    ),
]


def main() -> int:
    for arquivo, nome, antes, depois in EDICOES:
        destino = RAIZ / arquivo
        if not destino.exists():
            print("ERRO: arquivo nao encontrado:", arquivo)
            return 1
        texto = destino.read_text(encoding="utf-8")
        if depois in texto:
            print("ja aplicado, pulando:", nome)
            continue
        if antes not in texto:
            print("ERRO: ancora nao encontrada em", arquivo, ":", nome)
            return 1
        destino.write_text(texto.replace(antes, depois, 1), encoding="utf-8")
        print("aplicado:", nome)
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
