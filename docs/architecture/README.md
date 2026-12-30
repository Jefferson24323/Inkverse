# INKVERSE — arquitetura do SuperApp

**Status:** proposta de arquitetura incremental  
**Escopo:** Android, Kotlin, Jetpack Compose  
**Princípio:** uma experiência unificada; domínios e módulos independentes.

## 1. Diagnóstico da base atual

Este documento descreve a estrutura observada no ZIP analisado. Não pressupõe que todos os recursos estejam validados em execução.

- O projeto já é multi-módulo Gradle: `app`, `core:*`, `data`, `domain`, `source-api`, `source-local`, `presentation-*`, `i18n`, `telemetry` e módulos de ícones.
- O módulo `:app` concentra a composição da aplicação e cerca de 700 arquivos Kotlin em `app/src/main/java`.
- A navegação principal está em `eu.kanade.tachiyomi.ui.home.HomeScreen.kt`, com seis rotas de topo: Início, Biblioteca, Atualizações, Histórico, Navegar e Mais.
- A área de anime está majoritariamente em `ui/browse/anime`, enquanto o player está em `ui/player`. Assim, anime e leitura ainda não são módulos de feature independentes.
- Há contratos de fonte de anime em `:source-api`, armazenamento SQLDelight de anime em `:data` e integração de dependências no `AppGraph`.
- A tela de biblioteca e histórico já agrega dados de anime (`BibliotecaComAnimes` e `HistoricoComAnimes`), o que é útil para uma experiência unificada, mas deve ser mediado por contratos de domínio e não por dependências entre telas.
- `TopLevelRoute` ainda não possui uma rota Watch dedicada. A busca e downloads de anime são encaminhados pela área Browse/Início.
- O `applicationId` é `app.inkverse`, mas o `namespace` e muitos pacotes internos continuam `eu.kanade.tachiyomi` / `mihon`. Isso é uma dívida de identidade técnica, não uma razão para renomear tudo de uma vez.
- O arquivo `app/google-services.json` identifica o projeto Firebase como `mihonapp`. A configuração deve ser revisada antes de publicar builds próprios do INKVERSE; não reutilizar credenciais/configurações de outro projeto sem autorização.

## 2. Arquitetura-alvo

```text
:app                         composição, Application, Activity, DI e navegação raiz
│
├── :feature:home            dashboard unificado e continuar de onde parou
├── :feature:discover        descoberta, busca global e recomendações
├── :feature:read            biblioteca, detalhes, leitor e progresso de leitura
├── :feature:watch           catálogo de anime, detalhes, episódios e player
├── :feature:profile         perfil, estatísticas e preferências de consumo
│
├── :core:designsystem       tema, tokens, componentes e ícones de marca
├── :core:navigation         contratos/rotas e integração de navegação
├── :core:common             utilitários transversais sem regra de negócio
├── :core:model              modelos compartilhados mínimos (se necessário)
│
├── :domain                  casos de uso e contratos de repositório
├── :data                    implementações, banco, cache e persistência
├── :source-api              contratos de fontes de leitura e anime
├── :source-local            fonte de arquivos locais
├── :core:archive            leitura de arquivos compactados
└── :telemetry               telemetria opcional e isolada
```

Os módulos de feature são uma direção de destino, não uma instrução para mover centenas de arquivos em uma única alteração. A primeira implementação deve ser incremental e manter o APK compilável em cada etapa.

## 3. Responsabilidades e limites

### `:feature:read`

- Catálogo e fontes de mangá/HQ/manhwa/manhua.
- Biblioteca, detalhes, capítulos, downloads e leitor.
- Estado de leitura e progresso persistidos por contratos de `:domain`.
- Não deve importar classes de UI de `:feature:watch`.

### `:feature:watch`

- Fontes e catálogo de anime, temporadas, episódios, detalhes e histórico de reprodução.
- Player MPV/Media3, legendas, controles, Chromecast e opções de reprodução.
- O player recebe uma solicitação de reprodução por um modelo de domínio estável; não deve conhecer telas de biblioteca ou navegação do módulo Read.
- TorrServer deve ser uma integração opcional isolada atrás de uma interface de reprodução/fonte, com estados e erros explícitos.

### `:feature:discover`

- Busca unificada e filtros por tipo de mídia.
- Resultados devem manter o tipo (`Manga`, `Comic`, `Anime`) e o identificador da origem; a descoberta não deve gravar diretamente no banco.
- Ações como abrir detalhe, adicionar à biblioteca ou iniciar reprodução são encaminhadas por contratos de navegação/casos de uso.

### `:feature:home`

- Dashboard com Continue lendo, Continuar assistindo, novidades e recomendações.
- Consome resumos agregados de leitura e vídeo por interfaces de domínio.
- Não acessa diretamente SQLDelight nem classes internas do player.

### `:domain` e `:data`

- `:domain` define modelos, casos de uso e interfaces de repositório; não depende de Compose, Activity ou implementações concretas do banco.
- `:data` implementa persistência, rede, cache e mapeamentos; não depende de módulos de UI.
- O banco atual deve ser preservado durante a extração. Migrações SQLDelight devem ser aditivas e testadas com bancos existentes.

## 4. Regras de dependência

| Origem | Pode depender de | Não deve depender de |
|---|---|---|
| `:app` | features, core, domain, data | — (é o composition root) |
| `:feature:*` | `:domain`, `:core:*`, presentation compartilhada | outra feature, `:app` |
| `:domain` | `:core:common`, modelos Kotlin puros | Android UI, Compose, `:data`, `:app` |
| `:data` | `:domain`, `:core:common`, APIs de fonte | `:feature:*`, `:app` |
| `:source-api` | modelos/contratos mínimos | UI e player concreto |
| `:core:designsystem` | Compose e recursos visuais | domain/data/features |

Se uma tela precisar abrir outra feature, deve emitir uma ação/rota através de um contrato de navegação, não importar a implementação da tela destino.

## 5. Plano de migração

### Fase 0 — estabilizar a base (próxima etapa)

1. Registrar o mapa de módulos e dependências (este documento).
2. Confirmar builds debug/release e testes existentes em ambiente Android/Gradle.
3. Inventariar pontos de entrada, rotas, bancos, serviços, workers, player e extensões.
4. Revisar configuração Firebase, assinatura, IDs e metadados de publicação do INKVERSE.
5. Criar testes de caracterização para navegação, progresso e persistência antes de mover código.

### Fase 1 — contratos de domínio

1. Definir contratos independentes para `ReadingProgressRepository` e `PlaybackProgressRepository`.
2. Definir modelos resumidos para o dashboard (`ContinueReadingItem`, `ContinueWatchingItem`).
3. Encapsular acesso ao banco e às preferências por casos de uso.
4. Não duplicar tabelas nem introduzir uma segunda fonte de verdade para progresso.

### Fase 2 — extrair Watch

1. Criar `:feature:watch` como Android library Compose.
2. Mover primeiro componentes puros de apresentação e modelos de UI sem dependências de `:app`.
3. Depois mover telas de catálogo/detalhes e navegação interna.
4. Extrair player somente após separar contratos de reprodução, estado e preferências.
5. Manter API pública pequena; classes internas devem ser `internal` quando possível.

### Fase 3 — extrair Read e Discover

1. Criar `:feature:read` e migrar em fatias: biblioteca, detalhes e leitor.
2. Criar `:feature:discover` com busca global por adaptadores de domínio.
3. Manter compatibilidade com fontes e backups durante toda a migração.

### Fase 4 — Home e identidade

1. Criar `:feature:home` consumindo resumos dos domínios Read e Watch.
2. Consolidar tokens, componentes e ícones no design system INKVERSE.
3. Implementar navegação raiz para Início, Descobrir, Ler, Assistir e Perfil.
4. Fazer a navegação por deep links respeitar a feature proprietária do conteúdo.

## 6. Critérios de aceite por extração

- O módulo novo compila isoladamente (`:feature:<nome>:compileDebugKotlin`).
- `:app` compila e instala após cada fatia.
- Nenhuma dependência circular entre features.
- Testes de casos de uso e repositórios cobrem estados de sucesso, vazio, falha e cancelamento.
- Migrações preservam biblioteca, histórico, progresso, downloads e backups existentes.
- O player não bloqueia a inicialização da área de leitura quando uma engine opcional falha.
- Fontes/extensões continuam isoladas e suas permissões/instalações são tratadas explicitamente.

## 7. Riscos prioritários

1. **Módulo `:app` muito grande:** extração em massa pode quebrar DI, recursos, manifests e navegação.
2. **Banco compartilhado:** leitura e anime coexistem no mesmo app; migrações precisam de testes de upgrade.
3. **Player nativo:** MPV/FFmpeg/TorrServer aumentam complexidade de ABI, empacotamento e tamanho do APK.
4. **Extensões de terceiros:** contratos de fonte são superfície de compatibilidade; mudanças exigem versionamento e validação.
5. **Configuração Firebase:** `google-services.json` aponta para `mihonapp`; revisar antes de habilitar serviços em distribuição própria.
6. **Licenças e atribuições:** manter avisos e obrigações das dependências herdadas, inclusive bibliotecas nativas e componentes de anime.

## 8. Próxima tarefa de código recomendada

A primeira mudança de código não deve ser a criação de módulos vazios. Deve ser a extração de um contrato de domínio real para o dashboard unificado: leitura e reprodução fornecem seus resumos através de interfaces, e a tela Início apenas renderiza esses dados. Isso cria a primeira fronteira testável e reduz acoplamento sem reescrever o leitor ou o player.

## Estado da implementação

A primeira extração de limites está presente no código em `feature/home`, `feature/read` e `feature/watch`. Os três módulos foram incluídos no `settings.gradle.kts` e ligados ao módulo `app`. Seus contratos são pontos de partida para migrar a navegação e as telas em etapas, sem declarar que a migração já está concluída.
