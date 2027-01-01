# INKVERSE — busca na fonte sem resultados nao e erro (pacote 297)

Print do Jefferson em 2027-01-01: busca por
"Open-0604" dentro da fonte MissAV devolveu
"A fonte devolveu um erro... Detalhe tecnico:
Exception: No more results found", com botao
Tentar de novo. Ele reforçou: "Eu to
pesquisando e nao ta encontrando nada" e
pediu melhorar a busca de anime.

## Causa conferida no codigo

- Varias fontes (formato Aniyomi/Mihon)
  sinalizam "sem resultados" ou "sem mais
  resultados" lancando excecao, em vez de
  devolver lista vazia. E o jeito que a
  extensao tem de dizer "acabou".
- Anime: a tela da fonte, a busca global e a
  busca unica tratavam essa excecao como erro
  de verdade — tela vermelha, detalhe tecnico
  cru em ingles e Tentar de novo, mesmo nao
  havendo nada quebrado.
- Manga: a fonte aberta pelo Paging ja
  tratava pagina vazia como estado vazio
  (NoResultsException), mas a excecao da
  fonte virava LoadResult.Error, com cara de
  erro igual ao anime.
- A busca desistia na primeira forma do
  texto: codigo com hifen nao achava a forma
  sem hifen (e o contrario), texto com acento
  nao achava sem acento, e filtro padrao que
  a fonte ja traz ligado podia esconder o
  resultado inteiro sem aviso.

## Correcao

- Detector unico de "sem resultados" da
  fonte (mensagem ou classe da excecao, na
  cadeia de causas), nos dois lados.
- Anime, tela da fonte: sem resultados vira
  o estado vazio que ja existia ("Nenhum
  anime encontrado com essa busca" e os
  vazios de Popular/Recentes), sem vermelho
  e sem detalhe tecnico. Na paginacao, so
  marca que nao tem proxima pagina, sem erro
  de paginacao.
- Busca de anime que volta sem resultados
  tenta de novo sozinha, antes de mostrar
  vazio: variantes do texto (sem acento,
  hifen/sublinhado virando espaco, tudo
  junto) e uma tentativa sem os filtros
  padrao da fonte. A primeira que trouxer
  titulo vence; se nenhuma trouxer, ai sim
  e vazio de verdade.
- Busca global e busca unica: fonte sem
  resultados aparece como "Nenhum resultado
  nesta fonte", igual a fonte que devolve
  lista vazia, sem icone de erro.
- Manga, fonte aberta: excecao de sem
  resultados vira o mesmo estado vazio da
  pagina vazia; na busca, as mesmas
  variantes e a tentativa sem filtros
  valem antes de desistir; na paginacao,
  so encerra a lista.
- Erro de verdade (conexao, demora, fonte
  incompativel, qualquer outro) continua
  erro em portugues com tentar de novo,
  como antes. Nada esconde por padrao e
  nenhum filtro escolhido por ele e mexido:
  a tentativa sem filtros so acontece
  quando a busca com filtros nao achou nada.

Sem migracao, nenhum texto novo de tela
(reusa os estados vazios que ja existiam).
