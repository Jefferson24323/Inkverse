# Crash ao selecionar na Biblioteca de Animes (pacote 364)

Arquivo do erro dele de 2027-01-02 10:37: PDF com
o log do aparelho na versao 0.7.8. O app fechava
com IllegalFormatConversionException
"d != java.lang.String" em BibliotecaAnimesContent,
ao montar o texto de quantos estao selecionados.

## Causa

O texto ink_selecionados_contagem estava duplicado
nos tres idiomas: uma definicao pedindo texto
(%1$s) e outra pedindo numero (%1$d). A que vale
no app montado e a de numero, mas a Biblioteca e
os Detalhes passavam a contagem como texto, e a
busca global passava como numero. Selecionar na
Biblioteca fechava o app; nos Detalhes, idem.

## Correcao

- Uma definicao so, pedindo numero, nos tres
  idiomas, e as tres telas passando numero.
- Os outros quatro textos duplicados identicos
  nos tres idiomas tambem ficam um so.
- Varredura dos outros textos que pedem numero:
  nenhum outro recebe texto no lugar.
