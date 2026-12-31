# Pacote 243 - Etapa 11: seguranca avancada (primeira fatia).
# Modelo de ameacas documentado + loja de extensoes de manga
# so por https, igual ao lado anime ja fazia. Sem chave/token
# no app, nada destrutivo, conta por ultimo, Etapa 6 dispensada.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 242" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 242 ainda nao aplicado; abortando sem escrever.")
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


# 1) Adicionar loja de manga so por https. O lado anime ja
# recusava endereco sem https (AnimeRepositorios); o manga
# aceitava http, e indice http pode ser trocado no caminho
# (MITM) junto da chave de assinatura que o app confia.
editar(
    "domain/src/main/java/mihon/domain/extension/interactor/AddExtensionStore.kt",
    """    suspend operator fun invoke(indexUrl: String): Result<Unit> {
        return repository.insert(indexUrl)
    }
""",
    """    suspend operator fun invoke(indexUrl: String): Result<Unit> {
        // INKVERSE pacote 243 (Etapa 11): loja de extensoes
        // so por https, igual ao lado anime. Indice http pode
        // ser trocado no caminho (MITM) junto da chave de
        // assinatura que o app passa a confiar.
        val url = indexUrl.trim()
        if (!url.startsWith("https://", ignoreCase = true)) {
            return Result.failure(
                IllegalArgumentException(
                    "Endereço sem https recusado por segurança. " +
                        "Use o endereço https da loja de extensões.",
                ),
            )
        }
        return repository.insert(url)
    }
""",
)

# 2) O salto pro indice novo (indexV2) e a lista de extensoes
# separada tambem precisam ser https, sem rebaixar a
# confianca de uma loja que entrou por https.
editar(
    "data/src/main/java/mihon/data/extension/service/ExtensionStoreService.kt",
    """                if (networkStore is NetworkLegacyExtensionRepo && networkStore.indexV2 != null) {
                    return fetchStore(networkStore.indexV2)
                }
""",
    """                if (networkStore is NetworkLegacyExtensionRepo && networkStore.indexV2 != null) {
                    // INKVERSE pacote 243 (Etapa 11): o salto
                    // pro indice novo tambem precisa ser https.
                    if (!networkStore.indexV2.startsWith("https://", ignoreCase = true)) {
                        throw IllegalArgumentException(
                            "Extension store index without https refused for security",
                        )
                    }
                    return fetchStore(networkStore.indexV2)
                }
""",
)
editar(
    "data/src/main/java/mihon/data/extension/service/ExtensionStoreService.kt",
    """            val extensions = if (store.extensionListUrl != null) {
                val response = network.client.newCall(GET(store.extensionListUrl!!)).awaitSuccess()
""",
    """            val extensions = if (store.extensionListUrl != null) {
                // INKVERSE pacote 243 (Etapa 11): lista de
                // extensoes so por https; lista http pode ser
                // trocada no caminho apontando APK de outro.
                require(store.extensionListUrl!!.startsWith("https://", ignoreCase = true)) {
                    "Extension list without https refused for security"
                }
                val response = network.client.newCall(GET(store.extensionListUrl!!)).awaitSuccess()
""",
)

# 3) Modelo de ameacas e auditoria da Etapa 11.
novo_arquivo(
    "docs/architecture/ETAPA-11-SEGURANCA-243.md",
    """# Etapa 11 — Segurança avançada (pacote 243, primeira fatia)

Auditoria feita sobre o código real, sem presumir etapas
anteriores. Conta por último (decisão do proprietário) e
Etapa 6 dispensada seguem valendo. Este documento não afirma
que o app é "100% seguro" e não contém segredo, dado pessoal
nem instrução explorável.

## Inventário (dados e superfícies)

- Dados locais: biblioteca, histórico, progresso, categorias
  (inclusive protegidas por biometria), downloads, anotações,
  preferências e backup manual/automático em arquivo.
- Segredos só no aparelho: tokens de trackers vinculados
  manualmente, chave do OpenSubtitles do usuário, URL e chave
  pública do Supabase vazias por padrão (chave de serviço é
  recusada pela tela), cookies de fontes/WebView. Nenhuma
  chave privada ou token do projeto embutido no aplicativo.
- Superfícies: extensões de terceiros instaladas pelo
  usuário (código fora do app), lojas de extensões de mangá
  e anime, fontes e WebView, deep links (adicionar loja,
  login de tracker, abrir backup .tachibk, busca/compartilhar
  texto), FileProvider, permissões de instalar/remover
  pacotes e consultar pacotes, provedor Shizuku, rede das
  fontes, atualizações pelo GitHub Releases e serviços do
  Firebase herdados (google-services ainda do projeto
  original, revisão pendente de decisão do proprietário).

## Proteções já existentes (conferidas no código)

- `allowBackup=false`: backup do Android não copia os dados;
  backup é arquivo do próprio app, com segredo só no campo
  privado quando o usuário liga essa opção.
- Componentes exportados mínimos: atividades internas,
  receptor de notificações, widget e FileProvider não
  exportados; exportados são a tela principal (deep links),
  busca/compartilhar, login de tracker e aliases de ícone.
- Biometria pra travar o app e categorias protegidas, tela
  segura (FLAG_SECURE) configurável, modo anônimo global e
  por extensão sem gravar histórico, ocultar conteúdo das
  notificações e categoria protegida fora de widget/notificação.
- Lojas de anime só por https, com recusa se o redirecionamento
  sair do https; adicionar loja por deep link pede confirmação
  mostrando o endereço, nos dois lados.
- Atualização independente: só links do repositório oficial,
  detalhes e SHA-256 antes de baixar, download só após aceitar,
  integridade (SHA-256, pacote e assinatura) conferida antes
  de instalar pelo Android, sem instalação silenciosa.
- Sem desativação de validação TLS no código auditado e sem
  analytics/publicidade novos; crashlytics/analytics herdados
  têm interruptor em Configurações → Segurança.

## Riscos classificados

- Alto: extensão de terceiro é código instalado com acesso
  amplo — mitigado por origem escolhida pelo usuário,
  confirmação, assinatura conferida na atualização da
  extensão e instalação pelo Android; risco residual aceito
  por desenho, como nos apps de referência.
- Médio: tráfego cleartext liberado na configuração de rede
  e confiança em CAs do usuário, necessários pra algumas
  fontes funcionarem — exceção documentada; serviços do
  próprio app (lojas, atualização, trackers) devem ficar em
  https, e é isso que esta fatia fecha no lado mangá.
- Médio: FileProvider com caminhos amplos (cache, externo e
  raiz de armazenamento) pra compartilhar/exportar arquivos —
  concessão é por URI e temporária, mas estreitar os caminhos
  é item da fila.
- Baixo: logs com URL de fonte ao limpar cookies (sem token
  nem cabeçalho de autenticação encontrado); clipboard só com
  endereço/título que o usuário mandou copiar.
- Pendente de decisão: revisar google-services do projeto
  original e publicar política de privacidade própria antes
  de divulgar mais o app.

## Correção desta fatia (pacote 243)

A loja de extensões de mangá aceitava endereço http, ao
contrário da de anime: índice http pode ser trocado no
caminho junto da chave de assinatura que o app passa a
confiar. Agora adicionar loja de mangá exige https (com erro
claro na tela), o salto pro índice novo (indexV2) também
precisa ser https e a lista de extensões separada só é lida
por https. Loja já salva não é apagada; endereço http novo é
recusado. Sem migração, sem apagar dado nem funcionalidade,
assinatura e applicationId intactos.

## Fila da Etapa 11

- Endereço do APK da extensão também só https na instalação
  e na atualização, com a mesma recusa clara.
- Estreitar os caminhos do FileProvider ao que compartilhar,
  exportar e instalar realmente usam.
- Revisar WebView (acesso a arquivo/conteúdo, conteúdo misto)
  e logs com URL, sem quebrar fonte que precisa de login.
- Auditoria de dependências e análise estática no pipeline
  (workflow é edição manual do proprietário), com relatório
  sem segredo.
- Procedimento de incidente: triagem, correção, comunicação
  e release emergencial pelo fluxo de pacotes atual.
- Validação no aparelho: tentar adicionar loja http e ver a
  recusa, loja https adicionando normal, extensões e
  atualização funcionando como antes.
""",
)

# 4) Changelog e novidades (mudanca visivel pra quem instala).
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 242\n",
    """## INKVERSE pacote 243

Etapa 11, primeira fatia: seguranca avancada. Modelo de
ameacas e inventario documentados a partir do codigo real
(dados locais, segredos so no aparelho, extensoes, deep
links, FileProvider, cleartext das fontes, atualizacao pelo
GitHub), com riscos classificados e fila da etapa. Correcao:
loja de extensoes de manga so por https, igual ao lado anime
ja fazia - indice http pode ser trocado no caminho junto da
chave de assinatura confiada; salto pro indice novo e lista
de extensoes separada tambem exigem https. Loja ja salva nao
e apagada. Sem chave/token no app, conta por ultimo, Etapa 6
dispensada. NOVIDADES anotado pt+en.

## INKVERSE pacote 242
""",
)
editar(
    "NOVIDADES.md",
    "## Português\n",
    """## Português

- Segurança: loja de extensões de mangá agora só aceita endereço https, igual à de anime, pra ninguém trocar o índice da loja no caminho. Loja já salva continua como está.
""",
)
editar(
    "NOVIDADES.md",
    "## English\n",
    """## English

- Security: manga extension stores now only accept https addresses, like anime stores already did, so nobody can swap a store index in transit. Stores already saved stay as they are.
""",
)

print("Pacote 243 aplicado: Etapa 11 seguranca, loja de manga so https.")
