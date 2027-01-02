# Capas de anime com a fonte junto (353)

"Proximo" dele de 2027-01-02 07:49, depois
da fila do AniZen fechar no 352. Fatia
registrada desde o pacote 340: a grade da
fonte ganhou o modelo CapaFonteAnime
(cliente e cabecalhos da fonte, cache em
disco, nova tentativa em falha passageira
e endereco relativo resolvido), mas as
outras telas de anime continuaram passando
a URL crua pro carregador de imagem. Fonte
que protege a imagem devolve erro e a capa
some nessas telas, mesmo abrindo na grade.

Conferido no codigo atual, passavam URL
crua: Biblioteca de animes (grade e lista),
detalhes (fundo e capa do cabecalho,
relacionados, miniatura do episodio, capa
ampliada e salvar/compartilhar a capa),
Historico de animes, historico unificado,
Continuar assistindo, Atualizacoes,
Calendario, Downloads, Migrar (aba e busca
do destino), listas da Play, Quero assistir
depois, Sortear, widget de proximos
episodios e o Continuar do Inicio, que nem
guardava a fonte do item.

Ja usavam o modelo e nao foram refeitos:
grade e lista da fonte aberta, Feed, busca
global de anime e busca unificada (340).
Capa do AniList (temporada, ordem pra
assistir, elenco) e icone de loja nao vem
de fonte instalada e continuam na URL
crua, que e o certo pra elas.

Entrou: toda capa vinda de fonte passa pelo
CapaFonteAnime com a fonte do item, reusando
o buscador do 340 sem mudar cache nem o
comportamento de quem ja carregava. O item
do Continuar do Inicio ganhou a fonte
(sourceId, sem migracao) nos dois lados: o
anime usa o CapaFonteAnime e o manga o
modelo de capa dele, igual ao resto do app.
Sem texto novo, sem migracao, sem workflow.

Fila registrada que ainda falta: arquivos
MPV do usuario na pasta mpv-config com
validacao de seguranca; Relations no menu
dos detalhes; resto da organizacao das
configuracoes dos dois lados em fatias;
itens do plano 2027 e filas das
referencias/Hikari.
