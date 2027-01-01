# INKVERSE — Kiroku conferido, servidores
# progressivos (pacote 291)

Link que o Jefferson mandou em 2027-01-01:
github.com/Nahiro18/Kiroku. O Kiroku e um
fork do ReDantotsu, que e uma refacao do
Dantotsu: cliente de anime e manga centrado
no AniList (sincronizacao, listas e
descoberta pela conta), extensoes de
terceiros cadastradas pela pessoa, downloads
offline, pular abertura/encerramento/resumo
com tempos da comunidade, presenca no
Discord e visual "liquid glass" com desfoque
atras das superficies. A novidade que ele
anuncia sobre a base e o carregamento
progressivo de servidores de video: os
servidores aparecem do mais rapido pro mais
lento, sem esperar todos responderem, e o
resto continua carregando em segundo plano.

Licenca UPL (Unabandon Public License), que
incorpora todos os termos da GPLv3: codigo
dele nao entra no INKVERSE. So comportamento,
com codigo proprio, igual Animiru, Project
Nox, Yugen e Zangetsu. Nada subiu inteiro.

## O que ja existia (nao refeito)

- Fontes e lojas cadastradas pela pessoa nos
  dois lados, sem fonte embutida; busca
  global e unica com chips (276) e por voz
  (278); biblioteca, historico, downloads,
  categorias e listas.
- Trackers dos dois lados (AniList, MAL,
  Kitsu, Shikimori, Bangumi, Simkl e
  MangaBaka), so anime vinculado na mao e
  progresso nunca pra tras (277). Aqui a
  conta do tracker nao e obrigatoria nem o
  centro do app.
- Pular abertura/encerramento com tempos da
  fonte e da comunidade, funcionando offline
  (279), e pular filler/resumo.
- Servidores buscados em paralelo, cada um
  com prazo e erro isolado; toque direto na
  maior qualidade com folha HQ e queda pra
  proxima alternativa (259); torrent com
  cache pela memoria e envio limitado
  (251, 272); atualizacao propria.

## Fila do Kiroku

1. Presenca no Discord (ja estava na fila do
   Zangetsu, pacote 278): mostrar o que esta
   assistindo/lendo, so com a pessoa ligando
   e com a conta dela; nada sai do aparelho
   sem ela pedir.
2. Desfoque atras das superficies ("liquid
   glass"): so como opcao visual, sem mexer
   no layout principal dos prints dele nem
   no preto absoluto; medir o custo na
   rolagem antes, na biblioteca grande dele.

Fora: marca/nome dele, AniList obrigatorio
ou como centro do app, fonte embutida e
scraping especifico.

## O que faltava e entrou

- Servidores progressivos, comportamento do
  Kiroku com codigo proprio: a resolucao de
  cada servidor virou uma funcao so,
  compartilhada entre a busca comum e a
  progressiva. Na progressiva, cada servidor
  entra na lista assim que responde, do mais
  rapido pro mais lento, e a folha de baixar
  ja mostra os que chegaram, com aviso de
  que o resto continua buscando. Da pra
  escolher um servidor rapido sem esperar o
  pior (o prazo por servidor e de 90s).
- O toque direto no episodio nao muda:
  continua esperando todos os servidores pra
  entrar na maior qualidade, como ele
  escolheu no pacote 259. A lista final da
  busca progressiva e a mesma da comum.
