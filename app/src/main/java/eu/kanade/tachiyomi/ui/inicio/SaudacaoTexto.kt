package eu.kanade.tachiyomi.ui.inicio

import android.content.Context
import androidx.compose.foundation.clickable
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight

@Composable
fun SaudacaoTexto(saudacao: String) {
    val context = LocalContext.current
    val prefs = remember { context.getSharedPreferences("inkverse", Context.MODE_PRIVATE) }
    var nome by remember { mutableStateOf(prefs.getString("nome", null)) }
    var editando by remember { mutableStateOf(nome == null) }
    var digitado by remember { mutableStateOf(nome.orEmpty()) }

    fun salvar(valor: String) {
        nome = valor.trim()
        prefs.edit().putString("nome", nome).apply()
        editando = false
    }

    Text(
        text = if (nome.isNullOrEmpty()) saudacao else "$saudacao, $nome",
        style = MaterialTheme.typography.headlineMedium,
        fontWeight = FontWeight.Bold,
        modifier = Modifier.clickable {
            digitado = nome.orEmpty()
            editando = true
        },
    )

    if (editando) {
        AlertDialog(
            onDismissRequest = { salvar(nome.orEmpty()) },
            title = { Text("Como gostaria de ser chamado?") },
            text = {
                OutlinedTextField(
                    value = digitado,
                    onValueChange = { digitado = it.take(20) },
                    singleLine = true,
                    label = { Text("Seu nome ou apelido") },
                )
            },
            confirmButton = {
                TextButton(onClick = { salvar(digitado) }) { Text("Salvar") }
            },
            dismissButton = {
                TextButton(onClick = { salvar(nome.orEmpty()) }) { Text("Agora não") }
            },
        )
    }
}
