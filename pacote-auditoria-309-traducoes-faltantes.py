# Pacote 309 - traducoes que faltavam em
# portugues, achadas lendo o zip do repositorio
# que o Jefferson mandou em 2027-01-01 17:33
# ("ler o arqivo e ver si presisar melhora").
# O zip era foto do main no pacote 305, atras
# do 306 ja aplicado: nada novo nele, subir o
# zip inteiro voltaria codigo pra tras.
# Na leitura do codigo atual, 46 textos da
# base nao tinham traducao em pt-rBR (e os
# mesmos faltavam em pt): nessas telas o app
# em portugues mostrava o texto em ingles -
# backup de anime, desinstalar extensao,
# classificacao de conteudo, rolagem
# automatica do leitor, filtros de imagem e
# outros. Esta fatia traduz os 46 nos dois
# portugueses, sem mexer em codigo nem em
# texto da base. Fica registrado no roteiro:
# pt ainda tem outros 84 textos sem traducao
# que o pt-rBR ja tem.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 308" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 308 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)

TRADUCOES = {
    "action_add_shader": "Adicionar filtro (shader)",
    "action_auto_scroll_faster": "Mais rápido",
    "action_auto_scroll_slower": "Mais devagar",
    "action_choose_shader": "Escolher filtro (shader)",
    "action_start_auto_scroll": "Iniciar rolagem automática",
    "action_web_view": "WebView",
    "app_name": "INKVERSE",
    "backup_anime": "Animes (biblioteca, histórico e lojas)",
    "content_rating_adults": "Somente adultos",
    "content_rating_everyone": "Livre para todos",
    "content_rating_mature": "Maduro",
    "content_rating_teen": "Adolescente",
    "download_cbz_create_error": "Não foi possível criar o arquivo CBZ",
    "ext_confirm_uninstall": "Desinstalar esta extensão?",
    "ext_installer_packageinstaller": "Instalador do sistema",
    "ext_installer_private": "Privado",
    "ext_installer_shizuku": "Shizuku",
    "ext_unsupported": "Extensão não compatível",
    "ext_unsupported_install_message": (
        "Esta extensão foi feita para uma versão da biblioteca de "
        "extensões que esta versão do app não suporta, então ela não "
        "está disponível para instalar.\\n\\nAtualizar o app pode "
        "ajudar. Se não, espere uma versão mais nova da extensão."
    ),
    "image_filter_invalid": "Não foi possível adicionar o filtro (shader)",
    "missing_storage_permission": "Permissão de armazenamento não concedida",
    "no_app_found": "Nenhum app encontrado para abrir isto",
    "pref_auto_scroll": "Rolagem automática",
    "pref_auto_scroll_controls": "Mostrar controles no menu do leitor",
    "pref_auto_scroll_controls_summary": (
        "Rola ou vira as páginas sozinho, até você tocar na tela"
    ),
    "pref_crop_instead_of_zoom": "Cortar em vez de ampliar",
    "pref_disable_double_tap_gestures": "Desativar gestos de toque duplo",
    "pref_downscaler": "Redutor de imagem",
    "pref_fast_rendering_only": "Desativar blocos (tiles)",
    "pref_hold_until_final": "Mostrar todos os blocos juntos",
    "pref_image_filters": "Filtros de imagem",
    "pref_load_ahead_only_over_wifi": "Carregar à frente só no Wi-Fi",
    "pref_load_ahead_only_over_wifi_summary": (
        "Economiza dados móveis carregando só as páginas perto da que "
        "você está lendo"
    ),
    "pref_max_content_rating": "Classificação máxima das extensões",
    "pref_read_with_volume_keys_summary": (
        "Vira páginas ou rola com elas; na tira longa, segurar uma "
        "continua rolando"
    ),
    "pref_redact_sensitive_headers": "Ocultar cabeçalhos sensíveis",
    "pref_redact_sensitive_headers_summary": (
        "Oculta certos valores sensíveis nos registros. Mantenha "
        "ativado para sua segurança ao compartilhar registros com "
        "outras pessoas."
    ),
    "pref_tile_filters": "Filtros de blocos (tiles)",
    "pref_upscaler": "Ampliador de imagem",
    "refresh_tracker_error": "Erro ao atualizar %1$s: %2$s",
    "scanlator_unknown_summary": "Capítulos sem scanlator informado",
    "shader_param_default": "Padrão %1$s",
    "shader_param_range": "%1$s a %2$s, padrão %3$s",
    "shader_parameters": "Parâmetros",
    "show_chapter_thumbnail": "Miniatura do capítulo",
    "upcoming": "Em breve",
}

for idioma in ("pt-rBR", "pt"):
    caminho = (
        raiz
        / "i18n/src/commonMain/moko-resources"
        / idioma
        / "strings.xml"
    )
    texto = caminho.read_text(encoding="utf-8")
    faltando = [
        nome
        for nome in TRADUCOES
        if f'name="{nome}"' not in texto
    ]
    if not faltando:
        continue
    if texto.count("</resources>") != 1:
        print(f"Fecho de resources nao unico em {idioma}")
        sys.exit(1)
    linhas = "".join(
        f'    <string name="{nome}">{TRADUCOES[nome]}</string>\n'
        for nome in faltando
    )
    caminho.write_text(
        texto.replace("</resources>", linhas + "</resources>"),
        encoding="utf-8",
    )

doc = raiz / "docs/architecture/INKVERSE-TRADUCOES-FALTANTES-309.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 309 - traducoes que\n"
        "# faltavam em portugues\n\n"
        "Jefferson mandou um zip do repositorio em\n"
        "2027-01-01 17:33 pedindo pra ler e ver se\n"
        "precisa melhorar. O zip era foto do main\n"
        "no pacote 305, atras do 306 ja aplicado:\n"
        "diferenca de 8 arquivos, todos do 306.\n"
        "Nada novo no zip; subir ele inteiro\n"
        "voltaria codigo pra tras, entao nao subiu.\n\n"
        "Na leitura do codigo atual, 46 textos da\n"
        "base nao tinham traducao em pt-rBR nem em\n"
        "pt e apareciam em ingles no app em\n"
        "portugues: backup de anime, desinstalar\n"
        "extensao, classificacao de conteudo,\n"
        "rolagem automatica do leitor, filtros de\n"
        "imagem e outros. Esta fatia traduz os 46\n"
        "nos dois portugueses, sem mexer em codigo\n"
        "nem na base. Registrado pra depois: pt\n"
        "ainda tem outros 84 textos sem traducao\n"
        "que o pt-rBR ja tem; google-services.json\n"
        "do projeto mihonapp segue aguardando a\n"
        "decisao do dono antes de publicar builds\n"
        "proprios.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Textos que apareciam em inglês agora estão em português"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": backup de animes, desinstalar "
        "extensão, classificação de conteúdo, rolagem "
        "automática do leitor e filtros de imagem, entre "
        "outros.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Texts that showed in English are now in Portuguese: "
        "anime backup, uninstalling extensions, content "
        "rating, reader auto scroll and image filters, among "
        "others.\n",
        1,
    )
    novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 309" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 309\n"
        "- Traducoes que faltavam em portugues,\n"
        "  achadas lendo o zip que ele mandou em\n"
        "  2027-01-01 17:33: o zip era foto do\n"
        "  main no 305, atras do 306 (diferenca de\n"
        "  8 arquivos, todos do 306), nada novo\n"
        "  nele e nada subiu dele. No codigo\n"
        "  atual, 46 textos da base sem traducao\n"
        "  em pt-rBR e pt apareciam em ingles;\n"
        "  traduzidos os 46 nos dois portugueses,\n"
        "  sem mexer em codigo nem na base.\n"
        "  Registrado: pt com outros 84 textos\n"
        "  sem traducao que o pt-rBR ja tem.\n",
        encoding="utf-8",
    )

print("Pacote 309 aplicado.")
