# INKVERSE — conta: URL e rede (pacote 273)

Relato do Jefferson de 2027-01-01, com print:
ao criar a conta, aviso cru em ingles "Nao deu
pra entrar. Unable to resolve host ...", mesmo
depois de apagar a URL salva e colar a certa.

## Causa conferida no codigo

- A validacao da URL so pedia comecar com
  https:// e ter um ponto no meio. Host com
  caractere errado da colagem (aspa no fim,
  sublinhado), caminho colado junto
  (/auth/v1, /dashboard/...) e ate o link do
  painel do Supabase passavam como validos e
  so quebravam no entrar, com erro de DNS ou
  de caminho.
- A tela nao mostrava o endereco salvo: o
  resumo era generico, entao nao dava pra
  conferir na tela se a URL guardada era a
  certa, letra por letra.
- O cliente HTTP proprio da conta usava so o
  DNS do aparelho/operadora. O resto do app
  tem DNS seguro opcional (DoH); se o DNS da
  rede nao resolve o projeto, a conta falhava
  mesmo com tudo certo.
- Erro de rede e erro conhecido do servidor
  saiam crus, em ingles, sem dizer o que
  conferir.

## O que a correcao muda

- `normalizarUrlConta`: espacos e aspas da
  colagem fora, endereco sem esquema ganha
  https://, maiusculas do host viram
  minusculas, caminho/consulta/fragmento fora
  (fica so esquema e host) e link do painel
  (supabase.com/dashboard/project/<ref>) vira
  o endereco do projeto (<ref>.supabase.co).
  Vale ao salvar na tela e ao usar no auth,
  entao URL salva antiga tambem e corrigida
  no uso, sem ele precisar colar de novo.
- Validacao de host de verdade: rotulos so
  com letra, numero e hifen, sem comecar ou
  terminar com hifen, final com pelo menos
  duas letras. Colagem errada e recusada na
  tela, com o motivo, em vez de virar erro
  de DNS no entrar.
- A tela mostra o que esta salvo: o endereco
  inteiro embaixo de "URL do projeto
  Supabase" e a chave mascarada (comeco e
  fim) embaixo da chave publica. No dialogo
  da URL, a previa mostra como o endereco
  vai ficar salvo.
- Nova tentativa com DNS seguro (Cloudflare,
  o mesmo do resto do app) quando o DNS do
  aparelho nao resolve o host. So nessa
  falha; o caminho normal nao muda.
- Erro em portugues dizendo o que conferir:
  host nao resolvido (com o endereco que
  falhou), sem conexao, demora demais, e os
  erros conhecidos do servidor (credenciais,
  e-mail ja cadastrado, senha fraca, muitas
  tentativas, confirmar e-mail). Erro
  desconhecido do servidor continua mostrando
  a mensagem dele.

## Limites honestos

- Se o endereco salvo tiver letra trocada no
  meio do nome do projeto, nenhum conserto
  adivinha o certo: a tela agora mostra o
  endereco salvo pra conferir e o erro nomeia
  o host que falhou.
- Sem internet de verdade, criar conta
  continua nao indo; a mensagem so fica
  clara.
- Nenhuma URL nem chave de ninguem entrou no
  codigo; continua tudo guardado so no
  aparelho, e a chave Secret segue recusada.
