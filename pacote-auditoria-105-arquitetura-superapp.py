#!/usr/bin/env python3
# Pacote 105 - Arquitetura SuperApp v2 (scaffold feature/home, feature/read, feature/watch)
# Sobre o main com pacotes 11-104 aplicados. Adiciona os 6 arquivos dos tres
# modulos novos e os 2 documentos de arquitetura, verbatim do zip v2 que o
# Jefferson mandou, e liga os modulos no settings.gradle.kts e no
# app/build.gradle.kts. Nao move tela nenhuma, nao mexe em banco, fontes nem
# player: e o scaffold da migracao incremental. Idempotente e de estado
# parcialmente aplicado; arquivo existente e diferente aborta sem sobrescrever.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()

ARQUIVOS = {'docs/architecture/README.md': '# INKVERSE — arquitetura do SuperApp\n\n**Status:** proposta de arquitetura incremental  \n**Escopo:** Android, Kotlin, Jetpack Compose  \n**Princípio:** uma experiência unificada; domínios e módulos independentes.\n\n## 1. Diagnóstico da base atual\n\nEste documento descreve a estrutura observada no ZIP analisado. Não pressupõe que todos os recursos estejam validados em execução.\n\n- O projeto já é multi-módulo Gradle: `app`, `core:*`, `data`, `domain`, `source-api`, `source-local`, `presentation-*`, `i18n`, `telemetry` e módulos de ícones.\n- O módulo `:app` concentra a composição da aplicação e cerca de 700 arquivos Kotlin em `app/src/main/java`.\n- A navegação principal está em `eu.kanade.tachiyomi.ui.home.HomeScreen.kt`, com seis rotas de topo: Início, Biblioteca, Atualizações, Histórico, Navegar e Mais.\n- A área de anime está majoritariamente em `ui/browse/anime`, enquanto o player está em `ui/player`. Assim, anime e leitura ainda não são módulos de feature independentes.\n- Há contratos de fonte de anime em `:source-api`, armazenamento SQLDelight de anime em `:data` e integração de dependências no `AppGraph`.\n- A tela de biblioteca e histórico já agrega dados de anime (`BibliotecaComAnimes` e `HistoricoComAnimes`), o que é útil para uma experiência unificada, mas deve ser mediado por contratos de domínio e não por dependências entre telas.\n- `TopLevelRoute` ainda não possui uma rota Watch dedicada. A busca e downloads de anime são encaminhados pela área Browse/Início.\n- O `applicationId` é `app.inkverse`, mas o `namespace` e muitos pacotes internos continuam `eu.kanade.tachiyomi` / `mihon`. Isso é uma dívida de identidade técnica, não uma razão para renomear tudo de uma vez.\n- O arquivo `app/google-services.json` identifica o projeto Firebase como `mihonapp`. A configuração deve ser revisada antes de publicar builds próprios do INKVERSE; não reutilizar credenciais/configurações de outro projeto sem autorização.\n\n## 2. Arquitetura-alvo\n\n```text\n:app                         composição, Application, Activity, DI e navegação raiz\n│\n├── :feature:home            dashboard unificado e continuar de onde parou\n├── :feature:discover        descoberta, busca global e recomendações\n├── :feature:read            biblioteca, detalhes, leitor e progresso de leitura\n├── :feature:watch           catálogo de anime, detalhes, episódios e player\n├── :feature:profile         perfil, estatísticas e preferências de consumo\n│\n├── :core:designsystem       tema, tokens, componentes e ícones de marca\n├── :core:navigation         contratos/rotas e integração de navegação\n├── :core:common             utilitários transversais sem regra de negócio\n├── :core:model              modelos compartilhados mínimos (se necessário)\n│\n├── :domain                  casos de uso e contratos de repositório\n├── :data                    implementações, banco, cache e persistência\n├── :source-api              contratos de fontes de leitura e anime\n├── :source-local            fonte de arquivos locais\n├── :core:archive            leitura de arquivos compactados\n└── :telemetry               telemetria opcional e isolada\n```\n\nOs módulos de feature são uma direção de destino, não uma instrução para mover centenas de arquivos em uma única alteração. A primeira implementação deve ser incremental e manter o APK compilável em cada etapa.\n\n## 3. Responsabilidades e limites\n\n### `:feature:read`\n\n- Catálogo e fontes de mangá/HQ/manhwa/manhua.\n- Biblioteca, detalhes, capítulos, downloads e leitor.\n- Estado de leitura e progresso persistidos por contratos de `:domain`.\n- Não deve importar classes de UI de `:feature:watch`.\n\n### `:feature:watch`\n\n- Fontes e catálogo de anime, temporadas, episódios, detalhes e histórico de reprodução.\n- Player MPV/Media3, legendas, controles, Chromecast e opções de reprodução.\n- O player recebe uma solicitação de reprodução por um modelo de domínio estável; não deve conhecer telas de biblioteca ou navegação do módulo Read.\n- TorrServer deve ser uma integração opcional isolada atrás de uma interface de reprodução/fonte, com estados e erros explícitos.\n\n### `:feature:discover`\n\n- Busca unificada e filtros por tipo de mídia.\n- Resultados devem manter o tipo (`Manga`, `Comic`, `Anime`) e o identificador da origem; a descoberta não deve gravar diretamente no banco.\n- Ações como abrir detalhe, adicionar à biblioteca ou iniciar reprodução são encaminhadas por contratos de navegação/casos de uso.\n\n### `:feature:home`\n\n- Dashboard com Continue lendo, Continuar assistindo, novidades e recomendações.\n- Consome resumos agregados de leitura e vídeo por interfaces de domínio.\n- Não acessa diretamente SQLDelight nem classes internas do player.\n\n### `:domain` e `:data`\n\n- `:domain` define modelos, casos de uso e interfaces de repositório; não depende de Compose, Activity ou implementações concretas do banco.\n- `:data` implementa persistência, rede, cache e mapeamentos; não depende de módulos de UI.\n- O banco atual deve ser preservado durante a extração. Migrações SQLDelight devem ser aditivas e testadas com bancos existentes.\n\n## 4. Regras de dependência\n\n| Origem | Pode depender de | Não deve depender de |\n|---|---|---|\n| `:app` | features, core, domain, data | — (é o composition root) |\n| `:feature:*` | `:domain`, `:core:*`, presentation compartilhada | outra feature, `:app` |\n| `:domain` | `:core:common`, modelos Kotlin puros | Android UI, Compose, `:data`, `:app` |\n| `:data` | `:domain`, `:core:common`, APIs de fonte | `:feature:*`, `:app` |\n| `:source-api` | modelos/contratos mínimos | UI e player concreto |\n| `:core:designsystem` | Compose e recursos visuais | domain/data/features |\n\nSe uma tela precisar abrir outra feature, deve emitir uma ação/rota através de um contrato de navegação, não importar a implementação da tela destino.\n\n## 5. Plano de migração\n\n### Fase 0 — estabilizar a base (próxima etapa)\n\n1. Registrar o mapa de módulos e dependências (este documento).\n2. Confirmar builds debug/release e testes existentes em ambiente Android/Gradle.\n3. Inventariar pontos de entrada, rotas, bancos, serviços, workers, player e extensões.\n4. Revisar configuração Firebase, assinatura, IDs e metadados de publicação do INKVERSE.\n5. Criar testes de caracterização para navegação, progresso e persistência antes de mover código.\n\n### Fase 1 — contratos de domínio\n\n1. Definir contratos independentes para `ReadingProgressRepository` e `PlaybackProgressRepository`.\n2. Definir modelos resumidos para o dashboard (`ContinueReadingItem`, `ContinueWatchingItem`).\n3. Encapsular acesso ao banco e às preferências por casos de uso.\n4. Não duplicar tabelas nem introduzir uma segunda fonte de verdade para progresso.\n\n### Fase 2 — extrair Watch\n\n1. Criar `:feature:watch` como Android library Compose.\n2. Mover primeiro componentes puros de apresentação e modelos de UI sem dependências de `:app`.\n3. Depois mover telas de catálogo/detalhes e navegação interna.\n4. Extrair player somente após separar contratos de reprodução, estado e preferências.\n5. Manter API pública pequena; classes internas devem ser `internal` quando possível.\n\n### Fase 3 — extrair Read e Discover\n\n1. Criar `:feature:read` e migrar em fatias: biblioteca, detalhes e leitor.\n2. Criar `:feature:discover` com busca global por adaptadores de domínio.\n3. Manter compatibilidade com fontes e backups durante toda a migração.\n\n### Fase 4 — Home e identidade\n\n1. Criar `:feature:home` consumindo resumos dos domínios Read e Watch.\n2. Consolidar tokens, componentes e ícones no design system INKVERSE.\n3. Implementar navegação raiz para Início, Descobrir, Ler, Assistir e Perfil.\n4. Fazer a navegação por deep links respeitar a feature proprietária do conteúdo.\n\n## 6. Critérios de aceite por extração\n\n- O módulo novo compila isoladamente (`:feature:<nome>:compileDebugKotlin`).\n- `:app` compila e instala após cada fatia.\n- Nenhuma dependência circular entre features.\n- Testes de casos de uso e repositórios cobrem estados de sucesso, vazio, falha e cancelamento.\n- Migrações preservam biblioteca, histórico, progresso, downloads e backups existentes.\n- O player não bloqueia a inicialização da área de leitura quando uma engine opcional falha.\n- Fontes/extensões continuam isoladas e suas permissões/instalações são tratadas explicitamente.\n\n## 7. Riscos prioritários\n\n1. **Módulo `:app` muito grande:** extração em massa pode quebrar DI, recursos, manifests e navegação.\n2. **Banco compartilhado:** leitura e anime coexistem no mesmo app; migrações precisam de testes de upgrade.\n3. **Player nativo:** MPV/FFmpeg/TorrServer aumentam complexidade de ABI, empacotamento e tamanho do APK.\n4. **Extensões de terceiros:** contratos de fonte são superfície de compatibilidade; mudanças exigem versionamento e validação.\n5. **Configuração Firebase:** `google-services.json` aponta para `mihonapp`; revisar antes de habilitar serviços em distribuição própria.\n6. **Licenças e atribuições:** manter avisos e obrigações das dependências herdadas, inclusive bibliotecas nativas e componentes de anime.\n\n## 8. Próxima tarefa de código recomendada\n\nA primeira mudança de código não deve ser a criação de módulos vazios. Deve ser a extração de um contrato de domínio real para o dashboard unificado: leitura e reprodução fornecem seus resumos através de interfaces, e a tela Início apenas renderiza esses dados. Isso cria a primeira fronteira testável e reduz acoplamento sem reescrever o leitor ou o player.\n\n## Estado da implementação\n\nA primeira extração de limites está presente no código em `feature/home`, `feature/read` e `feature/watch`. Os três módulos foram incluídos no `settings.gradle.kts` e ligados ao módulo `app`. Seus contratos são pontos de partida para migrar a navegação e as telas em etapas, sem declarar que a migração já está concluída.\n', 'docs/architecture/DECISIONS.md': '# Decisões de arquitetura — INKVERSE\n\n## ADR-001 — SuperApp modular, migração incremental\n\n- **Status:** aceito como direção de desenvolvimento.\n- **Contexto:** o aplicativo combina leitura e anime, mas grande parte da UI e da integração está concentrada em `:app`.\n- **Decisão:** manter uma única aplicação Android e separar capacidades em features `home`, `discover`, `read`, `watch` e `profile`, apoiadas por `domain`, `data` e `core`.\n- **Consequências positivas:** limites mais claros, testes por feature, possibilidade de evolução independente e menor acoplamento entre leitura e reprodução.\n- **Custos:** mais módulos Gradle, configuração de DI/navegação e migração gradual de recursos/manifests.\n- **Restrições:** não mover código em massa; não duplicar bancos; não permitir dependências feature-to-feature; preservar contratos de extensões e backups.\n\n## ADR-002 — `:app` é o composition root\n\n- **Status:** aceito.\n- **Decisão:** `:app` mantém `Application`, Activities de entrada, configuração global, DI raiz e montagem das rotas. Features não devem depender de `:app`.\n- **Consequência:** integrações entre features passam por contratos de navegação e casos de uso.\n\n## ADR-003 — Leitura e reprodução compartilham dashboard, não implementação\n\n- **Status:** aceito.\n- **Decisão:** a Home pode agregar `ContinueReadingItem` e `ContinueWatchingItem`, mas Read e Watch mantêm seus próprios modelos, repositórios e regras.\n- **Consequência:** a experiência fica unificada sem misturar estado de capítulo com estado de episódio.\n\n## ADR-004 — Preservar persistência durante a extração\n\n- **Status:** aceito.\n- **Decisão:** manter SQLDelight e os dados atuais como fonte de verdade durante a primeira fase. Novos contratos devem encapsular o acesso existente antes de qualquer mudança de schema.\n- **Consequência:** a migração da arquitetura não força migração de dados simultânea.\n\n## Implementação inicial dos limites de feature\n\nA primeira etapa de extração cria `:feature:home`, `:feature:read` e `:feature:watch` como bibliotecas Android independentes. O módulo `:app` é o composition root e depende dos três módulos. Os contratos atuais são deliberadamente pequenos: definem tipos de conteúdo e rotas sem mover ainda telas, banco de dados, fontes ou player.\n\nRegras para a evolução:\n- `:feature:home` pode consumir contratos públicos de Read e Watch, mas não deve acessar seus bancos ou implementações internas.\n- `:feature:read` mantém a experiência de catálogo, detalhes, biblioteca e leitor.\n- `:feature:watch` mantém catálogo, detalhes e reprodução de vídeo.\n- Integrações entre features devem ocorrer por contratos/eventos ou por um módulo de integração explícito; evitar dependência circular.\n- `:app` conecta navegação, DI e dependências concretas. Features não devem depender de `:app`.\n\nEsta etapa é um scaffold de arquitetura, não uma migração completa das telas existentes.\n', 'feature/home/build.gradle.kts': 'plugins {\n    alias(mihonx.plugins.android.library)\n    alias(mihonx.plugins.spotless)\n}\n\nandroid {\n    namespace = "app.inkverse.feature.home"\n}\n\ndependencies {\n    implementation(projects.core.common)\n}\n', 'feature/home/src/main/kotlin/app/inkverse/feature/home/HomeFeatureContract.kt': 'package app.inkverse.feature.home\n\n/** Stable contract for the INKVERSE landing experience. */\npublic enum class HomeDestination {\n    DISCOVER,\n    READ,\n    WATCH,\n    LIBRARY,\n    PROFILE,\n}\n\n/** A lightweight item displayed in a cross-catalogue home section. */\npublic data class HomeContentItem(\n    val id: String,\n    val title: String,\n    val subtitle: String? = null,\n    val artworkUrl: String? = null,\n    val destination: HomeDestination,\n)\n\n/** Sections are supplied by feature repositories; Home does not own catalogue data. */\npublic data class HomeContentSection(\n    val id: String,\n    val title: String,\n    val items: List<HomeContentItem>,\n)\n', 'feature/read/build.gradle.kts': 'plugins {\n    alias(mihonx.plugins.android.library)\n    alias(mihonx.plugins.spotless)\n}\n\nandroid {\n    namespace = "app.inkverse.feature.read"\n}\n\ndependencies {\n    implementation(projects.core.common)\n}\n', 'feature/read/src/main/kotlin/app/inkverse/feature/read/ReadFeatureContract.kt': 'package app.inkverse.feature.read\n\n/** Readable formats supported by the reading experience. */\npublic enum class ReadContentType {\n    MANGA,\n    MANHWA,\n    MANHUA,\n    COMIC,\n}\n\n/** Feature-level navigation requests; storage and source access stay outside the UI. */\npublic sealed interface ReadRoute {\n    public data object Library : ReadRoute\n    public data object Browse : ReadRoute\n    public data class Details(val contentId: Long) : ReadRoute\n    public data class Reader(val contentId: Long, val chapterId: Long) : ReadRoute\n}\n', 'feature/watch/build.gradle.kts': 'plugins {\n    alias(mihonx.plugins.android.library)\n    alias(mihonx.plugins.spotless)\n}\n\nandroid {\n    namespace = "app.inkverse.feature.watch"\n}\n\ndependencies {\n    implementation(projects.core.common)\n}\n', 'feature/watch/src/main/kotlin/app/inkverse/feature/watch/WatchFeatureContract.kt': 'package app.inkverse.feature.watch\n\n/** Video catalogue types exposed by the Watch feature. */\npublic enum class WatchContentType {\n    ANIME,\n    MOVIE,\n    SERIES,\n}\n\n/** Feature-level navigation requests. Playback implementation remains encapsulated. */\npublic sealed interface WatchRoute {\n    public data object Discover : WatchRoute\n    public data object Library : WatchRoute\n    public data class Details(val contentId: String) : WatchRoute\n    public data class Player(val mediaId: String, val episodeId: String? = null) : WatchRoute\n}\n'}

INCLUDES = [
    'include(":feature:home")',
    'include(":feature:read")',
    'include(":feature:watch")',
]
DEPENDENCIAS = [
    "    implementation(projects.feature.home)",
    "    implementation(projects.feature.read)",
    "    implementation(projects.feature.watch)",
]


def falhar(mensagem):
    print("ERRO: " + mensagem)
    sys.exit(1)


def ler(relativo):
    caminho = RAIZ / relativo
    if not caminho.exists():
        return None
    return caminho.read_text(encoding="utf-8")


def conferir_antes():
    for relativo, conteudo in ARQUIVOS.items():
        atual = ler(relativo)
        if atual is not None and atual != conteudo:
            falhar(relativo + " ja existe com conteudo diferente; nada foi alterado.")
    settings = ler("settings.gradle.kts")
    if settings is None:
        falhar("settings.gradle.kts nao encontrado; nada foi alterado.")
    if settings.count('include(":app")') != 1:
        falhar("ancora include do app nao e unica no settings; nada foi alterado.")
    app = ler("app/build.gradle.kts")
    if app is None:
        falhar("app/build.gradle.kts nao encontrado; nada foi alterado.")
    ancora = "dependencies {\n    baselineProfile(projects.baselineProfile)"
    limpo = app
    for linha in DEPENDENCIAS:
        limpo = limpo.replace(linha + "\n", "")
    if limpo.count(ancora) != 1:
        falhar("ancora de dependencias do app nao e unica; nada foi alterado.")
    return settings, app


def aplicar():
    settings, app = conferir_antes()

    for relativo, conteudo in ARQUIVOS.items():
        caminho = RAIZ / relativo
        if caminho.exists():
            print("ja aplicado: " + relativo)
        else:
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_text(conteudo, encoding="utf-8")
            print("adicionado: " + relativo)

    bloco = "\n".join(INCLUDES)
    if 'include(":app")\n' + bloco + "\n" in settings:
        print("ja aplicado: includes no settings.gradle.kts")
    else:
        limpo = settings
        for linha in INCLUDES:
            limpo = limpo.replace(linha + "\n", "")
        novo = limpo.replace(
            'include(":app")\n',
            'include(":app")\n' + bloco + "\n",
            1,
        )
        (RAIZ / "settings.gradle.kts").write_text(novo, encoding="utf-8")
        print("editado: settings.gradle.kts (feature:home/read/watch)")

    bloco_dep = "\n".join(DEPENDENCIAS)
    if "dependencies {\n" + bloco_dep + "\n    baselineProfile" in app:
        print("ja aplicado: dependencias no app/build.gradle.kts")
    else:
        limpo = app
        for linha in DEPENDENCIAS:
            limpo = limpo.replace(linha + "\n", "")
        novo = limpo.replace(
            "dependencies {\n    baselineProfile(projects.baselineProfile)",
            "dependencies {\n" + bloco_dep + "\n    baselineProfile(projects.baselineProfile)",
            1,
        )
        (RAIZ / "app/build.gradle.kts").write_text(novo, encoding="utf-8")
        print("editado: app/build.gradle.kts (feature.home/read/watch)")

    print("Pacote 105 aplicado: arquitetura SuperApp v2 (scaffold home/read/watch).")


if __name__ == "__main__":
    aplicar()
