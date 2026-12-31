# Etapa 10 — Atualizações próprias (pacote 241)

Distribuição independente, sem Google Play Store. Canal: GitHub
Releases do repositório do proprietário. Nenhuma chave privada ou
token no aplicativo; assinatura e applicationId preservados.

Já existia: consulta periódica e manual à release mais recente,
tela de atualização com notas, download do APK, ignorar versão e
instalação pelo fluxo do Android, com confirmação do usuário.

Entrou no 241: comparação de versão na sequência atual (0.6.x),
mapeando a numeração antiga (6.1.4 vale 0.6.4) para nunca oferecer
versão antiga como nova; detalhes antes de baixar (origem, canal,
data, tamanho e SHA-256); download somente após o toque de aceitar
(antes começava ao abrir a tela); verificação de integridade após o
download (SHA-256 do GitHub quando disponível, mesmo pacote e mesma
assinatura do app instalado) antes de oferecer instalar; links
aceitos somente do repositório oficial; histórico de versões na
tela Sobre. Instalação continua pelo Android, sem silêncio e sem
contornar proteções; dados locais preservados pela instalação por
cima com a mesma assinatura.

Fila da Etapa 10: histórico de versões dentro do app (lista das
releases com notas, sem sair para o navegador); última verificação
e intervalo configurável na área de atualizações; checksum publicado
ao lado do APK no pipeline de release (edição manual do workflow
pelo proprietário); validação no aparelho do fluxo completo.
