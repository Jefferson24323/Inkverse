# INKVERSE — roteiro de evolução para SuperApp

**Direção:** SuperApp completo, identidade visual premium e evolução gradual.  
**Regra principal:** preservar leitura, biblioteca, fontes, player, backups e integrações existentes; cada capacidade nova entra como módulo independente e pode ser desativada sem comprometer o núcleo.

## 1. Diagnóstico do repositório analisado

- Aplicativo Android em Kotlin com Jetpack Compose.
- Estrutura Gradle modular com `:app`, `:domain`, `:data`, `:feature:home`, `:feature:read` e `:feature:watch`, além de módulos `core` e `presentation`.
- `:app` é definido como composition root; as features não devem depender de `:app` nem umas das outras.
- A arquitetura documentada determina persistência local existente como fonte de verdade durante a primeira migração, sem duplicar bancos ou alterar schemas em massa.
- Há documentação de dashboard unificado, descoberta, recomendações, aprendizagem/persistência de preferências, progresso de leitura e fronteira de Watch.
- O README descreve o produto principalmente como leitor de quadrinhos Android baseado no Mihon. A evolução para SuperApp precisa atualizar essa descrição quando os recursos estiverem realmente entregues.
- Na busca estática realizada, não foi identificada uma implementação completa de autenticação própria, backend social, sincronização geral em nuvem ou gateway de IA. Isso não prova ausência em todos os caminhos do projeto; cada integração deve ser confirmada antes de escolher uma tecnologia.

## 2. Princípios de arquitetura

1. **Local-first:** leitura e biblioteca continuam utilizáveis sem login ou conexão.
2. **Módulos isolados:** cada capacidade possui contratos em `:domain`, implementações em `:data` e UI em um módulo `:feature`.
3. **Sem dependências circulares:** comunicação entre features por contratos/casos de uso ou eventos compartilhados.
4. **Compatibilidade:** não quebrar IDs, backups, banco SQLDelight, extensões, progresso e preferências atuais.
5. **Segurança desde o início:** tokens fora do código-fonte, regras de acesso no servidor, armazenamento seguro de credenciais, rate limiting e proteção contra abuso.
6. **Integrações legais:** filmes e séries devem ser descobertos/reproduzidos por provedores autorizados, APIs licenciadas ou conteúdo do próprio usuário; não incluir fontes piratas.
7. **Entrega incremental:** cada etapa deve compilar, ter testes e poder ser revertida separadamente.

## 3. Mapa de módulos proposto

```text
:app                         Composition root, DI, navegação global
:feature:home                Dashboard e agregação de conteúdo
:feature:read                Catálogo, biblioteca e leitor existentes
:feature:watch               Catálogo e player existentes
:feature:discover            Busca e descoberta unificada
:feature:assistant           UI do Inkverse AI
:feature:community           Perfil, feed, comentários e denúncias
:feature:tools               Ferramentas e utilitários
:feature:profile             Conta, preferências e dispositivos
:domain                      Contratos, modelos e casos de uso
:data                        Repositórios e adaptadores locais/remotos
:core:*                      Navegação, rede, segurança e utilitários comuns
```

Os novos módulos são uma proposta, não módulos já existentes. Criá-los apenas quando a etapa correspondente começar. Evitar criar módulos vazios antecipadamente.

## 4. Etapas de implementação

### Etapa 0 — estabilização e linha de base

- Criar uma branch de trabalho e registrar o commit/versão de origem.
- Executar build e testes disponíveis; registrar falhas preexistentes sem misturá-las com novas alterações.
- Mapear rotas atuais, banco, modelos de progresso, backups, preferências, DI e pontos de extensão.
- Conferir segredos/configurações de serviços e garantir que credenciais privadas não estejam no APK nem no Git.
- Definir testes de regressão para abrir app, navegar, ler, reproduzir, baixar e restaurar backup.

**Aceite:** build de referência reproduzível e lista de riscos/limitações conhecida.

### Etapa 1 — experiência premium e navegação

- Definir tokens de design: cores semânticas, tipografia, espaçamento, raios, elevação, motion e estados.
- Preservar roxo/ciano como assinatura, com contraste acessível e opção de reduzir animações.
- Criar navegação principal consistente: Início, Explorar, Biblioteca, Comunidade e Perfil; ferramentas e IA entram como destinos acessíveis sem sobrecarregar a barra.
- Melhorar estados de carregamento, erro, vazio, offline e skeletons.
- Personalização: tema, cor de destaque, densidade, layout de cards e ordem de seções, persistidos localmente.

**Aceite:** navegação previsível, acessibilidade básica, preferências persistentes e regressão visual validada em diferentes tamanhos de tela.

### Etapa 2 — conta e sincronização entre dispositivos

- Definir backend após uma prova de conceito comparando Firebase e Supabase (ou backend próprio), considerando custo, região, regras, manutenção e exportação de dados.
- Criar identidade Inkverse independente de AniList/MyAnimeList; login opcional para recursos de nuvem.
- Sincronizar primeiro preferências, listas, favoritos e progresso; não sincronizar arquivos de mídia por padrão.
- Implementar fila offline, IDs estáveis, timestamps/versionamento, retry com backoff e resolução explícita de conflitos.
- Oferecer exportar/apagar conta e dados; proteger tokens com Android Keystore.
- Projetar minimização de dados e consentimento conforme LGPD.

**Aceite:** dois dispositivos convergem sem apagar progresso; uso local continua funcionando quando o serviço está indisponível.

### Etapa 3 — Inkverse AI

- Criar `:feature:assistant` e contratos de domínio independentes do fornecedor de IA.
- Começar com casos de baixo risco: busca em catálogo, recomendações explicáveis, organização de listas e perguntas sobre dados públicos da obra.
- Usar gateway/backend para chaves e limites; nunca embutir chave privada no APK.
- Enviar ao modelo somente o contexto mínimo, com consentimento; permitir limpar histórico e desativar personalização.
- Respostas devem distinguir metadados confirmados de sugestões geradas; não inventar disponibilidade de conteúdo.

**Aceite:** chamadas autenticadas, limite de uso, tratamento de falhas, controles de privacidade e testes de prompt injection/contexto não confiável.

### Etapa 4 — comunidade

- Criar perfis públicos opcionais, seguir usuários, listas compartilháveis, avaliações e comentários.
- Adicionar bloquear, silenciar, denunciar, moderação administrativa e limites anti-spam antes de abrir publicação pública.
- Definir política de conteúdo, privacidade e exclusão; não publicar automaticamente histórico ou biblioteca privada.
- Começar com listas e avaliações; feed e mensagens privadas ficam para etapa posterior.

**Aceite:** controles de segurança/moderação funcionais e dados privados nunca expostos por padrão.

### Etapa 5 — filmes e séries

- Reaproveitar a experiência Watch sem misturar modelos de episódio com capítulos de mangá.
- Criar catálogo unificado com origem, licença, região e disponibilidade claramente identificadas.
- Priorizar provedores oficiais, catálogos públicos autorizados e reprodução de arquivos locais do usuário.
- Separar metadados, fontes e player; nunca prometer que uma obra está disponível sem confirmação do provedor.

**Aceite:** origem e direitos identificáveis, retomada de reprodução preservada e nenhum provedor não autorizado incluído.

### Etapa 6 — ferramentas úteis e acabamento

- Ferramentas independentes e opt-in: calendário pessoal de lançamentos, conversor de unidades, temporizador, notas, listas e lembretes locais.
- Notificações configuráveis, com canais Android e controles de frequência.
- Painel de privacidade, diagnóstico, consumo de armazenamento e gerenciamento de dispositivos.
- Telemetria mínima e opt-in quando não for estritamente necessária; sem coletar conteúdo privado.

**Aceite:** cada ferramenta funciona isoladamente e pode ser removida/desativada sem afetar leitura ou vídeo.

## 5. Ordem recomendada

| Ordem | Entrega | Motivo |
|---|---|---|
| 0 | Estabilização e auditoria | Evita quebrar recursos existentes |
| 1 | Design system e navegação | Dá unidade visual e base às próximas telas |
| 2 | Conta e sincronização | Cria identidade e infraestrutura compartilhada |
| 3 | IA | Usa catálogo e conta já organizados |
| 4 | Comunidade | Exige identidade, segurança e moderação |
| 5 | Filmes e séries | Expande catálogo mantendo limites de origem/licença |
| 6 | Ferramentas e refinamento | Completa o ecossistema com baixo acoplamento |

## 6. Critérios gerais de qualidade

- Build e testes automatizados passam na CI para cada etapa.
- Nenhuma regressão em leitura, reprodução, downloads, backup/restauração e integrações existentes.
- Sem segredos no repositório; dependências e licenças revisadas.
- Estados offline/erro/loading tratados nas telas novas.
- Acessibilidade: contraste, escala de fonte, TalkBack e reduzir movimento.
- Migrações de banco versionadas e testadas com dados de versões anteriores.
- Funcionalidades remotas degradam com segurança quando o backend está fora do ar.

## 7. Próxima tarefa concreta

A primeira alteração de código deve ser a Etapa 0: preparar a branch, executar a compilação de referência e mapear navegação/DI/persistência. Depois disso, iniciar o design system sem alterar o banco. Não adicionar Firebase/Supabase ou SDK de IA antes da prova de conceito e da decisão documentada.

## 8. Fora do escopo inicial

- Reescrever o leitor ou o player.
- Migrar o banco local inteiro para nuvem.
- Sincronizar arquivos de mídia automaticamente.
- Feed social com mensagens privadas na primeira versão.
- Embutir chaves de IA ou credenciais de provedores no aplicativo.
