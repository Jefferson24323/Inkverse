# INKVERSE pacote 313 - conta pronta pra
# todo mundo, sem colar nada

Jefferson escolheu em 2027-01-01 19:22:
conta pronta pra todo mundo, sem colar
nada, em vez de cada pessoa criar o projeto
dela e colar URL e chave. O endereco do
projeto INKVERSE dele vem dentro do app
(CONTA_URL_PADRAO) e a chave publica
(Publishable) dele entra em
CONTA_CHAVE_PUBLICA_PADRAO, em
ContaInkverse.kt. Quem instala so cria a
conta com e-mail e senha: sem criar projeto,
sem colar URL nem chave, e a tela da conta
mostra o projeto em uso com o selo de
padrao. A Publishable pode ir dentro do
app: ela so deixa cada conta ver o que e
dela, com as regras de acesso (RLS) no
servidor. A Secret e a service_role nunca
entram, em lugar nenhum.

FALTA uma coisa: a Publishable dele nao
esta em nenhum arquivo, so mascarada nos
prints. A constante nasce vazia e marcada;
ele manda a chave publica uma vez e um
pacote de uma linha preenche. Ate la,
aparelho novo sem nada salvo segue nao
configurado, sem quebrar, e o aparelho dele
com URL e chave salvas continua igual.

Trocar o projeto continua possivel: valor
salvo no aparelho manda por cima do padrao
em entrar, criar conta e sincronizar, e
apagar o valor salvo volta pro padrao, sem
apagar sessao nem o resto do que esta
salvo. Sem conta, o app continua inteiro e
login nunca e obrigatorio.

O que continua dele cuidar no painel: as
contas de todo mundo ficam no projeto dele,
o plano gratuito tem limite de uso e de
usuarios, e projeto pausado por inatividade
derruba o entrar ate ele restaurar. Antes
de abrir pra muita gente, conferir no
painel confirmacao de e-mail, limite de
criacao de contas e o aviso de uso do
plano.
