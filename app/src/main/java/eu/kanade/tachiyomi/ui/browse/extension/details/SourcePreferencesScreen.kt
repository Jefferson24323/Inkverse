package eu.kanade.tachiyomi.ui.browse.extension.details

import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.net.Uri
import android.view.ViewGroup
import android.view.WindowManager
import android.webkit.CookieManager
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.Toast
import androidx.appcompat.widget.AppCompatButton
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.ui.window.DialogWindowProvider
import androidx.core.widget.doAfterTextChanged
import androidx.preference.CheckBoxPreference
import androidx.preference.DialogPreference
import androidx.preference.EditTextPreference
import androidx.preference.ListPreference
import androidx.preference.MultiSelectListPreference
import androidx.preference.Preference
import androidx.preference.PreferenceGroup
import androidx.preference.PreferenceManager
import androidx.preference.PreferenceScreen
import androidx.preference.TwoStatePreference
import androidx.preference.getOnBindEditTextListener
import androidx.preference.setOnStateChangeListener
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.more.settings.widget.CheckboxPreferenceWidget
import eu.kanade.presentation.more.settings.widget.ListPreferenceDialog
import eu.kanade.presentation.more.settings.widget.MultiSelectListPreferenceDialog
import eu.kanade.presentation.more.settings.widget.PreferenceDialogMessage
import eu.kanade.presentation.more.settings.widget.PreferenceGroupHeader
import eu.kanade.presentation.more.settings.widget.SwitchPreferenceWidget
import eu.kanade.presentation.more.settings.widget.TextPreferenceWidget
import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.data.preference.SharedPreferencesDataStore
import eu.kanade.tachiyomi.source.ConfigurableSource
import eu.kanade.tachiyomi.source.displayName
import eu.kanade.tachiyomi.source.sourcePreferences
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import eu.kanade.tachiyomi.ui.browse.anime.FonteAnimeCarregada
import eu.kanade.tachiyomi.ui.browse.anime.abrirWebViewFonteAnime
import eu.kanade.tachiyomi.ui.browse.anime.servidoresConhecidosDaFonte
import eu.kanade.tachiyomi.util.view.setIncognito
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import mihon.core.navigation.LocalNavigator
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.ScrollbarLazyColumn
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.screens.LoadingScreen

@Composable
fun SourcePreferencesScreen(sourceId: Long) {
    val context = LocalContext.current
    ExtensionPreferencesContent { savedDialogKey ->
        val source = context.appGraph.sourceManager.getOrStub(sourceId)
        // Reading a value loads the file, which shouldn't happen on the main thread
        val sourcePreferences = (source as? ConfigurableSource)?.let {
            withContext(Dispatchers.IO) { it.sourcePreferences().apply { all } }
        }
        ExtensionPreferenceScreen(
            context = context,
            title = source.displayName,
            sourcePreferences = sourcePreferences,
            dialogKey = savedDialogKey,
            setup = { screen -> (source as? ConfigurableSource)?.setupPreferenceScreen(screen) },
        )
    }
}

/**
 * INKVERSE: configurações de uma fonte de anime, na mesma tela das
 * fontes de mangá. As preferências vão pro arquivo que a própria
 * extensão lê ([ConfigurableAnimeSource.getSourcePreferences], que
 * por padrão é o `source_<id>` da API de anime).
 */
@Composable
fun AnimeSourcePreferencesScreen(
    sourceId: Long,
    pacote: String? = null,
    nome: String? = null,
    siteUrl: String? = null,
) {
    val context = LocalContext.current
    var carregada by remember { mutableStateOf<FonteAnimeCarregada?>(null) }
    var carregou by remember { mutableStateOf(false) }
    LaunchedEffect(sourceId, pacote) {
        carregada = withContext(Dispatchers.IO) {
            if (AnimeFontes.fonte(sourceId) == null) {
                AnimeFontes.carregar(context)
            }
            AnimeFontes.fonte(sourceId)
                ?: pacote?.let { pacoteFonte ->
                    AnimeFontes.fontes.firstOrNull { it.pacote == pacoteFonte }
                }
        }
        carregou = true
    }
    if (!carregou) {
        LoadingScreen()
        return
    }
    val atual = carregada
    val fonte = atual?.fonte as? ConfigurableAnimeSource
    if (atual == null || fonte == null) {
        // INKVERSE (auditoria 54): fonte sem configuracoes
        // proprias (ou que nem carregou) ganha a tela do
        // INKVERSE em vez de erro, pra engrenagem existir em
        // toda extensao instalada.
        AnimeSourcePreferencesInkverse(
            titulo = atual?.nome ?: nome ?: pacote ?: "Fonte de anime",
            pacote = atual?.pacote ?: pacote,
            sourceId = atual?.id ?: sourceId,
            fonteHttp = atual?.fonte as? AnimeHttpSource,
            siteUrl = siteUrl,
        )
        return
    }
    ExtensionPreferencesContent(
        // INKVERSE pacote 200: os itens do INKVERSE
        // (qualidade desta fonte, site, cookies e
        // desinstalar) aparecem tambem quando a fonte
        // tem configuracoes proprias, embaixo delas.
        itensExtras = {
            AnimeItensInkverseFonte(
                titulo = atual.nome,
                pacote = atual.pacote,
                sourceId = atual.id,
                fonteHttp = atual.fonte as? AnimeHttpSource,
                siteUrl = siteUrl,
                mostrarIntro = false,
            )
        },
    ) { savedDialogKey ->
        // Reading a value loads the file, which shouldn't happen on the main thread
        val sourcePreferences = withContext(Dispatchers.IO) {
            fonte.getSourcePreferences().apply { all }
        }
        ExtensionPreferenceScreen(
            context = context,
            title = atual.nome,
            sourcePreferences = sourcePreferences,
            dialogKey = savedDialogKey,
            setup = { screen -> fonte.setupPreferenceScreen(screen) },
            // Dominio/site e qualquer outra preferencia: a
            // instancia em cache leu o valor antigo ao nascer,
            // entao ela e recriada na proxima abertura da fonte.
            aoMudarPreferencia = { AnimeFontes.invalidar() },
        )
    }
}

// INKVERSE (auditoria 54): ajustes do app pra fonte que nao
// oferece tela propria. So acao real: qualidade preferida
// desta fonte, site da fonte, cookies dela e desinstalar.
// Pacote 200: o conteudo virou composable proprio pra
// aparecer tambem embaixo das configuracoes da fonte
// configuravel, sem duplicar os itens.
@Composable
private fun AnimeSourcePreferencesInkverse(
    titulo: String,
    pacote: String?,
    sourceId: Long?,
    fonteHttp: AnimeHttpSource?,
    siteUrl: String?,
) {
    val navigator = LocalNavigator.current
    Scaffold(
        topBar = {
            AppBar(
                title = titulo,
                navigateUp = navigator::pop,
                scrollBehavior = it,
            )
        },
    ) { contentPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(contentPadding)
                .verticalScroll(rememberScrollState()),
        ) {
            AnimeItensInkverseFonte(
                titulo = titulo,
                pacote = pacote,
                sourceId = sourceId,
                fonteHttp = fonteHttp,
                siteUrl = siteUrl,
                mostrarIntro = true,
            )
        }
    }
}

@Composable
internal fun AnimeItensInkverseFonte(
    titulo: String,
    pacote: String?,
    sourceId: Long?,
    fonteHttp: AnimeHttpSource?,
    siteUrl: String?,
    mostrarIntro: Boolean,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val mensagemSemEndereco = stringResource(
        MR.strings.ink_fonte_sem_endereco_webview,
    )
    val prefs = remember {
        context.getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)
    }
    val chaveQualidade = "qualidade_fonte_" + (pacote ?: titulo)
    var qualidade by remember {
        mutableIntStateOf(prefs.getInt(chaveQualidade, 0))
    }
    // INKVERSE pacote 298: servidor preferido
    // desta fonte, igual aos prints dele.
    val chaveServidor = "servidor_fonte_" + (pacote ?: titulo)
    var servidorPreferido by remember {
        mutableStateOf(prefs.getString(chaveServidor, null))
    }
    val servidoresConhecidos = remember {
        servidoresConhecidosDaFonte(context, pacote ?: titulo)
    }
    var confirmarDesinstalar by remember { mutableStateOf(false) }
    val motivoErro = pacote?.let { pacoteFonte ->
        AnimeFontes.erros.firstOrNull { it.pacote == pacoteFonte }?.motivo
    }

    Column(modifier = Modifier.fillMaxWidth()) {
        if (mostrarIntro) {
            Text(
                text = "Esta fonte não tem configurações próprias. " +
                    "Aqui ficam os ajustes do INKVERSE pra ela.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
        } else {
            PreferenceGroupHeader(title = "INKVERSE")
        }
        if (motivoErro != null) {
            Text(
                text = motivoErro,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.error,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
        }
        Box(modifier = Modifier.padding(horizontal = 16.dp)) {
            PreferenceGroupHeader(title = "Qualidade preferida desta fonte")
        }
        Text(
            text = "Usada quando o app escolhe a qualidade sozinho " +
                "nesta fonte: tocar no episódio, baixar próximos " +
                "e retomar do histórico. Sem escolha, entra a " +
                "maior qualidade.",
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(horizontal = 16.dp, vertical = 4.dp),
        )
        val opcoes = listOf(
            0 to "Automática",
            480 to "480p",
            720 to "720p",
            1080 to "1080p",
        )
        for ((valor, rotulo) in opcoes) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        qualidade = valor
                        prefs.edit().putInt(chaveQualidade, valor).apply()
                    }
                    .padding(horizontal = 16.dp, vertical = 4.dp),
            ) {
                RadioButton(
                    selected = qualidade == valor,
                    onClick = {
                        qualidade = valor
                        prefs.edit().putInt(chaveQualidade, valor).apply()
                    },
                )
                Text(
                    text = rotulo,
                    style = MaterialTheme.typography.bodyLarge,
                    modifier = Modifier.padding(top = 12.dp),
                )
            }
        }
        // INKVERSE pacote 298: servidor preferido
        // desta fonte. A preferencia dele manda no
        // toque direto; automatico = maior
        // qualidade, como ele escolheu no 259.
        Box(modifier = Modifier.padding(horizontal = 16.dp)) {
            PreferenceGroupHeader(
                title = stringResource(
                    MR.strings.ink_servidor_preferido_desta_fonte,
                ),
            )
        }
        Text(
            text = stringResource(
                MR.strings.ink_servidor_preferido_resumo,
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(horizontal = 16.dp, vertical = 4.dp),
        )
        val opcoesServidor = listOf<String?>(null) +
            (servidoresConhecidos + listOfNotNull(servidorPreferido))
                .distinct()
                .sorted()
        for (opcaoServidor in opcoesServidor) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        servidorPreferido = opcaoServidor
                        if (opcaoServidor == null) {
                            prefs.edit().remove(chaveServidor).apply()
                        } else {
                            prefs.edit()
                                .putString(chaveServidor, opcaoServidor)
                                .apply()
                        }
                    }
                    .padding(horizontal = 16.dp, vertical = 4.dp),
            ) {
                RadioButton(
                    selected = servidorPreferido == opcaoServidor,
                    onClick = {
                        servidorPreferido = opcaoServidor
                        if (opcaoServidor == null) {
                            prefs.edit().remove(chaveServidor).apply()
                        } else {
                            prefs.edit()
                                .putString(chaveServidor, opcaoServidor)
                                .apply()
                        }
                    },
                )
                Text(
                    text = opcaoServidor ?: stringResource(
                        MR.strings
                            .ink_servidor_automatico_maior_qualidade,
                    ),
                    style = MaterialTheme.typography.bodyLarge,
                    modifier = Modifier.padding(top = 12.dp),
                )
            }
        }
        if (servidoresConhecidos.isEmpty()) {
            Text(
                text = stringResource(
                    MR.strings.ink_servidores_aparecem_apos_episodio,
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(
                    horizontal = 16.dp,
                    vertical = 4.dp,
                ),
            )
        }
        // INKVERSE pacote 177: "Abrir site da fonte"
        // abre a WebView de dentro do app, no dominio
        // atual da fonte carregada, em vez do navegador
        // de fora. Sem endereco conhecido, o toque
        // avisa em portugues.
        val enderecoAtual = runCatching {
            fonteHttp?.getHomeUrl()
        }.getOrNull()?.takeIf { it.isNotBlank() }
            ?: siteUrl?.takeIf { it.isNotBlank() }
        PreferenceGroupHeader(title = "Site da fonte")
        TextPreferenceWidget(
            title = stringResource(
                MR.strings.ink_abrir_site_da_fonte,
            ),
            subtitle = enderecoAtual
                ?: stringResource(
                    MR.strings.ink_fonte_sem_endereco_webview,
                ),
            onPreferenceClick = {
                abrirWebViewFonteAnime(
                    context = context,
                    navigator = navigator,
                    nome = titulo,
                    fonteHttp = fonteHttp,
                    siteUrl = siteUrl,
                    sourceId = sourceId,
                    mensagemSemEndereco = mensagemSemEndereco,
                )
            },
        )
        if (enderecoAtual != null) {
            TextPreferenceWidget(
                title = "Limpar cookies desta fonte",
                subtitle = "Útil quando o site pede login ou " +
                    "verificação de novo",
                onPreferenceClick = {
                    limparCookiesFonte(enderecoAtual)
                    Toast.makeText(
                        context,
                        "Cookies desta fonte limpos.",
                        Toast.LENGTH_SHORT,
                    ).show()
                },
            )
        }
        if (pacote != null) {
            PreferenceGroupHeader(title = "Extensão")
            TextPreferenceWidget(
                title = "Desinstalar extensão",
                subtitle = pacote,
                onPreferenceClick = { confirmarDesinstalar = true },
            )
        }
        Spacer(Modifier.height(16.dp))
    }

    if (confirmarDesinstalar && pacote != null) {
        AlertDialog(
            onDismissRequest = { confirmarDesinstalar = false },
            title = { Text("Desinstalar extensão?") },
            text = {
                Text(
                    "A fonte some do app. Animes salvos dela " +
                        "continuam na biblioteca.",
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        confirmarDesinstalar = false
                        runCatching {
                            context.startActivity(
                                Intent(
                                    Intent.ACTION_DELETE,
                                    Uri.parse("package:" + pacote),
                                ),
                            )
                        }
                    },
                ) {
                    Text("Desinstalar")
                }
            },
            dismissButton = {
                TextButton(onClick = { confirmarDesinstalar = false }) {
                    Text("Cancelar")
                }
            },
        )
    }
}

private fun limparCookiesFonte(siteUrl: String) {
    runCatching {
        val manager = CookieManager.getInstance()
        val cookies = manager.getCookie(siteUrl) ?: return
        cookies.split(";").forEach { parte ->
            val nomeCookie = parte.substringBefore("=").trim()
            if (nomeCookie.isNotEmpty()) {
                manager.setCookie(
                    siteUrl,
                    nomeCookie +
                        "=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Path=/",
                )
            }
        }
        manager.flush()
    }
}

/**
 * Monta a tela de preferências de uma extensão (mangá ou anime).
 * Se a extensão der erro ao montar as próprias configurações, a
 * pessoa vê um aviso em português em vez de o app fechar.
 */
@Composable
private fun ExtensionPreferencesContent(
    itensExtras: (@Composable () -> Unit)? = null,
    load: suspend (savedDialogKey: String?) -> ExtensionPreferenceScreen,
) {
    val navigator = LocalNavigator.current

    // The preferences are made anew after a configuration change, so an open dialog is restored by key
    var savedDialogKey by rememberSaveable { mutableStateOf<String?>(null) }

    val result by produceState<Result<ExtensionPreferenceScreen>?>(initialValue = null) {
        value = try {
            Result.success(load(savedDialogKey))
        } catch (e: CancellationException) {
            throw e
        } catch (e: Throwable) {
            Result.failure(e)
        }
    }

    val loaded = result
    if (loaded == null) {
        LoadingScreen()
        return
    }

    val preferenceScreen = loaded.getOrNull()
    if (preferenceScreen == null) {
        Scaffold(
            topBar = {
                AppBar(
                    title = "Configurações da fonte",
                    navigateUp = navigator::pop,
                    scrollBehavior = it,
                )
            },
        ) { contentPadding ->
            Text(
                text = "Não consegui abrir as configurações desta fonte. " +
                    "A extensão deu erro ao montar a tela. Tente atualizar " +
                    "a extensão e abrir de novo.",
                modifier = Modifier
                    .padding(contentPadding)
                    .padding(16.dp),
            )
        }
        return
    }

    DisposableEffect(preferenceScreen) {
        onDispose { preferenceScreen.dispose() }
    }
    SideEffect { savedDialogKey = preferenceScreen.dialogPreference?.key }

    Scaffold(
        topBar = {
            AppBar(
                title = preferenceScreen.title,
                navigateUp = navigator::pop,
                scrollBehavior = it,
            )
        },
    ) { contentPadding ->
        val items = remember(preferenceScreen.version) { preferenceScreen.items() }
        ScrollbarLazyColumn(contentPadding = contentPadding) {
            items(items) { PreferenceRow(it) }
            // INKVERSE pacote 200: itens do app embaixo das
            // configuracoes da fonte configuravel.
            if (itensExtras != null) {
                item(key = "inkverse-itens-fonte") {
                    itensExtras()
                }
            }
        }
    }

    preferenceScreen.dialogPreference?.let {
        PreferenceDialog(
            preference = it,
            onDismissRequest = { preferenceScreen.dialogPreference = null },
        )
    }
}

/**
 * The screen an extension fills in `setupPreferenceScreen` (manga or anime). The [androidx.preference] objects stay
 * the model, so extensions keep the exact behaviour of the library, and are only drawn with Compose.
 */
@Stable
@SuppressLint("RestrictedApi")
private class ExtensionPreferenceScreen(
    context: Context,
    val title: String,
    sourcePreferences: SharedPreferences?,
    dialogKey: String?,
    setup: (PreferenceScreen) -> Unit,
    private val aoMudarPreferencia: () -> Unit = {},
) {
    // Bumped on every change the library would rebind a preference's view for
    var version by mutableIntStateOf(0)
        private set

    var dialogPreference by mutableStateOf<DialogPreference?>(null)

    private val screen: PreferenceScreen

    init {
        val preferenceManager = PreferenceManager(context)
        if (sourcePreferences != null) {
            preferenceManager.preferenceDataStore = SharedPreferencesDataStore(sourcePreferences)
        }
        preferenceManager.setOnDisplayPreferenceDialogListener { dialogPreference = it as? DialogPreference }

        screen = preferenceManager.createPreferenceScreen(context)
        setup(screen)
        preferenceManager.setPreferences(screen)
        screen.onAttached()
        observe(screen)
        dialogPreference = dialogKey?.let { screen.findPreference<Preference>(it) as? DialogPreference }
    }

    private fun observe(preference: Preference) {
        preference.setOnStateChangeListener {
            // A group changing may mean preferences were added to it
            if (it is PreferenceGroup) observe(it)
            aoMudarPreferencia()
            version++
        }
        if (preference is PreferenceGroup) {
            repeat(preference.preferenceCount) { observe(preference.getPreference(it)) }
        }
    }

    fun items(): List<PreferenceItem> = buildList { addVisible(screen) }

    private fun MutableList<PreferenceItem>.addVisible(group: PreferenceGroup) {
        repeat(group.preferenceCount) {
            val preference = group.getPreference(it)
            if (!preference.isVisible) return@repeat
            add(PreferenceItem.of(preference))
            if (preference is PreferenceGroup) addVisible(preference)
        }
    }

    fun dispose() {
        screen.onDetached()
    }
}

/**
 * What a preference shows, read once per change so the list redraws when an extension changes a preference.
 */
private data class PreferenceItem(
    val preference: Preference,
    val title: String?,
    val summary: String?,
    val enabled: Boolean,
    val checked: Boolean?,
) {
    companion object {
        fun of(preference: Preference): PreferenceItem {
            val summary = when {
                preference !is TwoStatePreference -> preference.summary
                preference.isChecked && !preference.summaryOn.isNullOrEmpty() -> preference.summaryOn
                !preference.isChecked && !preference.summaryOff.isNullOrEmpty() -> preference.summaryOff
                else -> preference.summary
            }
            return PreferenceItem(
                preference = preference,
                title = preference.title?.toString(),
                summary = summary?.toString(),
                enabled = preference.isEnabled,
                checked = (preference as? TwoStatePreference)?.isChecked,
            )
        }
    }
}

@SuppressLint("RestrictedApi")
@Composable
private fun PreferenceRow(item: PreferenceItem) {
    val preference = item.preference
    val onClick = if (preference.isSelectable) preference::performClick else null
    when {
        preference is PreferenceGroup -> PreferenceGroupHeader(title = item.title.orEmpty())
        preference is CheckBoxPreference -> CheckboxPreferenceWidget(
            title = item.title.orEmpty(),
            subtitle = item.summary,
            checked = item.checked == true,
            enabled = item.enabled,
            onCheckedChanged = { onClick?.invoke() },
        )
        item.checked != null -> SwitchPreferenceWidget(
            title = item.title.orEmpty(),
            subtitle = item.summary,
            checked = item.checked,
            enabled = item.enabled,
            onCheckedChanged = { onClick?.invoke() },
        )
        else -> TextPreferenceWidget(
            title = item.title,
            subtitle = item.summary,
            enabled = item.enabled,
            onPreferenceClick = onClick,
        )
    }
}

@Composable
private fun PreferenceDialog(preference: DialogPreference, onDismissRequest: () -> Unit) {
    val title = (preference.dialogTitle?.takeIf { it.isNotEmpty() } ?: preference.title)?.toString()
    val message = preference.dialogMessage?.toString()
    when (preference) {
        is ListPreference -> ListPreferenceDialog(
            title = title,
            message = message,
            value = preference.value,
            entries = entryMap(preference.entries, preference.entryValues),
            onValueChange = {
                if (preference.callChangeListener(it)) preference.value = it
            },
            onDismissRequest = onDismissRequest,
        )
        is MultiSelectListPreference -> MultiSelectListPreferenceDialog(
            title = title,
            message = message,
            values = preference.values,
            entries = entryMap(preference.entries, preference.entryValues),
            onValuesChange = {
                val values = it.toHashSet()
                if (values != preference.values && preference.callChangeListener(values)) {
                    preference.values = values
                }
            },
            onDismissRequest = onDismissRequest,
        )
        is EditTextPreference -> EditTextPreferenceDialog(preference, title, message, onDismissRequest)
        else -> LaunchedEffect(preference) { onDismissRequest() }
    }
}

private fun entryMap(entries: Array<CharSequence>?, entryValues: Array<CharSequence>?): Map<String, String> {
    return entryValues.orEmpty().zip(entries.orEmpty()) { value, entry -> value.toString() to entry.toString() }.toMap()
}

/**
 * Extensions get a real [EditText] through [EditTextPreference.OnBindEditTextListener], and some validate input by
 * disabling the dialog's `android.R.id.button1` found from [EditText.getRootView], so one stands in for the OK button.
 */
@Composable
private fun EditTextPreferenceDialog(
    preference: EditTextPreference,
    title: String?,
    message: String?,
    onDismissRequest: () -> Unit,
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    // What's typed, kept across a configuration change
    var draft by rememberSaveable { mutableStateOf<String?>(null) }
    var editText by remember { mutableStateOf<EditText?>(null) }
    var confirmEnabled by remember { mutableStateOf(true) }
    AlertDialog(
        onDismissRequest = onDismissRequest,
        title = title?.let { { Text(text = it) } },
        text = {
            // Like the library's dialog, which shows the keyboard as it opens
            val window = (LocalView.current.parent as? DialogWindowProvider)?.window
            SideEffect { window?.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_VISIBLE) }
            Column {
                if (message != null) PreferenceDialogMessage(message)
                AndroidView(
                    factory = { viewContext ->
                        LinearLayout(viewContext).apply {
                            val confirmButton = object : AppCompatButton(viewContext) {
                                init {
                                    id = android.R.id.button1
                                    visibility = GONE
                                }

                                override fun setEnabled(enabled: Boolean) {
                                    super.setEnabled(enabled)
                                    confirmEnabled = enabled
                                }
                            }
                            addView(confirmButton)
                            val field = EditText(viewContext).apply {
                                // In the order the library's own dialog binds it
                                setText(draft ?: preference.text)
                                setSelection(text.length)
                                setIncognito(context.appGraph.basePreferences, scope)
                                preference.getOnBindEditTextListener()?.onBindEditText(this)
                                doAfterTextChanged { draft = it?.toString() }
                                // Focus only takes once attached to the dialog's window
                                post { requestFocus() }
                            }
                            addView(field, ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
                            editText = field
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                )
            }
        },
        confirmButton = {
            TextButton(
                enabled = confirmEnabled,
                onClick = {
                    val value = editText?.text?.toString()
                    if (value != null && preference.callChangeListener(value)) {
                        preference.text = value
                    }
                    onDismissRequest()
                },
            ) {
                Text(text = stringResource(MR.strings.action_ok))
            }
        },
        dismissButton = {
            TextButton(onClick = onDismissRequest) {
                Text(text = stringResource(MR.strings.action_cancel))
            }
        },
    )
}
