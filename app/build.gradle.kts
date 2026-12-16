
plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
}

// Build-time endpoint injection. Missing values intentionally stay unconfigured.
fun endpointLiteral(value: String): String {
    require(value.none { it.isISOControl() || it == '"' || it == '\\' }) {
        "API endpoint contains invalid characters"
    }
    return "\"$value\""
}

android {
    namespace = "dev.devdigi.inkscroller"
    compileSdk = 37

    defaultConfig {
        applicationId = "dev.devdigi.inkscroller"

        minSdk = 24
        targetSdk = 37

        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner =
            "androidx.test.runner.AndroidJUnitRunner"
    }

    // Environments
    flavorDimensions += "environment"

    productFlavors {
        create("dev") {
            dimension = "environment"
            applicationIdSuffix = ".dev"
            versionNameSuffix = "-dev"
            buildConfigField("String", "API_BASE_URL", endpointLiteral(
                providers.environmentVariable("INKSCROLLER_DEV_API_BASE_URL").orElse("").get()
            ))
        }

        create("staging") {
            dimension = "environment"
            applicationIdSuffix = ".stg"
            versionNameSuffix = "-staging"
            buildConfigField("String", "API_BASE_URL", endpointLiteral(
                providers.environmentVariable("INKSCROLLER_STAGING_API_BASE_URL").orElse("").get()
            ))
        }

        create("pro") {
            dimension = "environment"
            buildConfigField("String", "API_BASE_URL", endpointLiteral(
                providers.environmentVariable("INKSCROLLER_PRO_API_BASE_URL").orElse("").get()
            ))
        }
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    // Android bytecode compatibility
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

// Development and compilation JDK
kotlin {
    jvmToolchain(25)
}

dependencies {
    // Dependency injection
    implementation(libs.koin.android)

    // Compose version alignment
    val composeBom = platform(libs.androidx.compose.bom)

    implementation(composeBom)
    androidTestImplementation(composeBom)

    // Jetpack Compose
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.foundation)
    implementation(libs.androidx.compose.material3)

    // Compose previews
    implementation(libs.androidx.compose.ui.tooling.preview)
    debugImplementation(libs.androidx.compose.ui.tooling)

    // Lifecycle and ViewModel
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.lifecycle.viewmodel.compose)

    // Navigation
    implementation(libs.androidx.navigation.compose)

    // Coroutines
    implementation(libs.kotlinx.coroutines.android)

    // Networking
    implementation(libs.retrofit)
    implementation(libs.okhttp)

    // Serialization
    implementation(libs.retrofit.serialization)
    implementation(libs.kotlinx.serialization.json)

    // JVM unit tests
    testImplementation(libs.junit)
    testImplementation(libs.kotlinx.coroutines.test)
    testImplementation(libs.mockwebserver3)

    // Android instrumentation tests
    androidTestImplementation(libs.androidx.junit)
    androidTestImplementation(libs.androidx.espresso.core)
    androidTestImplementation(libs.androidx.compose.ui.test.junit4)

    // Compose testing support
    debugImplementation(libs.androidx.compose.ui.test.manifest)
}
