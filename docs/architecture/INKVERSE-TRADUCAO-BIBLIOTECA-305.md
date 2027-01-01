# INKVERSE pacote 305 - traducao da Biblioteca

Pedido de 2027-01-01 17:14: traducao
automatica da Biblioteca; "so tem em
outras coisas".

Ja existia (pacote 24): tradutor gratuito
sem chave, cache no aparelho, interruptor
ligado por padrao em Configuracoes ->
Navegar, e chamada nos itens da Biblioteca
dos dois lados, filtros e sinopse (102).
Faltava na Biblioteca: cada item pedia
sozinho ao aparecer, rolando o pedido era
cancelado ao sair da tela; categoria,
genero sob o titulo e titulo de grupo nao
traduziam.

Agora, pelo mesmo caminho e sem
configuracao nova: ao abrir a Biblioteca,
os primeiros 160 titulos da categoria/
lista filtrada traduzem em lote em segundo
plano (traduzirVarios, um pedido por lote
de 40) e ficam no mesmo cache; rolar
mostra traduzido na hora. Teto por
abertura pra biblioteca enorme nao
traduzir tudo de uma vez nem travar a
tela. Categoria, genero e grupo passam
pelo mesmo textoTraduzido. Titulo original
continua no banco, na busca/ordenacao e
como descricao acessivel do traduzido.
Interruptor desligado = nenhum pedido.
