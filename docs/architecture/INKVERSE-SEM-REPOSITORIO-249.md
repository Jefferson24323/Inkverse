# Selo "Sem repositorio" (pacote 249)

Pedido do proprietario com prints de Navegar > Animes >
Extensoes: AniBunker, Anikyuu e Rede Canais instaladas
com o selo "Sem repositorio".

## Conferencia

Nos indices reais das lojas cadastradas dele, as tres
existem no catalogo do Project Nox, com o mesmo pacote
da instalada. O selo aparecia porque a instalada nao
casava com o catalogo montado no aparelho, e havia tres
caminhos pra isso sem a loja sumir de verdade:

- Loja oculta era pulada na leitura do catalogo:
  instalada dela ficava fora do catalogo, com o selo e
  sem atualizacao.
- Loja cadastrada que falhava ao ler virava selo nas
  instaladas dela, como se a loja nao existisse.
- Duas instaladas com mesmo nome e idioma, de pacotes
  diferentes, uma era descartada na deduplicacao por
  nome e ganhava o selo estando na loja.

## O que entrou

- Loja oculta e lida numa lista separada e volta a
  valer pras extensoes ja instaladas dela (selo fora,
  atualizacao de volta, mesma escolha de assinatura);
  o resto do catalogo dela segue fora da lista.
- Com alguma loja falhando ao ler, o selo nao aparece;
  o aviso de erro da tela ja explica o motivo.
- A deduplicacao por nome e idioma nunca descarta uma
  instalada.
- Se a loja de origem realmente nao estiver
  cadastrada, o selo fica, agora tocavel: explica o
  que significa e leva pra tela de lojas pra cadastrar.
- Nenhuma extensao nem loja e apagada.
