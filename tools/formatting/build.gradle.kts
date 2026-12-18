plugins {
    id("com.diffplug.spotless") version "8.12.0"
}
repositories { mavenCentral() }
val repositoryRoot = rootDir.parentFile.parentFile
spotless {
    kotlin {
        target(fileTree(repositoryRoot) { include("app/src/**/*.kt") })
        ktlint("1.8.0")
    }
    kotlinGradle {
        target(fileTree(repositoryRoot) { include("*.gradle.kts", "app/*.gradle.kts") })
        ktlint("1.8.0")
    }
}
