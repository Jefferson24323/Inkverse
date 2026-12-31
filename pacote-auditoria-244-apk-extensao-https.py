# Pacote 244 - Etapa 11: endereco do APK da extensao so https.
# O anime ja recusava APK sem https e redirecionamento que sai
# do https (baixarEInstalar); o manga baixava de qualquer
# endereco. Sem chave/token no app, nada destrutivo, conta por
# ultimo, Etapa 6 dispensada.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 243" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 243 ainda nao aplicado; abortando sem escrever.")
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


# 1) Download do APK de extensao de manga so por https. Vale
# pra instalar e pra atualizar (os dois passam por
# downloadAndInstall, inclusive extensao privada). Extensao
# ja instalada nao e tocada: so o download novo e recusado.
# O anime ja fazia isso em baixarEInstalar, com a mesma
# recusa de redirecionamento que sai do https.
editar(
    "app/src/main/java/eu/kanade/tachiyomi/extension/util/ExtensionInstaller.kt",
    """            try {
                step.value = InstallStep.Downloading
                val request = Request.Builder().url(extension.apkUrl).build()
                httpClient.newCall(request).await().use { response ->
                    if (!response.isSuccessful) {
""",
    """            try {
                // INKVERSE pacote 244 (Etapa 11): APK de extensao
                // de manga so por https, igual ao anime e as lojas
                // do pacote 243. Endereco http pode ser trocado no
                // caminho (MITM) antes da conferencia de assinatura.
                // Extensao ja instalada nao e tocada: so o download
                // novo (instalar ou atualizar) e recusado.
                require(extension.apkUrl.trim().startsWith("https://", ignoreCase = true)) {
                    "Endereço do APK sem https recusado por segurança. " +
                        "Use uma loja de extensões https."
                }
                step.value = InstallStep.Downloading
                val request = Request.Builder().url(extension.apkUrl.trim()).build()
                httpClient.newCall(request).await().use { response ->
                    // Redirecionamento que sai do https tambem
                    // recusa, antes de gravar qualquer byte do APK.
                    require(response.request.url.isHttps) {
                        "O download do APK saiu do https e foi cancelado por segurança."
                    }
                    if (!response.isSuccessful) {
""",
)

# 2) Registro da fatia na Etapa 11.
novo_arquivo(
    "docs/architecture/ETAPA-11-APK-HTTPS-244.md",
    """# Etapa 11 — APK da extensão só https (pacote 244)

Segunda fatia da Etapa 11, depois das lojas de mangá só
https do pacote 243. Conta por último e Etapa 6 dispensada
seguem valendo. Sem chave ou token no aplicativo e nada
destrutivo.

## O que já existia

- Anime: `baixarEInstalar` já exigia endereço https do APK
  e recusava redirecionamento que sai do https antes de
  gravar o arquivo; a leitura do índice faz o mesmo.
- Mangá: a conferência de assinatura do APK contra a chave
  da loja já existia depois do download, mas o download em
  si aceitava endereço http e redirecionamento pra http.

## Correção desta fatia

`ExtensionInstaller.downloadAndInstall` — caminho único de
instalar e atualizar extensão de mangá, inclusive a
privada — agora recusa endereço do APK sem https antes de
baixar e recusa redirecionamento que sai do https antes de
gravar qualquer byte, com a mesma mensagem clara do lado
anime. Loja antiga salva com endereço http não é apagada e
extensão já instalada não é tocada: só o download novo é
recusado, e a loja https continua funcionando como antes.

## Fila da Etapa 11

- Estreitar os caminhos do FileProvider ao que compartilhar,
  exportar e instalar realmente usam.
- Revisar WebView (acesso a arquivo/conteúdo, conteúdo
  misto) e logs com URL, sem quebrar fonte que precisa de
  login.
- Auditoria de dependências e análise estática no pipeline
  (workflow é edição manual do proprietário), com relatório
  sem segredo.
- Procedimento de incidente: triagem, correção, comunicação
  e release emergencial pelo fluxo de pacotes atual.
- Validação no aparelho: extensão de loja https instalando
  e atualizando normal nos dois lados; endereço http
  recusado sem apagar a extensão já instalada.
""",
)

# 3) Changelog e novidades (mudanca visivel pra quem instala).
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 243\n",
    """## INKVERSE pacote 244

Etapa 11, segunda fatia: endereco do APK da extensao so
https. O anime ja recusava APK sem https e redirecionamento
que sai do https; o manga baixava de qualquer endereco e so
conferia a assinatura depois. Agora instalar e atualizar
extensao de manga recusa APK sem https antes de baixar e
redirecionamento que sai do https antes de gravar, igual ao
anime e as lojas do pacote 243. Loja antiga salva nao e
apagada e extensao ja instalada nao e tocada. Sem
chave/token no app, conta por ultimo, Etapa 6 dispensada.
NOVIDADES anotado pt+en.

## INKVERSE pacote 243
""",
)
editar(
    "NOVIDADES.md",
    "## Português\n",
    """## Português

- Segurança: o download do APK de extensão de mangá agora só aceita endereço https, igual ao de anime. Extensão já instalada continua como está.
""",
)
editar(
    "NOVIDADES.md",
    "## English\n",
    """## English

- Security: manga extension APK downloads now only accept https addresses, like anime already did. Extensions already installed stay as they are.
""",
)

print("Pacote 244 aplicado: Etapa 11, APK de extensao so https.")
