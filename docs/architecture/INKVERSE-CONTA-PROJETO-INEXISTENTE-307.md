# INKVERSE pacote 307 - conta: projeto
# inexistente no DNS

Print de 2027-01-01 17:18: Criar conta
com o aviso "Nao achei o endereco do
projeto. Confira a URL salva e sua
intern..." cortado.

Conferido no codigo: URL salva
normalizada ao usar (273), nenhum
caminho com URL antiga, nova tentativa
com DNS seguro rodando e erro de verdade
(UnknownHost nos dois DNS). Conferido
fora do app, so leitura publica: o host
do projeto responde NXDOMAIN (Status 3)
no DNS publico da Cloudflare e do
Google, em A, AAAA e CNAME, enquanto
supabase.co resolve normal. Esse
endereco de projeto nao existe no DNS:
URL salva diferente da do painel, projeto
pausado no plano FREE ou apagado. Quem
resolve e o painel do Supabase (conferir
a URL letra por letra, projeto ativo e
restaurar se estiver pausado); nenhum
pacote cria o projeto.

O defeito do app era a mensagem culpar a
internet e o aviso cortar o endereco.
Agora, quando os dois DNS nao acham o
host, o app consulta o DNS publico
(Cloudflare, reserva Google; so o host,
sem chave nem dado pessoal): NXDOMAIN
vira mensagem propria em portugues, e o
erro fica escrito inteiro dentro do
dialogo. So a Publishable key entra no
app; Secret/service_role nunca.
