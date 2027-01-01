#!/usr/bin/env python3
# INKVERSE pacote 264: tela "Migrar de <fonte>" em
# tela cheia. Pedido dele de 2027-01-01 com print:
# "Consegue aumentar isso, tipo deixa tela cheia".
# Era um AlertDialog com a lista fixa em 320dp e
# corte nos primeiros 200. Agora e um Dialog de tela
# cheia (sem largura padrao da plataforma), lista
# rolando na altura inteira, mantendo busca,
# selecionar todos, selecao em lote, botao i e
# Fechar. Sem o corte de 200: a LazyColumn so monta
# o que aparece na tela, entao os 914 do print (e
# mais) rolam sem travar; o aviso dos 200 sai.
# Lado manga ja e tela cheia (MigrationListScreen
# com Scaffold e lista na tela inteira), conferido;
# nada a mudar la. Sobre o 263, sem desfazer pacote
# anterior. Idempotente e convergente de parcial.
import pathlib
import sys

DOC = """# INKVERSE — migrar em tela cheia (pacote 264)

Pedido do Jefferson em 2027-01-01, com print da
tela "Migrar de WatchAnimeHentai" (914 animes na
biblioteca nesta fonte): "Consegue aumentar isso,
tipo deixa tela cheia".

## Como era

- `AlertDialog` estreito, lista com altura fixa de
  320dp e corte nos primeiros 200, com o aviso
  "Mostrando os primeiros 200. Use a busca pra
  achar o anime."

## Correcao

- A tela virou `Dialog` de tela cheia
  (`usePlatformDefaultWidth = false` + `Surface`
  `fillMaxSize`): titulo, busca pelo titulo,
  selecionar todos/limpar selecao e a lista
  ocupando a altura inteira, com Fechar e Migrar
  selecionados fixos embaixo.
- Corte de 200 removido: a `LazyColumn` so compoe
  os itens visiveis, entao a lista inteira da
  fonte rola sem travar mesmo com a biblioteca
  dele; o aviso dos 200 saiu junto. Busca,
  selecao em lote e botao i iguais.
- Paridade: o lado manga ja e tela cheia
  (`MigrationListScreen`, Scaffold com lista na
  tela inteira) — conferido no codigo, nada a
  mudar la. Sem migracao, nada apagado.
"""

CHANGELOG = """
## INKVERSE pacote 264

Migrar em tela cheia, pedido dele de 2027-01-01
com print ("deixa tela cheia"). A tela "Migrar de
<fonte>" do anime era AlertDialog com lista fixa
de 320dp e corte nos primeiros 200; virou Dialog
de tela cheia com a lista rolando na altura
inteira, mantendo busca, selecionar todos, selecao
em lote, botao i e Fechar. Corte de 200 removido
(LazyColumn so monta o visivel) e aviso saiu.
Manga ja era tela cheia (MigrationListScreen),
conferido. Doc novo
INKVERSE-MIGRAR-TELA-CHEIA-264.md, NOVIDADES
anotado pt+en. Sem migracao.
"""

NOV_PT = "- A tela de migrar animes de uma fonte agora abre\n  em tela cheia, com a lista inteira rolando sem\n  o limite de 200. Busca e seleção continuam\n  iguais.\n"
NOV_EN = "- Migrating anime from a source now opens full\n  screen, with the whole list scrolling and no\n  200-item limit. Search and selection work the\n  same.\n"

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-PESQUISA-EXTENSOES-263.md"
if not GATE.exists():
    print("Pacote 263 ainda nao aplicado; abortando sem escrever.")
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
    gravar(caminho, texto.replace(antigo, novo))


MIGRAR = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeMigrarTab.kt"
)

# 1. Imports: sai o AlertDialog, entra o Dialog de
# tela cheia, na ordem da casa.
trocar(
    MIGRAR,
    "import androidx.compose.ui.unit.dp\n",
    "import androidx.compose.ui.unit.dp\n"
    "import androidx.compose.ui.window.Dialog\n"
    "import androidx.compose.ui.window.DialogProperties\n",
    "import androidx.compose.ui.window.Dialog\n",
)
texto = ler(MIGRAR)
if "import androidx.compose.material3.AlertDialog\n" in texto:
    gravar(
        MIGRAR,
        texto.replace(
            "import androidx.compose.material3.AlertDialog\n", "", 1,
        ),
    )

# 2. Cabecalho: AlertDialog vira Dialog de tela
# cheia com titulo dentro da coluna.
trocar(
    MIGRAR,
    """        AlertDialog(
            onDismissRequest = { fonteEscolhida = null },
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_migrar_de_fonte,
                        fonte.second,
                    ),
                )
            },
            text = {
                Column {
""",
    """        // INKVERSE pacote 264: migrar em tela cheia,
        // pedido dele com print ("deixa tela cheia").
        Dialog(
            onDismissRequest = { fonteEscolhida = null },
            properties = DialogProperties(
                usePlatformDefaultWidth = false,
            ),
        ) {
            Surface(
                modifier = Modifier.fillMaxSize(),
                color = MaterialTheme.colorScheme.surface,
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(20.dp),
                ) {
                    Text(
                        text = stringResource(
                            MR.strings.ink_migrar_de_fonte,
                            fonte.second,
                        ),
                        style = MaterialTheme.typography
                            .headlineSmall,
                    )
                    Spacer(Modifier.height(12.dp))
""",
    "INKVERSE pacote 264: migrar em tela cheia",
)

# 3. Lista na altura inteira, sem altura fixa.
trocar(
    MIGRAR,
    """                            LazyColumn(
                                modifier = Modifier.height(320.dp),
                            ) {
""",
    """                            // INKVERSE pacote 264: lista na
                            // altura inteira da tela.
                            LazyColumn(
                                modifier = Modifier
                                    .weight(1f)
                                    .fillMaxWidth(),
                            ) {
""",
    "INKVERSE pacote 264: lista na",
)

# 4. Sem corte de 200: a LazyColumn so monta o que
# aparece, a lista inteira rola.
trocar(
    MIGRAR,
    "                                    visiveis.take(200),\n",
    "                                    // INKVERSE pacote 264: sem\n"
    "                                    // corte de 200.\n"
    "                                    visiveis,\n",
    "INKVERSE pacote 264: sem",
)

# 5. Aviso dos primeiros 200 sai junto com o corte.
texto = ler(MIGRAR)
aviso = """                            if (visiveis.size > 200) {
                                Text(
                                    text = stringResource(MR.strings.ink_mostrando_primeiros_200_busca),
                                    style = MaterialTheme.typography
                                        .bodySmall,
                                    color = MaterialTheme.colorScheme
                                        .onSurfaceVariant,
                                )
                            }
"""
if aviso in texto:
    gravar(MIGRAR, texto.replace(aviso, "", 1))

# 6. Rodape: Fechar e Migrar selecionados fixos
# embaixo, fechando coluna, superficie e dialogo.
trocar(
    MIGRAR,
    """                }
            },
            confirmButton = {
                if (selecionados.isNotEmpty()) {
                    TextButton(
                        onClick = {
                            lote = animes.filter {
                                it.id in selecionados
                            }
                            fonteEscolhida = null
                        },
                    ) {
                        Text(
                            stringResource(
                                MR.strings.ink_migrar_selecionados,
                                selecionados.size.toString(),
                            ),
                        )
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = { fonteEscolhida = null }) {
                    Text(stringResource(MR.strings.ink_fechar))
                }
            },
        )
    }
    escolhido?.let { anime ->
""",
    """                    // INKVERSE pacote 264: botoes fixos
                    // embaixo da tela cheia.
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.End,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        TextButton(
                            onClick = { fonteEscolhida = null },
                        ) {
                            Text(
                                stringResource(
                                    MR.strings.ink_fechar,
                                ),
                            )
                        }
                        if (selecionados.isNotEmpty()) {
                            TextButton(
                                onClick = {
                                    lote = animes.filter {
                                        it.id in selecionados
                                    }
                                    fonteEscolhida = null
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_migrar_selecionados,
                                        selecionados.size
                                            .toString(),
                                    ),
                                )
                            }
                        }
                    }
                }
            }
        }
    }
    escolhido?.let { anime ->
""",
    "INKVERSE pacote 264: botoes fixos",
)

# 7. Doc, CHANGELOG e NOVIDADES com guarda, sem
# ancorar no topo mutavel (licao da correcao 253).
gravar("docs/architecture/INKVERSE-MIGRAR-TELA-CHEIA-264.md", DOC)
if "## INKVERSE pacote 264" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "A tela de migrar animes de uma fonte agora abre" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "Migrating anime from a source now opens full" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 264 aplicado.")
