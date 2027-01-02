# Pacote 367 - plano 2027: validacao no aparelho
# pelo checklist com matriz de estados do PDF
# (ele disse "proxima" em 2027-01-02 16:13, com
# o 366 ja aplicado e a raiz limpa). Ultimo
# item da fila do plano 2027: o checklist
# completo e pronto pra ele seguir no celular
# principal, em portugues simples, cobrindo a
# leva recente (342-366), os itens do plano e
# a matriz de estados do PDF (app aberto,
# minimizado, tela bloqueada, reinicio,
# economia de bateria, rede caindo). Sem
# codigo: quem valida e o aparelho dele, e o
# que falhar vira correcao numerada. Sem
# NOVIDADES, porque quem instala nao ve
# mudanca no app.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 366" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 366 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)

CHECKLIST = '# INKVERSE — Checklist de validação no celular\n\nJefferson, este é o roteiro pra conferir a versão nova no seu celular\nprincipal. Não precisa fazer tudo de uma vez: pode ir por partes e me\nmandar print do que der errado, ou o fim do log se o app fechar.\nMarque com [x] o que passou. Se algo falhar, anote o número do item.\n\n## Antes de começar\n\n- [ ] 0.1 Fazer backup manual com **Animes ligado** antes de instalar.\n- [ ] 0.2 Instalar a versão nova **por cima**, sem desinstalar.\n- [ ] 0.3 Abrir o app: biblioteca, histórico e progresso continuam lá,\n      nada zerou.\n- [ ] 0.4 Em Configurações → Sobre, conferir a versão nova instalada.\n\n## Parte 1 — O que mudou na leva recente\n\n- [ ] 1.1 Fonte de anime aberta: a grade **não pisca** ao rolar e\n      título já salvo não aparece e some.\n- [ ] 1.2 Selecionar tudo numa fonte: o contador mostra **só quantos\n      vão ser adicionados**, sem dizer quantos já estão salvos.\n- [ ] 1.3 Aba Atualizações: trocar entre Mangás e Animes **sem uma\n      lista por cima da outra** e sem piscar.\n- [ ] 1.4 Atualizações: o número na barra de baixo some depois de ver.\n- [ ] 1.5 Navegar → Animes → Feed: criar categoria, mover uma busca\n      salva pra ela, arrastar pra reordenar e reabrir pra ver se ficou.\n- [ ] 1.6 Feed: botão de capa larga alarga só capa que é larga.\n- [ ] 1.7 Busca global de anime: segurar num resultado seleciona,\n      dá pra adicionar vários de uma vez, contador só dos novos.\n- [ ] 1.8 Player: matiz e nitidez mudam a imagem; volume no gesto\n      passa de 100% se o teto estiver em 200%; proporção 16:9, 4:3\n      e 21:9 valem; HQ e Transmitir somem e voltam pelos interruptores.\n- [ ] 1.9 Player: em Configurações do Player, arrastar a ordem dos\n      botões muda a ordem no player; tirar um botão de baixo e pôr\n      em cima funciona; restaurar volta ao padrão.\n- [ ] 1.10 Downloads de anime: gerenciador externo desligado não muda\n      nada; ligado, baixar um episódio na mão abre o outro app e o\n      episódio **não** fica marcado como baixado aqui.\n- [ ] 1.11 Extensões de mangá: instalar cópia da mesma extensão de\n      duas lojas sem as duas ficarem **Pendente** juntas.\n- [ ] 1.12 Extensão que dava "não compatível" e lê no Mihon: instala\n      **e abre** aqui também.\n- [ ] 1.13 Erro ao instalar extensão: aparece **inteiro**, com motivo\n      e botão Tentar de novo, sem aviso cortado.\n- [ ] 1.14 Navegar → Animes → Extensões: fonte pra atualizar aparece\n      na seção de pendentes no topo, com botão; o selo do Explorar\n      soma mangá + anime.\n- [ ] 1.15 Biblioteca de animes: selecionar vários **sem o app\n      fechar**, contagem aparecendo. Nos Detalhes, selecionar\n      episódios também sem fechar.\n- [ ] 1.16 Biblioteca de animes vazia (ou categoria vazia): carinha,\n      "A sua biblioteca está vazia" e Guia de introdução, igual ao\n      mangá.\n- [ ] 1.17 Capas da biblioteca, dos detalhes e do histórico de\n      animes enchem igual às da grade da fonte.\n- [ ] 1.18 Configurações → Aparência: trocar o estilo de uma aba\n      (Padrão/Container/Simples) e o vidro fosco nas barras; voltar\n      pro Padrão deixa igual ao de antes.\n- [ ] 1.19 Estatísticas dos dois lados: hábitos (período preferido,\n      ritmo) e distribuição de notas aparecem sem travar.\n- [ ] 1.20 Diagnóstico: exportar o relatório e abrir o arquivo —\n      **não** pode ter título da biblioteca, chave nem senha.\n- [ ] 1.21 Detalhes do anime: menu de três pontos → Relacionados\n      abre a folha; fonte sem relacionados avisa e oferece tentar\n      de novo; tocar num relacionado abre os detalhes dele.\n- [ ] 1.22 Configurações do Player → Avançado: importar mpv.conf\n      válido vale na abertura; inválido mostra o motivo e não grava.\n\n## Parte 2 — Plano 2027\n\n- [ ] 2.1 Configurações → Biblioteca: a linha **Estado da\n      atualização automática** aparece nos mangás e nos animes\n      (desligada, agendada com hora, em andamento ou última rodada).\n- [ ] 2.2 Extensão não confiável: o diálogo diz qual é, de onde\n      veio, o que é a assinatura e o risco; **Agora não** fecha sem\n      confiar nem desinstalar.\n- [ ] 2.3 Busca na fonte e busca global: abrir um resultado e\n      voltar mantém texto, filtros e posição.\n- [ ] 2.4 Acessibilidade (se usar leitor de tela): voltar/avançar\n      do player dizem os segundos; HQ diz "Servidor e qualidade";\n      avatar do Início diz "Perfil"; expandir grupo nas Atualizações\n      tem nome.\n- [ ] 2.5 Medições: usar o app normalmente (abrir as abas, tocar\n      num episódio, atualizar a biblioteca) e conferir em\n      Configurações → Avançado → Diagnóstico as medições com\n      antes/agora/última.\n\n## Parte 3 — Matriz de estados (do PDF do plano)\n\nFaça cada linha com a atualização da biblioteca ou um download\nrodando, e veja se o app continua de pé e o trabalho termina ou\nretoma sem erro:\n\n- [ ] 3.1 App aberto na tela.\n- [ ] 3.2 App minimizado (botão início, outro app na frente).\n- [ ] 3.3 Tela bloqueada por alguns minutos.\n- [ ] 3.4 Depois de reiniciar o celular, abrir o app: agendamentos\n      continuam (atualização automática e backup, se ligados).\n- [ ] 3.5 Economia de bateria ligada.\n- [ ] 3.6 Wi-Fi desligado no meio e ligado de novo: erro mostra o\n      motivo de verdade, sem travar carregando pra sempre.\n- [ ] 3.7 Notificação de progresso aparece fora do app, com\n      porcentagem, barra e Cancelar que para de verdade. Se não\n      aparecer, o aviso com botão Ativar tem que estar nas\n      Atualizações.\n- [ ] 3.8 Fonte lenta ou vazia: mostra aviso com Tentar de novo,\n      nunca tela carregando infinita.\n\n## Parte 4 — Regressão do dia a dia\n\n- [ ] 4.1 Tocar num episódio entra direto no play, na maior\n      qualidade; HQ troca servidor/qualidade mantendo a posição.\n- [ ] 4.2 Pular abertura/encerramento aparece só na janela certa.\n- [ ] 4.3 Torrent: começa, mostra fontes/velocidade; torrent sem\n      fontes avisa em vez de esperar pra sempre.\n- [ ] 4.4 Vídeo vertical toca em pé.\n- [ ] 4.5 Leitor de mangá: abrir capítulo baixado **sem internet**\n      (modo avião) e ler.\n- [ ] 4.6 Backup: criar backup e restaurar por cima sem duplicar\n      biblioteca nem perder progresso.\n- [ ] 4.7 Atualizar a biblioteca dos dois lados: contador sobe\n      durante a rodada e os novos aparecem na lista.\n- [ ] 4.8 Banner Em alta do Início gira, arrastar troca, e muda\n      quando você lê um mangá novo.\n- [ ] 4.9 Barra de baixo com as seis abas cabe sem cortar nome.\n- [ ] 4.10 Procurar versão nova em Configurações → Sobre não dá\n      erro 403.\n\n## Como me mandar o resultado\n\n- Print da tela do item que falhou, com o número do item.\n- Se o app fechar: o arquivo do erro/log, igual ao que você mandou.\n- Se travar um trabalho (Montar/Aplicar pacote): o fim do log.\n\nO que passar aqui fecha a validação do plano 2027. O que falhar vira\ncorreção numerada, um de cada vez, aguardando o verde.\n'

doc = raiz / "docs/architecture/INKVERSE-PLANO-2027-CHECKLIST-367.md"
doc.parent.mkdir(parents=True, exist_ok=True)
doc.write_text(CHECKLIST, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 367" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 367\n"
        "- Plano 2027, validacao no aparelho: checklist\n"
        "  completo em portugues simples pro celular\n"
        "  principal, cobrindo a leva recente, os itens\n"
        "  do plano e a matriz de estados do PDF (app\n"
        "  aberto, minimizado, tela bloqueada, reinicio,\n"
        "  economia de bateria, rede caindo). Doc novo\n"
        "  INKVERSE-PLANO-2027-CHECKLIST-367.md. Sem\n"
        "  codigo e sem NOVIDADES: quem valida e o\n"
        "  aparelho dele, e o que falhar vira correcao\n"
        "  numerada.\n",
        encoding="utf-8",
    )

print("Pacote 367 aplicado.")
