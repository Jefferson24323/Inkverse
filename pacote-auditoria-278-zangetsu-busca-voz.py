#!/usr/bin/env python3
# INKVERSE pacote 278: primeira fatia do
# Zangetsu, zip que o Jefferson mandou em
# 2027-01-01 (Zangetsu-main_10_2zj6.zip, copia
# datada em repo-zip/Zangetsu-main-2027-01-01.zip),
# logo depois do Yugen (pacote 277).
# O Zangetsu e um app Flutter de anime, filmes,
# series, manga e light novels, com modos
# Streaming/Manga/Novel, Android TV, iOS e
# sincronizacao por Supabase, sem conteudo
# embutido. Licenca GPL-3.0: codigo dele nao
# entra; so o comportamento, com codigo proprio.
# Comportamento aproveitado nesta fatia: busca
# por voz na tela de pesquisa. Conferido no
# INKVERSE: nao existia (nenhum
# RecognizerIntent/SpeechRecognizer no app).
# O que entra: microfone na barra de pesquisa
# compartilhada (SearchToolbar), entao vale na
# biblioteca, historico, fonte aberta, busca
# global e busca unica, nos dois lados, manga
# e anime, pela mesma barra. Usa o
# reconhecimento de fala do proprio Android
# (ACTION_RECOGNIZE_SPEECH): sem permissao nova
# de microfone, sem chave e sem servico nosso;
# aparelho sem reconhecimento, o toque nao faz
# nada (falha macia). O texto falado entra no
# campo e a busca roda igual a digitada.
# Icone mic.svg novo na colecao rounded
# (Material Symbols, Apache-2.0, mesmo formato
# dos outros 91 icones).
# Fila do Zangetsu registrada no doc: assistir
# junto, perfis com trava, leitor de novel com
# texto pra fala e exportar EPUB, debrid com
# chave propria, formatos de plugin
# Stremio/Nuvio/CloudStream, presenca no
# Discord. Fora: marca/nome dele, fonte
# embutida, scraping especifico, Android TV
# (adiado por ele em 2026-12-30), iOS/Windows.
# Sobre o 277, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Zangetsu: busca por voz
# (pacote 278)

Zip do Jefferson em 2027-01-01
(Zangetsu-main_10_2zj6.zip, copia datada em
repo-zip/Zangetsu-main-2027-01-01.zip), logo
depois do Yugen (pacote 277).

## O que o Zangetsu e

App Flutter (Dart) de anime, filmes, series,
manga e light novels num app so, com tres
modos (Streaming, Manga e Novel), fontes por
extensao/plugin que a pessoa cadastra
(CloudStream, Aniyomi, Mihon, LNReader,
Stremio, Nuvio), trackers, downloads,
calendario, estatisticas, perfis com trava,
assistir junto, conta e sincronizacao por
Supabase, Android TV, iOS e Windows beta.
Sem conteudo embutido: ele se apresenta como
ferramenta de acompanhar e organizar.
Licenca GPL-3.0: codigo dele nao entra no
INKVERSE; so comportamento, com codigo
proprio, como Animiru, Project Nox e Yugen.

## O que ja existia (nao refeito)

- Manga e anime com fontes por repositorio
  cadastrado, busca global e unica com chips
  Fixado/Todas/Ha resultados, biblioteca,
  historico, downloads, calendario de
  lancamentos, estatisticas e retrospectiva,
  elenco/personagens, trailer, widgets,
  bloqueio biometrico, busca nas
  configuracoes, conta Supabase com login e
  atualizacao propria pelas releases.
- Player MPV com pular abertura, failover de
  servidor, miniatura ao arrastar e PiP.
- Progresso de tracker que nunca anda pra
  tras (277, fatia do Yugen).

## O que faltava e entrou

No Zangetsu a pesquisa tem busca por voz. No
INKVERSE nao existia. Entrou o microfone na
barra de pesquisa compartilhada
(SearchToolbar), entao vale na biblioteca,
historico, fonte aberta, busca global e
busca unica, manga e anime pela mesma barra
(regra dele: tudo que pega no manga pega no
anime). Usa o reconhecimento de fala do
proprio Android: sem permissao nova de
microfone, sem chave e sem servico nosso; o
texto falado entra no campo e busca igual ao
digitado. Aparelho sem reconhecimento de
fala: o toque nao faz nada, sem erro na tela.
Icone mic novo na colecao rounded dos
Material Symbols (Apache-2.0).

## Fila do Zangetsu (proximas fatias)

1. Assistir junto (sala sincronizada): so
   depois da conta validada e da Comunidade
   (Etapa 4), que e a pre-condicao dele.
2. Perfis de espectador com trava, sem
   misturar biblioteca/progresso entre eles.
3. Leitor de light novel com texto pra fala
   e exportar EPUB (casa com a fila do
   Yugen, itens 1 e 2).
4. Debrid (TorBox) com a chave da propria
   pessoa, guardada so no aparelho, igual
   OpenSubtitles e Supabase.
5. Formatos de plugin Stremio/Nuvio/
   CloudStream como fonte cadastrada, so
   compatibilidade generica.
6. Presenca no Discord (mostrar o que esta
   assistindo/lendo), com a conta dele.

Fora da fila: nome/marca do Zangetsu, fonte
embutida, scraping especifico, Android TV e
controle remoto companheiro (TV adiada pelo
Jefferson em 2026-12-30) e versoes iOS/
Windows.
"""

CHANGELOG = """
## INKVERSE pacote 278
- Primeira fatia do Zangetsu (zip dele de
  2027-01-01, GPL-3.0, so comportamento):
  busca por voz na barra de pesquisa
  compartilhada, valendo na biblioteca,
  historico, fonte aberta, busca global e
  busca unica, manga e anime. Usa o
  reconhecimento do proprio Android, sem
  permissao nova; sem reconhecimento no
  aparelho, falha macia. Icone mic novo na
  colecao rounded. Fila do Zangetsu
  registrada no doc
  INKVERSE-ZANGETSU-BUSCA-VOZ-278.
"""

MIC_SVG = """<!--
  Material Symbols Rounded 'mic'.
  Copyright (C) Google LLC
  SPDX-License-Identifier: Apache-2.0
-->
<svg xmlns="http://www.w3.org/2000/svg" height="24" viewBox="0 -960 960 960" width="24"><path d="M408-453.92q-29-30.91-29-75.08v-251q0-41.67 29.44-70.83Q437.88-880 479.94-880t71.56 29.17Q581-821.67 581-780v251q0 44.17-29 75.08Q523-423 480-423t-72-30.92ZM450-150v-106q-96-11-166.5-77.5T202-498q-2-12.85 6.59-21.93 8.6-9.07 21.5-9.07 12.91 0 21.41 9t10.5 22q12 81 74.71 132.5Q399.42-314 479.65-314q81.35 0 143.85-51.5T698-498q2-13 10.68-22 8.67-9 21.5-9 12.82 0 21.32 9.07 8.5 9.08 6.5 21.93-11 97-81 164t-167 78v106q0 12.75-8.68 21.37-8.67 8.63-21.5 8.63-12.82 0-21.32-8.63-8.5-8.62-8.5-21.37Z"/></svg>
"""

RAIZ = pathlib.Path.cwd()
GATE = (
    RAIZ
    / "docs/architecture/INKVERSE-YUGEN-PROGRESSO-TRACKER-277.md"
)
if not GATE.exists():
    print("Pacote 277 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


APPBAR = (
    "app/src/main/java/eu/kanade/presentation/"
    "components/AppBar.kt"
)

# 1) Imports do reconhecimento de fala e do icone.
trocar(
    APPBAR,
    "package eu.kanade.presentation.components\n"
    "\n"
    "import androidx.compose.foundation.basicMarquee\n",
    "package eu.kanade.presentation.components\n"
    "\n"
    "import android.app.Activity\n"
    "import android.content.Intent\n"
    "import android.speech.RecognizerIntent\n"
    "import androidx.activity.compose.rememberLauncherForActivityResult\n"
    "import androidx.activity.result.contract.ActivityResultContracts\n"
    "import androidx.compose.foundation.basicMarquee\n",
    "import android.speech.RecognizerIntent",
)
trocar(
    APPBAR,
    "import mihon.icons.materialsymbols.rounded.Close\n"
    "import mihon.icons.materialsymbols.rounded.MoreVert\n",
    "import mihon.icons.materialsymbols.rounded.Close\n"
    "import mihon.icons.materialsymbols.rounded.Mic\n"
    "import mihon.icons.materialsymbols.rounded.MoreVert\n",
    "import mihon.icons.materialsymbols.rounded.Mic",
)

# 2) Launcher da voz dentro da SearchToolbar.
trocar(
    APPBAR,
    "    val currentOnChangeSearchQuery by rememberUpdatedState(onChangeSearchQuery)\n"
    "    val searchOpen by rememberUpdatedState(searchQuery != null)\n",
    "    val currentOnChangeSearchQuery by rememberUpdatedState(onChangeSearchQuery)\n"
    "    val searchOpen by rememberUpdatedState(searchQuery != null)\n"
    "\n"
    "    // INKVERSE pacote 278 (Zangetsu): busca por\n"
    "    // voz pelo reconhecimento do proprio\n"
    "    // Android, sem permissao nova. O texto\n"
    "    // falado entra no campo e busca igual ao\n"
    "    // digitado, nos dois lados.\n"
    "    val promptVoz = stringResource(MR.strings.ink_busca_por_voz)\n"
    "    val currentOnSearch by rememberUpdatedState(onSearch)\n"
    "    val launcherVoz = rememberLauncherForActivityResult(\n"
    "        ActivityResultContracts.StartActivityForResult(),\n"
    "    ) { resultado ->\n"
    "        val falado = resultado.data\n"
    "            ?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)\n"
    "            ?.firstOrNull()\n"
    "            ?.trim()\n"
    "            .orEmpty()\n"
    "        if (resultado.resultCode == Activity.RESULT_OK && falado.isNotEmpty()) {\n"
    "            searchFieldState.setTextAndPlaceCursorAtEnd(falado)\n"
    "            currentOnSearch(falado)\n"
    "        }\n"
    "    }\n",
    "val launcherVoz = rememberLauncherForActivityResult(",
)

# 3) Botao do microfone quando a busca esta aberta.
trocar(
    APPBAR,
    '            key("actions") { actions() }\n',
    '            key("voice") {\n'
    "                if (searchQuery != null) {\n"
    "                    TooltipBox(\n"
    "                        positionProvider = rememberTooltipPositionProvider(\n"
    "                            TooltipAnchorPosition.Above,\n"
    "                        ),\n"
    "                        tooltip = {\n"
    "                            PlainTooltip {\n"
    "                                Text(promptVoz)\n"
    "                            }\n"
    "                        },\n"
    "                        state = rememberTooltipState(),\n"
    "                        focusable = false,\n"
    "                    ) {\n"
    "                        IconButton(\n"
    "                            onClick = {\n"
    "                                // Sem reconhecimento de fala\n"
    "                                // no aparelho, nao faz nada.\n"
    "                                runCatching {\n"
    "                                    launcherVoz.launch(\n"
    "                                        Intent(\n"
    "                                            RecognizerIntent.ACTION_RECOGNIZE_SPEECH,\n"
    "                                        ).apply {\n"
    "                                            putExtra(\n"
    "                                                RecognizerIntent.EXTRA_LANGUAGE_MODEL,\n"
    "                                                RecognizerIntent.LANGUAGE_MODEL_FREE_FORM,\n"
    "                                            )\n"
    "                                            putExtra(\n"
    "                                                RecognizerIntent.EXTRA_PROMPT,\n"
    "                                                promptVoz,\n"
    "                                            )\n"
    "                                        },\n"
    "                                    )\n"
    "                                }\n"
    "                            },\n"
    "                        ) {\n"
    "                            Icon(\n"
    "                                MaterialSymbols.Rounded.Mic,\n"
    "                                contentDescription = promptVoz,\n"
    "                            )\n"
    "                        }\n"
    "                    }\n"
    "                }\n"
    "            }\n"
    "\n"
    '            key("actions") { actions() }\n',
    'key("voice")',
)

# 4) Icone mic na colecao rounded.
gravar(
    "icons/material-symbols/src/main/valkyrieResources/rounded/mic.svg",
    MIC_SVG,
)

# 5) Texto novo nos tres idiomas.
trocar(
    "i18n/src/commonMain/moko-resources/base/strings.xml",
    '    <string name="action_search">Search</string>\n',
    '    <string name="action_search">Search</string>\n'
    '    <string name="ink_busca_por_voz">Voice search</string>\n',
    'name="ink_busca_por_voz"',
)
for idioma in ("pt-rBR", "pt"):
    trocar(
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml",
        '    <string name="action_search">Pesquisar</string>\n',
        '    <string name="action_search">Pesquisar</string>\n'
        '    <string name="ink_busca_por_voz">Pesquisar por voz</string>\n',
        'name="ink_busca_por_voz"',
    )

# 6) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-ZANGETSU-BUSCA-VOZ-278.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 278" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "falar o nome" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Agora da pra pesquisar falando: com a\n"
        "  pesquisa aberta, toca no microfone e\n"
        "  falar o nome do manga ou do anime.\n"
        "  Vale na biblioteca, no historico, nas\n"
        "  fontes e na busca em todas as fontes.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- You can now search by voice: with search\n"
        "  open, tap the microphone and say the\n"
        "  name of the manga or anime. It works in\n"
        "  the library, history, sources and the\n"
        "  search across all sources.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 278 aplicado.")
