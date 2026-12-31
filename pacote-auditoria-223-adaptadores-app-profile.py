#!/usr/bin/env python3
"""INKVERSE pacote 223 - adaptadores em app (PROFILE).

Quarta secao da fila do pacote 215 (READ, DISCOVER,
PROFILE, WATCH, uma de cada vez no mesmo adaptador),
sem mudar tela nem rota visivel: destino PROFILE
resolve pela chave ("more") e TabEvent.More resolve
pelo adaptador, com testes. Conta/sincronizacao por
ultimo (decisao do Jefferson, 2026-12-31). Sem
migracao, sem apagar dado, sem mudanca visivel (sem
NOVIDADES). Nunca toca .github/workflows/. Exige o
pacote 222 aplicado; antes dele, aborta sem escrever.
Idempotente e convergente de estado parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

NOVOS = {'docs/architecture/APP-ADAPTERS-223.md': '# Adaptadores em app — pacote 223 (secao PROFILE)\n\nQuarta secao dos adaptadores em `app` (fila do pacote\n215: READ, DISCOVER, PROFILE, WATCH, uma de cada vez\nno mesmo adaptador), sem mudar tela nem rota visivel.\nConta/sincronizacao segue por ultimo, por decisao do\nJefferson em 2026-12-31 ("deixa a conta por ultimo",\npacote 221): nada de login, tabelas ou sincronizacao\nagora.\n\n## O que ja existia\n\n- HOME adaptada no pacote 215, READ no 221 e DISCOVER\n  no 222: `InkverseDestination.toTopLevelRoute()`\n  resolve HOME e READ/DISCOVER pela chave, devolvendo\n  `null` pras secoes nao adaptadas e chave\n  desconhecida.\n- PROFILE mapeia uma rota atual so (More), mas a\n  chave do destino continua dizendo qual: "more" pro\n  Mais; qualquer outra chave, `null`, no mesmo padrao\n  das secoes anteriores.\n\n## O que o 223 fez (secao PROFILE)\n\n- Adaptador: destino PROFILE com chave "more" resolve\n  pra `TopLevelRoute.More`; qualquer outra chave,\n  `null`. WATCH segue `null` ate a vez dela (sem aba\n  dedicada, ver inventario do pacote 214).\n- `TabEvent.More` no `HomeScreen` passou a resolver\n  pelo adaptador, com reserva pra rota atual e o\n  mesmo efeito de antes (abrir downloads quando\n  pedido): comportamento visivel identico.\n- Testes: destino PROFILE da chave "more", chave\n  desconhecida devolvendo `null` e a secao ainda nao\n  adaptada (WATCH) em `null`.\n\n## Proxima secao (uma de cada vez)\n\nWATCH (sem aba dedicada, ver inventario do pacote\n214). Conta/sincronizacao por ultimo, por decisao do\nproprietario; Etapas 3 e 4 bloqueadas atras dela.\n'}

EDICOES = {'app/src/main/java/eu/kanade/tachiyomi/ui/home/InkverseLegacySectionMapping.kt': [('/**\n * INKVERSE pacotes 215/221/222: adaptador destino ->\n * rota atual, uma secao de cada vez. HOME resolve pra\n * rota do Inicio. READ e DISCOVER cobrem duas rotas\n * atuais cada, entao a chave do destino diz qual:\n * "library"/"history" e "updates"/"browse". Secao\n * ainda nao adaptada (e chave desconhecida) devolve\n * null, pra quem chama manter a rota atual em vez de\n * adivinhar destino.\n */\ninternal fun InkverseDestination.toTopLevelRoute(): TopLevelRoute? = when {\n    section == InkverseSection.HOME -> TopLevelRoute.Inicio\n    section == InkverseSection.READ && key == "library" ->\n        TopLevelRoute.Library\n    section == InkverseSection.READ && key == "history" ->\n        TopLevelRoute.History\n    section == InkverseSection.DISCOVER && key == "updates" ->\n        TopLevelRoute.Updates\n    section == InkverseSection.DISCOVER && key == "browse" ->\n        TopLevelRoute.Browse\n    else -> null\n}\n', '/**\n * INKVERSE pacotes 215/221/222/223: adaptador destino\n * -> rota atual, uma secao de cada vez. HOME resolve\n * pra rota do Inicio. READ e DISCOVER cobrem duas\n * rotas atuais cada e PROFILE cobre o Mais, entao a\n * chave do destino diz qual: "library"/"history",\n * "updates"/"browse" e "more". Secao ainda nao\n * adaptada (e chave desconhecida) devolve null, pra\n * quem chama manter a rota atual em vez de adivinhar\n * destino.\n */\ninternal fun InkverseDestination.toTopLevelRoute(): TopLevelRoute? = when {\n    section == InkverseSection.HOME -> TopLevelRoute.Inicio\n    section == InkverseSection.READ && key == "library" ->\n        TopLevelRoute.Library\n    section == InkverseSection.READ && key == "history" ->\n        TopLevelRoute.History\n    section == InkverseSection.DISCOVER && key == "updates" ->\n        TopLevelRoute.Updates\n    section == InkverseSection.DISCOVER && key == "browse" ->\n        TopLevelRoute.Browse\n    section == InkverseSection.PROFILE && key == "more" ->\n        TopLevelRoute.More\n    else -> null\n}\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt': [('            is TabEvent.More -> TopLevelRoute.More\n', '            // INKVERSE pacote 223: Mais resolve pelo\n            // adaptador da secao PROFILE, sem mudar a rota.\n            is TabEvent.More -> InkverseDestination(\n                section = InkverseSection.PROFILE,\n                key = "more",\n            ).toTopLevelRoute() ?: TopLevelRoute.More\n')], 'app/src/test/java/eu/kanade/tachiyomi/ui/home/InkverseLegacySectionMappingTest.kt': [('    @Test\n    fun `sections not adapted yet resolve to null`() {\n        InkverseDestination(InkverseSection.WATCH, "catalogue")\n            .toTopLevelRoute() shouldBe null\n        InkverseDestination(InkverseSection.PROFILE, "more")\n            .toTopLevelRoute() shouldBe null\n    }\n}\n', '    @Test\n    fun `profile destination resolves by key`() {\n        InkverseDestination(InkverseSection.PROFILE, "more")\n            .toTopLevelRoute() shouldBe TopLevelRoute.More\n        InkverseDestination(InkverseSection.PROFILE, "unknown")\n            .toTopLevelRoute() shouldBe null\n    }\n\n    @Test\n    fun `sections not adapted yet resolve to null`() {\n        InkverseDestination(InkverseSection.WATCH, "catalogue")\n            .toTopLevelRoute() shouldBe null\n    }\n}\n')]}

SECAO_CHANGELOG = '\n## INKVERSE pacote 223 — adaptadores em app (PROFILE)\n\nQuarta secao dos adaptadores em `app` (fila do pacote\n215), sem mudar tela nem rota visivel: destino PROFILE\nresolve pela chave ("more" pro Mais, chave desconhecida\ndevolve null) e `TabEvent.More` passou a resolver pelo\nadaptador, com o mesmo efeito de antes (abrir downloads\nquando pedido) e testes. Conta/sincronizacao segue por\nultimo, por decisao do Jefferson em 2026-12-31 — nada de\nlogin, tabelas ou sincronizacao agora. Doc em\n`docs/architecture/APP-ADAPTERS-223.md`. Sem migracao,\nsem apagar dado, sem mudanca visivel pra quem instala\n(sem NOVIDADES).\n'

def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 222" not in texto_changelog:
        print(
            "Pacote 223 aguardando: o pacote 222 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 222."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 223 abortado: arquivo novo ja "
                    "existe diferente: " + caminho
                )
                return 1
            continue
        arquivos[caminho] = conteudo

    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            if novo in texto:
                continue
            if texto.count(antigo) != 1:
                print(
                    "Pacote 223 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    if "## INKVERSE pacote 223" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 223 aplicado: adaptador da secao PROFILE; "
        "conta por ultimo."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
