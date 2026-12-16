# DevDigi InkScroller Android

Native Kotlin and Jetpack Compose Android client for InkScroller.

InkScroller is evolving into a self-hosted library and reading
platform for manga, manhwa, manhua and light novels.

## Project status

The native Android client is under active development.

The existing Flutter application remains the behavioral reference
during the native migration.

Feature parity and owner acceptance precede the new self-hosted
server integration.

## Technology

- Kotlin
- Jetpack Compose
- Material 3
- Hilt
- Retrofit and OkHttp
- Gradle Kotlin DSL
- Android product flavors: dev, staging and pro

The Gradle version catalog and build configuration are the
authoritative sources for dependency and toolchain versions.

## Architecture and documentation

- [Android architecture](docs/architecture/android-architecture-proposal.md)
- [Migration roadmap](docs/migration/implementation-roadmap.md)
- [Feature parity matrix](docs/migration/feature-parity-matrix.md)
- [API contract inventory](docs/migration/api-contract-inventory.md)
- [Design system](docs/migration/design-system-inventory.md)
- [Test parity matrix](docs/migration/test-parity-matrix.md)
- [Native foundation plan](docs/migration/wu1-implementation-plan.md)
- [Repository engineering](docs/repository-engineering.md)

## Local development

Use the repository Gradle wrapper and the approved Android
development environment.

Run the DEV quality checks:

    ./gradlew :app:assembleDevDebug
    ./gradlew :app:lintDevDebug
    ./gradlew :app:testDevDebugUnitTest
    ./gradlew :app:assembleDevDebugAndroidTest

Run instrumentation tests separately with a configured Android
device or emulator:

    ./gradlew :app:connectedDevDebugAndroidTest

## Engineering workflow

Development follows ODD, with task records under `odd/tasks/`.

See [AGENTS.md](AGENTS.md) and
[CONTRIBUTING.md](CONTRIBUTING.md) for engineering and review
practices.

## Security

See [SECURITY.md](SECURITY.md).

Credentials, signing material, local configuration and generated
build artifacts must not be committed.

## License

This project is proprietary, with all rights reserved.
It follows the licensing policy of the original Flutter client.
See [LICENSE](LICENSE) for the applicable terms.

Third-party assets retain their respective licenses.
