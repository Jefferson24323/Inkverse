#!/usr/bin/env python3
# INKVERSE - auditoria 18: divisao Mangas | Animes em uma barra so.
# No aparelho, as abas Mangas/Animes da Biblioteca ficavam coladas
# na barra de status, sobrepostas ao relogio: a barra era desenhada
# fora da estrutura que respeita o topo da tela. Este pacote:
# - cria uma barra unica Mangas | Animes (pilula segmentada, a
#   selecionada no gradiente roxo/ciano), no padrao AniZen;
# - usa a mesma barra na Biblioteca, no Historico e no Navegar;
# - na Biblioteca e no Historico, a barra fica abaixo da barra de
#   status, com respiro, sem sobrepor relogio nem icones;
# - o lado Animes da Biblioteca/Historico ganha o titulo da tela,
#   igual ao lado Mangas ja tinha.
# A divisao continua existindo: manga e anime nao se misturam na
# mesma grade. Idempotente e de estado parcialmente aplicado.
import pathlib
import re
import sys

RAIZ = pathlib.Path.cwd()
ANIME = RAIZ / "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime"
BIBLIOTECA = ANIME / "AnimeBiblioteca.kt"
HISTORICO = ANIME / "AnimeHistorico.kt"
NAVEGAR = RAIZ / "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BrowseTab.kt"
DIVISAO = ANIME / "AnimeDivisaoMidia.kt"

DIVISAO_KT = '''package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp

// INKVERSE auditoria 18: barra unica Mangas | Animes, no padrao
// AniZen. A mesma barra aparece na Biblioteca, no Historico e no
// Navegar; a opcao selecionada fica no gradiente roxo/ciano.
@Composable
fun DivisaoMangasAnimes(
    midia: Int,
    onMudar: (Int) -> Unit,
    modifier: Modifier = Modifier,
) {
    Row(
        modifier = modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp)
            .clip(RoundedCornerShape(50))
            .background(MaterialTheme.colorScheme.surfaceContainerHigh)
            .padding(4.dp),
    ) {
        OpcaoDivisao(
            texto = "Mangás",
            selecionada = midia == 0,
            onClick = { onMudar(0) },
            modifier = Modifier.weight(1f),
        )
        OpcaoDivisao(
            texto = "Animes",
            selecionada = midia == 1,
            onClick = { onMudar(1) },
            modifier = Modifier.weight(1f),
        )
    }
}

@Composable
private fun OpcaoDivisao(
    texto: String,
    selecionada: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val fundo = if (selecionada) {
        Modifier.background(
            brush = Brush.horizontalGradient(
                listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
            ),
            shape = RoundedCornerShape(50),
        )
    } else {
        Modifier
    }
    Box(
        modifier = modifier
            .clip(RoundedCornerShape(50))
            .then(fundo)
            .clickable(onClick = onClick)
            .padding(vertical = 8.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text = texto,
            style = MaterialTheme.typography.titleSmall,
            fontWeight = if (selecionada) FontWeight.Bold else FontWeight.Normal,
            color = if (selecionada) {
                Color.White
            } else {
                MaterialTheme.colorScheme.onSurfaceVariant
            },
        )
    }
}
'''

BARRA_VELHA = """    Column(modifier = Modifier.fillMaxSize()) {
        PrimaryTabRow(selectedTabIndex = midia) {
            Tab(
                selected = midia == 0,
                onClick = { midia = 0 },
                text = { TabText(text = "Mangás") },
                unselectedContentColor = MaterialTheme.colorScheme.onSurface,
            )
            Tab(
                selected = midia == 1,
                onClick = { midia = 1 },
                text = { TabText(text = "Animes") },
                unselectedContentColor = MaterialTheme.colorScheme.onSurface,
            )
        }
"""

BARRA_NOVA = """    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
    ) {
        DivisaoMangasAnimes(midia = midia, onMudar = { midia = it })
"""

IMPORTS_VELHOS = [
    "import androidx.compose.material3.PrimaryTabRow\n",
    "import androidx.compose.material3.Tab\n",
    "import tachiyomi.presentation.core.components.material.TabText\n",
]


def ler(caminho):
    if not caminho.exists():
        print("ERRO: nao achei " + str(caminho))
        sys.exit(1)
    return caminho.read_text(encoding="utf-8")


def gravar(caminho, texto):
    caminho.write_text(texto, encoding="utf-8")


def trocar(texto, velho, novo, rotulo):
    if novo in texto:
        print(rotulo + ": ja aplicado")
        return texto
    if velho not in texto:
        print("AVISO: " + rotulo + " - trecho nao encontrado, pulando")
        return texto
    print(rotulo + ": aplicado")
    return texto.replace(velho, novo, 1)


def passo_divisao():
    if DIVISAO.exists() and "DivisaoMangasAnimes" in ler(DIVISAO):
        print("AnimeDivisaoMidia.kt: ja aplicado")
        return
    gravar(DIVISAO, DIVISAO_KT)
    print("AnimeDivisaoMidia.kt: criado")


def passo_tela(caminho, rotulo):
    texto = ler(caminho)
    texto = trocar(texto, BARRA_VELHA, BARRA_NOVA, rotulo + " barra unica")
    ancora = "import androidx.compose.foundation.layout.size\n"
    if ancora not in texto:
        ancora = "import androidx.compose.foundation.layout.padding\n"
    imp = "import androidx.compose.foundation.layout.statusBarsPadding\n"
    if imp not in texto and ancora in texto:
        texto = texto.replace(ancora, ancora + imp, 1)
        print(rotulo + " import statusBarsPadding: aplicado")
    for velho in IMPORTS_VELHOS:
        if velho in texto and "PrimaryTabRow(" not in texto.replace(velho, ""):
            if "TabText(" not in texto.replace(velho, ""):
                texto = texto.replace(velho, "", 1)
    gravar(caminho, texto)


def passo_biblioteca_titulo():
    texto = ler(BIBLIOTECA)
    velho = """    LazyVerticalGrid(
        columns = GridCells.Adaptive(minSize = 110.dp),"""
    novo = """    Column(modifier = Modifier.fillMaxSize()) {
        Text(
            text = "Biblioteca",
            style = MaterialTheme.typography.headlineSmall,
            fontWeight = FontWeight.Bold,
            modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
        )
        LazyVerticalGrid(
            columns = GridCells.Adaptive(minSize = 110.dp),"""
    if "text = \"Biblioteca\"" in texto:
        print("biblioteca titulo: ja aplicado")
        return
    if velho not in texto:
        print("AVISO: biblioteca titulo - trecho nao encontrado, pulando")
        return
    texto = texto.replace(velho, novo, 1)
    # Fecha a Column nova no fim da funcao da grade: o ultimo
    # fechamento da grade ganha um nivel a mais de indentacao nao;
    # so acrescenta o fechamento da Column antes do fim da funcao.
    marcador = "                navigator.push(AnimeDetailsRoute(anime.fonteId, anime.url))\n"
    trecho_fim = """            }
        }
    }
}

@Composable
private fun CapaAnimeBiblioteca"""
    trecho_novo = """            }
            }
        }
    }
}

@Composable
private fun CapaAnimeBiblioteca"""
    if marcador in texto and trecho_fim in texto:
        texto = texto.replace(trecho_fim, trecho_novo, 1)
        print("biblioteca titulo: aplicado")
    else:
        print("AVISO: biblioteca titulo - fim da grade nao encontrado")
    gravar(BIBLIOTECA, texto)


def passo_historico_titulo():
    texto = ler(HISTORICO)
    velho = """        erro?.let { mensagem ->"""
    novo = """        item(key = "titulo") {
            Text(
                text = "Histórico",
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(horizontal = 4.dp, vertical = 8.dp),
            )
        }
        erro?.let { mensagem ->"""
    texto = trocar(texto, velho, novo, "historico titulo")
    gravar(HISTORICO, texto)


def passo_navegar():
    texto = ler(NAVEGAR)
    velho = """        header = {
            PrimaryTabRow(selectedTabIndex = midia) {
                Tab(
                    selected = midia == 0,
                    onClick = { midia = 0 },
                    text = { TabText(text = "Mangás") },
                    unselectedContentColor = MaterialTheme.colorScheme.onSurface,
                )
                Tab(
                    selected = midia == 1,
                    onClick = { midia = 1 },
                    text = { TabText(text = "Animes") },
                    unselectedContentColor = MaterialTheme.colorScheme.onSurface,
                )
            }
        },"""
    novo = """        header = {
            DivisaoMangasAnimes(midia = midia, onMudar = { midia = it })
        },"""
    texto = trocar(texto, velho, novo, "navegar barra unica")
    ancora = "import eu.kanade.tachiyomi.ui.browse.anime.AnimeCatalogoState\n"
    imp = "import eu.kanade.tachiyomi.ui.browse.anime.DivisaoMangasAnimes\n"
    if imp not in texto and ancora in texto:
        texto = texto.replace(ancora, ancora + imp, 1)
        print("navegar import divisao: aplicado")
    for velho_imp in [
        "import androidx.compose.material3.MaterialTheme\n",
        "import androidx.compose.material3.PrimaryTabRow\n",
        "import androidx.compose.material3.Tab\n",
        "import tachiyomi.presentation.core.components.material.TabText\n",
    ]:
        resto = texto.replace(velho_imp, "")
        nome = velho_imp.rsplit(".", 1)[-1].strip()
        if velho_imp in texto and not re.search(r"\b" + nome + r"[.(]", resto):
            texto = resto
    gravar(NAVEGAR, texto)


def main():
    passo_divisao()
    passo_tela(BIBLIOTECA, "biblioteca")
    passo_biblioteca_titulo()
    passo_tela(HISTORICO, "historico")
    passo_historico_titulo()
    passo_navegar()
    print("Pacote auditoria 18 concluido.")


if __name__ == "__main__":
    main()
