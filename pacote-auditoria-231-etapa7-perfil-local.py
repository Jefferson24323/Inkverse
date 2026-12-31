#!/usr/bin/env python3
# INKVERSE pacote 231 - Etapa 7 perfil local
# editavel (primeira fatia). Etapa 6 dispensada
# pelo Jefferson e nao implementada. Conta por
# ultimo: perfil local, sem login nem sync
# simulado. Exige a secao do pacote 230 no
# CHANGELOG e aborta sem escrever antes dele.
import pathlib
import re
import sys

RAIZ = pathlib.Path.cwd()

NOVOS = {'docs/implementation/ETAPA-7-PERFIL-PERSONALIZACAO.md': '# INKVERSE — Etapa 7: Perfil, personalizacao e Home\n\nDocumento do Jefferson registrado no pacote 231\n(zip INKVERSE-Etapa7-Personalizacao, copia datada em\nrepo-zip). A Etapa 6 (Tools) foi dispensada por ele\nem 2026-12-31 e nao deve ser implementada nem tratada\ncomo bloqueio.\n\n## Conferencia das etapas anteriores\n\n- Etapa 1 integrada e compilada no Montar (pacotes\n  209-218, correcao 225, release posterior).\n- Etapa 2 so fundacao (pacote 220, Supabase\n  escolhido) e conta por ultimo por decisao dele de\n  2026-12-31: perfil e local, sem login nem\n  sincronizacao simulada.\n- Etapas 3 (IA) e 4 (comunidade) registradas e\n  bloqueadas atras da conta; nenhuma IA ativa e\n  fingida e nenhum dado sai do aparelho.\n- Etapa 5 fechada nos pacotes 226-230 (Play +\n  Extensions, listas locais por tipo).\n\n## O que ja existia e nao foi refeito\n\n- Perfil Seu universo com avatar com foto, nivel,\n  sequencia, calendario e conquistas (pacotes 5,\n  5.1 e 206); nome de exibicao ja guardado local\n  pela saudacao do Inicio.\n- Personalizacao visual: tema claro/escuro/sistema,\n  paletas, AMOLED, 6 layouts com estrutura, reduzir\n  animacoes (217), icone do app e idioma seguindo o\n  sistema.\n- Atalhos ao segurar o icone e recomendacoes locais\n  transparentes do Para voce (187/212), sem IA.\n\n## Fila da Etapa 7\n\n1. Perfil local editavel: nome e biografia com\n   previa, salvar e cancelar (pacote 231).\n2. Home configuravel: mostrar/ocultar e reordenar\n   secoes e atalhos, com restaurar o padrao.\n3. Preferencias de conteudo: generos, categorias e\n   tipos preferidos, com limpar/redefinir.\n4. Personalizacao visual fina: densidade e tamanho\n   de texto com previa, se consistente com a base.\n5. Recomendacoes controladas: desligar\n   personalizacao e limpar dados locais usados.\n\nSincronizar perfil/preferencias/layout so quando a\nEtapa 2 estiver concluida e testada, com a conta\npor ultimo. Sem Pull Request separado: fluxo dele e\npacote numerado direto no main, um de cada vez\naguardando o verde.\n'}

EDICOES = {'app/src/main/java/eu/kanade/presentation/more/stats/StatsScreenContent.kt': [('import androidx.compose.material3.Button\n', 'import androidx.compose.material3.AlertDialog\nimport androidx.compose.material3.Button\n'), ('import androidx.compose.material3.Text\n', 'import androidx.compose.material3.OutlinedTextField\nimport androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\n'), ('    val nomeLeitor = context\n        .getSharedPreferences("inkverse", 0)\n        .getString("nome", null)\n        ?.ifEmpty { null } ?: "Leitor"\n', '    // INKVERSE pacote 231 (Etapa 7): perfil local\n    // editavel (nome e biografia) guardado so neste\n    // aparelho, sem conta nem sincronizacao simulada.\n    val prefsPerfil = context.getSharedPreferences(\n        "inkverse",\n        0,\n    )\n    var nomeLeitor by remember {\n        mutableStateOf(prefsPerfil.getString("nome", "") ?: "")\n    }\n    var biografia by remember {\n        mutableStateOf(prefsPerfil.getString("bio", "") ?: "")\n    }\n    var editandoPerfil by remember { mutableStateOf(false) }\n'), ('                Text(\n                    text = nomeLeitor,\n                    style = MaterialTheme.typography.headlineSmall,\n                    fontWeight = FontWeight.Bold,\n                )\n', '                Text(\n                    text = nomeLeitor.ifBlank { "Leitor" },\n                    style = MaterialTheme.typography.headlineSmall,\n                    fontWeight = FontWeight.Bold,\n                )\n                if (biografia.isNotBlank()) {\n                    Text(\n                        text = biografia,\n                        style = MaterialTheme.typography.bodyMedium,\n                        color = MaterialTheme.colorScheme\n                            .onSurfaceVariant,\n                    )\n                }\n                Text(\n                    text = stringResource(\n                        MR.strings.ink_editar_perfil,\n                    ),\n                    style = MaterialTheme.typography.labelLarge,\n                    color = MaterialTheme.colorScheme.primary,\n                    modifier = Modifier\n                        .clickable { editandoPerfil = true }\n                        .padding(top = 4.dp),\n                )\n                if (editandoPerfil) {\n                    var nomeEditado by remember {\n                        mutableStateOf(nomeLeitor)\n                    }\n                    var bioEditada by remember {\n                        mutableStateOf(biografia)\n                    }\n                    AlertDialog(\n                        onDismissRequest = {\n                            editandoPerfil = false\n                        },\n                        title = {\n                            Text(\n                                stringResource(\n                                    MR.strings.ink_editar_perfil,\n                                ),\n                            )\n                        },\n                        text = {\n                            Column {\n                                OutlinedTextField(\n                                    value = nomeEditado,\n                                    onValueChange = {\n                                        nomeEditado = it.take(40)\n                                    },\n                                    label = {\n                                        Text(\n                                            stringResource(\n                                                MR.strings\n                                                    .ink_perfil_nome,\n                                            ),\n                                        )\n                                    },\n                                    singleLine = true,\n                                )\n                                Spacer(Modifier.height(12.dp))\n                                OutlinedTextField(\n                                    value = bioEditada,\n                                    onValueChange = {\n                                        bioEditada = it.take(160)\n                                    },\n                                    label = {\n                                        Text(\n                                            stringResource(\n                                                MR.strings\n                                                    .ink_perfil_bio,\n                                            ),\n                                        )\n                                    },\n                                    minLines = 2,\n                                )\n                                Spacer(Modifier.height(8.dp))\n                                Text(\n                                    text = stringResource(\n                                        MR.strings\n                                            .ink_perfil_local,\n                                    ),\n                                    style = MaterialTheme\n                                        .typography.bodySmall,\n                                    color = MaterialTheme\n                                        .colorScheme\n                                        .onSurfaceVariant,\n                                )\n                            }\n                        },\n                        confirmButton = {\n                            TextButton(\n                                onClick = {\n                                    nomeLeitor =\n                                        nomeEditado.trim()\n                                    biografia = bioEditada.trim()\n                                    prefsPerfil.edit()\n                                        .putString(\n                                            "nome",\n                                            nomeLeitor,\n                                        )\n                                        .putString(\n                                            "bio",\n                                            biografia,\n                                        )\n                                        .apply()\n                                    editandoPerfil = false\n                                },\n                            ) {\n                                Text(\n                                    stringResource(\n                                        MR.strings.action_save,\n                                    ),\n                                )\n                            }\n                        },\n                        dismissButton = {\n                            TextButton(\n                                onClick = {\n                                    editandoPerfil = false\n                                },\n                            ) {\n                                Text(\n                                    stringResource(\n                                        MR.strings.action_cancel,\n                                    ),\n                                )\n                            }\n                        },\n                    )\n                }\n')]}

TEXTOS = {'i18n/src/commonMain/moko-resources/base/strings.xml': [('ink_editar_perfil', 'Edit profile'), ('ink_perfil_nome', 'Display name'), ('ink_perfil_bio', 'Bio (optional)'), ('ink_perfil_local', 'Kept only on this device. No account or sync.')], 'i18n/src/commonMain/moko-resources/pt/strings.xml': [('ink_editar_perfil', 'Editar perfil'), ('ink_perfil_nome', 'Nome de exibição'), ('ink_perfil_bio', 'Biografia (opcional)'), ('ink_perfil_local', 'Guardado só neste aparelho. Sem conta nem sincronização.')], 'i18n/src/commonMain/moko-resources/pt-rBR/strings.xml': [('ink_editar_perfil', 'Editar perfil'), ('ink_perfil_nome', 'Nome de exibição'), ('ink_perfil_bio', 'Biografia (opcional)'), ('ink_perfil_local', 'Guardado só neste aparelho. Sem conta nem sincronização.')]}

NOVIDADE_PT = (
    "- Seu perfil agora é editável: nome e biografia "
    "no Seu universo, guardados só neste aparelho.\n"
)
NOVIDADE_EN = (
    "- Your profile is now editable: name and bio in "
    "Your universe, kept only on this device.\n"
)

SECAO_CHANGELOG = """
## INKVERSE pacote 231 — Etapa 7 perfil local editavel

Primeira fatia da Etapa 7 (documento registrado em
docs/implementation/ETAPA-7-PERFIL-PERSONALIZACAO.md;
a Etapa 6 foi dispensada pelo Jefferson em
2026-12-31 e nao deve ser implementada). Perfil do
Seu universo editavel no aparelho: nome de exibicao
e biografia opcional com previa, salvar e cancelar,
reusando o nome local ja guardado pela saudacao e o
avatar com foto existentes. Conta por ultimo
(decisao dele de 2026-12-31): nada de login, e-mail
exposto ou sincronizacao simulada; Etapas 3/4 seguem
bloqueadas atras da conta e nenhuma IA e fingida.
Temas, 6 layouts, atalhos e reduzir animacoes ja
existiam e nao foram refeitos. Fila da etapa: Home
configuravel, preferencias de conteudo,
personalizacao visual fina e recomendacoes
controladas. Sem migracao, sem apagar dado;
NOVIDADES anotado pt+en.
"""


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def novidades(texto):
    if "Seu perfil agora" in texto:
        return texto
    texto = re.sub(
        r"<!-- ate-pacote: \d+ -->",
        "<!-- ate-pacote: 231 -->",
        texto,
        count=1,
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n",
            "## Português\n\n" + NOVIDADE_PT,
            1,
        )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n",
            "## English\n\n" + NOVIDADE_EN,
            1,
        )
    return texto


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 230" not in texto_changelog:
        print(
            "Pacote 231 aguardando: o pacote 230 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 230."
        )
        return 1

    arquivos = {}
    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 231 abortado: arquivo novo ja "
                    "existe diferente: " + caminho
                )
                return 1
            continue
        arquivos[caminho] = conteudo

    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            if novo in texto:
                continue
            if texto.count(antigo) != 1:
                print(
                    "Pacote 231 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    for caminho, pares in TEXTOS.items():
        texto = ler(caminho)
        for nome, valor in pares:
            if 'name="' + nome + '"' in texto:
                continue
            linha = [
                linha
                for linha in texto.splitlines()
                if "ink_listas_local" in linha
            ]
            if len(linha) != 1:
                print(
                    "Pacote 231 abortado: ancora de texto "
                    "nao unica em " + caminho
                )
                return 1
            texto = texto.replace(
                linha[0],
                linha[0]
                + '\n    <string name="'
                + nome
                + '">'
                + valor
                + "</string>",
                1,
            )
        arquivos[caminho] = texto

    arquivos["NOVIDADES.md"] = novidades(ler("NOVIDADES.md"))

    if "## INKVERSE pacote 231" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print("Pacote 231 aplicado: perfil local editavel.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
