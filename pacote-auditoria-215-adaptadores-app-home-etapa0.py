#!/usr/bin/env python3
"""INKVERSE pacote 215 - adaptadores em app (HOME) + Etapa 0.

Fatia da arquitetura: traduzir destinos do contrato de
navegacao pras rotas atuais, uma secao de cada vez,
comecando pela HOME, sem mudar tela nem rota visivel.
O mapeamento rota->secao ja existia; faltava o caminho
inverso e o uso na UI. Tambem registra a auditoria da
Etapa 0 recebida em zip (documento novo; nenhum codigo
do zip subiu, google-services.json segue pendente de
decisao do proprietario). Sem migracao, sem apagar
dado. Nunca toca .github/workflows/. Exige o pacote
214 ja aplicado (secao dele no CHANGELOG); antes dele,
aborta sem escrever nada. Idempotente e convergente de
estado parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

NOVOS = {'docs/architecture/ETAPA-0-AUDITORIA.md': '# INKVERSE — auditoria inicial (Etapa 0)\n\n**Data da auditoria:** 31/12/2026  \n**Base analisada:** `Inkverse-roadmap.zip` (cópia do projeto com `SUPERAPP-ROADMAP.md`)  \n**Escopo:** inspeção estática inicial. Não representa validação funcional em dispositivo.\n\n## 1. Estado do ambiente\n\n- O projeto contém `gradlew` e `gradle/wrapper/gradle-wrapper.properties`.\n- O wrapper solicita Gradle `9.9.4` em `services.gradle.org`.\n- A tentativa de `./gradlew check --no-daemon` falhou antes de configurar o projeto porque o ambiente não conseguiu resolver `services.gradle.org` (`UnknownHostException`).\n- Não foi detectado `ANDROID_HOME`, `ANDROID_SDK_ROOT` ou `JAVA_HOME` no ambiente usado nesta auditoria.\n- O ZIP não contém metadados `.git`; portanto, não foi possível identificar commit de origem nem criar uma branch real nesta cópia.\n\n**Conclusão:** build, testes, lint e validação de migrações permanecem pendentes. A falha observada é de obtenção da distribuição Gradle, não um erro Kotlin/Android confirmado.\n\n## 2. Estrutura e tecnologias observadas\n\n- Android, Kotlin e Jetpack Compose.\n- Gradle modular, com `:app`, `:domain`, `:data`, `:feature:home`, `:feature:read`, `:feature:watch`, `:core:*`, `:presentation-*` e módulos auxiliares.\n- Navegação Navigation 3.\n- Injeção de dependências Metro, com `AppGraph` como grafo principal.\n- Persistência SQLDelight em `:data`.\n\n## 3. Navegação principal atual\n\nA declaração `TopLevelRoute` em `app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt` contém seis destinos principais:\n\n1. Início\n2. Biblioteca\n3. Atualizações\n4. Histórico\n5. Navegar\n6. Mais\n\nA navegação principal é composta em `HomeScreen`. O roadmap futuro prevê uma organização mais ampla, mas a barra atual não deve ser substituída antes de mapear e testar os fluxos existentes.\n\n## 4. Persistência e compatibilidade\n\nForam encontrados arquivos SQLDelight para anime, categoria, capítulo, histórico, mangá, relação mangá-categoria, acompanhamento, fonte e outros dados. Também foram encontrados 30 arquivos de migração (`1.sqm` a `30.sqm`).\n\n**Regra para as próximas etapas:** não alterar schemas, IDs, progresso, backups ou migrações existentes sem testes de compatibilidade e plano de reversão.\n\n## 5. Injeção de dependências\n\n`app/src/main/java/mihon/app/di/AppGraph.kt` declara `AppGraph` com escopo de aplicação, integra `AppBindings` e expõe dependências de banco, preferências, downloads, extensões, rastreadores e casos de uso. Novas funcionalidades devem entrar por módulos e contratos próprios, evitando dependências circulares e acesso direto da UI ao banco.\n\n## 6. Riscos e pendências\n\n- **Build não validado:** falta acesso à distribuição Gradle e a um Android SDK configurado.\n- **Sem histórico Git nesta cópia:** não há commit de referência verificável nem branch de trabalho.\n- **Regressão funcional não testada:** abrir app, navegar, ler, reproduzir, baixar e restaurar backup precisam de execução em emulador/dispositivo.\n- **Configurações de serviços:** revisar propriedade e configuração de serviços externos antes de publicar uma build própria. Não reutilizar credenciais ou projetos de terceiros sem autorização.\n- **Identidade do produto:** o `applicationId` observado é `app.inkverse`, mas namespaces e pacotes internos ainda incluem nomes Mihon/Tachiyomi. Não fazer renomeação global nesta fase.\n\n## 7. Próximos passos seguros\n\n1. Repetir `./gradlew check` em ambiente com acesso à distribuição Gradle e Android SDK configurado.\n2. Abrir o projeto em Android Studio, sincronizar Gradle e guardar a versão/commit original no Git.\n3. Executar a regressão manual dos fluxos essenciais e registrar resultados.\n4. Só então iniciar a Etapa 1 (design system e navegação), sem alterar o banco de dados.\n\n## 8. O que esta auditoria não afirma\n\nEsta inspeção não confirma que todos os recursos funcionam, não prova ausência de backend/conta/IA em todos os caminhos do repositório e não constitui teste de APK. As conclusões são limitadas aos arquivos estáticos inspecionados e ao ambiente disponível.\n\n## Registro no repositorio (pacote 215)\n\nDocumento recebido em 2026-12-31 no zip\n`Inkverse-etapa0-auditoria` (copia datada guardada fora\ndo repo), conferido contra o main e contra o plano\nSuperApp registrado no pacote 214\n(`SUPERAPP-PLAN-214.md`). O zip e snapshot do projeto:\no unico arquivo novo e esta auditoria; nenhum codigo do\nzip subiu e nada voltou pra tras.\n\nConferencia contra o estado atual:\n\n- Build nao validado no ambiente da auditoria (Gradle\n  9.9.4 nao baixou, sem Android SDK): continua valendo\n  que a validacao real e o Montar INKVERSE no GitHub\n  Actions + teste no aparelho do proprietario. Nenhuma\n  correcao de codigo decorre disso.\n- Navegacao principal com seis destinos (Inicio,\n  Biblioteca, Atualizacoes, Historico, Navegar, Mais):\n  confere; a barra atual nao muda. O pacote 215 comeca\n  os adaptadores em `app` pela secao HOME, sem mudar\n  tela nem rota visivel.\n- Persistencia SQLDelight com migracoes 1 a 30 e a\n  regra de nao alterar schema/IDs/progresso/backup sem\n  teste de compatibilidade: confere e continua valendo.\n- `AppGraph` como grafo principal: confere; funcao nova\n  entra por modulo/contrato proprio.\n- Servicos externos: revisar propriedade/configuracao\n  antes de publicar build propria continua pendente,\n  incluindo o `google-services.json` do projeto\n  `mihonapp` registrado nos pacotes 213/214. Nenhuma\n  credencial ou projeto foi trocado: isso espera\n  decisao do proprietario.\n- `applicationId` `app.inkverse` com namespaces internos\n  Mihon/Tachiyomi: sem renomeacao global nesta fase,\n  como a auditoria recomenda.\n\nNenhum item da auditoria ja aplicado foi refeito; as\npendencias dela (build em ambiente com Gradle/SDK,\nregressao manual no aparelho, revisao de servicos) sao\nde validacao/decisao, nao de pacote.\n', 'docs/architecture/APP-ADAPTERS-215.md': '# Adaptadores em app — pacote 215 (secao HOME)\n\nFatia da fila da arquitetura: traduzir os destinos do\ncontrato de navegacao (`InkverseSection`/\n`InkverseDestination`, em `:feature:home`) pras rotas\natuais do app (`TopLevelRoute`), uma secao de cada vez,\nsem mudar tela nem rota visivel.\n\n## O que ja existia\n\n- Contrato `InkverseSection` (HOME/READ/WATCH/DISCOVER/\n  PROFILE), `InkverseDestination` e reducer puro em\n  `feature/home/.../navigation/InkverseNavigation.kt`.\n- Mapeamento rota atual -> secao em\n  `InkverseLegacySectionMapping.kt`\n  (Inicio->HOME, Library/History->READ,\n  Updates/Browse->DISCOVER, More->PROFILE), com teste,\n  mas sem uso na UI e sem o caminho inverso.\n\n## O que o 215 fez (primeira secao: HOME)\n\n- `InkverseDestination.toTopLevelRoute()` no mesmo\n  arquivo de adaptadores: destino da secao HOME resolve\n  pra `TopLevelRoute.Inicio`; destino de secao ainda\n  nao adaptada devolve `null` (quem chama mantem a rota\n  atual), em vez de adivinhar rota.\n- `TabEvent.Inicio` no `HomeScreen` passou a resolver\n  pelo adaptador, com reserva pra rota atual: o\n  comportamento visivel e o mesmo (abre o Inicio).\n- Testes do caminho inverso e das secoes nao adaptadas.\n\n## Proximas secoes (uma de cada vez)\n\nREAD (Library/History — destino precisa dizer qual das\nduas), DISCOVER (Updates/Browse, idem), PROFILE (More)\ne WATCH (sem aba dedicada, ver inventario do pacote\n214). Cada uma entra no mesmo adaptador, com teste, sem\nmover tela de lugar.\n'}

EDICOES = {'app/src/main/java/eu/kanade/tachiyomi/ui/home/InkverseLegacySectionMapping.kt': [('import app.inkverse.feature.home.navigation.InkverseSection\n', 'import app.inkverse.feature.home.navigation.InkverseDestination\nimport app.inkverse.feature.home.navigation.InkverseSection\n'), ('    TopLevelRoute.More -> InkverseSection.PROFILE\n}\n', '    TopLevelRoute.More -> InkverseSection.PROFILE\n}\n\n/**\n * INKVERSE pacote 215: adaptador destino -> rota atual,\n * uma secao de cada vez. Comeca pela HOME: destino dessa\n * secao resolve pra rota do Inicio. Secao ainda nao\n * adaptada devolve null, pra quem chama manter a rota\n * atual em vez de adivinhar destino.\n */\ninternal fun InkverseDestination.toTopLevelRoute(): TopLevelRoute? = when (section) {\n    InkverseSection.HOME -> TopLevelRoute.Inicio\n    InkverseSection.READ,\n    InkverseSection.WATCH,\n    InkverseSection.DISCOVER,\n    InkverseSection.PROFILE,\n    -> null\n}\n')], 'app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt': [('import androidx.navigation3.runtime.result.ResultEffect\nimport eu.kanade.domain.ui.model.AppLayout\n', 'import androidx.navigation3.runtime.result.ResultEffect\nimport app.inkverse.feature.home.navigation.InkverseDestination\nimport app.inkverse.feature.home.navigation.InkverseSection\nimport eu.kanade.domain.ui.model.AppLayout\n'), ('            TabEvent.Inicio -> TopLevelRoute.Inicio\n', '            // INKVERSE pacote 215: Inicio resolve pelo\n            // adaptador da secao HOME, sem mudar a rota.\n            TabEvent.Inicio -> InkverseDestination(\n                section = InkverseSection.HOME,\n                key = "home",\n            ).toTopLevelRoute() ?: TopLevelRoute.Inicio\n')], 'app/src/test/java/eu/kanade/tachiyomi/ui/home/InkverseLegacySectionMappingTest.kt': [('import app.inkverse.feature.home.navigation.InkverseSection\n', 'import app.inkverse.feature.home.navigation.InkverseDestination\nimport app.inkverse.feature.home.navigation.InkverseSection\n'), ('    @Test\n    fun `more maps to profile`() {\n        TopLevelRoute.More.toInkverseSection() shouldBe InkverseSection.PROFILE\n    }\n}\n', '    @Test\n    fun `more maps to profile`() {\n        TopLevelRoute.More.toInkverseSection() shouldBe InkverseSection.PROFILE\n    }\n\n    @Test\n    fun `home destination resolves to inicio route`() {\n        InkverseDestination(InkverseSection.HOME, "home")\n            .toTopLevelRoute() shouldBe TopLevelRoute.Inicio\n    }\n\n    @Test\n    fun `sections not adapted yet resolve to null`() {\n        InkverseDestination(InkverseSection.READ, "library")\n            .toTopLevelRoute() shouldBe null\n        InkverseDestination(InkverseSection.WATCH, "catalogue")\n            .toTopLevelRoute() shouldBe null\n        InkverseDestination(InkverseSection.DISCOVER, "browse")\n            .toTopLevelRoute() shouldBe null\n        InkverseDestination(InkverseSection.PROFILE, "more")\n            .toTopLevelRoute() shouldBe null\n    }\n}\n')]}

SECAO_CHANGELOG = '\n## INKVERSE pacote 215 — adaptadores em app (HOME) + auditoria Etapa 0\n\nFatia da arquitetura: adaptadores em `app` traduzindo\ndestinos do contrato de navegacao pras rotas atuais,\numa secao de cada vez, comecando pela HOME. O\nmapeamento rota->secao ja existia sem uso na UI; o 215\npos o caminho inverso (`InkverseDestination.\ntoTopLevelRoute()`, HOME -> Inicio, secao nao adaptada\ndevolve null) e ligou o `TabEvent.Inicio` nele, sem\nmudar tela nem rota visivel, com testes. Tambem\nregistra a auditoria da Etapa 0 recebida em zip em\n`docs/architecture/ETAPA-0-AUDITORIA.md`, conferida\ncontra o main e o plano do pacote 214: documento novo,\nnenhum codigo do zip subiu; build nao validado no\nambiente da auditoria (validacao e Montar + aparelho),\nregressao manual e revisao de servicos externos\n(incluindo `google-services.json` do projeto\n`mihonapp`) seguem pendentes de validacao/decisao do\nproprietario, sem trocar credencial. Doc em\n`docs/architecture/APP-ADAPTERS-215.md`. Sem migracao,\nsem apagar dado. NOVIDADES pt/en anotado.\n'

NOVIDADE_PT = '- Organizacao por dentro: o Inicio agora resolve pelo adaptador novo da secao HOME, primeiro passo pra ligar o contrato de navegacao as telas atuais uma secao de cada vez, sem mudar nenhuma tela nem rota. E a auditoria da Etapa 0 ficou registrada por dentro, conferida contra o plano: o que ja existe nao vai ser refeito, e a revisao dos servicos externos continua esperando sua decisao, sem trocar nada sozinho.\n'

NOVIDADE_EN = '- Internal organization: Home now resolves through the new HOME section adapter, the first step in wiring the navigation contract to the current screens one section at a time, without changing any screen or route. The Stage 0 audit is also recorded inside, checked against the plan: what already exists will not be redone, and the external services review still awaits your decision, with nothing changed on its own.\n'


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 214" not in texto_changelog:
        print(
            "Pacote 215 aguardando: o pacote 214 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 214."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 215 abortado: arquivo novo ja "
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
                    "Pacote 215 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    if "## INKVERSE pacote 215" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        if novidades.count("### O que melhorou\n") != 1:
            print("Pacote 215 abortado: NOVIDADES sem ancora pt.")
            return 1
        novidades = novidades.replace(
            "### O que melhorou\n",
            "### O que melhorou\n" + NOVIDADE_PT,
            1,
        )
    if NOVIDADE_EN not in novidades:
        if novidades.count("### What improved\n") != 1:
            print("Pacote 215 abortado: NOVIDADES sem ancora en.")
            return 1
        novidades = novidades.replace(
            "### What improved\n",
            "### What improved\n" + NOVIDADE_EN,
            1,
        )
    arquivos["NOVIDADES.md"] = novidades

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 215 aplicado: adaptador da secao HOME e "
        "auditoria da Etapa 0 registrada."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
