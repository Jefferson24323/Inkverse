# Automatico nos dois lados (pacote 299)

Pedido do Jefferson: atualizacao automatica da biblioteca
funcionando pra manga e anime, e backup tambem.

Ja existia: manga agendado (LibraryUpdateWorker), anime
agendado proprio desligado por padrao com limite, backup
automatico incluindo anime (opcoes padrao ligadas).

Buraco: ao abrir o app so o anime garantia o agendamento
(KEEP). Manga e backup so agendavam na migracao, ao mudar
a opcao ou ao restaurar; trabalho apagado pelo Android/OEM
deixava a opcao ligada sem nunca rodar. Rodada atrasada
esperava o proximo ciclo. Worker de anime sem primeiro
plano podia ser morto no meio.

Entrou: abrir o app garante os tres com KEEP (sem
reiniciar o relogio, nada liga sozinho); rodada atrasada
de manga e de backup entra na hora com as mesmas
restricoes; worker de anime sobe pra primeiro plano
quando o Android permite; tela explica notificacao e
economia de bateria em portugues.
