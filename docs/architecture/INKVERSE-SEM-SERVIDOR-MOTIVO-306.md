# INKVERSE pacote 306 - episodio sem servidor

Prints de 2027-01-01 17:16: Jav Guru com
"Buscando episodio..." e JavGG com a folha
em "Nenhum servidor devolveu video pra
este episodio.", sem motivo nem saida.

Conferido: servidor preferido (298) e
qualidade preferida (54) so ordenam, nao
filtram. Prazo ja existia (chamarFonte
90s por chamada, servidores em paralelo).
O defeito: erro de cada servidor engolido
em silencio no resolver compartilhado
(timeout, Cloudflare, login e erro da
fonte viravam lista vazia), video sem
link tocavel contando como encontrado e
folha de erro sem tentar de novo, WebView
ou outra fonte.

Agora a busca devolve o motivo em
portugues (fonte nao listou servidor,
nenhum servidor respondeu com o erro de
verdade, respondeu sem video, ou listou
servidor sem link tocavel), so video
tocavel entra na lista, fonte que
respondeu vazia ganha uma nova tentativa
automatica (erro/demora nao, pra nao
dobrar a espera) e a folha oferece Tentar
de novo, Abrir na WebView e Procurar em
outra fonte. Se a fonte nao tem video
mesmo (removido ou travado por conta/
pagamento), a tela diz isso e o caminho
e WebView ou outra fonte; nenhum pacote
cria video que a fonte nao devolve.
