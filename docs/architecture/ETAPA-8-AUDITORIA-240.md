# Etapa 8 — Auditoria do estado real (pacote 240)

Data: 2026-12-31. Base: documentos da Etapa 8 enviados
pelo Jefferson, roteiro interno de pacotes e estado do
repositorio apos o pacote 239 aplicado. Classificacao
honesta: aplicar pacote nao e compilar, e compilar nao
e testar no aparelho. Nada aqui afirma teste que nao
aconteceu.

## Etapas anteriores

| Etapa | Estado real | Evidencia / limite |
|---|---|---|
| 1 Premium/navegacao | Implementada; validacao no aparelho pendente | Identidade, layouts, reduzir animacoes e
skeleton entraram; prints de todas as telas ainda nao confirmam tudo. |
| 2 Conta/sincronizacao | Parcial/bloqueada por decisao | So fundacao local e decisao de backend; Jefferson decidiu
deixar a conta por ultimo. Sem login, tabelas ou sync reais. |
| 3 Inkverse AI | Bloqueada | Documento registrado; sem Etapa 2 concluida e sem gateway aprovado, nenhuma chamada real
ou tela falsa. |
| 4 Comunidade | Bloqueada | Documento registrado; depende de conta, backend, autorizacao, privacidade e moderacao.
Nenhum recurso social no app. |
| 5 Play + Extensoes | Implementada; compilacao/aparelho pendentes | Compatibilidade generica
filme/serie/anime/dorama, central de extensoes, busca por categoria, selos e listas locais (226-230). Sem fonte
embutida nem scraping. |
| 6 | Dispensada | Decisao expressa do Jefferson: nao implementar. |
| 7 Personalizacao | Implementada; aparelho pendente | Perfil local, Home configuravel, preferencias de conteudo,
visual fino, recomendacoes controladas e menu inferior (231-236). Sync so com a Etapa 2. |

## Correcoes recentes que afetam o lancamento

- 237 corrigiu o erro de compilacao do Montar vindo do
  pacote 233; o compilador para no primeiro modulo,
  entao erro escondido atras so aparece no Montar novo.
- 238 colocou o numero na sequencia do Jefferson:
  codigo em 0.6.5 com versionCode subindo, instalando
  por cima da 6.1.4 sem desinstalar.
- 239 fez o preto absoluto valer em qualquer layout;
  confirmacao visual depende de print no aparelho.

## Bloqueios e pendencias conhecidos

1. Compilacao real: Gradle nao baixa no ambiente de
   trabalho; a prova e Aplicar pacote verde + Montar
   INKVERSE verde no GitHub do Jefferson.
2. Aparelho: prints/testes das levas 209-239 ainda
   pendentes, incluindo Etapa 5, Etapa 7, preto
   absoluto e numero 0.6.5 instalado por cima.
3. Conta por ultimo bloqueia, por desenho, sync,
   Etapa 3 (IA) e Etapa 4 (Comunidade).
4. Revisar `app/google-services.json` (projeto
   `mihonapp`) antes de publicar builds proprios:
   decisao do Jefferson pendente, nenhuma credencial
   trocada e nenhum valor copiado para este documento.
5. Politica de privacidade ainda e a do Mihon, ate o
   INKVERSE ter a propria.
6. Legendas da internet dependem da chave propria do
   Jefferson no aparelho; trackers dependem dos logins
   e vinculos manuais dele.
7. Miyomi em revisao e convite do Discord pendentes;
   nada foi publicado em loja nem sera sem autorizacao
   explicita dele.

## Fila da Etapa 8

1. Auditoria e checklist (este pacote).
2. Rodada de compilacao: Montar verde ou correcao do
   primeiro erro real, sem empilhar pacote sem verde.
3. Validacao no aparelho pelo checklist QA, com
   backup manual antes e instalacao por cima.
4. Seguranca/privacidade: permissoes, componentes
   exportados, deep links, logs e segredos versionados
   (sem copiar valores), decisao do google-services.
5. Acessibilidade e compatibilidade: fonte ampliada,
   contraste, TalkBack, alvos de toque, telas
   pequenas/grandes e tablet.
6. Desempenho medido antes de otimizar: abertura,
   listas com a biblioteca real, memoria e rede, com
   metodo e ambiente registrados.
7. Release: nome, icone, applicationId `app.inkverse`,
   versao, assinatura existente dele e notas reais.
   Publicacao so com autorizacao explicita.

## Criterio de prontidao

O INKVERSE nao deve ser declarado pronto para
lancamento enquanto compilacao, aparelho, privacidade
e google-services nao forem resolvidos ou aceitos
expressamente pelo Jefferson.
