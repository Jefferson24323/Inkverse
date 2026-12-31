# INKVERSE — auditoria inicial (Etapa 0)

**Data da auditoria:** 31/12/2026  
**Base analisada:** `Inkverse-roadmap.zip` (cópia do projeto com `SUPERAPP-ROADMAP.md`)  
**Escopo:** inspeção estática inicial. Não representa validação funcional em dispositivo.

## 1. Estado do ambiente

- O projeto contém `gradlew` e `gradle/wrapper/gradle-wrapper.properties`.
- O wrapper solicita Gradle `9.9.4` em `services.gradle.org`.
- A tentativa de `./gradlew check --no-daemon` falhou antes de configurar o projeto porque o ambiente não conseguiu resolver `services.gradle.org` (`UnknownHostException`).
- Não foi detectado `ANDROID_HOME`, `ANDROID_SDK_ROOT` ou `JAVA_HOME` no ambiente usado nesta auditoria.
- O ZIP não contém metadados `.git`; portanto, não foi possível identificar commit de origem nem criar uma branch real nesta cópia.

**Conclusão:** build, testes, lint e validação de migrações permanecem pendentes. A falha observada é de obtenção da distribuição Gradle, não um erro Kotlin/Android confirmado.

## 2. Estrutura e tecnologias observadas

- Android, Kotlin e Jetpack Compose.
- Gradle modular, com `:app`, `:domain`, `:data`, `:feature:home`, `:feature:read`, `:feature:watch`, `:core:*`, `:presentation-*` e módulos auxiliares.
- Navegação Navigation 3.
- Injeção de dependências Metro, com `AppGraph` como grafo principal.
- Persistência SQLDelight em `:data`.

## 3. Navegação principal atual

A declaração `TopLevelRoute` em `app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt` contém seis destinos principais:

1. Início
2. Biblioteca
3. Atualizações
4. Histórico
5. Navegar
6. Mais

A navegação principal é composta em `HomeScreen`. O roadmap futuro prevê uma organização mais ampla, mas a barra atual não deve ser substituída antes de mapear e testar os fluxos existentes.

## 4. Persistência e compatibilidade

Foram encontrados arquivos SQLDelight para anime, categoria, capítulo, histórico, mangá, relação mangá-categoria, acompanhamento, fonte e outros dados. Também foram encontrados 30 arquivos de migração (`1.sqm` a `30.sqm`).

**Regra para as próximas etapas:** não alterar schemas, IDs, progresso, backups ou migrações existentes sem testes de compatibilidade e plano de reversão.

## 5. Injeção de dependências

`app/src/main/java/mihon/app/di/AppGraph.kt` declara `AppGraph` com escopo de aplicação, integra `AppBindings` e expõe dependências de banco, preferências, downloads, extensões, rastreadores e casos de uso. Novas funcionalidades devem entrar por módulos e contratos próprios, evitando dependências circulares e acesso direto da UI ao banco.

## 6. Riscos e pendências

- **Build não validado:** falta acesso à distribuição Gradle e a um Android SDK configurado.
- **Sem histórico Git nesta cópia:** não há commit de referência verificável nem branch de trabalho.
- **Regressão funcional não testada:** abrir app, navegar, ler, reproduzir, baixar e restaurar backup precisam de execução em emulador/dispositivo.
- **Configurações de serviços:** revisar propriedade e configuração de serviços externos antes de publicar uma build própria. Não reutilizar credenciais ou projetos de terceiros sem autorização.
- **Identidade do produto:** o `applicationId` observado é `app.inkverse`, mas namespaces e pacotes internos ainda incluem nomes Mihon/Tachiyomi. Não fazer renomeação global nesta fase.

## 7. Próximos passos seguros

1. Repetir `./gradlew check` em ambiente com acesso à distribuição Gradle e Android SDK configurado.
2. Abrir o projeto em Android Studio, sincronizar Gradle e guardar a versão/commit original no Git.
3. Executar a regressão manual dos fluxos essenciais e registrar resultados.
4. Só então iniciar a Etapa 1 (design system e navegação), sem alterar o banco de dados.

## 8. O que esta auditoria não afirma

Esta inspeção não confirma que todos os recursos funcionam, não prova ausência de backend/conta/IA em todos os caminhos do repositório e não constitui teste de APK. As conclusões são limitadas aos arquivos estáticos inspecionados e ao ambiente disponível.

## Registro no repositorio (pacote 215)

Documento recebido em 2026-12-31 no zip
`Inkverse-etapa0-auditoria` (copia datada guardada fora
do repo), conferido contra o main e contra o plano
SuperApp registrado no pacote 214
(`SUPERAPP-PLAN-214.md`). O zip e snapshot do projeto:
o unico arquivo novo e esta auditoria; nenhum codigo do
zip subiu e nada voltou pra tras.

Conferencia contra o estado atual:

- Build nao validado no ambiente da auditoria (Gradle
  9.9.4 nao baixou, sem Android SDK): continua valendo
  que a validacao real e o Montar INKVERSE no GitHub
  Actions + teste no aparelho do proprietario. Nenhuma
  correcao de codigo decorre disso.
- Navegacao principal com seis destinos (Inicio,
  Biblioteca, Atualizacoes, Historico, Navegar, Mais):
  confere; a barra atual nao muda. O pacote 215 comeca
  os adaptadores em `app` pela secao HOME, sem mudar
  tela nem rota visivel.
- Persistencia SQLDelight com migracoes 1 a 30 e a
  regra de nao alterar schema/IDs/progresso/backup sem
  teste de compatibilidade: confere e continua valendo.
- `AppGraph` como grafo principal: confere; funcao nova
  entra por modulo/contrato proprio.
- Servicos externos: revisar propriedade/configuracao
  antes de publicar build propria continua pendente,
  incluindo o `google-services.json` do projeto
  `mihonapp` registrado nos pacotes 213/214. Nenhuma
  credencial ou projeto foi trocado: isso espera
  decisao do proprietario.
- `applicationId` `app.inkverse` com namespaces internos
  Mihon/Tachiyomi: sem renomeacao global nesta fase,
  como a auditoria recomenda.

Nenhum item da auditoria ja aplicado foi refeito; as
pendencias dela (build em ambiente com Gradle/SDK,
regressao manual no aparelho, revisao de servicos) sao
de validacao/decisao, nao de pacote.
