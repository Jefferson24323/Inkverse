# INKVERSE — Etapa 2: conta e sincronização (fundação e decisão técnica)

## Objetivo
Preparar a arquitetura segura de conta Inkverse e sincronização entre dispositivos, sem comprometer o funcionamento local. Esta etapa começa com auditoria e prova de conceito; não deve ativar sincronização real nem exigir login até que a escolha do backend e os contratos estejam aprovados.

## Pré-condição obrigatória
A Etapa 1 deve estar integrada na branch principal do GitHub e compilando. Antes de qualquer alteração:
- Atualize a branch de trabalho a partir da versão mais recente do repositório remoto.
- Confirme o commit da Etapa 1 e leia o relatório de build/testes.
- Não substitua arquivos mais novos do GitHub pelos arquivos deste ZIP. Este ZIP é referência e contém as instruções da etapa.
- Se a Etapa 1 não estiver concluída, pare e informe isso; não aplique a Etapa 2 sobre uma base antiga.

## Escopo

### 1. Auditoria do estado atual
Inspecione o repositório atualizado e confirme:
- autenticação, Firebase/Supabase, APIs, endpoints e SDKs já existentes;
- módulos de domínio, dados, DI, navegação e armazenamento de preferências;
- identificadores estáveis e modelos existentes para biblioteca, favoritos e progresso;
- compatibilidade dos backups e comportamento offline;
- configuração de build, flavors e arquivos de configuração/segredos.

Não conclua que algo inexiste apenas porque não apareceu numa busca superficial. Registre caminhos e evidências.

### 2. Comparação documentada de backend
Compare pelo menos Firebase, Supabase e backend próprio, considerando:
- custo e limites gratuitos/pagos para um app Android;
- disponibilidade/região e latência para usuários no Brasil;
- autenticação, recuperação de conta e provedores de login;
- banco, regras de autorização, isolamento por usuário e segurança;
- sincronização offline, conflitos, filas e observabilidade;
- portabilidade/exportação de dados, LGPD, exclusão e retenção;
- manutenção, complexidade operacional e risco de dependência do fornecedor.

Use documentação oficial atualizada e cite links/data no relatório. Não escolha um backend apenas por preferência pessoal. Se a decisão depender do dono do produto, apresente recomendação fundamentada e registre a decisão como pendente.

### 3. Contratos neutros e desenho de sincronização
Somente se a auditoria confirmar que não há contrato equivalente:
- propor interfaces de domínio independentes do fornecedor para identidade, sessão e sincronização;
- definir entidades candidatas para primeira sincronização: preferências, listas/favoritos e progresso;
- especificar IDs estáveis, versão/updatedAt, tombstones para exclusões, idempotência e resolução de conflitos;
- definir fila local, retry com backoff, estado de sincronização e comportamento offline;
- manter arquivos de mídia fora da sincronização automática;
- manter login opcional e leitura/biblioteca locais sem conta.

Não adicionar SDK de backend nesta etapa, a menos que já exista decisão aprovada no repositório. Não criar telas de login falsas ou botões sem funcionamento.

### 4. Segurança e privacidade
Documentar:
- fluxo de autenticação e renovação/revogação de sessão;
- uso de Android Keystore para segredos/tokens locais, se aplicável;
- autorização no servidor (nunca confiar só em filtros do cliente);
- minimização de dados, consentimento, exportação e exclusão de conta;
- threat model básico e proteção contra vazamento entre contas.

Nunca incluir chaves privadas, tokens, service-role keys, arquivos de credenciais ou endpoints secretos no Git/APK. Se encontrar credenciais existentes, não as copiar; registrar o risco e orientar rotação/remoção segura.

## Fora do escopo
- Não conectar Firebase/Supabase nem criar infraestrutura de produção sem decisão explícita.
- Não implementar login real, sincronização remota ou migração de dados nesta etapa.
- Não alterar schemas SQLDelight, IDs, backups, modelos persistidos ou progresso.
- Não sincronizar mídia/arquivos.
- Não quebrar ou substituir integrações AniList/MyAnimeList/Kitsu/Shikimori/Bangumi/Simkl.
- Não refatorar módulos em massa.

## Entregáveis
1. `docs/architecture/ACCOUNT-SYNC-DECISION.md`: comparação e recomendação de backend, fontes oficiais, riscos e decisão pendente/aprovada.
2. `docs/architecture/ACCOUNT-SYNC-DESIGN.md`: diagrama textual, contratos propostos, entidades, sincronização, conflitos, offline e privacidade.
3. `docs/architecture/ACCOUNT-SYNC-THREAT-MODEL.md`: ameaças principais, mitigação e responsabilidades cliente/servidor.
4. Lista exata dos arquivos alterados e justificativa.
5. Build e testes executados com resultados reais.

Se houver contratos neutros úteis e compatíveis, implementar apenas a fundação mínima, testada e sem dependência de fornecedor. Caso contrário, entregar somente a documentação técnica e explicar por quê.

## Critérios de aceite
- App continua utilizável sem login e sem rede.
- Nenhuma alteração de banco/migração/backup nesta etapa.
- Nenhum segredo ou credencial adicionado.
- Decisão de backend sustentada por documentação oficial atual.
- Conflitos, exclusões, offline e isolamento entre usuários tratados no desenho.
- Build/testes reportados honestamente; falhas ambientais separadas de falhas de código.

## Validação
Executar os comandos disponíveis no repositório, incluindo quando aplicável:

```bash
./gradlew :app:assembleStandardDebug --no-daemon
./gradlew check --no-daemon
```

Se a variante não existir, descobrir a variante debug correta com `./gradlew :app:tasks --all`. Não afirmar sucesso sem saída de sucesso.

## Registro no repositorio (pacote 218)

Documento recebido em 2026-12-31 no zip
`Inkverse-etapa2-pacote-para-implementacao` (copia
datada guardada fora do repo), diferenciado do snapshot
da Etapa 1 e conferido contra o main e o plano SuperApp
do pacote 214: o unico conteudo novo do zip sao este
documento e o prompt que o acompanha; nenhum codigo do
zip subiu e nada voltou pra tras.

Conferencia contra o estado atual, seguindo a
pre-condicao obrigatoria do proprio documento:

- A Etapa 1 (pacote 217) ainda nao estava integrada e
  validada no main quando este registro entrou, e a
  compilacao nao foi afirmada (o ambiente nao baixa o
  Gradle; validacao e Aplicar pacote verde + Montar +
  aparelho). Por isso a Etapa 2 NAO foi aplicada sobre
  base antiga: nenhum backend foi conectado, nenhum
  login foi criado e nenhuma sincronizacao foi ativada.
- Conta/sincronizacao continua esperando a decisao de
  backend do Jefferson (Firebase, Supabase ou backend
  proprio), como o documento e o plano do pacote 214
  registram. Sem essa decisao, nao entra SDK, tela de
  login nem contrato de sincronizacao.
- Sem migracao, sem tocar banco, backups, progresso ou
  as integracoes de monitoramento existentes.

## Decisao de backend e fundacao (pacote 220)

Em 2026-12-31 o Jefferson decidiu o backend:
**Supabase**. A fundacao entrou no pacote 220 sem
conectar nada de verdade: contrato neutro de conta
(`eu.kanade.domain.account`), configuracao vazia por
padrao guardada so no aparelho (URL e chave publica
anon coladas pelo dono; service_role recusada e
nunca no aplicativo), secao Configuracoes > Conta
INKVERSE mostrando o estado real sem tela falsa de
login, e os entregaveis
`docs/architecture/ACCOUNT-SYNC-DECISION.md`,
`ACCOUNT-SYNC-DESIGN.md` e
`ACCOUNT-SYNC-THREAT-MODEL.md`, mais o passo a passo
`docs/implementation/ETAPA-2-SUPABASE-PASSO-A-PASSO.md`.
Login, tabelas/RLS e sincronizacao real entram nas
proximas fatias, depois que o projeto Supabase do
dono existir. Local-first segue valendo: sem conta,
o app funciona inteiro.
