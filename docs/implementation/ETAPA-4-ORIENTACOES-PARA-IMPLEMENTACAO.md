# INKVERSE — Etapa 4: Comunidade (fundação social segura)

## Objetivo
Adicionar uma primeira experiência comunitária ao INKVERSE, permitindo que pessoas descubram publicações e conversem sobre obras, sem transformar o app em uma rede social invasiva. A implementação deve respeitar privacidade, segurança, direitos autorais e a arquitetura já existente.

## Pré-condições obrigatórias
- Etapas 1, 2 e 3 devem estar integradas ao branch principal e validadas.
- Atualizar a partir do repositório GitHub remoto e usar o commit mais recente.
- Confirmar autenticação, backend, regras de autorização, política de privacidade e estratégia de moderação aprovadas.
- Se backend/autenticação/moderação não estiverem prontos, não criar comunidade remota fictícia nem armazenar dados inseguros. Entregar auditoria, contratos e plano de implementação; bloquear publicação de recursos sociais até a infraestrutura estar aprovada.
- Este pacote é referência documental. Nunca sobrescrever o GitHub com uma cópia antiga do ZIP.

## Auditoria inicial
Mapear e registrar evidências de: sessão e identidade; perfis e preferências; backend/API; banco e migrações; navegação; notificações; upload de imagens; denúncias e bloqueios já existentes; feature flags; analytics; regras de segurança e testes. Verificar se já existe funcionalidade equivalente antes de criar qualquer módulo.

## Escopo funcional inicial
### 1. Perfil comunitário mínimo
- Nome de exibição e avatar opcional.
- Bio opcional com limite de tamanho.
- Preferências de visibilidade claras.
- Não exibir e-mail, identificadores internos, progresso de leitura ou biblioteca por padrão.
- Permitir editar e excluir o perfil e encerrar sessões.

### 2. Feed e publicações
- Feed paginado de publicações relacionadas a obras, com estados vazio, carregando, offline e erro.
- Publicações em texto curto e referência a obra/metadados públicos; anexos somente após avaliação de armazenamento, moderação e direitos autorais.
- Curtidas e comentários simples, com prevenção de spam e limites de frequência.
- Não permitir upload ou compartilhamento de capítulos, páginas digitalizadas, episódios, links de fontes não autorizadas ou cópias integrais de obras protegidas.
- Ordenação cronológica como padrão; qualquer recomendação personalizada deve ser opcional e explicável.

### 3. Segurança e moderação desde o início
- Denunciar publicação, comentário e perfil, com categorias e fluxo de confirmação.
- Bloquear e silenciar usuários; conteúdo bloqueado não deve reaparecer por cache, busca ou notificações.
- Ferramentas administrativas apenas no backend, com autorização por função, auditoria e princípio do menor privilégio. Nunca embutir credenciais de moderação no APK.
- Rate limits, proteção contra spam, validação de payloads, limites de tamanho e sanitização de conteúdo.
- Política de conteúdo, termos comunitários, processo de recurso e canal de suporte documentados antes de abrir a comunidade ao público.
- Não publicar automaticamente conteúdo produzido pela IA.

### 4. Privacidade e dados
- Minimizar os dados pessoais; não expor e-mail, localização precisa, contatos ou histórico privado.
- Obter consentimento quando necessário e explicar o que é público.
- Definir retenção e exclusão para perfil, publicações, comentários, denúncias e logs.
- Implementar exportação/exclusão conforme os recursos e obrigações aplicáveis.
- Notificações opt-in, com prévia configurável e sem conteúdo sensível na tela bloqueada por padrão.

### 5. UX e acessibilidade
- Interface premium coerente com o design system existente.
- Estados de rede e ações com feedback acessível; suporte a TalkBack, fonte ampliada e contraste.
- Não substituir a navegação atual nem prejudicar leitor, biblioteca, player ou uso offline.
- Feature flag para habilitar a comunidade gradualmente e desligá-la sem afetar o restante do app.

## Arquitetura e qualidade
- Reutilizar contratos, DI, navegação, rede e design system existentes; não criar módulos vazios.
- Separar domínio, dados e apresentação conforme convenções reais do repositório.
- Toda autorização deve ser validada no servidor; ocultar botão no cliente não é controle de segurança.
- Evitar migrações em bancos existentes de leitura/progresso. Usar armazenamento social isolado quando tecnicamente apropriado.
- Testar autorização, bloqueio, denúncias, rate limits, paginação, falhas de rede, cache e exclusão.
- Não registrar texto privado de mensagens/publicações em analytics por padrão.

## Fora do escopo desta etapa
- Mensagens privadas/DMs, chamadas de voz/vídeo, grupos, lives e marketplace.
- Publicação automática por IA.
- Ranking competitivo, monetização ou anúncios.
- Upload de mídia livre sem política, moderação e proteção contra abuso.
- Acesso público à biblioteca, histórico ou progresso de leitura.

## Entregáveis
1. `docs/architecture/INKVERSE-COMMUNITY-ARCHITECTURE.md` com fluxo, componentes, contratos e diagrama.
2. `docs/architecture/INKVERSE-COMMUNITY-SAFETY-PRIVACY.md` com política de dados, moderação, denúncia, bloqueio, retenção e exclusão.
3. Implementação mínima vertical (perfil + feed + publicação/comentário + denúncia/bloqueio) apenas se a infraestrutura estiver pronta e aprovada. Caso contrário, PR documental sem habilitar recursos remotos.
4. Testes unitários, integração e UI aplicáveis, com evidência de resultados.
5. Relatório de arquivos, decisões, riscos, comandos e resultados reais de build/testes.

## Critérios de aceite
- Etapas anteriores preservadas e validadas.
- Nenhuma informação privada exposta por padrão.
- Bloqueio e denúncia funcionam de ponta a ponta e são autorizados no servidor.
- Limites anti-spam e validação de conteúdo implementados.
- Conteúdo protegido não pode ser enviado como cópia integral.
- Usuário consegue controlar visibilidade, notificações e exclusão.
- Comunidade pode ser desativada por feature flag.
- Sem credenciais administrativas ou segredos no APK/Git.
- Build e testes reportados com logs verificáveis; falhas ambientais separadas das falhas de código.

## Validação
Descubra tarefas e variantes existentes antes de executar. Quando aplicável:

```bash
./gradlew :app:assembleStandardDebug --no-daemon
./gradlew check --no-daemon
```

Se a variante não existir, use `./gradlew :app:tasks --all`. Não declarar build ou testes aprovados sem saída de sucesso.


---

## Conferencia INKVERSE (pacote 222, 2026-12-31)

Documento recebido em zip do Jefferson, copia datada em
`repo-zip/Inkverse-etapa4-pacote-para-implementacao-2026-12-31.zip`,
diferenciado do snapshot da Etapa 3 (prefixo removido):
o unico conteudo novo sao este documento, o prompt que o
acompanha e a linha da Etapa 4 no indice de etapas;
nenhum codigo do zip subiu e nada voltou pra tras.

**Bloqueio confirmado**: as pre-condicoes nao estao
cumpridas. A Etapa 1 entrou no pacote 217; a Etapa 2
(conta/sincronizacao, Supabase decidido no pacote 220)
foi adiada pelo Jefferson em 2026-12-31 ("deixa a conta
por ultimo") — so a fundacao sem conectar nada existe,
sem login, tabelas ou sincronizacao; a Etapa 3
(Inkverse AI) segue bloqueada atras dela. Nao ha
autenticacao, backend, regras de autorizacao, politica
de privacidade comunitaria nem estrategia de moderacao
aprovadas. Como o documento manda, nenhuma comunidade
remota ficticia, tela social, feed, publicacao,
comentario, denuncia/bloqueio ou dado social entrou.
Entregue so o registro documental: este documento com a
conferencia, `docs/architecture/INKVERSE-COMMUNITY-ARCHITECTURE.md`
e `docs/architecture/INKVERSE-COMMUNITY-SAFETY-PRIVACY.md`.
Para destravar: conta por ultimo concluida e validada
(Etapa 2 integrada), Etapa 3 validada, e backend,
autorizacao no servidor e moderacao aprovados pelo
Jefferson — ai a implementacao minima vertical entra em
pacotes numerados, sem credencial administrativa no APK.
