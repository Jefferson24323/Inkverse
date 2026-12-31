#!/usr/bin/env python3
"""INKVERSE pacote 218 - UI consumindo HomePresentation.

Ultima fatia da fila da arquitetura: a secao Para voce
do Inicio consome a HomePresentation (pacote 149) de
verdade, sem mudar visual, ordem ou ranking. O zip da
Etapa 2 (conta/sincronizacao) foi conferido: unico
conteudo novo e o documento, registrado com a
conferencia; a pre-condicao dele (Etapa 1 integrada e
compilando) nao estava cumprida e a decisao de backend
e do Jefferson, entao nenhum backend/login entrou.
Sem migracao, sem apagar dado. Nunca toca
.github/workflows/. Exige o pacote 217 aplicado;
antes dele, aborta sem escrever. Idempotente e
convergente de estado parcial.
"""

import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent
NUMERO = 218
GATE = '## INKVERSE pacote 217'
SECAO_MARCA = '## INKVERSE pacote 218'

NOVOS = {'docs/architecture/HOME-PRESENTATION-UI-218.md': '# INKVERSE — UI consumindo HomePresentation (pacote 218)\n\nUltima fatia da fila da arquitetura registrada no\npacote 209: a apresentacao consistente da Home\n(`HomePresentation`/`HomePresentationPolicy`, pacote\n149) ligada de verdade na tela do Inicio.\n\n## O que mudou\n\n- A secao Para voce / Novidades pra voce do\n  `InicioTab` (`SecaoNovidadesInicio`, todos os\n  layouts) agora monta um `HomeContentSection` com os\n  itens reais ja ranqueados/excluidos como antes e\n  passa por `HomePresentationPolicy.prepare`: a lista\n  exibida e a da apresentacao normalizada (sem\n  duplicados, sem titulo em branco, limite por secao\n  da politica) e o estado vazio vem de\n  `HomeContentState.EMPTY`.\n- Visual, ordem, ranking por generos, exclusao do\n  Continuar, capas, selo, textos e toques sao os\n  mesmos dos prints aprovados: a apresentacao so\n  normaliza o que ja ia pra tela, nao inventa item\n  nem recomendacao.\n- Sem migracao, sem apagar dado, biblioteca,\n  historico ou progresso.\n\n## Etapa 2 registrada, nao aplicada\n\nO zip da Etapa 2 (conta e sincronizacao) foi\nconferido e o documento entrou em\n`docs/implementation/ETAPA-2-ORIENTACOES-PARA-IMPLEMENTACAO.md`\ncom a conferencia. A pre-condicao do documento (Etapa\n1 integrada e compilando) nao estava cumprida e a\ndecisao de backend e do Jefferson: nenhum backend,\nlogin ou sincronizacao entrou neste pacote.\n', 'docs/implementation/ETAPA-2-ORIENTACOES-PARA-IMPLEMENTACAO.md': '# INKVERSE — Etapa 2: conta e sincronização (fundação e decisão técnica)\n\n## Objetivo\nPreparar a arquitetura segura de conta Inkverse e sincronização entre dispositivos, sem comprometer o funcionamento local. Esta etapa começa com auditoria e prova de conceito; não deve ativar sincronização real nem exigir login até que a escolha do backend e os contratos estejam aprovados.\n\n## Pré-condição obrigatória\nA Etapa 1 deve estar integrada na branch principal do GitHub e compilando. Antes de qualquer alteração:\n- Atualize a branch de trabalho a partir da versão mais recente do repositório remoto.\n- Confirme o commit da Etapa 1 e leia o relatório de build/testes.\n- Não substitua arquivos mais novos do GitHub pelos arquivos deste ZIP. Este ZIP é referência e contém as instruções da etapa.\n- Se a Etapa 1 não estiver concluída, pare e informe isso; não aplique a Etapa 2 sobre uma base antiga.\n\n## Escopo\n\n### 1. Auditoria do estado atual\nInspecione o repositório atualizado e confirme:\n- autenticação, Firebase/Supabase, APIs, endpoints e SDKs já existentes;\n- módulos de domínio, dados, DI, navegação e armazenamento de preferências;\n- identificadores estáveis e modelos existentes para biblioteca, favoritos e progresso;\n- compatibilidade dos backups e comportamento offline;\n- configuração de build, flavors e arquivos de configuração/segredos.\n\nNão conclua que algo inexiste apenas porque não apareceu numa busca superficial. Registre caminhos e evidências.\n\n### 2. Comparação documentada de backend\nCompare pelo menos Firebase, Supabase e backend próprio, considerando:\n- custo e limites gratuitos/pagos para um app Android;\n- disponibilidade/região e latência para usuários no Brasil;\n- autenticação, recuperação de conta e provedores de login;\n- banco, regras de autorização, isolamento por usuário e segurança;\n- sincronização offline, conflitos, filas e observabilidade;\n- portabilidade/exportação de dados, LGPD, exclusão e retenção;\n- manutenção, complexidade operacional e risco de dependência do fornecedor.\n\nUse documentação oficial atualizada e cite links/data no relatório. Não escolha um backend apenas por preferência pessoal. Se a decisão depender do dono do produto, apresente recomendação fundamentada e registre a decisão como pendente.\n\n### 3. Contratos neutros e desenho de sincronização\nSomente se a auditoria confirmar que não há contrato equivalente:\n- propor interfaces de domínio independentes do fornecedor para identidade, sessão e sincronização;\n- definir entidades candidatas para primeira sincronização: preferências, listas/favoritos e progresso;\n- especificar IDs estáveis, versão/updatedAt, tombstones para exclusões, idempotência e resolução de conflitos;\n- definir fila local, retry com backoff, estado de sincronização e comportamento offline;\n- manter arquivos de mídia fora da sincronização automática;\n- manter login opcional e leitura/biblioteca locais sem conta.\n\nNão adicionar SDK de backend nesta etapa, a menos que já exista decisão aprovada no repositório. Não criar telas de login falsas ou botões sem funcionamento.\n\n### 4. Segurança e privacidade\nDocumentar:\n- fluxo de autenticação e renovação/revogação de sessão;\n- uso de Android Keystore para segredos/tokens locais, se aplicável;\n- autorização no servidor (nunca confiar só em filtros do cliente);\n- minimização de dados, consentimento, exportação e exclusão de conta;\n- threat model básico e proteção contra vazamento entre contas.\n\nNunca incluir chaves privadas, tokens, service-role keys, arquivos de credenciais ou endpoints secretos no Git/APK. Se encontrar credenciais existentes, não as copiar; registrar o risco e orientar rotação/remoção segura.\n\n## Fora do escopo\n- Não conectar Firebase/Supabase nem criar infraestrutura de produção sem decisão explícita.\n- Não implementar login real, sincronização remota ou migração de dados nesta etapa.\n- Não alterar schemas SQLDelight, IDs, backups, modelos persistidos ou progresso.\n- Não sincronizar mídia/arquivos.\n- Não quebrar ou substituir integrações AniList/MyAnimeList/Kitsu/Shikimori/Bangumi/Simkl.\n- Não refatorar módulos em massa.\n\n## Entregáveis\n1. `docs/architecture/ACCOUNT-SYNC-DECISION.md`: comparação e recomendação de backend, fontes oficiais, riscos e decisão pendente/aprovada.\n2. `docs/architecture/ACCOUNT-SYNC-DESIGN.md`: diagrama textual, contratos propostos, entidades, sincronização, conflitos, offline e privacidade.\n3. `docs/architecture/ACCOUNT-SYNC-THREAT-MODEL.md`: ameaças principais, mitigação e responsabilidades cliente/servidor.\n4. Lista exata dos arquivos alterados e justificativa.\n5. Build e testes executados com resultados reais.\n\nSe houver contratos neutros úteis e compatíveis, implementar apenas a fundação mínima, testada e sem dependência de fornecedor. Caso contrário, entregar somente a documentação técnica e explicar por quê.\n\n## Critérios de aceite\n- App continua utilizável sem login e sem rede.\n- Nenhuma alteração de banco/migração/backup nesta etapa.\n- Nenhum segredo ou credencial adicionado.\n- Decisão de backend sustentada por documentação oficial atual.\n- Conflitos, exclusões, offline e isolamento entre usuários tratados no desenho.\n- Build/testes reportados honestamente; falhas ambientais separadas de falhas de código.\n\n## Validação\nExecutar os comandos disponíveis no repositório, incluindo quando aplicável:\n\n```bash\n./gradlew :app:assembleStandardDebug --no-daemon\n./gradlew check --no-daemon\n```\n\nSe a variante não existir, descobrir a variante debug correta com `./gradlew :app:tasks --all`. Não afirmar sucesso sem saída de sucesso.\n\n## Registro no repositorio (pacote 218)\n\nDocumento recebido em 2026-12-31 no zip\n`Inkverse-etapa2-pacote-para-implementacao` (copia\ndatada guardada fora do repo), diferenciado do snapshot\nda Etapa 1 e conferido contra o main e o plano SuperApp\ndo pacote 214: o unico conteudo novo do zip sao este\ndocumento e o prompt que o acompanha; nenhum codigo do\nzip subiu e nada voltou pra tras.\n\nConferencia contra o estado atual, seguindo a\npre-condicao obrigatoria do proprio documento:\n\n- A Etapa 1 (pacote 217) ainda nao estava integrada e\n  validada no main quando este registro entrou, e a\n  compilacao nao foi afirmada (o ambiente nao baixa o\n  Gradle; validacao e Aplicar pacote verde + Montar +\n  aparelho). Por isso a Etapa 2 NAO foi aplicada sobre\n  base antiga: nenhum backend foi conectado, nenhum\n  login foi criado e nenhuma sincronizacao foi ativada.\n- Conta/sincronizacao continua esperando a decisao de\n  backend do Jefferson (Firebase, Supabase ou backend\n  proprio), como o documento e o plano do pacote 214\n  registram. Sem essa decisao, nao entra SDK, tela de\n  login nem contrato de sincronizacao.\n- Sem migracao, sem tocar banco, backups, progresso ou\n  as integracoes de monitoramento existentes.\n'}

EDICOES = {'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt': [('import app.inkverse.feature.home.domain.HomeDashboardPolicy\nimport app.inkverse.feature.home.domain.HomeDashboardSummary\n', 'import app.inkverse.feature.home.HomeContentItem\nimport app.inkverse.feature.home.HomeContentSection\nimport app.inkverse.feature.home.HomeDestination\nimport app.inkverse.feature.home.domain.HomeContentState\nimport app.inkverse.feature.home.domain.HomeDashboardPolicy\nimport app.inkverse.feature.home.domain.HomeDashboardSummary\nimport app.inkverse.feature.home.domain.HomePresentationPolicy\n'), ('    val exibidas = if (principal && recomendacoes.isNotEmpty()) {\n        val porId = novidades.associateBy { it.mangaId }\n        val ranqueadas = recomendacoes.mapNotNull { porId[it.mangaId] }\n        val resto = novidades.filter {\n            it.mangaId !in generosPorManga && it.mangaId !in excluirIds\n        }\n        (ranqueadas + resto).ifEmpty { novidades }\n    } else {\n        novidades\n    }\n', '    val ordenadas = if (principal && recomendacoes.isNotEmpty()) {\n        val porId = novidades.associateBy { it.mangaId }\n        val ranqueadas = recomendacoes.mapNotNull { porId[it.mangaId] }\n        val resto = novidades.filter {\n            it.mangaId !in generosPorManga && it.mangaId !in excluirIds\n        }\n        (ranqueadas + resto).ifEmpty { novidades }\n    } else {\n        novidades\n    }\n    // INKVERSE pacote 218: a secao consome a\n    // HomePresentation (pacote 149) de verdade. A\n    // politica so normaliza o que ja ia pra tela (sem\n    // duplicado, sem titulo em branco, limite por\n    // secao); ordem, ranking, visual e toques sao os\n    // mesmos, e o estado vazio vem da apresentacao.\n    val apresentacao = remember(ordenadas) {\n        HomePresentationPolicy.prepare(\n            listOf(\n                HomeContentSection(\n                    id = "para-voce",\n                    title = "Para voce",\n                    items = ordenadas.map { item ->\n                        HomeContentItem(\n                            id = item.mangaId.toString(),\n                            title = item.mangaTitle,\n                            subtitle = item.chapterName,\n                            destination = HomeDestination.READ,\n                        )\n                    },\n                ),\n            ),\n        )\n    }\n    val exibidas = remember(ordenadas, apresentacao) {\n        val porId = ordenadas.associateBy { it.mangaId }\n        apresentacao.sections.firstOrNull()?.items\n            .orEmpty()\n            .mapNotNull { porId[it.id.toLongOrNull()] }\n    }\n'), ('        if (exibidas.isEmpty()) {', '        if (apresentacao.state == HomeContentState.EMPTY) {')]}

SECAO_CHANGELOG = '\n## INKVERSE pacote 218 — UI consumindo HomePresentation + Etapa 2 registrada\n\nUltima fatia da fila da arquitetura: a secao Para\nvoce / Novidades pra voce do Inicio consome a\n`HomePresentation` do pacote 149 de verdade — a lista\nexibida e a da apresentacao normalizada (sem\nduplicado, sem titulo em branco, limite por secao) e o\nestado vazio vem de `HomeContentState.EMPTY`. Ordem,\nranking por generos, exclusao do Continuar, visual e\ntoques sao os mesmos dos prints aprovados; nada e\ninventado. Doc em\n`docs/architecture/HOME-PRESENTATION-UI-218.md`. O zip\nda Etapa 2 (conta e sincronizacao) foi diferenciado\ndo snapshot da Etapa 1: unico conteudo novo e o\ndocumento de orientacoes, registrado em\n`docs/implementation/ETAPA-2-ORIENTACOES-PARA-IMPLEMENTACAO.md`\ncom a conferencia — a pre-condicao do documento (Etapa\n1 integrada e compilando) nao estava cumprida e a\ndecisao de backend e do Jefferson, entao nenhum\nbackend, login ou sincronizacao entrou. Sem migracao,\nsem apagar dado. NOVIDADES pt/en anotado.\n'

NOVIDADE_PT = '- Organização por dentro: a seção Para você do Início agora passa pela apresentação consistente da Home, que tira repetidos e itens sem título antes de mostrar — a ordem, o ranking pelo que você lê e o visual continuam os mesmos. E o documento da Etapa 2, conta e sincronização, ficou registrado conferido: ela só começa depois da Etapa 1 validada e da sua decisão de onde guardar a conta, então nenhum login foi criado.\\n'

NOVIDADE_EN = '- Internal organization: the For you section on Home now goes through the consistent Home presentation, which removes duplicates and untitled items before showing them — order, ranking by what you read and the look stay the same. And the Stage 2 document, account and sync, was registered and checked: it only starts after Stage 1 is validated and you decide where the account lives, so no login was created.\\n'

MENSAGEM = 'Pacote 218 aplicado: UI consumindo HomePresentation, Etapa 2 registrada.'

def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if GATE not in texto_changelog:
        print("Pacote %d aguardando: o pacote anterior ainda "
              "nao aplicou (secao dele ausente no CHANGELOG). "
              "Nada foi escrito." % NUMERO)
        return 1
    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print("Pacote %d abortado: arquivo novo ja "
                      "existe diferente: %s" % (NUMERO, caminho))
                return 1
            continue
        arquivos[caminho] = conteudo
    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            if novo in texto:
                continue
            if texto.count(antigo) != 1:
                print("Pacote %d abortado: ancora nao unica "
                      "em %s" % (NUMERO, caminho))
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto
    if SECAO_MARCA not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )
    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        ancora = "### O que melhorou\n"
        if novidades.count(ancora) != 1:
            print("Pacote %d abortado: NOVIDADES sem ancora pt." % NUMERO)
            return 1
        novidades = novidades.replace(ancora, ancora + NOVIDADE_PT, 1)
    if NOVIDADE_EN not in novidades:
        ancora_en = "### What improved\n"
        if novidades.count(ancora_en) != 1:
            print("Pacote %d abortado: NOVIDADES sem ancora en." % NUMERO)
            return 1
        novidades = novidades.replace(
            ancora_en, ancora_en + NOVIDADE_EN, 1,
        )
    arquivos["NOVIDADES.md"] = novidades
    for caminho, conteudo in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(conteudo, encoding="utf-8")
    print(MENSAGEM)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
