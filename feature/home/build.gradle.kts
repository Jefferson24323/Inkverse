plugins {
    alias(mihonx.plugins.android.library)
    alias(mihonx.plugins.spotless)
}

android {
    namespace = "app.inkverse.feature.home"
}

dependencies {
    implementation(projects.core.common)
}
