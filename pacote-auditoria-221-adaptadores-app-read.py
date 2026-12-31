#!/usr/bin/env python3
"""INKVERSE pacote 221 - adaptadores em app (READ).

Segunda secao da fila do pacote 215 (READ, DISCOVER,
PROFILE, WATCH, uma de cada vez no mesmo adaptador),
sem mudar tela nem rota visivel: destino READ resolve
pela chave ("library"/"history") e TabEvent.Library/
History resolvem pelo adaptador, com testes. Registra
a decisao do Jefferson (2026-12-31) "deixa a conta por
ultimo": conta/sincronizacao (Etapa 2) fica por
ultimo, sem login/tabelas/sincronizacao agora. Sem
migracao, sem apagar dado, sem mudanca visivel (sem
NOVIDADES). Nunca toca .github/workflows/. Exige o
pacote 220 aplicado; antes dele, aborta sem escrever.
Idempotente e convergente de estado parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

NOVOS = {'docs/architecture/APP-ADAPTERS-221.md': '# Adaptadores em app — pacote 221 (secao READ)\n\nSegunda secao dos adaptadores em `app` (fila do pacote\n215: READ, DISCOVER, PROFILE, WATCH, uma de cada vez\nno mesmo adaptador), sem mudar tela nem rota visivel.\n\n## Decisao do proprietario: conta por ultimo\n\nEm 2026-12-31 o Jefferson disse "deixa a conta por\nultimo": conta/sincronizacao (Etapa 2, Supabase, cuja\nfundacao entrou no pacote 220) fica por ultimo. Nao\nmontar login, tabelas nem sincronizacao agora e nao\ncobrar a criacao do projeto no Supabase. A Etapa 3\n(Inkverse AI) segue bloqueada atras dela. A fila segue\npelas secoes restantes do adaptador.\n\n## O que ja existia\n\n- HOME adaptada no pacote 215:\n  `InkverseDestination.toTopLevelRoute()` resolve\n  HOME para `TopLevelRoute.Inicio` e devolve `null`\n  pras secoes nao adaptadas; `TabEvent.Inicio` ja\n  resolve pelo adaptador.\n- READ mapeia duas rotas atuais (Library e History),\n  entao o destino precisa dizer qual das duas: a\n  chave (`key`) do destino distingue "library" de\n  "history". Chave desconhecida devolve `null`, pra\n  quem chama manter a rota atual em vez de adivinhar.\n\n## O que o 221 fez (secao READ)\n\n- Adaptador: destino READ com chave "library"\n  resolve pra `TopLevelRoute.Library`; com chave\n  "history", pra `TopLevelRoute.History`; qualquer\n  outra chave, `null`. WATCH, DISCOVER e PROFILE\n  seguem `null` ate a vez delas.\n- `TabEvent.Library` e `TabEvent.History` no\n  `HomeScreen` passaram a resolver pelo adaptador,\n  com reserva pras rotas atuais e os mesmos efeitos\n  de antes (busca na biblioteca, mostrar animes):\n  comportamento visivel identico.\n- Testes: destinos READ das duas chaves, chave\n  desconhecida devolvendo `null` e secoes ainda nao\n  adaptadas (WATCH/DISCOVER/PROFILE) em `null`.\n\n## Proximas secoes (uma de cada vez)\n\nDISCOVER (Updates/Browse, chave distingue as duas),\nPROFILE (More) e WATCH (sem aba dedicada, ver\ninventario do pacote 214). Conta/sincronizacao por\nultimo, por decisao do proprietario.\n'}

EDICOES = {'app/src/main/java/eu/kanade/tachiyomi/ui/home/InkverseLegacySectionMapping.kt': [('/**\n * INKVERSE pacote 215: adaptador destino -> rota atual,\n * uma secao de cada vez. Comeca pela HOME: destino dessa\n * secao resolve pra rota do Inicio. Secao ainda nao\n * adaptada devolve null, pra quem chama manter a rota\n * atual em vez de adivinhar destino.\n */\ninternal fun InkverseDestination.toTopLevelRoute(): TopLevelRoute? = when (section) {\n    InkverseSection.HOME -> TopLevelRoute.Inicio\n    InkverseSection.READ,\n    InkverseSection.WATCH,\n    InkverseSection.DISCOVER,\n    InkverseSection.PROFILE,\n    -> null\n}\n', '/**\n * INKVERSE pacotes 215/221: adaptador destino -> rota\n * atual, uma secao de cada vez. HOME resolve pra rota\n * do Inicio. READ cobre duas rotas atuais, entao a\n * chave do destino diz qual: "library" pra Biblioteca\n * e "history" pro Historico. Secao ainda nao adaptada\n * (e chave READ desconhecida) devolve null, pra quem\n * chama manter a rota atual em vez de adivinhar.\n */\ninternal fun InkverseDestination.toTopLevelRoute(): TopLevelRoute? = when {\n    section == InkverseSection.HOME -> TopLevelRoute.Inicio\n    section == InkverseSection.READ && key == "library" ->\n        TopLevelRoute.Library\n    section == InkverseSection.READ && key == "history" ->\n        TopLevelRoute.History\n    else -> null\n}\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt': [('            is TabEvent.Library -> {\n                if (it.query != null) resultEventBus.sendResult(LibrarySearchEvent(it.query))\n                if (it.anime) resultEventBus.sendResult(MostrarAnimesBibliotecaEvent)\n                TopLevelRoute.Library\n            }\n', '            is TabEvent.Library -> {\n                if (it.query != null) resultEventBus.sendResult(LibrarySearchEvent(it.query))\n                if (it.anime) resultEventBus.sendResult(MostrarAnimesBibliotecaEvent)\n                // INKVERSE pacote 221: Biblioteca resolve pelo\n                // adaptador da secao READ, sem mudar a rota.\n                InkverseDestination(\n                    section = InkverseSection.READ,\n                    key = "library",\n                ).toTopLevelRoute() ?: TopLevelRoute.Library\n            }\n'), ('            TabEvent.Updates -> TopLevelRoute.Updates\n            TabEvent.History -> TopLevelRoute.History\n', '            TabEvent.Updates -> TopLevelRoute.Updates\n            // INKVERSE pacote 221: Historico resolve pelo\n            // adaptador da secao READ, sem mudar a rota.\n            TabEvent.History -> InkverseDestination(\n                section = InkverseSection.READ,\n                key = "history",\n            ).toTopLevelRoute() ?: TopLevelRoute.History\n')], 'app/src/test/java/eu/kanade/tachiyomi/ui/home/InkverseLegacySectionMappingTest.kt': [('    @Test\n    fun `sections not adapted yet resolve to null`() {\n        InkverseDestination(InkverseSection.READ, "library")\n            .toTopLevelRoute() shouldBe null\n        InkverseDestination(InkverseSection.WATCH, "catalogue")\n            .toTopLevelRoute() shouldBe null\n        InkverseDestination(InkverseSection.DISCOVER, "browse")\n            .toTopLevelRoute() shouldBe null\n        InkverseDestination(InkverseSection.PROFILE, "more")\n            .toTopLevelRoute() shouldBe null\n    }\n}\n', '    @Test\n    fun `read destinations resolve by key`() {\n        InkverseDestination(InkverseSection.READ, "library")\n            .toTopLevelRoute() shouldBe TopLevelRoute.Library\n        InkverseDestination(InkverseSection.READ, "history")\n            .toTopLevelRoute() shouldBe TopLevelRoute.History\n        InkverseDestination(InkverseSection.READ, "unknown")\n            .toTopLevelRoute() shouldBe null\n    }\n\n    @Test\n    fun `sections not adapted yet resolve to null`() {\n        InkverseDestination(InkverseSection.WATCH, "catalogue")\n            .toTopLevelRoute() shouldBe null\n        InkverseDestination(InkverseSection.DISCOVER, "browse")\n            .toTopLevelRoute() shouldBe null\n        InkverseDestination(InkverseSection.PROFILE, "more")\n            .toTopLevelRoute() shouldBe null\n    }\n}\n')]}

SECAO_CHANGELOG = '\n## INKVERSE pacote 221 — adaptadores em app (READ)\n\nSegunda secao dos adaptadores em `app` (fila do pacote\n215), sem mudar tela nem rota visivel: destino READ\nresolve pela chave ("library" pra Biblioteca, "history"\npro Historico, chave desconhecida devolve null) e\n`TabEvent.Library`/`TabEvent.History` passaram a\nresolver pelo adaptador, com os mesmos efeitos de\nantes e testes. Decisao do Jefferson em 2026-12-31\nregistrada: "deixa a conta por ultimo" — conta/\nsincronizacao (Etapa 2, Supabase) fica por ultimo, sem\nlogin, tabelas ou sincronizacao agora e sem cobrar a\ncriacao do projeto; a Etapa 3 segue bloqueada atras\ndela. Doc em `docs/architecture/APP-ADAPTERS-221.md`.\nSem migracao, sem apagar dado, sem mudanca visivel\npra quem instala (sem NOVIDADES).\n'

def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 220" not in texto_changelog:
        print(
            "Pacote 221 aguardando: o pacote 220 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 220."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 221 abortado: arquivo novo ja "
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
                    "Pacote 221 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    if "## INKVERSE pacote 221" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 221 aplicado: adaptador da secao READ; "
        "conta/sincronizacao por ultimo, como o dono pediu."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
