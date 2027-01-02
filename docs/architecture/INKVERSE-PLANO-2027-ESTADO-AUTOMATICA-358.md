# Plano 2027 - estado da atualizacao automatica (358)

"Proxima" de 2027-01-02 09:01, continuando a
fila registrada depois do 357. O plano 2027
foi registrado no pacote 267; o item 3 (busca
mantendo estado) fechou no 276 e cores
dinamicas continuam fora, porque brigam com
roxo/ciano e preto absoluto.

Conferido no codigo atual: o agendamento
existe dos dois lados (LibraryUpdateWorker
nos mangas, AnimeAtualizacaoAutomatica nos
animes, garantido ao abrir o app no 299) e o
retry ja tinha backoff, mas linear de 10
minutos e, no manga, falha da rodada
automatica virava Result.failure() sem nova
tentativa. A tela nao mostrava estado nenhum.

Entrou (item 1 do plano):

- Estado na tela, nos dois grupos de
  Configuracoes -> Biblioteca: desligada, em
  andamento, agendada com a proxima hora,
  aguardando condicoes, nao deu e tenta de
  novo com hora e numero da tentativa, e a
  ultima rodada concluida ou falhou com o
  horario. Estado do WorkManager pela tag do
  trabalho automatico de cada lado, mais o
  desfecho gravado de cada rodada automatica
  (EstadoAtualizacaoAutomatica, arquivo novo).
- Backoff conferido e reforcado: linear de 10
  minutos vira exponencial de 10 minutos nos
  dois lados (10, 20, 40..., teto do proprio
  WorkManager), e falha da rodada automatica
  de mangas tenta de novo ate 3 vezes antes
  de desistir.
- Rodada manual nao grava desfecho e nada
  automatico nasce ligado; nenhuma opcao
  mudou de chave, valor ou padrao.
- Limite honesto: agendamento periodico que
  ja existe mantem o backoff linear ate ser
  refeito (mudar uma opcao reagenda com o
  exponencial); nao trocamos a politica pra
  nao reiniciar o relogio do intervalo a
  cada abertura (pacote 299).

Fila registrada que ainda falta: itens do
plano 2027 (origem/assinatura no dialogo de
extensao nao confiavel; auditoria de
acessibilidade das telas principais;
medicoes antes/depois; validacao no aparelho
pelo checklist com matriz de estados) e
filas das referencias/Hikari.
