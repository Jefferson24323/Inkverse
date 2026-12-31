#!/usr/bin/env python3
# INKVERSE pacote 186 - cabecalho sem lema. O Jefferson
# disse que nao quer o lema "LER - ASSISTIR - DESCOBRIR"
# do pacote 185: removido do Inicio e as variantes do
# mesmo estilo nas outras telas ("Navegar - Descobrir -
# Ler" no Navegar e "Sua jornada, do seu jeito!" na tela
# Mais). Fica so o nome INKVERSE no cabecalho, resto do
# visual neon intacto, so no layout principal. Strings
# dos tres lemas removidas dos tres idiomas. Exige o
# pacote 185 aplicado (antes dele aborta sem escrever;
# subindo junto, a rodada roda o 185 primeiro). Rodar de
# novo nao duplica. Arquivo diferente do esperado aborta
# sem escrever nada. Nao altera .github/workflows/.
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

EDICOES = [
 [
  "CHANGELOG.md",
  "- Textos novos como recurso de idioma em inglês,\n  português e pt-BR. Dados reais, nada inventado.\n",
  "- Textos novos como recurso de idioma em inglês,\n  português e pt-BR. Dados reais, nada inventado.\n\n## INKVERSE pacote 186 — cabeçalho sem lema\n\n- O Jefferson disse que não quer o lema\n  \"LER • ASSISTIR • DESCOBRIR\" do pacote 185.\n  Removido do cabeçalho do Início e as variantes do\n  mesmo estilo nas outras telas: \"Navegar • Descobrir\n  • Ler\" no Navegar e \"Sua jornada, do seu jeito!\"\n  na tela Mais. Fica só o nome INKVERSE no cabeçalho,\n  resto do visual neon intacto, só no layout\n  principal; os outros layouts continuam como estavam.\n- Strings dos três lemas removidas dos recursos de\n  idioma (inglês, português e pt-BR), sem referência\n  quebrada. Sem migração.\n"
 ],
 [
  "NOVIDADES.md",
  "Mais com logo, lema e itens em cartões.\n",
  "Mais com logo e itens em cartões.\n- Cabeçalho só com o nome INKVERSE, sem lema.\n"
 ],
 [
  "NOVIDADES.md",
  "More with logo, motto and items in cards.\n",
  "More with logo and items in cards.\n- Header with just the INKVERSE name, no motto.\n"
 ],
 [
  "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt",
  "                            Spacer(Modifier.width(10.dp))\n                            Column {\n                                Text(\n                                    text = \"INKVERSE\",\n                                    style = MaterialTheme\n                                        .typography.titleLarge,\n                                    fontWeight = FontWeight.Bold,\n                                    fontStyle = FontStyle.Italic,\n                                )\n                                if (layout == AppLayout.INKVERSE) {\n                                    Text(\n                                        text = stringResource(\n                                            MR.strings\n                                                .ink_ler_assistir_descobrir,\n                                        ),\n                                        style = MaterialTheme\n                                            .typography.labelSmall,\n                                        color = MaterialTheme\n                                            .colorScheme.primary,\n                                        fontWeight = FontWeight.Bold,\n                                    )\n                                }\n                            }\n",
  "                            Spacer(Modifier.width(10.dp))\n                            // INKVERSE pacote 186: cabecalho\n                            // so com o nome, sem lema.\n                            Text(\n                                text = \"INKVERSE\",\n                                style = MaterialTheme\n                                    .typography.titleLarge,\n                                fontWeight = FontWeight.Bold,\n                                fontStyle = FontStyle.Italic,\n                            )\n"
 ],
 [
  "app/src/main/java/eu/kanade/presentation/components/TabbedScreen.kt",
  "            // INKVERSE pacote 185 (v53): cabecalho do\n            // Navegar com identidade e lema no layout\n            // principal, igual ao conceito.\n            val principal = LocalAppLayout.current == AppLayout.INKVERSE\n            SearchToolbar(\n                titleContent = {\n                    if (principal) {\n                        AppBarTitle(\n                            title = \"INKVERSE\",\n                            subtitle = stringResource(\n                                MR.strings.ink_navegar_descobrir_ler,\n                            ),\n                        )\n                    } else {\n",
  "            // INKVERSE pacote 185 (v53): cabecalho do\n            // Navegar com identidade no layout principal.\n            // Pacote 186: so o nome, sem lema.\n            val principal = LocalAppLayout.current == AppLayout.INKVERSE\n            SearchToolbar(\n                titleContent = {\n                    if (principal) {\n                        AppBarTitle(title = \"INKVERSE\")\n                    } else {\n"
 ],
 [
  "app/src/main/java/eu/kanade/presentation/more/LogoHeader.kt",
  "import eu.kanade.presentation.theme.LocalAppLayout\nimport eu.kanade.tachiyomi.R\nimport tachiyomi.i18n.MR\nimport tachiyomi.presentation.core.i18n.stringResource\n\n@Composable\n",
  "import eu.kanade.presentation.theme.LocalAppLayout\nimport eu.kanade.tachiyomi.R\n\n@Composable\n"
 ],
 [
  "app/src/main/java/eu/kanade/presentation/more/LogoHeader.kt",
  "        // INKVERSE pacote 185 (v53): logo ao lado do nome\n        // com o lema, igual ao conceito da tela Mais.\n",
  "        // INKVERSE pacote 185 (v53): logo ao lado do nome\n        // na tela Mais. Pacote 186: so o nome, sem lema.\n"
 ],
 [
  "app/src/main/java/eu/kanade/presentation/more/LogoHeader.kt",
  "            Spacer(Modifier.width(16.dp))\n            Column {\n                Text(\n                    text = \"INKVERSE\",\n                    style = MaterialTheme.typography.headlineMedium,\n                    fontWeight = FontWeight.Bold,\n                    fontStyle = FontStyle.Italic,\n                )\n                Text(\n                    text = stringResource(MR.strings.ink_sua_jornada),\n                    style = MaterialTheme.typography.bodyMedium,\n                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                )\n            }\n",
  "            Spacer(Modifier.width(16.dp))\n            Text(\n                text = \"INKVERSE\",\n                style = MaterialTheme.typography.headlineMedium,\n                fontWeight = FontWeight.Bold,\n                fontStyle = FontStyle.Italic,\n            )\n"
 ],
 [
  "i18n/src/commonMain/moko-resources/base/strings.xml",
  "    <string name=\"ink_ler_assistir_descobrir\">READ • WATCH • DISCOVER</string>\n",
  ""
 ],
 [
  "i18n/src/commonMain/moko-resources/base/strings.xml",
  "    <string name=\"ink_sua_jornada\">Your journey, your way!</string>\n",
  ""
 ],
 [
  "i18n/src/commonMain/moko-resources/base/strings.xml",
  "    <string name=\"ink_navegar_descobrir_ler\">Browse • Discover • Read</string>\n",
  ""
 ],
 [
  "i18n/src/commonMain/moko-resources/pt/strings.xml",
  "    <string name=\"ink_ler_assistir_descobrir\">LER • ASSISTIR • DESCOBRIR</string>\n",
  ""
 ],
 [
  "i18n/src/commonMain/moko-resources/pt/strings.xml",
  "    <string name=\"ink_sua_jornada\">Sua jornada, do seu jeito!</string>\n",
  ""
 ],
 [
  "i18n/src/commonMain/moko-resources/pt/strings.xml",
  "    <string name=\"ink_navegar_descobrir_ler\">Navegar • Descobrir • Ler</string>\n",
  ""
 ],
 [
  "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
  "    <string name=\"ink_ler_assistir_descobrir\">LER • ASSISTIR • DESCOBRIR</string>\n",
  ""
 ],
 [
  "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
  "    <string name=\"ink_sua_jornada\">Sua jornada, do seu jeito!</string>\n",
  ""
 ],
 [
  "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
  "    <string name=\"ink_navegar_descobrir_ler\">Navegar • Descobrir • Ler</string>\n",
  ""
 ]
]

def main():
    changelog = RAIZ / "CHANGELOG.md"
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "## INKVERSE pacote 185" not in texto_changelog:
        print("Pacote 185 ainda nao aplicado; nada foi escrito.")
        return 1

    # Confere tudo antes de escrever qualquer arquivo.
    # Edicao de remocao (novo vazio) ja aplicada e a linha
    # ausente: como o 185 e exigido, ela existia antes.
    conteudos = {}
    for caminho, antigo, novo in EDICOES:
        if caminho not in conteudos:
            conteudos[caminho] = (RAIZ / caminho).read_text(
                encoding="utf-8"
            )
        atual = conteudos[caminho]
        if novo and novo in atual:
            continue
        if not novo and antigo not in atual:
            continue
        if atual.count(antigo) != 1:
            print("Trecho nao encontrado uma unica vez em " + caminho)
            print("Nada foi escrito.")
            return 1

    for caminho, antigo, novo in EDICOES:
        atual = conteudos[caminho]
        if novo and novo in atual:
            continue
        if not novo and antigo not in atual:
            continue
        conteudos[caminho] = atual.replace(antigo, novo, 1)

    # Nenhum lema pode sobrar nos arquivos mexidos.
    for caminho, texto in conteudos.items():
        for lema in (
            "ink_ler_assistir_descobrir",
            "ink_navegar_descobrir_ler",
            "ink_sua_jornada",
        ):
            if lema in texto and caminho != "CHANGELOG.md":
                print("Lema ainda presente em " + caminho)
                print("Nada foi escrito.")
                return 1

    for caminho, texto in conteudos.items():
        (RAIZ / caminho).write_text(texto, encoding="utf-8")

    print("Pacote 186 aplicado: cabecalho sem lema.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
