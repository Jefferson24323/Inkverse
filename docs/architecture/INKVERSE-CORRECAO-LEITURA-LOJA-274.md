# INKVERSE — correcao LeituraLoja (pacote 274)

Log do Montar INKVERSE de 2027-01-01 11:18
(versao automatica 0.7.3), enviado pelo
Jefferson: compilacao falhou com 9 erros,
todos em AnimeBrowseTab.kt — "Unresolved
reference 'LeituraLoja'" nas linhas 185 e 193
e tipos nao inferidos nas linhas em volta
(175-177, 199, 204, 208), todos consequencia
da mesma classe faltando. Erro de codigo, nao
de rede: sem 429 e sem push recusado, entao
nao e re-run.

## Causa conferida no codigo

No pacote 271 (lojas lidas em paralelo), a
edicao que usa LeituraLoja entrou no arquivo
antes da edicao que cria a classe, e a guarda
da criacao era so o nome "LeituraLoja". Como o
uso ja tinha posto o nome no arquivo, a guarda
achou que ja estava aplicado e pulou a
criacao em silencio. O Aplicar pacote nao
compila, entao o erro so apareceu no Montar,
junto com o 272 ja aplicado. Mesma familia da
licao do pacote 261/262: guarda nunca pode ser
nome que outra edicao do mesmo pacote ja
escreveu no arquivo.

## O que a correcao muda

- Cria a classe que faltou, exatamente como o
  271 desenhava: private data class
  LeituraLoja(repositorio, oculta, meta,
  extensoes, falha), antes do estado do
  catalogo, com guarda na declaracao inteira.
- Nada mais: comportamento igual ao desenhado
  no 271, sem texto novo de tela e sem
  novidade visivel pra quem instala.

## Varredura da leva

- Os outros arquivos do 271 e do 272 sao do
  mesmo modulo :app e o compilador listou so
  esses 9 erros, todos da mesma classe; nenhum
  outro erro escondido no log.
- O 273 (ainda nao aplicado quando o log foi
  gerado) foi conferido guarda a guarda pelo
  mesmo tipo de armadilha e simulado junto com
  este pacote no clone: definicoes e usos
  conferem depois da sequencia.
- O que a varredura nao prova: compilacao de
  verdade continua sendo o Montar no GitHub, e
  o comportamento no aparelho continua sendo a
  conferencia dele (Navegar carregando as
  lojas juntas, conta criando).
