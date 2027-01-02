# Plano 2027 - origem e assinatura no dialogo de confianca (359)

"Proxima" de 2027-01-02 09:27, continuando os
itens do plano 2027 depois do 358 (estado da
atualizacao automatica). O plano foi registrado
no pacote 267.

Conferido no codigo atual: o dialogo de
confianca (ExtensionTrustDialog, em
ExtensionsScreen) so mostrava o titulo generico
e a frase de risco herdada, sem dizer qual
extensao e, de onde ela veio, o que a
assinatura significa nem ate onde a confianca
vale. Os botoes eram Confiar e Desinstalar,
sem um agora nao pra fechar sem decidir.

A protecao em si esta certa e nao muda:
extensao cuja assinatura nao bate com nenhuma
loja cadastrada fica parada sem carregar
(ExtensionLoader + TrustExtension), confiar
grava pacote + versao + carimbo, atualizacao
com outro carimbo pergunta de novo e revogar
continua em Configuracoes -> Navegar. No anime
nao ha dialogo de confianca: a assinatura la e
conferida na instalacao (pacote 349), entao
nada foi inventado la.

Entrou (item 2 do plano), so no dialogo e em
linguagem simples:

- Qual extensao: nome e versao.
- Origem: nome da loja cadastrada, ou que ela
  esta no aparelho mas nao veio de nenhuma
  loja cadastrada (arquivo, ou loja removida
  do cadastro).
- O que a assinatura significa: carimbo de
  quem fez a extensao, conferido com o das
  lojas cadastradas; como nao bateu, ela ficou
  parada sem carregar. O comeco do carimbo
  aparece, pra conferir com a loja.
- O risco dito claro e ate onde confiar vale
  (so esta versao com este carimbo; revogar
  depois em Configuracoes -> Navegar).
- Botao Agora nao, pra fechar sem confiar nem
  desinstalar. Confiar continua decisao dele.

Fila registrada que ainda falta: itens do
plano 2027 (auditoria de acessibilidade das
telas principais; medicoes antes/depois;
validacao no aparelho pelo checklist com
matriz de estados) e filas das
referencias/Hikari.
