# Pacote 247 - Etapa 11: procedimento de incidente.
# Ultima fatia de codigo da etapa. A fila do pacote 246
# tinha dois itens: auditoria de dependencias/analise
# estatica no pipeline (workflow e edicao manual do
# proprietario, entregue como arquivo colavel fora do
# pacote) e procedimento de incidente (este pacote).
# So documentacao no repositorio: nenhum codigo, nenhuma
# tela, nada muda pra quem instala, entao sem NOVIDADES.
# Sem chave/token no app, nada destrutivo, conta por
# ultimo, Etapa 6 dispensada.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 246" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 246 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def novo_arquivo(caminho, conteudo):
    p = raiz / caminho
    if p.exists():
        if p.read_text(encoding="utf-8") == conteudo:
            return
        print(f"Arquivo existente diferente: {caminho}")
        sys.exit(1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


# 1) Procedimento de incidente no repositorio: o que fazer
# se uma release, uma loja/repositorio de extensoes ou uma
# extensao for comprometida. Ordem fixa: conter, revogar,
# avisar, corrigir, publicar, registrar. Sem apagar
# evidencia e sem expor segredo em aviso publico.
novo_arquivo(
    "docs/architecture/ETAPA-11-INCIDENTE-247.md",
    """# Etapa 11 - Procedimento de incidente (pacote 247)

O que fazer se uma release, uma loja/repositorio de
extensoes ou uma extensao for comprometida. Vale tambem
pra chave vazada e conta do GitHub invadida. A ordem e
sempre a mesma: **conter, revogar, avisar, corrigir,
publicar, registrar**. Nada de apagar evidencia pra
"limpar" antes de entender o que aconteceu.

## Principios que nao mudam no susto

- A assinatura do app e o `applicationId` (`app.inkverse`)
  nao trocam no meio do incidente. Trocar a assinatura
  impede instalar por cima e faz todo mundo perder a
  atualizacao normal; so com plano proprio, avisado antes.
- Nenhum segredo vai pro aviso publico, pra release, pro
  codigo ou pra conversa: nem chave, nem token, nem senha,
  nem o conteudo do keystore. Aviso diz o que aconteceu e
  o que a pessoa deve fazer, sem o detalhe que ajuda o
  atacante.
- Downgrade nao existe no Android: quem instalou a versao
  ruim so sai dela com uma versao nova de `versionCode`
  maior. Por isso a correcao e sempre publicar pra frente,
  nunca "voltar" a release anterior como se fosse nova.
- Biblioteca, historico e progresso de quem usa nao sao
  apagados pela correcao. Se algum dado precisar sair, a
  release avisa antes, em linguagem simples.

## 1. Conter (primeira hora)

- Release/APK comprometido: marcar a release como
  pre-release ou apagar o asset do APK no GitHub, pra
  parar de baixar. Nao apagar a tag nem o historico antes
  de anotar versao, data, SHA-256 do arquivo ruim e de
  onde ele veio.
- Loja/repositorio de extensoes comprometido: tirar o
  endereco das recomendacoes e dos textos do app na
  proxima versao; quem ja cadastrou a loja continua com
  ela salva, entao o aviso precisa dizer pra remover a
  loja manualmente em Navegar > Extensoes.
- Extensao comprometida: avisar pra desinstalar a extensao
  pelo nome e pacote. O app nao desinstala extensao de
  terceiro sozinho e nao deve fingir que desinstalou.
- Conta do GitHub invadida: trocar a senha, revogar
  sessoes e tokens, ligar/confirmar verificacao em duas
  etapas e conferir commits, releases e workflows que nao
  foram feitos pelo proprietario antes de publicar qualquer
  correcao.

## 2. Revogar o que vazou

- Token ou chave que apareceu em log, print ou commit e
  tratado como vazado mesmo se "ninguem viu": revogar e
  gerar outro. Apagar o commit nao desvaza.
- Chave do OpenSubtitles e dos trackers e de cada pessoa e
  fica so no aparelho dela; se a do proprietario vazar,
  ele revoga na conta dele e cola a nova no app. Nenhuma
  chave de usuario vai pro repositorio.
- Supabase: a chave publica (anon) pode ser trocada no
  painel se precisar; a `service_role` nunca entra no app
  e, se um dia vazar, e rotacao imediata no painel e
  revisao das regras de acesso antes de qualquer release.
- Keystore de assinatura vazado e o caso mais grave: nao
  ha revogacao que preserve instalar por cima. Conter a
  distribuicao, avisar com clareza e decidir com calma o
  plano de troca de assinatura como projeto proprio, sem
  prometer prazo no aviso.

## 3. Avisar quem usa

- Aviso curto, em portugues primeiro e ingles embaixo, na
  release corrigida e nos canais que existirem (pagina do
  app, Discord quando houver). Sem citar outra marca e sem
  bastidor: o que aconteceu, qual versao/loja/extensao
  afeta, o que fazer agora e o que nao precisa fazer.
- Se a pessoa nao precisa fazer nada alem de atualizar,
  dizer isso. Se precisa desinstalar extensao, remover
  loja ou trocar senha de algum servico, dizer o passo
  exato, um por linha.
- Nao afirmar que "nenhum dado foi afetado" sem ter
  conferido. Quando nao souber, dizer que esta conferindo
  e atualizar o aviso depois.

## 4. Corrigir e publicar

- Correcao entra pelo fluxo normal de pacotes numerados,
  um de cada vez aguardando o verde, sem pular a
  conferencia do repositorio. Urgencia nao justifica subir
  arquivo sem testar o pacote duas vezes.
- Montar com versao e novidades vazios gera o proximo
  numero sozinho na sequencia atual; conferir que o
  `versionCode` subiu e que a assinatura e a mesma de
  sempre antes de anunciar.
- A tela de atualizacao ja confere integridade (SHA-256,
  mesmo pacote, mesma assinatura) antes de oferecer
  instalar; release corrigida usa esse mesmo caminho, sem
  instalacao silenciosa e sem atalho por fora do Android.
- Depois de publicar, baixar o APK da release e conferir
  o SHA-256 contra o que a tela de atualizacao mostra.

## 5. Registrar e aprender

- Anotar no roteiro do projeto: data, o que foi
  comprometido, como foi descoberto, o que foi revogado,
  qual versao corrigiu e o que muda pra nao repetir.
  Sem segredo e sem dado pessoal de quem usa.
- Se o incidente veio de dependencia, a correcao inclui
  atualizar a dependencia e conferir o relatorio da
  auditoria de dependencias do pipeline (workflow manual
  do proprietario, arquivo colavel entregue no pacote
  247). Achado alto conhecido nao espera a proxima
  feature.
- Revisar este documento depois do primeiro uso real:
  passo que nao funcionou sai, passo que faltou entra.

## O que este procedimento nao promete

- Nao ha como recolher APK ja baixado nem extensao ja
  instalada no aparelho de outra pessoa; o que da e parar
  a distribuicao, avisar e publicar a correcao.
- Extensao de terceiro roda com o acesso que o Android da
  a ela; o app reduz o risco (loja e APK so https,
  assinatura conferida, WebView sem arquivo local), mas
  nao transforma fonte desconhecida em fonte confiavel.
""",
)

# 2) Changelog. Sem NOVIDADES: documento interno, nada
# muda na tela de quem instala.
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 246\n",
    """## INKVERSE pacote 247

Etapa 11, ultima fatia de codigo: procedimento de
incidente documentado no repositorio
(`docs/architecture/ETAPA-11-INCIDENTE-247.md`) - conter,
revogar, avisar, corrigir, publicar e registrar se uma
release, loja ou extensao for comprometida, sem trocar
assinatura/applicationId no susto e sem segredo em aviso
publico. A auditoria de dependencias/analise estatica do
pipeline vai como workflow colavel de edicao manual do
proprietario, fora do pacote. Com o 247 verde, a parte de
codigo da Etapa 11 fecha; restam a validacao no aparelho
e ele colar o workflow. Sem chave/token no app, conta
por ultimo, Etapa 6 dispensada.

## INKVERSE pacote 246
""",
)

print("Pacote 247 aplicado: Etapa 11, procedimento de incidente.")
