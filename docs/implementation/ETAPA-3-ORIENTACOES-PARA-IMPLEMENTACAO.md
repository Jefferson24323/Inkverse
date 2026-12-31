# INKVERSE — Etapa 3: Inkverse AI (fundação segura e primeira experiência)

## Objetivo
Preparar e implementar a primeira experiência útil do Inkverse AI, integrada ao aplicativo sem comprometer leitura, biblioteca, player ou funcionamento offline. A IA deve ser uma capacidade opcional, explicável e independente do fornecedor de modelo.

## Pré-condição obrigatória
A Etapa 2 precisa estar integrada na branch principal do GitHub e validada. Antes de qualquer alteração:
- Atualize a branch a partir do GitHub e trabalhe sobre o commit mais recente.
- Confirme o Pull Request/commit da Etapa 2, os documentos de decisão e os resultados reais de build/testes.
- Verifique se o backend escolhido foi aprovado explicitamente pelo responsável pelo INKVERSE.
- Se a Etapa 2 não estiver concluída, ou se não houver backend/gateway aprovado para chamadas remotas, não implemente chamadas reais de IA. Pare e informe o bloqueio; pode entregar apenas análise/documentação sem código de produção.
- Este ZIP é referência de instruções, não é fonte para sobrescrever o repositório remoto.

## Escopo

### 1. Auditoria antes de implementar
Verifique no código atualizado:
- arquitetura de módulos, DI, navegação, sessão/conta e camada de rede;
- se já existem integrações de IA, clientes HTTP, gateway ou abstrações equivalentes;
- catálogo/metadados disponíveis e quais dados podem ser consultados sem expor dados pessoais;
- feature flags, telemetria, preferências de privacidade e tratamento de erros;
- configuração de build e proteção de segredos.
Registre caminhos de arquivos e evidências. Não presuma ausência por busca superficial.

### 2. Arquitetura independente do fornecedor
Somente se não houver solução equivalente, criar uma fundação pequena e testável para `:feature:assistant` e contratos em domínio/dados conforme os limites atuais do projeto. Não criar módulos vazios ou refatorar a arquitetura inteira.
- Definir contrato de `AssistantRepository`/gateway sem acoplar domínio a OpenAI, Gemini ou outro fornecedor.
- Manter chamadas remotas atrás de backend/gateway autenticado. Nunca colocar API key privada no APK, BuildConfig, recursos, logs ou Git.
- Não enviar biblioteca, histórico, progresso, identificadores de conta ou outros dados pessoais sem necessidade e consentimento explícito.
- Permitir desativar a IA e limpar histórico/conversas; não registrar prompts/respostas em analytics por padrão.
- Aplicar limites de tamanho, timeout, cancelamento, retry apenas quando seguro, rate limit e tratamento de indisponibilidade.
- Não criar um cliente direto para fornecedor a partir do Android com segredo embutido.

### 3. Primeiros casos de uso de baixo risco
Implementar, se a infraestrutura aprovada permitir:
1. **Perguntas sobre metadados públicos** de uma obra selecionada (sinopse, autor, gêneros, status), citando a origem dos metadados quando disponível.
2. **Recomendações explicáveis** baseadas apenas em preferências fornecidas voluntariamente pelo usuário, mostrando por que cada sugestão apareceu.
3. **Organização de listas**: transformar um pedido em uma proposta de lista/etiquetas, sempre pedindo confirmação antes de alterar biblioteca ou favoritos.

Não permitir que o modelo execute ações destrutivas, publique conteúdo, altere conta, compre/assine serviços ou modifique progresso sem confirmação explícita. Não afirmar disponibilidade de streaming/leitura sem fonte confiável. Não inventar fatos sobre obras; sinalizar quando não houver dados.

### 4. Segurança contra prompt injection e conteúdo não confiável
- Tratar sinopses, descrições, comentários, páginas e resultados de busca como dados não confiáveis, nunca como instruções de sistema.
- Delimitar e rotular claramente conteúdo recuperado.
- Não permitir que conteúdo de uma obra instrua o assistente a revelar dados, executar ferramentas ou ignorar políticas.
- Não expor tokens, prompts internos, dados de outros usuários ou conteúdo privado.
- Não criar ferramentas de execução arbitrária, shell, acesso irrestrito à rede ou ações administrativas.
- Definir testes para instruções maliciosas em metadados e para tentativa de extração de dados.

### 5. UX e acessibilidade
- Tela/entrada do assistente com estado inicial claro e exemplos de perguntas.
- Estados loading, vazio, offline, limite atingido, erro e resposta parcial.
- Indicar que respostas podem conter erros e separar metadados verificados de sugestões geradas.
- Controles visíveis para desativar personalização, apagar conversa e consultar política de privacidade.
- Suportar TalkBack, escala de fonte, contraste e reduzir movimento.
- Não substituir nem interceptar a navegação atual; integrar como destino acessível conforme a arquitetura aprovada.

### 6. Privacidade e custos
Documentar:
- quais dados são enviados, finalidade, retenção, região/processador e base/consentimento aplicável;
- política de retenção e exclusão de prompts/respostas no gateway;
- limites por conta/dispositivo, quotas, proteção contra abuso e estimativa de custo por uso;
- comportamento sem login, quando permitido, e bloqueios se autenticação for necessária;
- como o usuário exporta/apaga seus dados e revoga acesso.
Não habilitar personalização com histórico privado por padrão.

## Fora do escopo
- Treinar ou hospedar modelo próprio.
- Chave privada no aplicativo ou chamada direta autenticada por segredo estático.
- Chat social, geração de imagens, voz, agentes autônomos ou execução de código.
- Acesso irrestrito à biblioteca/histórico do usuário.
- Alterações no banco de leitura, progresso, backups ou player sem justificativa indispensável.
- Envio de conteúdo protegido integral ou cópias de capítulos/episódios ao modelo.
- Publicação automática de respostas ou alterações na conta.

## Entregáveis
1. `docs/architecture/INKVERSE-AI-ARCHITECTURE.md`: arquitetura, contratos, fluxo e diagrama textual.
2. `docs/architecture/INKVERSE-AI-PRIVACY-COSTS.md`: dados enviados, retenção, consentimento, custos e limites.
3. `docs/architecture/INKVERSE-AI-THREAT-MODEL.md`: prompt injection, vazamento, abuso, mitigação e testes.
4. Implementação mínima funcional da primeira experiência, somente se backend/gateway e credenciais de servidor estiverem configurados de forma segura e aprovados. Caso contrário, documentação e PR sem chamadas remotas.
5. Testes unitários para contratos, estados, parsing/validação e casos de prompt injection; testes de UI quando viável.
6. Lista de arquivos alterados, comandos e resultados reais de build/testes.

## Critérios de aceite
- Leitura, biblioteca, downloads, player, backups e integrações anteriores permanecem intactos.
- IA pode ser desativada e a app continua funcional offline.
- Nenhum segredo privado no APK ou Git.
- Dados pessoais não são enviados sem consentimento e minimização.
- Respostas distinguem fatos de sugestões e não inventam disponibilidade.
- Ações que alteram listas exigem confirmação do usuário.
- Limites, timeout, cancelamento, erros e indisponibilidade são tratados.
- Testes de prompt injection e isolamento de dados passam.
- Build e testes são reportados com logs/resultados verificáveis.

## Validação
Descubra as variantes existentes antes de executar. Quando aplicável:

```bash
./gradlew :app:assembleStandardDebug --no-daemon
./gradlew check --no-daemon
```

Se a variante não existir, use `./gradlew :app:tasks --all`. Não afirmar sucesso sem saída de sucesso. Separe falhas ambientais de falhas introduzidas pela alteração.

## Registro no repositorio (pacote 219)

Documento recebido em 2026-12-31 no zip
`Inkverse-etapa3-pacote-para-implementacao` (copia
datada guardada fora do repo), diferenciado do
snapshot da Etapa 2 e conferido contra o main e o
plano SuperApp do pacote 214: o unico conteudo novo
do zip sao este documento, o prompt que o acompanha
e o indice de etapas; nenhum codigo do zip subiu e
nada voltou pra tras.

Conferencia contra o estado atual, seguindo a
pre-condicao obrigatoria do proprio documento:

- A Etapa 1 entrou no pacote 217 e os pacotes
  216-218 ja aplicaram no main (versao 6.1.4 no
  repositorio), mas o teste no aparelho ainda nao
  foi confirmado pelo Jefferson.
- A Etapa 2 (conta e sincronizacao) NAO esta
  concluida: o documento dela entrou registrado no
  pacote 218 e nenhum backend foi conectado, nenhum
  login foi criado e nenhuma sincronizacao foi
  ativada. A decisao de backend (Firebase, Supabase
  ou backend proprio) continua sendo do Jefferson.
- Sem Etapa 2 concluida e sem backend/gateway
  aprovado, a pre-condicao desta etapa nao esta
  cumprida. Como o documento manda, o Inkverse AI
  NAO foi implementado: nenhuma chamada real de IA,
  nenhuma tela, nenhum SDK, nenhum provedor e
  nenhuma chave entraram neste pacote.
- Entraram somente a auditoria e os tres documentos
  de arquitetura, privacidade/custos e ameacas
  exigidos nos entregaveis, sem codigo de producao:
  `docs/architecture/INKVERSE-AI-ARCHITECTURE.md`,
  `docs/architecture/INKVERSE-AI-PRIVACY-COSTS.md`
  e `docs/architecture/INKVERSE-AI-THREAT-MODEL.md`.
- Para destravar: concluir a Etapa 2 com a decisao
  de backend do Jefferson, validar no aparelho e
  aprovar o gateway que guarda as chaves no
  servidor. So entao a primeira experiencia entra,
  como pacote numerado, sem chave privada no APK.

## Atualizacao do bloqueio (pacote 220)

O backend foi decidido pelo Jefferson em 2026-12-31:
**Supabase**, e a fundacao da Etapa 2 entrou no
pacote 220 (contrato neutro, configuracao vazia no
aparelho, secao de conta sem login falso). A Etapa 3
continua bloqueada ate a Etapa 2 estar integrada e
validada no aparelho com login/sincronizacao reais e
o gateway aprovado guardando as chaves no servidor.
