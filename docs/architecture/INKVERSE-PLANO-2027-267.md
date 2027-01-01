# INKVERSE — plano completo de atualizacoes 2027 (pacote 267)

PDF enviado pelo Jefferson em 2027-01-01
(`Inkverse_Plano_Completo_Atualizacoes_2027`),
copia datada guardada fora do repositorio.
Proposta em prioridades P0-P3 e 5 fases:
auditoria, WorkManager e estabilidade, UI e
biblioteca, performance e seguranca, regressao
e release. O documento foi escrito sem o estado
atual do app e afirma que as melhorias "ainda
nao foram implementadas"; conferido item a
item, quase tudo ja existe. O que ja existe nao
se refaz.

## Conferencia item a item

### P0 / fase 2 — WorkManager (secao 2 do PDF)

- Ja feito no pacote 260, a partir do mesmo log
  (`2027-01-01-release.txt`): nao existe
  `EHentaiUpdateWorker` no app (e da extensao);
  os workers do app ja passavam por
  `setForegroundSafely` capturando a recusa do
  Android 12+; processo em segundo plano de
  verdade nem tenta o foreground, a tarefa
  continua sem a notificacao de progresso, com
  WARN em vez de ERROR no log; instalador de
  extensao com motivo claro na tela.
- Ja existia: restricoes de rede (Wi-Fi por
  padrao, madrugada, espaco, carregador —
  pacotes 158-160), cancelamento, progresso e
  tela de Atualizacoes dos dois lados (196).
- Falta de verdade, entra na fila: exibir o
  estado da atualizacao automatica (agendada,
  em andamento, concluida, falhou, proxima
  tentativa) e conferir retry com backoff dos
  workers periodicos.

### P1 / fase 4 — seguranca (secoes 1 e 6)

- Ja feito: Etapa 11 inteira (243-247) — loja
  e APK de extensao so https, FileProvider
  estreito, WebView sem acesso a arquivo local
  e log so com host, procedimento de incidente;
  atualizacao propria com origem, tamanho,
  SHA-256 e mesma assinatura conferidos, sem
  token no app e sem instalacao silenciosa
  (241-242); backup completo com segredo so no
  campo privado (197, 208).
- Aviso de extensao nao confiavel: e protecao
  esperada do loader de manga, com dialogo de
  confianca (conferido no 260), sem relacao com
  o erro do WorkManager. Falta de verdade,
  entra na fila: mostrar origem e assinatura
  de forma compreensivel nesse dialogo.
- Nada de ignorar verificacao de confianca nem
  instalar extensao silenciosamente: ja e a
  regra do app, mantida.

### P2 / fase 3 — interface e biblioteca (secoes 3 e 4)

- Ja feito: layout principal igual aos prints
  dele com padrao neon roxo/ciano (183-189),
  seis layouts que mudam estrutura e paleta
  (156, 175), preto absoluto em qualquer layout
  (239), skeleton na descoberta e reduzir
  animacoes (217), estados vazios com motivo e
  acao (250, 258), tablet e paisagem (167),
  densidade e tamanho de texto com previa
  (234), Home configuravel (232), biblioteca
  com filtros, ordenacao, categorias, pastas,
  selecao em lote e indicadores nos dois lados
  (188, 194, 202), leitor com direcao, zoom,
  rolagem, brilho e preferencias por obra
  (base Mihon + pacotes do INKVERSE), historico
  e progresso preservados em migracoes
  compativeis (nunca substituir migracao antiga).
- Conflito registrado, nao executado: "cores
  dinamicas quando disponiveis" brigaria com a
  identidade roxo/ciano e com o preto absoluto
  que ele definiu; cor dinamica so entra se ele
  pedir, como opcao, nunca trocando o padrao.
- Falta de verdade, entra na fila: auditoria de
  acessibilidade (contraste, tamanhos de toque,
  leitor de tela) nas telas principais, e o
  estado da busca global de anime e da busca
  unica sobrevivendo a volta dos detalhes
  (mesma classe do pacote 266, ja registrada).

### P3 / fase 4 — desempenho (secao 5)

- Ja feito: desempenho com a biblioteca real
  dele (~94 mil animes, ~11 mil obras) no
  pacote 207 (consulta agregada, indices na
  migracao 30.sqm, trabalho fora da thread da
  tela, atualizador paginado), cache e
  paginacao das fontes, nada automatico nasce
  ligado.
- Falta de verdade, entra na fila: medicoes
  antes/depois (abertura, fluidez, bateria)
  antes de otimizar qualquer coisa nova, como
  o proprio PDF e a Etapa 8 mandam.

### Fase 1 e 5 — auditoria, testes e entrega (secoes 7 e 8)

- Ja feito: auditoria da Etapa 8 e checklist
  executavel de QA/release (240), workflow de
  auditoria de dependencias entregue pra ele
  colar manualmente (247), novidades e versao
  automaticas no Montar (178-180, 238).
- Compilacao e APK continuam no Montar dele no
  GitHub Actions, com a assinatura dele; nada
  de Play Store (decisao dele), distribuicao
  por GitHub Releases.
- Falta de verdade, entra na fila: rodar o
  checklist no aparelho e a matriz de estados
  do PDF (aberto, minimizado, tela bloqueada,
  apos reinicio, economia de bateria) na
  validacao da proxima versao.

## Decisoes dele por cima do documento

- Conta comecou agora (2027-01-01, pacotes
  261-262) pra destravar a Comunidade (Etapa 4
  atras da conta); o PDF nao menciona conta nem
  comunidade e nao muda essa ordem.
- Etapa 6 dispensada, nao implementar.
- Sem Play Store; sem fonte embutida, scraping
  ou tela falsa; chave privada nunca no app.
- Paridade mangas x animes em tudo que o plano
  tocar.

## Fila que ficou, na ordem do documento

1. Estado da atualizacao automatica na tela
   (agendada, em andamento, concluida, falhou,
   proxima tentativa) e retry com backoff
   conferido nos workers periodicos.
2. Dialogo de extensao nao confiavel mostrando
   origem e assinatura de forma compreensivel,
   sem afrouxar a protecao.
3. Busca global de anime e busca unica mantendo
   busca, filtros e posicao ao voltar dos
   detalhes (classe do pacote 266).
4. Auditoria de acessibilidade das telas
   principais: contraste, toque e leitor de
   tela, corrigindo o que falhar.
5. Medicoes antes/depois de abertura, fluidez
   e bateria; otimizar so o que a medicao
   apontar.
6. Validacao no aparelho pelo checklist (240)
   com a matriz de estados do PDF, antes da
   proxima release.

Sem codigo, sem texto novo de tela, sem
migracao, nada apagado.
