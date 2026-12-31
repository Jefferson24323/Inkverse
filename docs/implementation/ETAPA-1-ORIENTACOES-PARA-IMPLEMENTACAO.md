# INKVERSE — Etapa 1: identidade visual e experiência principal

## Objetivo

Evoluir a experiência visual do INKVERSE para um SuperApp premium, sem substituir os fluxos já existentes. Esta etapa é de apresentação e consistência visual: não implementar ainda conta em nuvem, comunidade, IA real, streaming de filmes/séries ou sincronização remota.

## Estado conhecido da base

- Android / Kotlin / Jetpack Compose.
- A navegação principal está em `app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt`.
- A tela inicial está em `app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt` e componentes próximos.
- O projeto já tem personalizações de INKVERSE, incluindo barra flutuante, recomendações, continuar assistindo/lendo e dashboard. Não presumir que esses recursos estão ausentes.
- Há outras opções de layout (`INKVERSE`, `CRUNCHYROLL`, `KOTOTORO`, `NETFLIX`, `PRIME_VIDEO`, `DISNEY`). Não quebrar nem remover esses layouts.
- Banco de dados e migrações não fazem parte desta etapa.

## Escopo autorizado

1. Auditar os tokens e componentes visuais já existentes antes de criar novos.
2. Consolidar, se necessário, cores, gradientes, formas, espaçamentos e estilos tipográficos do layout INKVERSE em componentes/tokens reutilizáveis.
3. Melhorar consistência visual da tela inicial e da barra inferior INKVERSE: hierarquia, alinhamento, estados selecionados, acessibilidade e adaptação a telas pequenas/largas.
4. Manter os destinos e eventos atuais. Não renomear nem excluir `Inicio`, `Library`, `Updates`, `History`, `Browse` ou `More`.
5. Se algum componente já atender ao objetivo, reutilizá-lo em vez de duplicar.
6. Adicionar testes unitários ou de UI apenas onde a infraestrutura existente permitir, sem introduzir dependências grandes.

## Não fazer nesta etapa

- Não alterar SQLDelight, schemas, IDs, migrações, backups ou modelos persistidos.
- Não trocar Navigation 3, Metro, player, leitor ou contratos de fontes.
- Não remover código legado nem reorganizar todos os pacotes.
- Não adicionar telas falsas que aparentem ter IA, comunidade, conta ou catálogo de streaming funcionais.
- Não inserir chaves, tokens, credenciais Firebase ou endpoints privados.
- Não alterar layouts alternativos além do necessário para evitar regressões.

## Critérios de aceite

- O projeto continua compilando com a versão de JDK/Gradle/Android Gradle Plugin exigida pelo repositório.
- A navegação atual continua abrindo as mesmas telas e respondendo a re-seleção de aba.
- A barra inferior continua respeitando `ShowBottomNavEvent`, `AppLayout` e o modo tablet.
- Início, Biblioteca, Atualizações, Histórico, Navegar e Mais continuam acessíveis.
- Nenhuma migração de banco é criada ou alterada.
- Acessibilidade: ícones com descrição quando necessária, alvos de toque adequados e contraste legível.
- O agente entrega lista de arquivos alterados, resumo das mudanças, comandos executados, resultado integral do build/testes e limitações encontradas.

## Validação exigida

Executar no ambiente configurado do projeto, no mínimo:

```bash
./gradlew :app:assembleStandardDebug --no-daemon
./gradlew check --no-daemon
```

Se a tarefa `assembleStandardDebug` não existir, verificar as variantes disponíveis com `./gradlew :app:tasks --all` e usar a variante debug correta. Não afirmar que compilou se o comando não terminou com sucesso. Distinguir falha de rede/SDK de erro de código.

## Instrução para o agente de implementação

Trabalhe diretamente nesta cópia do repositório. Primeiro leia este documento, `docs/architecture/ETAPA-0-AUDITORIA.md`, `docs/architecture/SUPERAPP-ROADMAP.md` e os arquivos reais da tela inicial/tema. Faça mudanças pequenas e focadas. Antes de editar, identifique os componentes e tokens já disponíveis. Depois compile e teste. Se houver dúvida que possa causar regressão, não invente comportamento: preserve o existente e registre a pendência.

## Registro no repositorio (pacote 217)

Documento recebido em 2026-12-31 no zip
`Inkverse-etapa1-pacote-para-implementacao` (copia
datada guardada fora do repo), diferenciado do snapshot
anterior (auditoria da Etapa 0, pacote 215) e conferido
contra o main e contra o plano SuperApp do pacote 214
(`SUPERAPP-PLAN-214.md`). O zip e snapshot anterior aos
pacotes 209-216: o unico conteudo novo sao este
documento e o prompt que o acompanha; nenhum codigo do
zip subiu e nada voltou pra tras.

Conferencia contra o estado atual:

- Identidade visual premium roxo/ciano, barra flutuante,
  layouts alternativos com estrutura propria e telas
  principais consistentes: ja existem (pacotes 74, 156,
  163, 175, 183-189) e nao foram refeitos.
- Do plano, da Etapa 1 faltava reduzir animacoes e
  skeletons: e a fatia do pacote 217 — interruptor
  "Reduzir animacoes" em Configuracoes -> Aparencia
  (nasce desligado) e cartoes de espera (skeleton) na
  descoberta do Inicio, parados quando o interruptor
  esta ligado.
- Sem migracao, sem tocar banco, navegacao, player,
  leitor ou contratos de fontes, como o documento pede.
- Compilacao nao afirmada: o ambiente nao baixa o
  Gradle; validacao e Aplicar pacote verde + Montar +
  aparelho, como nas etapas anteriores.
