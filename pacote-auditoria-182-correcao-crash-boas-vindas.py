#!/usr/bin/env python3
# INKVERSE pacote 182 - correcao do crash ao abrir a
# tela de boas-vindas (crash log de 2026-12-30 20:19,
# versao 6.1.1, IllegalStateException "Vertically
# scrollable component was measured with an infinity
# maximum height constraints").
# Causa, pela pilha e pelo codigo: o InfoScreen que
# envolve o fluxo de configuracao ja e uma Column com
# verticalScroll; dentro dela, o OnboardingScreen poe
# um AnimatedContent com as etapas, e a etapa de
# boas-vindas do pacote 166 (WelcomeStep) tinha o
# proprio verticalScroll. Rolagem vertical dentro de
# rolagem vertical recebe altura infinita e derruba o
# app ao medir. As outras etapas nao tem rolagem
# propria, por isso so as boas-vindas quebravam.
# Correcao na raiz, sem mudar o visual: tirar a
# rolagem propria do WelcomeStep; quem rola e a tela
# de fora, igual as outras etapas. Varredura nas
# telas novas (Inicio/layouts do 175, historico e
# busca unicos, retrospectiva, anime) nao achou outra
# rolagem vertical aninhada sem altura limitada: as
# fileiras do Inicio sao LazyRow (horizontal) e os
# verticalScroll restantes sao telas/dialogos com
# altura propria.
# Construido sobre o main com 11-181 (180 e 181 ja
# aplicados, Montar automatico ja gerou a 6.1.1).
# Sem desfazer nada. Pacote nao altera
# .github/workflows/. Idempotente e de estado
# parcial: confere tudo antes de escrever; ancora
# repetida ou arquivo diferente aborta sem escrever.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

BOAS_VINDAS = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "onboarding/WelcomeStep.kt"
)

SECAO = (
    "\n## INKVERSE pacote 182 — correção do crash das boas-vindas\n"
    "\n"
    "- Crash ao abrir a tela de boas-vindas na 6.1.1\n"
    "  (`IllegalStateException`: componente rolável\n"
    "  vertical medido com altura infinita). O\n"
    "  `InfoScreen` que envolve o fluxo já rola a tela\n"
    "  e a etapa de boas-vindas do pacote 166 tinha o\n"
    "  próprio `verticalScroll` dentro do\n"
    "  `AnimatedContent` — rolagem dentro de rolagem.\n"
    "- Correção sem mudar o visual: o `WelcomeStep`\n"
    "  perde a rolagem própria e quem rola é a tela de\n"
    "  fora, igual às outras etapas do fluxo.\n"
)

BULLET_PT = (
    "- Corrigido o fechamento do app ao abrir a tela\n"
    "  de boas-vindas."
)
BULLET_EN = (
    "- Fixed the app closing when opening the welcome\n"
    "  screen."
)

EDITS = {
    BOAS_VINDAS: [
        (
            "import androidx.compose.foundation.rememberScrollState\n"
            "import androidx.compose.foundation.shape.RoundedCornerShape\n"
            "import androidx.compose.foundation.verticalScroll\n",
            "import androidx.compose.foundation.shape.RoundedCornerShape\n",
        ),
        (
            "        Column(\n"
            "            modifier = Modifier\n"
            "                .verticalScroll(rememberScrollState())\n"
            "                .padding(16.dp),\n",
            "        // Sem verticalScroll proprio: o InfoScreen que\n"
            "        // envolve o fluxo ja rola a tela; rolagem dentro\n"
            "        // de rolagem derrubava o app ao abrir as\n"
            "        // boas-vindas (crash da 6.1.1, 2026-12-30).\n"
            "        Column(\n"
            "            modifier = Modifier.padding(16.dp),\n",
        ),
    ],
}


def main() -> int:
    changelog = ROOT / "CHANGELOG.md"
    novidades = ROOT / "NOVIDADES.md"
    for caminho in (changelog, novidades):
        if not caminho.exists():
            print(f"{caminho.name} nao encontrado; abortando sem escrever.")
            return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 181" not in texto_changelog:
        print("Pacote 181 ainda nao aplicado; abortando sem escrever.")
        return 1
    texto_novidades = novidades.read_text(encoding="utf-8")
    if "## English" not in texto_novidades:
        print("NOVIDADES.md sem a secao English; abortando sem escrever.")
        return 1

    # Conferir tudo antes de escrever qualquer coisa.
    planos = {}
    for rel, edicoes in EDITS.items():
        caminho = ROOT / rel
        if not caminho.exists():
            print(f"{rel} nao encontrado; abortando sem escrever.")
            return 1
        texto = caminho.read_text(encoding="utf-8")
        novo = texto
        for antigo, substituicao in edicoes:
            if antigo not in novo and substituicao in novo:
                continue
            if novo.count(antigo) != 1:
                print(f"Ancora nao unica em {rel}; abortando sem escrever.")
                return 1
            novo = novo.replace(antigo, substituicao)
        planos[rel] = novo

    for rel, novo in planos.items():
        (ROOT / rel).write_text(novo, encoding="utf-8")
        print(f"{rel}: ok")

    if BULLET_PT not in texto_novidades:
        texto_novidades = texto_novidades.replace(
            "\n## English", "\n" + BULLET_PT + "\n\n## English", 1
        )
    if BULLET_EN not in texto_novidades:
        texto_novidades = texto_novidades.rstrip("\n") + "\n" + BULLET_EN + "\n"
    texto_novidades = texto_novidades.replace(
        "<!-- ate-pacote: 181 -->", "<!-- ate-pacote: 182 -->", 1
    )
    novidades.write_text(texto_novidades, encoding="utf-8")
    print("NOVIDADES.md: ok")

    if "pacote 182" not in texto_changelog:
        with changelog.open("a", encoding="utf-8") as arquivo:
            arquivo.write(SECAO)
        print("CHANGELOG.md: secao do pacote 182 adicionada")
    else:
        print("CHANGELOG.md: secao do pacote 182 ja aplicada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
