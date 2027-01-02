# Procurar a versao nova sem 403 (338)

Print dele de 2027-01-02 00:35: tela Sobre,
Stable v0.7.6, aviso "HTTP error 403" ao
procurar atualizacao. "To tentando instalar
a nova versao".

Causa: a procura usava so a API do GitHub
(api.github.com/.../releases/latest), que
sem conta aceita 60 consultas por hora por
endereco de rede. Na rede movel o endereco
e compartilhado com muita gente, o limite
estoura e a consulta volta 403. Conferido
fora do app: a mesma consulta respondeu
403 com X-RateLimit-Limit 60 e Remaining 0,
enquanto github.com/.../releases/latest
respondeu o redirecionamento normal pra
versao nova, e a lista de arquivos da
release (expanded_assets) traz nome,
tamanho, data e o SHA-256 do APK. O
download em si nunca foi o problema: ele
baixa do link da release, que nao passa
pela API.

Correcao: a consulta a API vai com os
cabecalhos que o GitHub pede (Accept,
versao da API e identificacao do app). Se
voltar 403 ou 429, a procura cai pra rota
sem API: o redirecionamento de
releases/latest diz a versao, a lista de
arquivos traz nome, tamanho, data e o
SHA-256, e as notas vem do NOVIDADES.md da
propria versao. A escolha do APK e a
validacao dos links oficiais continuam as
mesmas, origem/canal/data/tamanho/SHA-256
continuam mostrados antes de baixar, o
download continua so depois que ele
aceita, e integridade e mesma assinatura
continuam conferidas no arquivo baixado.
Sem token nem chave no app e sem
instalacao silenciosa. Se as duas rotas
falharem, o aviso sai em portugues dizendo
o limite e em quantos minutos libera.

Limite honesto: o limite de 60 por hora da
API sem conta continua existindo; a rota
sem API e que evita bater nele. O
Historico de versoes continua consultando
a API e, com o limite estourado, mostra o
erro em portugues com Tentar de novo. E a
versao ja instalada sem esta correcao
continua dando 403 ate instalar uma versao
com ela: nesse meio-tempo, esperar o
limite liberar, trocar de rede ou baixar o
APK pelo navegador em
github.com/Jefferson24323/Inkverse/releases/latest
e instalar por cima.
