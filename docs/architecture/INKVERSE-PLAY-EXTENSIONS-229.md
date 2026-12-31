# INKVERSE Play — catalogo e detalhes por tipo (pacote 229)

Quarta fatia da Etapa 5 (fila do pacote 228), conta
por ultimo: o catalogo e a ficha do conteudo mostram
o tipo do Play (filme, serie, anime, dorama) pelo
contrato declarado pela fonte no pacote 226.

## O que ja existia e foi reusado

- Biblioteca, historico, downloads, categorias,
  pastas, assistir depois, anotacoes, backup e player
  MPV do lado anime: a ficha ja usa todos, e nenhum
  foi duplicado nem substituido.
- Selos e rotulos de tipo/capacidade da central de
  extensoes (pacote 227) e chips de categoria da
  pesquisa (pacote 228).
- Extensao de anime atual declarada `LEGACY_ANIME`:
  so ANIME, sem presumir filme, serie ou dorama.

## O que o 229 fez

- `SeloTipoPlay`: selo do tipo unico declarado pela
  fonte; fonte com mais de um tipo nao ganha selo
  unico inventado.
- Ficha do conteudo: selo do tipo no cabecalho, junto
  de status e fonte.
- Catalogo da fonte: selo do tipo no cartao em grade
  (some na selecao em lote) e no item em lista.

Nenhuma extensao existente substituida, nenhuma fonte
embutida, nenhum scraping, nenhuma tela falsa, nenhum
dado tocado. Sem migracao. Textos reusados dos pacotes
227/228, sem texto novo.

## Fila restante da Etapa 5

Listas e acompanhamento locais por tipo (quero
assistir, assistindo, pausado, concluido, abandonado;
filme: quero assistir/assistido), sem simular sync
enquanto a conta segue por ultimo.
