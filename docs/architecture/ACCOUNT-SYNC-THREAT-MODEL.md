# Conta e sincronizacao — ameacas (Etapa 2)

Entregavel 3 da Etapa 2.

- **Chave de servico vazada**: service_role no APK
  ou no Git daria acesso total ao banco. Mitigacao:
  nunca entra no aplicativo; a tela de configuracao
  recusa chave com esse papel; segredos futuros
  moram no servidor (funcoes do Supabase).
- **Vazamento entre contas**: filtro so no cliente
  nao basta. Mitigacao: RLS por usuario em toda
  tabela sincronizavel, testada com duas contas
  antes de ativar.
- **Sessao roubada**: token no aparelho e alvo.
  Mitigacao quando o login existir: armazenamento
  protegido (Keystore), renovacao e revogacao de
  sessao, sair apaga o token local.
- **Dado a mais**: sincronizar biblioteca inteira
  sem necessidade expoe o dono. Mitigacao:
  minimizacao (preferencias, listas e progresso),
  consentimento claro, exportar e excluir a conta
  como caminho desenhado desde o inicio (LGPD).
- **Conflito destrutivo**: dois aparelhos editando
  offline nao podem apagar progresso. Mitigacao:
  updatedAt + tombstone + progresso nunca regride.
- **Configuracao errada**: URL/chave de outro
  projeto coladas por engano. Mitigacao: validacao
  de formato, estado visivel na tela e nada conecta
  sozinho nesta fundacao.
