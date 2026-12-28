plugins {
    alias(mihonx.plugins.android.library)
    alias(mihonx.plugins.spotless)

    alias(libs.plugins.kotlin.serialization)
}

android {
    namespace = "eu.kanade.tachiyomi.source"

    defaultConfig {
        consumerProguardFiles("consumer-proguard.pro")
    }
}

// INKVERSE fase 2b: DefaultImpls nas interfaces da API, pra extensao
// compilada contra a lib 16/17 nao quebrar com AbstractMethodError.
kotlin {
    compilerOptions {
        freeCompilerArgs.add("-Xjvm-default=all-compatibility")
    }
}

dependencies {
    implementation(projects.core.common)

    implementation(libs.kotlinx.serialization.json)
    implementation(libs.injekt)
    implementation(libs.rxJava)
    implementation(libs.jsoup)

    implementation(libs.androidx.preference)

    // INKVERSE fase 2b: API de anime (animesource) adaptada do AniZen.
    // NanoHTTPD e o servidor HTTP local da lib 17; kotlin-reflect e
    // usado por extensoes em runtime, como no AniZen.
    // api (nao implementation): HttpServer herda do
    // NanoHTTPD e o player le listeningPort, entao quem
    // depende do source-api precisa enxergar a superclasse.
    api(libs.nanohttpd)
    implementation(libs.kotlin.reflect)

    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.compose.runtime)
}
