package dev.devdigi.inkscroller.core.network

import androidx.test.platform.app.InstrumentationRegistry
import dev.devdigi.inkscroller.BuildConfig
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.koin.core.context.GlobalContext

class NetworkLiveDevTest {

    @Test(timeout = 65_000)
    fun configuredDevHealthIsReachable() {
        val arguments = InstrumentationRegistry.getArguments()

        // Ordinary instrumentation runs must never depend on an external server.
        assumeTrue(arguments.getString("inkLiveDev") == "true")

        assertEquals("dev", BuildConfig.FLAVOR)
        assertTrue("DEV endpoint is missing", BuildConfig.API_BASE_URL.isNotBlank())

        val koin = GlobalContext.get()
        val endpoint = koin.get<ApiEndpoint>()

        assertEquals(
            ApiEndpoint.parse(BuildConfig.API_BASE_URL).url,
            endpoint.url,
        )

        val health = koin.get<HealthClient>()

        runBlocking {
            assertEquals(
                NetworkResult.Success(PingDto(true)),
                health.ping(),
            )

            assertEquals(
                NetworkResult.Success(ReadyDto(true, "ok")),
                health.ready(),
            )
        }
    }
}
