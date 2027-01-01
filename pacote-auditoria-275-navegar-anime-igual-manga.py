#!/usr/bin/env python3
# INKVERSE pacote 275: Navegar de anime igual
# ao print dele de 2027-01-01 (Fontes |
# Extensoes | Migrar, pesquisa de fonte salva
# com botao 18+ ao lado, secoes Ultima
# utilizada / Fixado / idioma, cartao com
# icone, nome, idioma + 18+, Recentes e
# alfinete) - regra dele: tudo que pega no
# manga pega no anime.
# Conferido no codigo: quase tudo ja existia
# (203 campo + 18+ + cartao, 250 aviso de
# desativadas, 263 pesquisa atravessando
# filtro, 266 estado ao voltar, 269 prazo).
# O que faltava e entra aqui:
# - busca duplicada no topo da aba Fontes de
#   anime (icone de pesquisa da barra mais o
#   campo da tela); no manga e no print so
#   ficam busca global e funil;
# - campo de pesquisa preenchido em pilula e
#   botao 18+ da mesma altura, igual ao print
#   (antes campo com contorno e chip baixo);
# - titulos de secao pelo idioma do aparelho
#   (antes "Ultima utilizada"/"Fixado" fixos
#   em portugues no codigo);
# - toque longo na fonte com Fixar/Desafixar
#   e Desativar/Ativar, igual ao manga;
# - no layout principal, cartao com borda
#   neon, Recentes em pilula, alfinete em
#   circulo e cartao Fontes Disponiveis com a
#   contagem, igual ao lado manga (185).
# A engrenagem da fonte (54) e o Feed (40)
# ficam: sao funcoes do anime sem equivalente
# no print, tirar seria perder funcao.
# Sobre o 274, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Navegar de anime igual ao manga
# (pacote 275)

Print anotado do Jefferson em 2027-01-01:
"E Pra ser assim a parte do anime" e "E Essa
parte e a pesquisa de fonte que ja tenho
salvo", sobre a tela Fontes | Extensoes |
Migrar com campo Pesquisar e botao 18+ ao
lado, secoes Ultima utilizada / Fixado /
Multiplos e cartao de fonte com icone, nome,
idioma + 18+, Recentes e alfinete.

## O que ja existia (nao refeito)

- Abas Fontes | Extensoes | Migrar dos dois
  lados, com divisao Mangas | Animes (62).
- Campo de pesquisar fontes salvas com botao
  18+ ao lado e cartao arredondado (203).
- Secoes Ultima utilizada, Fixado e por
  idioma, Recentes e alfinete (203).
- Aviso de fontes desativadas com Mostrar
  (250), pesquisa achando fonte desativada
  e 18+ (263), estado mantido ao voltar dos
  detalhes (266) e prazo na fonte (269).

## O que faltava e entrou

- A aba Fontes de anime tinha busca
  duplicada: icone de pesquisa na barra do
  topo mais o campo da tela. No manga e no
  print o topo so tem busca global e funil.
  O icone duplicado sai; o campo da tela
  continua sendo a pesquisa de fonte salva.
- Campo de pesquisa preenchido em pilula e
  botao 18+ da mesma altura do campo, igual
  ao print (antes campo com contorno e chip
  mais baixo que o campo).
- Titulos Ultima utilizada e Fixado pelo
  idioma do aparelho, reusando os textos do
  lado manga (antes fixos em portugues).
- Toque longo na fonte abre Fixar/Desafixar
  e Desativar/Ativar, igual ao manga; a
  desativacao usa a mesma lista do funil e
  do aviso com Mostrar.
- No layout principal, o cartao ganha a
  borda neon, Recentes em pilula e alfinete
  em circulo, e a lista abre com o cartao
  Fontes Disponiveis e a contagem real,
  igual ao lado manga.

A engrenagem de configuracoes da fonte e o
Feed de buscas salvas continuam: sao funcoes
do lado anime sem equivalente no print, e
tirar seria perder funcao.
"""

CHANGELOG = """
## INKVERSE pacote 275
- Navegar de anime igual ao print dele e ao
  lado manga: sem busca duplicada no topo da
  aba Fontes, campo de pesquisa de fonte
  salva em pilula com botao 18+ da mesma
  altura, titulos de secao pelo idioma,
  toque longo com Fixar/Desativar e, no
  layout principal, cartao neon com Recentes
  em pilula, alfinete em circulo e cartao
  Fontes Disponiveis com a contagem.
"""

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-CORRECAO-LEITURA-LOJA-274.md"
if not GATE.exists():
    print("Pacote 274 ainda nao aplicado; abortando sem escrever.")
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


FONTES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeFontesTab.kt"
)
BROWSE = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeBrowseTab.kt"
)

# 1) Sem busca duplicada no topo da aba Fontes.
trocar(
    BROWSE,
    """    return TabContent(
        titleRes = MR.strings.label_sources,
        searchEnabled = true,
        actions = listOf(
            // INKVERSE (auditoria 40): feed de buscas salvas""",
    """    return TabContent(
        titleRes = MR.strings.label_sources,
        // INKVERSE pacote 275: sem icone de pesquisa
        // na barra - a pesquisa de fonte salva e o
        // campo da tela, igual ao manga e ao print.
        actions = listOf(
            // INKVERSE (auditoria 40): feed de buscas salvas""",
    "sem icone de pesquisa",
)

# 2) Imports novos, na ordem da casa.
trocar(
    FONTES,
    "import androidx.compose.foundation.clickable\n",
    "import androidx.compose.foundation.BorderStroke\n"
    "import androidx.compose.foundation.background\n"
    "import androidx.compose.foundation.border\n"
    "import androidx.compose.foundation.clickable\n"
    "import androidx.compose.foundation.combinedClickable\n",
    "import androidx.compose.foundation.combinedClickable",
)
trocar(
    FONTES,
    "import androidx.compose.foundation.layout.fillMaxWidth\n",
    "import androidx.compose.foundation.layout.fillMaxWidth\n"
    "import androidx.compose.foundation.layout.height\n",
    "import androidx.compose.foundation.layout.height",
)
trocar(
    FONTES,
    "import androidx.compose.foundation.layout.padding\n",
    "import androidx.compose.foundation.layout.padding\n"
    "import androidx.compose.foundation.layout.size\n",
    "import androidx.compose.foundation.layout.size",
)
trocar(
    FONTES,
    "import androidx.compose.foundation.shape.RoundedCornerShape\n",
    "import androidx.compose.foundation.shape.CircleShape\n"
    "import androidx.compose.foundation.shape.RoundedCornerShape\n",
    "import androidx.compose.foundation.shape.CircleShape",
)
trocar(
    FONTES,
    "import androidx.compose.material3.CircularProgressIndicator\n",
    "import androidx.compose.material3.AlertDialog\n"
    "import androidx.compose.material3.CircularProgressIndicator\n",
    "import androidx.compose.material3.AlertDialog",
)
trocar(
    FONTES,
    "import androidx.compose.material3.FilterChip\n",
    "",
    "import androidx.compose.material3.TextField\n",
)
trocar(
    FONTES,
    "import androidx.compose.material3.OutlinedTextField\n",
    "",
    "import androidx.compose.material3.TextFieldDefaults",
)
trocar(
    FONTES,
    "import androidx.compose.material3.TextButton\n",
    "import androidx.compose.material3.TextButton\n"
    "import androidx.compose.material3.TextField\n"
    "import androidx.compose.material3.TextFieldDefaults\n",
    "import androidx.compose.material3.TextFieldDefaults",
)
trocar(
    FONTES,
    "import androidx.compose.runtime.LaunchedEffect\n",
    "import androidx.compose.runtime.LaunchedEffect\n"
    "import androidx.compose.runtime.getValue\n"
    "import androidx.compose.runtime.mutableStateOf\n",
    "import androidx.compose.runtime.mutableStateOf",
)
trocar(
    FONTES,
    "import androidx.compose.runtime.rememberCoroutineScope\n",
    "import androidx.compose.runtime.rememberCoroutineScope\n"
    "import androidx.compose.runtime.setValue\n",
    "import androidx.compose.runtime.setValue",
)
trocar(
    FONTES,
    "import androidx.compose.ui.Modifier\n",
    "import androidx.compose.ui.Modifier\n"
    "import androidx.compose.ui.draw.clip\n"
    "import androidx.compose.ui.graphics.Brush\n",
    "import androidx.compose.ui.graphics.Brush",
)
trocar(
    FONTES,
    "import androidx.lifecycle.compose.LifecycleEventEffect\n",
    "import androidx.lifecycle.compose.LifecycleEventEffect\n"
    "import eu.kanade.domain.ui.model.AppLayout\n"
    "import eu.kanade.presentation.theme.LocalAppLayout\n",
    "import eu.kanade.presentation.theme.LocalAppLayout",
)
trocar(
    FONTES,
    "import mihon.icons.materialsymbols.rounded.Keep\n",
    "import mihon.icons.materialsymbols.rounded.Keep\n"
    "import mihon.icons.materialsymbols.rounded.KeyboardArrowDown\n"
    "import mihon.icons.materialsymbols.rounded.RocketLaunch\n",
    "import mihon.icons.materialsymbols.rounded.RocketLaunch",
)

# 3) Estado do toque longo + dialogo de opcoes,
# igual ao manga (Fixar/Desafixar, Desativar).
trocar(
    FONTES,
    """    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
    }
    ObservarInstalacoesAnime(estado)
""",
    """    LaunchedEffect(Unit) {
        if (!estado.iniciou) estado.atualizar(context, escopo)
    }
    ObservarInstalacoesAnime(estado)

    // INKVERSE pacote 275: toque longo na fonte abre
    // as opcoes, igual ao lado manga.
    var fonteOpcoes by remember { mutableStateOf<FonteAnime?>(null) }
    fonteOpcoes?.let { fonte ->
        val fixadaOpcao = fonte.chaveFixada in estado.fixadas ||
            fonte.pacote in estado.fixadas
        val desativadaOpcao = fonte.chaveFixada in
            estado.fontesDesativadas
        AlertDialog(
            onDismissRequest = { fonteOpcoes = null },
            title = { Text(fonte.nome) },
            text = {
                Column {
                    Text(
                        text = stringResource(
                            if (fixadaOpcao) {
                                MR.strings.action_unpin
                            } else {
                                MR.strings.action_pin
                            },
                        ),
                        modifier = Modifier
                            .clickable {
                                estado.alternarFixada(
                                    context,
                                    fonte.chaveFixada,
                                )
                                fonteOpcoes = null
                            }
                            .fillMaxWidth()
                            .padding(vertical = 16.dp),
                    )
                    Text(
                        text = stringResource(
                            if (desativadaOpcao) {
                                MR.strings.ink_ativar
                            } else {
                                MR.strings.action_disable
                            },
                        ),
                        modifier = Modifier
                            .clickable {
                                estado.alternarFonteDesativada(
                                    context,
                                    fonte.chaveFixada,
                                )
                                fonteOpcoes = null
                            }
                            .fillMaxWidth()
                            .padding(vertical = 16.dp),
                    )
                }
            },
            confirmButton = {},
            dismissButton = {
                TextButton(onClick = { fonteOpcoes = null }) {
                    Text(stringResource(MR.strings.action_cancel))
                }
            },
        )
    }
""",
    "var fonteOpcoes by remember",
)

# 4) Campo em pilula + botao 18+ da mesma altura.
trocar(
    FONTES,
    """            OutlinedTextField(
                value = estado.buscaFontes.orEmpty(),
                onValueChange = { estado.buscaFontes = it },
                singleLine = true,
                placeholder = {
                    Text(
                        stringResource(
                            MR.strings.ink_pesquisar_reticencias,
                        ),
                    )
                },
                leadingIcon = {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Search,
                        contentDescription = null,
                    )
                },
                shape = RoundedCornerShape(50),
                modifier = Modifier.weight(1f),
            )
            Spacer(Modifier.width(8.dp))
            FilterChip(
                selected = estado.soAdultasFontes,
                onClick = {
                    estado.soAdultasFontes =
                        !estado.soAdultasFontes
                },
                label = { Text("18+") },
            )""",
    """            // INKVERSE pacote 275: campo preenchido em
            // pilula e botao 18+ da mesma altura, igual
            // ao print dele.
            TextField(
                value = estado.buscaFontes.orEmpty(),
                onValueChange = { estado.buscaFontes = it },
                singleLine = true,
                placeholder = {
                    Text(
                        stringResource(
                            MR.strings.ink_pesquisar_reticencias,
                        ),
                    )
                },
                leadingIcon = {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Search,
                        contentDescription = null,
                    )
                },
                shape = RoundedCornerShape(50),
                colors = TextFieldDefaults.colors(
                    focusedContainerColor = MaterialTheme
                        .colorScheme.surfaceContainerHigh,
                    unfocusedContainerColor = MaterialTheme
                        .colorScheme.surfaceContainerHigh,
                    focusedIndicatorColor = Color.Transparent,
                    unfocusedIndicatorColor = Color.Transparent,
                    disabledIndicatorColor = Color.Transparent,
                ),
                modifier = Modifier.weight(1f),
            )
            Spacer(Modifier.width(8.dp))
            Box(
                contentAlignment = Alignment.Center,
                modifier = Modifier
                    .height(56.dp)
                    .clip(RoundedCornerShape(16.dp))
                    .then(
                        if (estado.soAdultasFontes) {
                            Modifier.background(
                                brush = Brush.horizontalGradient(
                                    listOf(
                                        Color(0xFF7C3AED),
                                        Color(0xFF06B6D4),
                                    ),
                                ),
                            )
                        } else {
                            Modifier.border(
                                width = 1.dp,
                                color = MaterialTheme.colorScheme
                                    .outlineVariant,
                                shape = RoundedCornerShape(16.dp),
                            )
                        },
                    )
                    .clickable {
                        estado.soAdultasFontes =
                            !estado.soAdultasFontes
                    }
                    .padding(horizontal = 16.dp),
            ) {
                Text(
                    text = "18+",
                    style = MaterialTheme.typography.labelLarge,
                    fontWeight = FontWeight.Bold,
                    color = if (estado.soAdultasFontes) {
                        Color.White
                    } else {
                        MaterialTheme.colorScheme.onSurface
                    },
                )
            }""",
    "campo preenchido em",
)

# 5) Titulos de secao pelo idioma, textos do manga.
trocar(
    FONTES,
    'TituloSecao("Última utilizada")',
    "TituloSecao(stringResource(MR.strings.last_used_source))",
    "MR.strings.last_used_source",
)
trocar(
    FONTES,
    'item(key = "secao-fixadas") { TituloSecao("Fixado") }',
    "item(key = \"secao-fixadas\") {\n"
    "                            TituloSecao(\n"
    "                                stringResource(\n"
    "                                    MR.strings.pinned_sources,\n"
    "                                ),\n"
    "                            )\n"
    "                        }",
    "MR.strings.pinned_sources",
)

# 6) Cartao Fontes Disponiveis no layout principal,
# igual ao manga, abrindo a lista.
trocar(
    FONTES,
    """                ) {
                    if (ultimaUtilizada != null) {""",
    """                ) {
                    if (LocalAppLayout.current == AppLayout.INKVERSE) {
                        item(key = "fontes-disponiveis-anime") {
                            Surface(
                                shape = RoundedCornerShape(18.dp),
                                color = MaterialTheme.colorScheme
                                    .surfaceContainerLow,
                                border = BorderStroke(
                                    width = 1.dp,
                                    brush = Brush.horizontalGradient(
                                        listOf(
                                            Color(0xFF7C3AED),
                                            Color(0xFF06B6D4),
                                        ),
                                    ),
                                ),
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                    vertical = 4.dp,
                                ),
                            ) {
                                Row(
                                    verticalAlignment =
                                    Alignment.CenterVertically,
                                    modifier = Modifier.padding(14.dp),
                                ) {
                                    Icon(
                                        imageVector = MaterialSymbols
                                            .Rounded.RocketLaunch,
                                        contentDescription = null,
                                        tint = Color(0xFF06B6D4),
                                        modifier = Modifier.size(28.dp),
                                    )
                                    Spacer(Modifier.width(12.dp))
                                    Column(
                                        modifier = Modifier.weight(1f),
                                    ) {
                                        Text(
                                            text = stringResource(
                                                MR.strings
                                                    .ink_fontes_disponiveis,
                                            ),
                                            style = MaterialTheme
                                                .typography.titleMedium,
                                            fontWeight = FontWeight.Bold,
                                        )
                                        Text(
                                            text = stringResource(
                                                MR.strings
                                                    .ink_fontes_disponiveis_sub_anime,
                                            ),
                                            style = MaterialTheme
                                                .typography.bodySmall,
                                            color = MaterialTheme
                                                .colorScheme
                                                .onSurfaceVariant,
                                        )
                                    }
                                    Box(
                                        modifier = Modifier
                                            .clip(RoundedCornerShape(50))
                                            .background(
                                                brush = Brush
                                                    .horizontalGradient(
                                                        listOf(
                                                            Color(0xFF7C3AED),
                                                            Color(0xFF06B6D4),
                                                        ),
                                                    ),
                                            )
                                            .padding(
                                                horizontal = 12.dp,
                                                vertical = 4.dp,
                                            ),
                                    ) {
                                        Text(
                                            text = fontes.size.toString(),
                                            color = Color.White,
                                            fontWeight = FontWeight.Bold,
                                            style = MaterialTheme
                                                .typography.labelLarge,
                                        )
                                    }
                                }
                            }
                        }
                    }
                    if (ultimaUtilizada != null) {""",
    "fontes-disponiveis-anime",
)

# 7) Toque longo nas tres chamadas do cartao.
trocar(
    FONTES,
    """                                onRecentes = {
                                    abrirFonteRecentes(ultimaUtilizada)
                                },""",
    """                                onRecentes = {
                                    abrirFonteRecentes(ultimaUtilizada)
                                },
                                onLongClick = {
                                    fonteOpcoes = ultimaUtilizada
                                },""",
    "fonteOpcoes = ultimaUtilizada",
)
# As chamadas de fixadas e demais sao iguais;
# a marca e a contagem de 2.
texto = ler(FONTES)
faltam = 2 - texto.count("onLongClick = { fonteOpcoes = fonte }")
if faltam > 0:
    antigo = """                                onClick = { abrirFonte(fonte) },
                                onRecentes = { abrirFonteRecentes(fonte) },
                            )"""
    if texto.count(antigo) != faltam:
        print("Ancora das demais fontes nao confere")
        sys.exit(1)
    texto = texto.replace(
        antigo,
        """                                onClick = { abrirFonte(fonte) },
                                onRecentes = { abrirFonteRecentes(fonte) },
                                onLongClick = { fonteOpcoes = fonte },
                            )""",
        faltam,
    )
    gravar(FONTES, texto)

# 8) Cartao: toque longo, borda neon, Recentes em
# pilula e alfinete em circulo no layout principal.
trocar(
    FONTES,
    """internal fun ItemFonteAnime(
    fonte: FonteAnime,
    fixada: Boolean,
    onFixar: () -> Unit,
    onClick: () -> Unit = {},
    onRecentes: () -> Unit = {},
) {
    val navigator = LocalNavigator.current""",
    """internal fun ItemFonteAnime(
    fonte: FonteAnime,
    fixada: Boolean,
    onFixar: () -> Unit,
    onClick: () -> Unit = {},
    onRecentes: () -> Unit = {},
    onLongClick: () -> Unit = {},
) {
    val navigator = LocalNavigator.current
    val principal = LocalAppLayout.current == AppLayout.INKVERSE""",
    "onLongClick: () -> Unit = {},",
)
trocar(
    FONTES,
    """    Surface(
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 4.dp),
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .clickable(onClick = onClick)
                .padding(horizontal = 12.dp, vertical = 8.dp),""",
    """    Surface(
        shape = RoundedCornerShape(if (principal) 18.dp else 16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = if (principal) {
            BorderStroke(
                width = 1.dp,
                brush = Brush.horizontalGradient(
                    listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                ),
            )
        } else {
            null
        },
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 4.dp),
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .combinedClickable(
                    onClick = onClick,
                    onLongClick = onLongClick,
                )
                .padding(horizontal = 12.dp, vertical = 8.dp),""",
    ".combinedClickable(",
)
trocar(
    FONTES,
    """            if (fonte.erro == null && fonte.suportaRecentes) {
                TextButton(onClick = onRecentes) {
                    Text(
                        text = stringResource(MR.strings.ink_recentes),
                        color = MaterialTheme.colorScheme.primary,
                    )
                }
            }""",
    """            if (fonte.erro == null && fonte.suportaRecentes) {
                if (principal) {
                    Box(
                        modifier = Modifier
                            .clip(RoundedCornerShape(50))
                            .border(
                                width = 1.dp,
                                brush = Brush.horizontalGradient(
                                    listOf(
                                        Color(0xFF7C3AED),
                                        Color(0xFF06B6D4),
                                    ),
                                ),
                                shape = RoundedCornerShape(50),
                            )
                            .clickable(onClick = onRecentes)
                            .padding(
                                horizontal = 12.dp,
                                vertical = 6.dp,
                            ),
                    ) {
                        Row(
                            verticalAlignment =
                            Alignment.CenterVertically,
                        ) {
                            Text(
                                text = stringResource(
                                    MR.strings.ink_recentes,
                                ),
                                style = MaterialTheme
                                    .typography.labelLarge,
                                color = MaterialTheme
                                    .colorScheme.onSurface,
                            )
                            Icon(
                                imageVector = MaterialSymbols
                                    .Rounded.KeyboardArrowDown,
                                contentDescription = null,
                                modifier = Modifier.size(16.dp),
                                tint = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    }
                } else {
                    TextButton(onClick = onRecentes) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_recentes,
                            ),
                            color = MaterialTheme.colorScheme.primary,
                        )
                    }
                }
            }""",
    "Rounded.KeyboardArrowDown,",
)
trocar(
    FONTES,
    """            IconButton(onClick = onFixar) {
                Icon(
                    imageVector = if (fixada) {
                        MaterialSymbols.RoundedFilled.Keep
                    } else {
                        MaterialSymbols.Rounded.Keep
                    },
                    contentDescription = if (fixada) {
                        stringResource(MR.strings.ink_desafixar)
                    } else {
                        stringResource(MR.strings.ink_fixar)
                    },
                    tint = if (fixada) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            }""",
    """            if (principal) {
                Box(
                    modifier = Modifier
                        .padding(start = 8.dp)
                        .size(40.dp)
                        .clip(CircleShape)
                        .border(
                            width = 1.dp,
                            color = Color(0xFF7C3AED),
                            shape = CircleShape,
                        ),
                    contentAlignment = Alignment.Center,
                ) {
                    IconButton(onClick = onFixar) {
                        Icon(
                            imageVector = if (fixada) {
                                MaterialSymbols.RoundedFilled.Keep
                            } else {
                                MaterialSymbols.Rounded.Keep
                            },
                            contentDescription = if (fixada) {
                                stringResource(MR.strings.ink_desafixar)
                            } else {
                                stringResource(MR.strings.ink_fixar)
                            },
                            tint = if (fixada) {
                                MaterialTheme.colorScheme.primary
                            } else {
                                MaterialTheme.colorScheme
                                    .onSurfaceVariant
                            },
                        )
                    }
                }
            } else {
                IconButton(onClick = onFixar) {
                    Icon(
                        imageVector = if (fixada) {
                            MaterialSymbols.RoundedFilled.Keep
                        } else {
                            MaterialSymbols.Rounded.Keep
                        },
                        contentDescription = if (fixada) {
                            stringResource(MR.strings.ink_desafixar)
                        } else {
                            stringResource(MR.strings.ink_fixar)
                        },
                        tint = if (fixada) {
                            MaterialTheme.colorScheme.primary
                        } else {
                            MaterialTheme.colorScheme.onSurfaceVariant
                        },
                    )
                }
            }""",
    ".clip(CircleShape)",
)

# 9) Textos novos nos tres idiomas.
TEXTOS = {
    "i18n/src/commonMain/moko-resources/base/strings.xml": [
        ("ink_ativar", "Enable"),
        (
            "ink_fontes_disponiveis_sub_anime",
            "Explore your favorite anime sources",
        ),
    ],
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": [
        ("ink_ativar", "Ativar"),
        (
            "ink_fontes_disponiveis_sub_anime",
            "Explore suas fontes favoritas de animes",
        ),
    ],
    "i18n/src/commonMain/moko-resources/pt/strings.xml": [
        ("ink_ativar", "Ativar"),
        (
            "ink_fontes_disponiveis_sub_anime",
            "Explore as suas fontes favoritas de animes",
        ),
    ],
}
for caminho, textos in TEXTOS.items():
    texto = ler(caminho)
    for nome, valor in textos:
        if 'name="' + nome + '"' not in texto:
            if texto.count("</resources>") != 1:
                print("Fim de recursos nao unico em " + caminho)
                sys.exit(1)
            linha = (
                '    <string name="' + nome + '">' + valor
                + "</string>\n"
            )
            texto = texto.replace(
                "</resources>", linha + "</resources>", 1
            )
    gravar(caminho, texto)

# 10) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-NAVEGAR-ANIME-IGUAL-MANGA-275.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 275" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "Navegar de animes ficou igual" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- O Navegar de animes ficou igual ao de\n"
        "  mangas: pesquisa de fonte salva em\n"
        "  pilula com o botao 18+ do lado, sem\n"
        "  busca duplicada no topo, toque longo\n"
        "  na fonte pra fixar ou desativar e, no\n"
        "  visual principal, cartao com a\n"
        "  contagem das fontes.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Anime Browse now matches manga Browse:\n"
        "  saved-source search in a pill with the\n"
        "  18+ button beside it, no duplicated\n"
        "  search at the top, long-press a source\n"
        "  to pin or disable it and, in the main\n"
        "  look, a card with the source count.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 275 aplicado.")
