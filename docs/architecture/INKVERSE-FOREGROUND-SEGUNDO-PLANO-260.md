# INKVERSE pacote 260 - foreground recusado em segundo plano

Log do Jefferson via Copilot (2027-01-01, Xiaomi
Android 16): ForegroundServiceStartNotAllowedException
no EHentaiUpdateWorker, via WorkManager e
SystemForegroundService, sem falha fatal do app.
Aviso separado de extensao nao confiavel.

## O que foi conferido

- Nao existe EHentaiUpdateWorker no codigo do
  INKVERSE: o nome vem de fora do app (extensao).
  Codigo de extensao nao se corrige daqui; atualizar
  a extensao e o caminho dela. O que o app controla
  foi endurecido abaixo.
- Workers do app com foreground: atualizacao da
  biblioteca, download de manga, download de anime,
  backup criar e restaurar. Todos ja passavam por
  setForegroundSafely, que capturava
  IllegalStateException (a excecao do Android 12+ e
  subclasse) e seguia sem foreground. Nenhum usa
  expedited. O worker automatico de anime nao pede
  foreground.
- O que faltava: rodada periodica com o app fechado
  ainda tentava subir o servico, o Android recusava
  e o erro ia pro log como ERROR; e o instalador de
  extensao chamava startForegroundService direto,
  com a recusa virando mensagem crua na tela.
- Aviso "isn't trusted": protecao esperada do
  ExtensionLoader de manga. Assinatura fora das
  lojas cadastradas nao carrega ate a pessoa confiar
  na tela de Extensoes (dialogo de confianca) ou a
  loja dona ser cadastrada. Nao e bloqueio indevido
  e nao tem relacao com o erro do servico. O loader
  de anime nao tem essa trava. Nenhuma protecao foi
  afrouxada.

## O que mudou

- setForegroundSafely: no Android 12+, processo em
  segundo plano de verdade (importancia de servico
  ou cache) nem tenta o foreground; a tarefa
  continua igual, so sem a notificacao de
  progresso, com aviso WARN no log. Processo
  visivel/perceptivel continua tentando, recusa
  continua capturada e cancelamento relanca.
- Instalador de extensao: recusa do
  startForegroundService vira motivo claro na tela
  (abrir o INKVERSE e tocar de novo), texto novo
  nos tres idiomas.

Sem migracao, nada apagado. Validacao: Aplicar
pacote verde + Montar + aparelho (atualizacao
automatica com o app fechado rodando sem erro no
log, download com o app aberto com notificacao de
progresso igual).
