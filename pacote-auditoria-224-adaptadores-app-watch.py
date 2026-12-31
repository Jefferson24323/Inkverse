#!/usr/bin/env python3
"""INKVERSE pacote 224 - adaptadores em app (WATCH).

Ultima secao da fila do pacote 215 (READ, DISCOVER,
PROFILE, WATCH, uma de cada vez no mesmo adaptador),
sem mudar tela nem rota visivel e sem criar aba WATCH
dedicada (inventario do pacote 214): destino WATCH
resolve pela chave pras rotas atuais que ja hospedam
o anime e a Biblioteca de Animes resolve pelo
adaptador, com testes. Conta/sincronizacao por ultimo
(decisao do Jefferson, 2026-12-31). Sem migracao, sem
apagar dado, sem mudanca visivel (sem NOVIDADES).
Nunca toca .github/workflows/. Exige o pacote 223
aplicado; antes dele, aborta sem escrever.
Idempotente e convergente de estado parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

NOVOS = {'docs/architecture/APP-ADAPTERS-224.md': '# Adaptadores em app — pacote 224 (secao WATCH)\n\nUltima secao dos adaptadores em `app` (fila do pacote\n215: READ, DISCOVER, PROFILE, WATCH, uma de cada vez\nno mesmo adaptador), sem mudar tela nem rota visivel e\nsem criar aba WATCH dedicada. Conta/sincronizacao\nsegue por ultimo, por decisao do Jefferson em\n2026-12-31 ("deixa a conta por ultimo", pacote 221):\nnada de login, tabelas ou sincronizacao agora.\n\n## O que ja existia\n\n- HOME (215), READ (221), DISCOVER (222) e PROFILE\n  (223) adaptadas: `InkverseDestination\n  .toTopLevelRoute()` resolve essas secoes pela chave\n  e devolvia `null` pra WATCH.\n- Inventario do pacote 214: o anime ja entra por\n  todas as telas principais com a divisao\n  Mangas | Animes; aba WATCH dedicada duplicaria\n  Biblioteca/Historico/Navegar de animes. Recomendacao\n  registrada: nao criar a aba agora.\n- Contrato `WatchRoute` (Discover/Library/Details/\n  Player) em `:feature:watch`, sem UI propria.\n\n## O que o 224 fez (secao WATCH)\n\n- Adaptador: destino WATCH resolve pela chave pras\n  rotas atuais que ja hospedam o anime:\n  "discover" pro Navegar, "library" pra Biblioteca,\n  "history" pro Historico e "updates" pras\n  Atualizacoes. Qualquer outra chave, `null` — em\n  especial detalhes e player, que nao sao aba e nao\n  se adivinham a partir de uma rota de topo; quem\n  chama mantem a rota atual, no mesmo padrao das\n  secoes anteriores. Nenhuma aba nova foi criada e a\n  divisao Mangas | Animes fica como esta: a rota de\n  topo so diz a tela, o lado anime continua sendo\n  escolhido pelo fluxo existente.\n- `TabEvent.Library` com `anime = true` no\n  `HomeScreen` passou a resolver pelo adaptador da\n  secao WATCH (chave "library"), com reserva pra rota\n  atual e os mesmos efeitos de antes (busca na\n  biblioteca e mostrar animes): comportamento\n  visivel identico. Sem `anime`, segue pela secao\n  READ como antes.\n- Testes: destinos WATCH das quatro chaves e chave\n  desconhecida/detalhes devolvendo `null`. Nao resta\n  secao sem adaptador: o teste das secoes nao\n  adaptadas saiu, substituido pelo da WATCH.\n\n## Fila encerrada\n\nCom o 224 fecham as cinco secoes do adaptador\n(HOME, READ, DISCOVER, PROFILE, WATCH). Conta/\nsincronizacao por ultimo, por decisao do\nproprietario; Etapas 3 e 4 bloqueadas atras dela.\nSe um dia ele quiser a aba WATCH dedicada, o\nadaptador ja resolve os destinos e as telas de anime\nnao precisam mudar de lugar.\n'}

EDICOES = {'app/src/main/java/eu/kanade/tachiyomi/ui/home/InkverseLegacySectionMapping.kt': [('/**\n * Transitional mapping between the current Mihon-derived tabs and INKVERSE areas.\n * WATCH remains reachable through the existing anime flows until its dedicated tab\n * is integrated; it is intentionally not inferred from the generic Browse tab.\n */', '/**\n * Transitional mapping between the current Mihon-derived tabs and INKVERSE areas.\n * WATCH has no dedicated tab by design (package 214 inventory): anime lives in\n * the Mangas | Animes split of these tabs, so no tab maps to WATCH here.\n */'), ('/**\n * INKVERSE pacotes 215/221/222/223: adaptador destino\n * -> rota atual, uma secao de cada vez. HOME resolve\n * pra rota do Inicio. READ e DISCOVER cobrem duas\n * rotas atuais cada e PROFILE cobre o Mais, entao a\n * chave do destino diz qual: "library"/"history",\n * "updates"/"browse" e "more". Secao ainda nao\n * adaptada (e chave desconhecida) devolve null, pra\n * quem chama manter a rota atual em vez de adivinhar\n * destino.\n */', '/**\n * INKVERSE pacotes 215/221/222/223/224: adaptador\n * destino -> rota atual, uma secao de cada vez. HOME\n * resolve pra rota do Inicio. READ e DISCOVER cobrem\n * duas rotas atuais cada e PROFILE cobre o Mais,\n * entao a chave do destino diz qual:\n * "library"/"history", "updates"/"browse" e "more".\n * WATCH nao tem aba dedicada (inventario do pacote\n * 214): resolve pras rotas atuais que ja hospedam o\n * anime ("discover"/"library"/"history"/"updates"),\n * e o lado anime segue escolhido pelo fluxo\n * existente. Chave desconhecida devolve null, pra\n * quem chama manter a rota atual em vez de adivinhar\n * destino.\n */'), ('    section == InkverseSection.PROFILE && key == "more" ->\n        TopLevelRoute.More\n    else -> null\n}', '    section == InkverseSection.PROFILE && key == "more" ->\n        TopLevelRoute.More\n    section == InkverseSection.WATCH && key == "discover" ->\n        TopLevelRoute.Browse\n    section == InkverseSection.WATCH && key == "library" ->\n        TopLevelRoute.Library\n    section == InkverseSection.WATCH && key == "history" ->\n        TopLevelRoute.History\n    section == InkverseSection.WATCH && key == "updates" ->\n        TopLevelRoute.Updates\n    else -> null\n}')], 'app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt': [('                // INKVERSE pacote 221: Biblioteca resolve pelo\n                // adaptador da secao READ, sem mudar a rota.\n                InkverseDestination(\n                    section = InkverseSection.READ,\n                    key = "library",\n                ).toTopLevelRoute() ?: TopLevelRoute.Library', '                // INKVERSE pacotes 221/224: Biblioteca resolve\n                // pelo adaptador (READ, ou WATCH quando o pedido\n                // e a Biblioteca de Animes), sem mudar a rota.\n                InkverseDestination(\n                    section = if (it.anime) {\n                        InkverseSection.WATCH\n                    } else {\n                        InkverseSection.READ\n                    },\n                    key = "library",\n                ).toTopLevelRoute() ?: TopLevelRoute.Library')], 'app/src/test/java/eu/kanade/tachiyomi/ui/home/InkverseLegacySectionMappingTest.kt': [('    @Test\n    fun `sections not adapted yet resolve to null`() {\n        InkverseDestination(InkverseSection.WATCH, "catalogue")\n            .toTopLevelRoute() shouldBe null\n    }\n}', '    @Test\n    fun `watch destinations resolve to anime host routes`() {\n        InkverseDestination(InkverseSection.WATCH, "discover")\n            .toTopLevelRoute() shouldBe TopLevelRoute.Browse\n        InkverseDestination(InkverseSection.WATCH, "library")\n            .toTopLevelRoute() shouldBe TopLevelRoute.Library\n        InkverseDestination(InkverseSection.WATCH, "history")\n            .toTopLevelRoute() shouldBe TopLevelRoute.History\n        InkverseDestination(InkverseSection.WATCH, "updates")\n            .toTopLevelRoute() shouldBe TopLevelRoute.Updates\n        InkverseDestination(InkverseSection.WATCH, "details")\n            .toTopLevelRoute() shouldBe null\n        InkverseDestination(InkverseSection.WATCH, "unknown")\n            .toTopLevelRoute() shouldBe null\n    }\n}')]}

SECAO_CHANGELOG = '\n## INKVERSE pacote 224 — adaptadores em app (WATCH)\n\nUltima secao dos adaptadores em `app` (fila do pacote\n215), sem mudar tela nem rota visivel e sem criar aba\nWATCH dedicada (inventario do pacote 214): destino\nWATCH resolve pela chave pras rotas atuais que ja\nhospedam o anime ("discover"/"library"/"history"/\n"updates", chave desconhecida devolve null) e a\nBiblioteca de Animes (`TabEvent.Library` com anime)\npassou a resolver pelo adaptador, com os mesmos\nefeitos de antes e testes. Com o 224 fecham as cinco\nsecoes do adaptador. Conta/sincronizacao segue por\nultimo, por decisao do Jefferson em 2026-12-31 — nada\nde login, tabelas ou sincronizacao agora. Doc em\n`docs/architecture/APP-ADAPTERS-224.md`. Sem migracao,\nsem apagar dado, sem mudanca visivel pra quem instala\n(sem NOVIDADES).\n'

def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 223" not in texto_changelog:
        print(
            "Pacote 224 aguardando: o pacote 223 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 223."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 224 abortado: arquivo novo ja "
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
                    "Pacote 224 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    if "## INKVERSE pacote 224" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 224 aplicado: adaptador da secao WATCH, "
        "ultima secao; conta por ultimo."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
