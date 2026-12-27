# INKVERSE - Corrige o aviso "The coroutine was canceled..."
# Ao sair da tela Sobre durante a verificacao de atualizacao, o
# cancelamento normal da tarefa virava um aviso de erro na tela.
# Agora cancelamento e ignorado em silencio. Idempotente.

import pathlib
import sys

raiz = pathlib.Path(__file__).resolve().parent
caminho = (
    raiz
    / "app/src/main/java/eu/kanade/presentation/more/settings/screen/about/AboutScreen.kt"
)
if not caminho.exists():
    print("ERRO: AboutScreen.kt nao encontrado")
    sys.exit(1)
texto = caminho.read_text(encoding="utf-8")

if "catch (e: kotlinx.coroutines.CancellationException)" in texto:
    print("  ja aplicado: cancelamento silencioso")
else:
    antigo = """        } catch (e: Exception) {
            context.toast(e.message)"""
    novo = """        } catch (e: kotlinx.coroutines.CancellationException) {
            // Sair da tela cancela a verificacao; nao e erro.
            throw e
        } catch (e: Exception) {
            context.toast(e.message)"""
    if antigo not in texto:
        print("ERRO: trecho nao encontrado no AboutScreen.kt")
        sys.exit(1)
    texto = texto.replace(antigo, novo, 1)
    caminho.write_text(texto, encoding="utf-8")
    print("  aplicado: cancelamento silencioso")

print("Pronto: aviso de cancelamento corrigido.")
