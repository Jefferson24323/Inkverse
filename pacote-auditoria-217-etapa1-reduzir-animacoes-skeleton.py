#!/usr/bin/env python3
"""INKVERSE pacote 217 - Etapa 1: reduzir animacoes e skeleton.

Zip da Etapa 1 conferido: snapshot anterior aos
pacotes 209-216, unico conteudo novo e o documento de
orientacoes (registrado como veio, com a conferencia).
Identidade visual/layouts ja existem e nao foram
refeitos; do plano faltava reduzir animacoes e
skeletons, que e esta fatia: interruptor em
Configuracoes -> Aparencia (nasce desligado) e cartoes
de espera na descoberta do Inicio, parados com o
interruptor ligado. Sem migracao, sem apagar dado.
Nunca toca .github/workflows/. Exige o pacote 216
aplicado; antes dele, aborta sem escrever. Idempotente
e convergente de estado parcial.
"""

import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent
NUMERO = 217
GATE = '## INKVERSE pacote 216'
SECAO_MARCA = '## INKVERSE pacote 217'
NOVOS = {'docs/implementation/ETAPA-1-ORIENTACOES-PARA-IMPLEMENTACAO.md': '# INKVERSE — Etapa 1: identidade visual e experiência principal\n\n## Objetivo\n\nEvoluir a experiência visual do INKVERSE para um SuperApp premium, sem substituir os fluxos já existentes. Esta etapa é de apresentação e consistência visual: não implementar ainda conta em nuvem, comunidade, IA real, streaming de filmes/séries ou sincronização remota.\n\n## Estado conhecido da base\n\n- Android / Kotlin / Jetpack Compose.\n- A navegação principal está em `app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt`.\n- A tela inicial está em `app/src/main/java/eu/kanade/tachiyomi/ui/inicio/InicioTab.kt` e componentes próximos.\n- O projeto já tem personalizações de INKVERSE, incluindo barra flutuante, recomendações, continuar assistindo/lendo e dashboard. Não presumir que esses recursos estão ausentes.\n- Há outras opções de layout (`INKVERSE`, `CRUNCHYROLL`, `KOTOTORO`, `NETFLIX`, `PRIME_VIDEO`, `DISNEY`). Não quebrar nem remover esses layouts.\n- Banco de dados e migrações não fazem parte desta etapa.\n\n## Escopo autorizado\n\n1. Auditar os tokens e componentes visuais já existentes antes de criar novos.\n2. Consolidar, se necessário, cores, gradientes, formas, espaçamentos e estilos tipográficos do layout INKVERSE em componentes/tokens reutilizáveis.\n3. Melhorar consistência visual da tela inicial e da barra inferior INKVERSE: hierarquia, alinhamento, estados selecionados, acessibilidade e adaptação a telas pequenas/largas.\n4. Manter os destinos e eventos atuais. Não renomear nem excluir `Inicio`, `Library`, `Updates`, `History`, `Browse` ou `More`.\n5. Se algum componente já atender ao objetivo, reutilizá-lo em vez de duplicar.\n6. Adicionar testes unitários ou de UI apenas onde a infraestrutura existente permitir, sem introduzir dependências grandes.\n\n## Não fazer nesta etapa\n\n- Não alterar SQLDelight, schemas, IDs, migrações, backups ou modelos persistidos.\n- Não trocar Navigation 3, Metro, player, leitor ou contratos de fontes.\n- Não remover código legado nem reorganizar todos os pacotes.\n- Não adicionar telas falsas que aparentem ter IA, comunidade, conta ou catálogo de streaming funcionais.\n- Não inserir chaves, tokens, credenciais Firebase ou endpoints privados.\n- Não alterar layouts alternativos além do necessário para evitar regressões.\n\n## Critérios de aceite\n\n- O projeto continua compilando com a versão de JDK/Gradle/Android Gradle Plugin exigida pelo repositório.\n- A navegação atual continua abrindo as mesmas telas e respondendo a re-seleção de aba.\n- A barra inferior continua respeitando `ShowBottomNavEvent`, `AppLayout` e o modo tablet.\n- Início, Biblioteca, Atualizações, Histórico, Navegar e Mais continuam acessíveis.\n- Nenhuma migração de banco é criada ou alterada.\n- Acessibilidade: ícones com descrição quando necessária, alvos de toque adequados e contraste legível.\n- O agente entrega lista de arquivos alterados, resumo das mudanças, comandos executados, resultado integral do build/testes e limitações encontradas.\n\n## Validação exigida\n\nExecutar no ambiente configurado do projeto, no mínimo:\n\n```bash\n./gradlew :app:assembleStandardDebug --no-daemon\n./gradlew check --no-daemon\n```\n\nSe a tarefa `assembleStandardDebug` não existir, verificar as variantes disponíveis com `./gradlew :app:tasks --all` e usar a variante debug correta. Não afirmar que compilou se o comando não terminou com sucesso. Distinguir falha de rede/SDK de erro de código.\n\n## Instrução para o agente de implementação\n\nTrabalhe diretamente nesta cópia do repositório. Primeiro leia este documento, `docs/architecture/ETAPA-0-AUDITORIA.md`, `docs/architecture/SUPERAPP-ROADMAP.md` e os arquivos reais da tela inicial/tema. Faça mudanças pequenas e focadas. Antes de editar, identifique os componentes e tokens já disponíveis. Depois compile e teste. Se houver dúvida que possa causar regressão, não invente comportamento: preserve o existente e registre a pendência.\n\n## Registro no repositorio (pacote 217)\n\nDocumento recebido em 2026-12-31 no zip\n`Inkverse-etapa1-pacote-para-implementacao` (copia\ndatada guardada fora do repo), diferenciado do snapshot\nanterior (auditoria da Etapa 0, pacote 215) e conferido\ncontra o main e contra o plano SuperApp do pacote 214\n(`SUPERAPP-PLAN-214.md`). O zip e snapshot anterior aos\npacotes 209-216: o unico conteudo novo sao este\ndocumento e o prompt que o acompanha; nenhum codigo do\nzip subiu e nada voltou pra tras.\n\nConferencia contra o estado atual:\n\n- Identidade visual premium roxo/ciano, barra flutuante,\n  layouts alternativos com estrutura propria e telas\n  principais consistentes: ja existem (pacotes 74, 156,\n  163, 175, 183-189) e nao foram refeitos.\n- Do plano, da Etapa 1 faltava reduzir animacoes e\n  skeletons: e a fatia do pacote 217 — interruptor\n  "Reduzir animacoes" em Configuracoes -> Aparencia\n  (nasce desligado) e cartoes de espera (skeleton) na\n  descoberta do Inicio, parados quando o interruptor\n  esta ligado.\n- Sem migracao, sem tocar banco, navegacao, player,\n  leitor ou contratos de fontes, como o documento pede.\n- Compilacao nao afirmada: o ambiente nao baixa o\n  Gradle; validacao e Aplicar pacote verde + Montar +\n  aparelho, como nas etapas anteriores.\n'}

EDICOES = {'app/src/main/java/eu/kanade/domain/ui/UiPreferences.kt': [('    val relativeTime: Preference<Boolean> = preferenceStore.getBoolean("relative_time_v2", true)\n', '    val relativeTime: Preference<Boolean> = preferenceStore.getBoolean("relative_time_v2", true)\n\n    // INKVERSE pacote 217 (Etapa 1): reduzir animacoes,\n    // nasce desligado; quem liga ve espera parada.\n    val reduceAnimations: Preference<Boolean> =\n        preferenceStore.getBoolean("pref_reduce_animations", false)\n')], 'app/src/main/java/eu/kanade/presentation/more/settings/screen/SettingsAppearanceScreen.kt': [('                Preference.PreferenceItem.SwitchPreference(\n                    preference = uiPreferences.imagesInDescription,\n                    title = stringResource(MR.strings.pref_display_images_description),\n                ),', '                Preference.PreferenceItem.SwitchPreference(\n                    preference = uiPreferences.imagesInDescription,\n                    title = stringResource(MR.strings.pref_display_images_description),\n                ),\n                // INKVERSE pacote 217 (Etapa 1): reduzir\n                // animacoes, nasce desligado.\n                Preference.PreferenceItem.SwitchPreference(\n                    preference = uiPreferences.reduceAnimations,\n                    title = stringResource(MR.strings.ink_reduzir_animacoes),\n                    subtitle = stringResource(\n                        MR.strings.ink_reduzir_animacoes_resumo,\n                    ),\n                ),')], 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt': [('import androidx.compose.runtime.Composable\n', 'import androidx.compose.animation.core.RepeatMode\nimport androidx.compose.animation.core.animateFloat\nimport androidx.compose.animation.core.infiniteRepeatable\nimport androidx.compose.animation.core.rememberInfiniteTransition\nimport androidx.compose.animation.core.tween\nimport androidx.compose.runtime.Composable\n'), ('import androidx.compose.ui.Modifier\n', 'import androidx.compose.ui.Modifier\nimport androidx.compose.ui.draw.alpha\n'), ('import androidx.compose.ui.layout.ContentScale\n', 'import androidx.compose.ui.layout.ContentScale\nimport androidx.compose.ui.platform.LocalContext\n'), ('import mihon.core.navigation.AnimeDetailsRoute\n', 'import mihon.app.di.appGraph\nimport mihon.core.navigation.AnimeDetailsRoute\n'), ('import mihon.icons.materialsymbols.rounded.Search\n', 'import mihon.icons.materialsymbols.rounded.Search\nimport tachiyomi.presentation.core.util.collectAsState\n'), ('        if (mostrarBusca && state.isSearching) {\n            CircularProgressIndicator()\n        }', '        if (mostrarBusca && state.isSearching) {\n            // INKVERSE pacote 217 (Etapa 1): cartoes de\n            // espera no lugar da rodinha solta; com\n            // "Reduzir animacoes" ligado, ficam parados.\n            EsperaDescoberta()\n        }'), ('private fun HomeCatalogFormat.label(): String = when (this) {', '@Composable\nprivate fun EsperaDescoberta() {\n    val context = LocalContext.current\n    val reduzir by remember {\n        context.appGraph.uiPreferences.reduceAnimations\n    }.collectAsState()\n    val alfa = if (reduzir) {\n        0.55f\n    } else {\n        val transicao = rememberInfiniteTransition(\n            label = "espera-descoberta",\n        )\n        val animado by transicao.animateFloat(\n            initialValue = 0.35f,\n            targetValue = 0.7f,\n            animationSpec = infiniteRepeatable(\n                animation = tween(durationMillis = 700),\n                repeatMode = RepeatMode.Reverse,\n            ),\n            label = "espera-descoberta-alfa",\n        )\n        animado\n    }\n    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {\n        repeat(3) {\n            Card(\n                modifier = Modifier.fillMaxWidth().alpha(alfa),\n                shape = RoundedCornerShape(12.dp),\n                colors = CardDefaults.cardColors(\n                    containerColor =\n                    MaterialTheme.colorScheme.surfaceContainerLow,\n                ),\n            ) {\n                Row(\n                    modifier = Modifier.padding(10.dp),\n                    horizontalArrangement = Arrangement.spacedBy(12.dp),\n                ) {\n                    Card(\n                        modifier = Modifier.width(56.dp).height(80.dp),\n                        shape = RoundedCornerShape(8.dp),\n                        colors = CardDefaults.cardColors(\n                            containerColor = MaterialTheme\n                                .colorScheme.surfaceContainerHighest,\n                        ),\n                    ) {}\n                    Column(\n                        modifier = Modifier.weight(1f),\n                        verticalArrangement = Arrangement.spacedBy(8.dp),\n                    ) {\n                        Card(\n                            modifier = Modifier\n                                .fillMaxWidth(0.7f)\n                                .height(16.dp),\n                            shape = RoundedCornerShape(6.dp),\n                            colors = CardDefaults.cardColors(\n                                containerColor = MaterialTheme\n                                    .colorScheme.surfaceContainerHighest,\n                            ),\n                        ) {}\n                        Card(\n                            modifier = Modifier\n                                .fillMaxWidth(0.45f)\n                                .height(12.dp),\n                            shape = RoundedCornerShape(6.dp),\n                            colors = CardDefaults.cardColors(\n                                containerColor = MaterialTheme\n                                    .colorScheme.surfaceContainerHighest,\n                            ),\n                        ) {}\n                    }\n                }\n            }\n        }\n    }\n}\n\nprivate fun HomeCatalogFormat.label(): String = when (this) {'), ('import androidx.compose.runtime.getValue\n', 'import androidx.compose.runtime.getValue\nimport androidx.compose.runtime.remember\n'), ('import androidx.compose.material3.CardDefaults\nimport androidx.compose.material3.CircularProgressIndicator\nimport androidx.compose.material3.FilterChip\n', 'import androidx.compose.material3.CardDefaults\nimport androidx.compose.material3.FilterChip\n')], 'i18n/src/commonMain/moko-resources/base/strings.xml': [('    <string name="ink_layout_do_app">App layout</string>\n', '    <string name="ink_layout_do_app">App layout</string>\n    <string name="ink_reduzir_animacoes">Reduce animations</string>\n    <string name="ink_reduzir_animacoes_resumo">Loading placeholders stay still instead of pulsing</string>\n')], 'i18n/src/commonMain/moko-resources/pt/strings.xml': [('    <string name="ink_layout_do_app">Layout do app</string>\n', '    <string name="ink_layout_do_app">Layout do app</string>\n    <string name="ink_reduzir_animacoes">Reduzir animações</string>\n    <string name="ink_reduzir_animacoes_resumo">Os cartões de espera ficam parados, sem pulsar</string>\n')], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': [('    <string name="ink_layout_do_app">Layout do app</string>\n', '    <string name="ink_layout_do_app">Layout do app</string>\n    <string name="ink_reduzir_animacoes">Reduzir animações</string>\n    <string name="ink_reduzir_animacoes_resumo">Os cartões de espera ficam parados, sem pulsar</string>\n')]}

SECAO_CHANGELOG = '\n## INKVERSE pacote 217 — Etapa 1: reduzir animacoes e skeleton\n\nZip `Inkverse-etapa1-pacote-para-implementacao`\nrecebido em 2026-12-31, copia datada guardada fora do\nrepo, diferenciado do snapshot da Etapa 0 e conferido\ncontra o main e o plano do pacote 214: snapshot\nanterior aos pacotes 209-216, unico conteudo novo e o\ndocumento de orientacoes da Etapa 1 (registrado em\n`docs/implementation/ETAPA-1-ORIENTACOES-PARA-\nIMPLEMENTACAO.md` com a conferencia; nenhum codigo do\nzip subiu). Identidade premium, barra flutuante e\nlayouts ja existem (74/156/163/175/183-189) e nao foram\nrefeitos. A fatia que faltava do plano entrou:\ninterruptor "Reduzir animacoes" em Configuracoes ->\nAparencia (`reduceAnimations`, nasce desligado, textos\nnos tres idiomas) e cartoes de espera (skeleton) na\ndescoberta do Inicio no lugar da rodinha, parados com\no interruptor ligado. Sem migracao, sem apagar dado.\nNOVIDADES pt/en anotado.\n'

NOVIDADE_PT = '- Chegou a Etapa 1 do plano e o que faltava dela entrou: em Configurações → Aparência tem o interruptor Reduzir animações, e enquanto a descoberta do Início procura, aparecem cartões de espera no lugar da rodinha — com o interruptor ligado, eles ficam parados, sem pulsar. O resto da Etapa 1, a identidade visual e os layouts, já estava no app e não foi refeito.\n'

NOVIDADE_EN = '- Stage 1 of the plan arrived and its missing piece is in: Settings → Appearance now has a Reduce animations switch, and while Home discovery searches, placeholder cards show instead of a lone spinner — with the switch on, they stay still instead of pulsing. The rest of Stage 1, the visual identity and layouts, was already in the app and was not redone.\n'

MENSAGEM = 'Pacote 217 aplicado: Etapa 1 registrada, reduzir animacoes e skeleton.'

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
            ancora_en, ancora_en + NOVIDADE_EN, 1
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
