# Etapa 10 — Histórico de versões no app (pacote 242)

Segunda fatia da Etapa 10. O item Histórico de versões em
Configurações → Sobre, que abria a página de releases no
navegador, agora abre uma tela dentro do app, no design atual:
lista das releases públicas do GitHub (até 30), com versão,
data, canal beta quando for pré-release e notas em markdown
expansível ao tocar. A mais recente já abre expandida.

Numeração antiga aparece mapeada para a sequência atual
(6.1.4 vira v0.6.4, com "Publicada como v6.1.4" ao lado) e a
versão instalada ganha o selo Instalada. O item "O que há de
novo" do Sobre também abre essa tela, sem sair do app.

Somente leitura da API pública do GitHub: nenhum token ou
chave no aplicativo, nenhuma instalação silenciosa, assinatura
e applicationId intactos. Sem conexão, a tela mostra o erro
com botão de tentar de novo.

Fila da Etapa 10: última verificação e intervalo configurável
na área de atualizações; checksum publicado ao lado do APK no
pipeline de release (edição manual do workflow pelo
proprietário); validação no aparelho do fluxo completo.
