#!/usr/bin/env python3
"""INKVERSE pacote 239 - preto absoluto em qualquer layout.

O Jefferson mandou print de Configuracoes -> Aparencia
em 2026-12-31 com "Modo noturno com preto absoluto"
ligado, layout Disney+ selecionado e tema Padrao, e
disse: "esse modo absoluto parece que nao ta pegando".
O fundo continuava azul-marinho escuro, nao preto.

Causa, conferida no main pos-238: o preto absoluto
(AMOLED) entra no esquema base do tema de cor
(BaseColorScheme), mas depois o TachiyomiTheme aplica
a paleta do layout por cima (pacotes 156/175) e o
aplicarLayout sobrescreve background, surface e os
containers com o fundo da paleta (Disney+ 0xFF040714).
So o layout INKVERSE, que nao tem paleta propria,
mostrava o preto de verdade.

O que muda:
- AppLayoutTokens.kt: aplicarLayout recebe
  pretoAbsoluto; ligado, fundo, superficie e containers
  baixos viram preto puro em qualquer layout, e o
  container da barra vira cinza quase preto neutro.
  Destaque, cartoes (surfaceVariant/cartaoAlto),
  texto e bordas continuam os da paleta, legiveis.
  Desligado, a paleta volta exatamente como era.
- TachiyomiTheme.kt: o interruptor e lido de forma
  reativa (collectAsState, igual ao layout), entao
  ligar/desligar muda na hora, sem reiniciar; o preto
  vale no tema escuro do sistema e nos layouts de
  streaming, que ja sao escuros mesmo com tema claro.
  No layout INKVERSE com tema claro, continua claro,
  como sempre foi.
- NOVIDADES anotado pt+en (mudanca visivel pra quem
  usa o preto absoluto).

Sem migracao, sem apagar dado, conta por ultimo.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

TEMA = (
    "app/src/main/java/eu/kanade/presentation/theme/"
    "TachiyomiTheme.kt"
)
TOKENS = (
    "app/src/main/java/eu/kanade/presentation/theme/"
    "AppLayoutTokens.kt"
)

APLICAR_ANTIGO = """// Aplica a paleta do layout sobre o esquema do tema de cor escolhido.
// O terciario continua sendo o do tema de cor (pacote 72) e o
// Kototoro mantem tambem o destaque dele; nos layouts de streaming o
// fundo e escuro como nos apps de referencia, mesmo com tema claro.
fun ColorScheme.aplicarLayout(layout: AppLayout): ColorScheme {
    val paleta = layout.paletaLayout ?: return this
    val manterDestaque = layout == AppLayout.KOTOTORO
    return copy(
        primary = if (manterDestaque) primary else paleta.destaque,
        onPrimary = if (manterDestaque) onPrimary else paleta.sobreDestaque,
        primaryContainer = paleta.cartaoAlto,
        onPrimaryContainer = paleta.texto,
        secondary = if (manterDestaque) secondary else paleta.secundaria,
        onSecondary = if (manterDestaque) onSecondary else paleta.fundo,
        secondaryContainer = paleta.cartaoAlto,
        onSecondaryContainer = paleta.texto,
        surfaceTint = paleta.destaque,
        background = paleta.fundo,
        onBackground = paleta.texto,
        surface = paleta.superficie,
        onSurface = paleta.texto,
        surfaceVariant = paleta.cartao,
        onSurfaceVariant = paleta.textoSuave,
        surfaceContainerLowest = paleta.fundo,
        surfaceContainerLow = paleta.superficie,
        surfaceContainer = paleta.cartao,
        surfaceContainerHigh = paleta.cartaoAlto,
        surfaceContainerHighest = paleta.cartaoAlto,
        outline = paleta.borda,
        outlineVariant = paleta.borda,
        inverseSurface = paleta.texto,
        inverseOnSurface = paleta.fundo,
        inversePrimary = paleta.destaque,
    )
}
"""

APLICAR_NOVO = """// Aplica a paleta do layout sobre o esquema do tema de cor escolhido.
// O terciario continua sendo o do tema de cor (pacote 72) e o
// Kototoro mantem tambem o destaque dele; nos layouts de streaming o
// fundo e escuro como nos apps de referencia, mesmo com tema claro.
// INKVERSE pacote 239: com o preto absoluto ligado, fundo,
// superficie e containers baixos sao preto puro em qualquer layout
// (antes a paleta sobrescrevia o AMOLED do tema base e o fundo
// continuava azul-marinho no Disney+). Destaque, cartoes, texto e
// bordas continuam os da paleta, legiveis sobre o preto.
fun ColorScheme.aplicarLayout(
    layout: AppLayout,
    pretoAbsoluto: Boolean = false,
): ColorScheme {
    val paleta = layout.paletaLayout
    if (paleta == null) {
        if (!pretoAbsoluto) return this
        return copy(
            background = Color.Black,
            onBackground = Color.White,
            surface = Color.Black,
            onSurface = Color.White,
            surfaceContainerLowest = Color.Black,
            surfaceContainerLow = Color.Black,
        )
    }
    val manterDestaque = layout == AppLayout.KOTOTORO
    val fundo = if (pretoAbsoluto) Color.Black else paleta.fundo
    val superficie = if (pretoAbsoluto) Color.Black else paleta.superficie
    val container = if (pretoAbsoluto) Color(0xFF0C0C0C) else paleta.cartao
    return copy(
        primary = if (manterDestaque) primary else paleta.destaque,
        onPrimary = if (manterDestaque) onPrimary else paleta.sobreDestaque,
        primaryContainer = paleta.cartaoAlto,
        onPrimaryContainer = paleta.texto,
        secondary = if (manterDestaque) secondary else paleta.secundaria,
        onSecondary = if (manterDestaque) onSecondary else fundo,
        secondaryContainer = paleta.cartaoAlto,
        onSecondaryContainer = paleta.texto,
        surfaceTint = paleta.destaque,
        background = fundo,
        onBackground = paleta.texto,
        surface = superficie,
        onSurface = paleta.texto,
        surfaceVariant = paleta.cartao,
        onSurfaceVariant = paleta.textoSuave,
        surfaceContainerLowest = fundo,
        surfaceContainerLow = superficie,
        surfaceContainer = container,
        surfaceContainerHigh = paleta.cartaoAlto,
        surfaceContainerHighest = paleta.cartaoAlto,
        outline = paleta.borda,
        outlineVariant = paleta.borda,
        inverseSurface = paleta.texto,
        inverseOnSurface = fundo,
        inversePrimary = paleta.destaque,
    )
}
"""

EDICOES = {
    TOKENS: [
        (APLICAR_ANTIGO, APLICAR_NOVO),
    ],
    TEMA: [
        (
            "import eu.kanade.domain.ui.model.AppTheme\n",
            "import eu.kanade.domain.ui.model.AppLayout\n"
            "import eu.kanade.domain.ui.model.AppTheme\n",
        ),
        (
            "    val appLayout by uiPreferences.appLayout.collectAsState()\n",
            "    val appLayout by uiPreferences.appLayout.collectAsState()\n"
            "    // INKVERSE pacote 239: preto absoluto reativo,\n"
            "    // igual ao layout; ligar/desligar muda na hora.\n"
            "    val pretoAbsolutoPref by uiPreferences\n"
            "        .themeDarkAmoled.collectAsState()\n"
            "    val sistemaEscuro = isSystemInDarkTheme()\n"
            "    val pretoAbsoluto = (amoled ?: pretoAbsolutoPref) &&\n"
            "        (sistemaEscuro || appLayout != AppLayout.INKVERSE)\n",
        ),
        (
            "        isAmoled = amoled ?: uiPreferences.themeDarkAmoled.get(),\n",
            "        isAmoled = amoled ?: pretoAbsolutoPref,\n",
        ),
        (
            "                val esquema = remember(appLayout, esquemaBase) {\n"
            "                    esquemaBase.aplicarLayout(appLayout)\n"
            "                }\n",
            "                val esquema = remember(\n"
            "                    appLayout,\n"
            "                    esquemaBase,\n"
            "                    pretoAbsoluto,\n"
            "                ) {\n"
            "                    esquemaBase.aplicarLayout(\n"
            "                        appLayout,\n"
            "                        pretoAbsoluto,\n"
            "                    )\n"
            "                }\n",
        ),
    ],
    "NOVIDADES.md": [
        (
            "## Português\n\n## English\n",
            "## Português\n\n"
            "- O modo noturno com preto absoluto agora "
            "funciona de verdade em qualquer layout do "
            "app: com ele ligado, o fundo das telas fica "
            "preto puro, mantendo as cores de destaque e "
            "os cartões. Ligar e desligar muda na hora.\n\n"
            "## English\n\n"
            "- Absolute-black night mode now truly works "
            "in every app layout: with it on, screen "
            "backgrounds are pure black while accent "
            "colors and cards stay. Toggling it applies "
            "right away.\n",
        ),
    ],
}

SECAO_CHANGELOG = """
## INKVERSE pacote 239

Preto absoluto em qualquer layout: o Jefferson mandou
print de Configuracoes -> Aparencia em 2026-12-31 com
o interruptor ligado, layout Disney+ e tema Padrao, e
disse que o modo absoluto parecia nao pegar - o fundo
continuava azul-marinho. Causa conferida no main
pos-238: o AMOLED entra no esquema base do tema de
cor, mas a paleta do layout (pacotes 156/175) era
aplicada depois e sobrescrevia background, surface e
containers com o fundo da paleta; so o layout
INKVERSE, sem paleta propria, mostrava preto de
verdade. O aplicarLayout agora recebe pretoAbsoluto:
ligado, fundo, superficie e containers baixos sao
preto puro em qualquer layout e o container da barra
vira cinza quase preto neutro, mantendo destaque,
cartoes, texto e bordas da paleta; desligado, volta
exatamente ao que era. O TachiyomiTheme le o
interruptor de forma reativa (collectAsState), entao
muda na hora sem reiniciar, valendo no tema escuro do
sistema e nos layouts de streaming (escuros mesmo com
tema claro); INKVERSE com tema claro continua claro.
NOVIDADES anotado pt+en. Sem migracao, sem apagar
dado, conta por ultimo.
"""


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 238" not in texto_changelog:
        print(
            "Pacote 239 aguardando: o pacote 238 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 238."
        )
        return 1

    arquivos = {}
    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            if novo in texto:
                continue
            if texto.count(antigo) != 1:
                print(
                    "Pacote 239 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    if "## INKVERSE pacote 239" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 239 aplicado: preto absoluto em qualquer "
        "layout, mudando na hora; conta por ultimo."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
