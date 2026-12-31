# Etapa 11 — Segurança avançada (pacote 243, primeira fatia)

Auditoria feita sobre o código real, sem presumir etapas
anteriores. Conta por último (decisão do proprietário) e
Etapa 6 dispensada seguem valendo. Este documento não afirma
que o app é "100% seguro" e não contém segredo, dado pessoal
nem instrução explorável.

## Inventário (dados e superfícies)

- Dados locais: biblioteca, histórico, progresso, categorias
  (inclusive protegidas por biometria), downloads, anotações,
  preferências e backup manual/automático em arquivo.
- Segredos só no aparelho: tokens de trackers vinculados
  manualmente, chave do OpenSubtitles do usuário, URL e chave
  pública do Supabase vazias por padrão (chave de serviço é
  recusada pela tela), cookies de fontes/WebView. Nenhuma
  chave privada ou token do projeto embutido no aplicativo.
- Superfícies: extensões de terceiros instaladas pelo
  usuário (código fora do app), lojas de extensões de mangá
  e anime, fontes e WebView, deep links (adicionar loja,
  login de tracker, abrir backup .tachibk, busca/compartilhar
  texto), FileProvider, permissões de instalar/remover
  pacotes e consultar pacotes, provedor Shizuku, rede das
  fontes, atualizações pelo GitHub Releases e serviços do
  Firebase herdados (google-services ainda do projeto
  original, revisão pendente de decisão do proprietário).

## Proteções já existentes (conferidas no código)

- `allowBackup=false`: backup do Android não copia os dados;
  backup é arquivo do próprio app, com segredo só no campo
  privado quando o usuário liga essa opção.
- Componentes exportados mínimos: atividades internas,
  receptor de notificações, widget e FileProvider não
  exportados; exportados são a tela principal (deep links),
  busca/compartilhar, login de tracker e aliases de ícone.
- Biometria pra travar o app e categorias protegidas, tela
  segura (FLAG_SECURE) configurável, modo anônimo global e
  por extensão sem gravar histórico, ocultar conteúdo das
  notificações e categoria protegida fora de widget/notificação.
- Lojas de anime só por https, com recusa se o redirecionamento
  sair do https; adicionar loja por deep link pede confirmação
  mostrando o endereço, nos dois lados.
- Atualização independente: só links do repositório oficial,
  detalhes e SHA-256 antes de baixar, download só após aceitar,
  integridade (SHA-256, pacote e assinatura) conferida antes
  de instalar pelo Android, sem instalação silenciosa.
- Sem desativação de validação TLS no código auditado e sem
  analytics/publicidade novos; crashlytics/analytics herdados
  têm interruptor em Configurações → Segurança.

## Riscos classificados

- Alto: extensão de terceiro é código instalado com acesso
  amplo — mitigado por origem escolhida pelo usuário,
  confirmação, assinatura conferida na atualização da
  extensão e instalação pelo Android; risco residual aceito
  por desenho, como nos apps de referência.
- Médio: tráfego cleartext liberado na configuração de rede
  e confiança em CAs do usuário, necessários pra algumas
  fontes funcionarem — exceção documentada; serviços do
  próprio app (lojas, atualização, trackers) devem ficar em
  https, e é isso que esta fatia fecha no lado mangá.
- Médio: FileProvider com caminhos amplos (cache, externo e
  raiz de armazenamento) pra compartilhar/exportar arquivos —
  concessão é por URI e temporária, mas estreitar os caminhos
  é item da fila.
- Baixo: logs com URL de fonte ao limpar cookies (sem token
  nem cabeçalho de autenticação encontrado); clipboard só com
  endereço/título que o usuário mandou copiar.
- Pendente de decisão: revisar google-services do projeto
  original e publicar política de privacidade própria antes
  de divulgar mais o app.

## Correção desta fatia (pacote 243)

A loja de extensões de mangá aceitava endereço http, ao
contrário da de anime: índice http pode ser trocado no
caminho junto da chave de assinatura que o app passa a
confiar. Agora adicionar loja de mangá exige https (com erro
claro na tela), o salto pro índice novo (indexV2) também
precisa ser https e a lista de extensões separada só é lida
por https. Loja já salva não é apagada; endereço http novo é
recusado. Sem migração, sem apagar dado nem funcionalidade,
assinatura e applicationId intactos.

## Fila da Etapa 11

- Endereço do APK da extensão também só https na instalação
  e na atualização, com a mesma recusa clara.
- Estreitar os caminhos do FileProvider ao que compartilhar,
  exportar e instalar realmente usam.
- Revisar WebView (acesso a arquivo/conteúdo, conteúdo misto)
  e logs com URL, sem quebrar fonte que precisa de login.
- Auditoria de dependências e análise estática no pipeline
  (workflow é edição manual do proprietário), com relatório
  sem segredo.
- Procedimento de incidente: triagem, correção, comunicação
  e release emergencial pelo fluxo de pacotes atual.
- Validação no aparelho: tentar adicionar loja http e ver a
  recusa, loja https adicionando normal, extensões e
  atualização funcionando como antes.
