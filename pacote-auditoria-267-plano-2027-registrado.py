#!/usr/bin/env python3
# INKVERSE pacote 267: plano completo de
# atualizacoes 2027 registrado e conferido.
# PDF enviado pelo Jefferson em 2027-01-01
# (Inkverse_Plano_Completo_Atualizacoes_2027):
# proposta generica em 5 fases (auditoria,
# WorkManager, UI/biblioteca, performance/
# seguranca, regressao/release), escrita sem
# conhecer o estado atual do app ("as melhorias
# ainda nao foram implementadas"). Conferido
# item a item contra o codigo: quase tudo ja
# existe e nao se refaz. Esta fatia registra o
# plano, o que ja existe, os conflitos com
# decisoes dele e a fila do que falta de
# verdade, na ordem do documento. Sem codigo,
# sem texto novo, sem NOVIDADES (nada visivel
# pra quem instala).
# Sobre o 266, sem desfazer pacote anterior.
# Idempotente e convergente de parcial.
import pathlib
import sys

DOC = """# INKVERSE — plano completo de atualizacoes 2027 (pacote 267)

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
"""

CHANGELOG = """
## INKVERSE pacote 267

Plano completo de atualizacoes 2027 (PDF dele
de 2027-01-01) registrado e conferido item a
item: WorkManager ja corrigido no 260, seguranca
na Etapa 11 (243-247), interface/biblioteca nos
pacotes 156-239, desempenho no 207 e QA no 240
— o que ja existe nao se refaz. Conflito
registrado e nao executado: cores dinamicas
brigariam com a identidade roxo/ciano e o preto
absoluto dele. Decisoes dele por cima do
documento: conta agora pra destravar a
Comunidade, Etapa 6 dispensada, sem Play Store,
sem fonte embutida/scraping/tela falsa, chave
privada nunca no app. Fila do que falta de
verdade, na ordem do PDF: estado da atualizacao
automatica e backoff, origem/assinatura no
dialogo de extensao nao confiavel, busca global
de anime e busca unica mantendo estado (classe
do 266), auditoria de acessibilidade, medicoes
antes/depois e validacao no aparelho pelo
checklist. Doc novo
INKVERSE-PLANO-2027-267.md. Sem codigo, sem
texto novo, sem NOVIDADES, sem migracao.
"""

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-FONTE-MANTEM-FILTRO-266.md"
if not GATE.exists():
    print("Pacote 266 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


# 1. Doc do plano conferido e CHANGELOG com
# guarda, sem ancorar no topo mutavel (licao da
# correcao 253). Sem NOVIDADES: nada visivel pra
# quem instala nesta fatia de registro.
gravar(
    "docs/architecture/INKVERSE-PLANO-2027-267.md",
    DOC,
)
if "## INKVERSE pacote 267" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)

print("Pacote 267 aplicado.")
