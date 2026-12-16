package dev.devdigi.inkscroller.core.network

import org.koin.dsl.module
import retrofit2.Retrofit

// Lazy graph: the shell can start with no configured endpoint and never makes a startup call.
internal fun networkModule(baseUrl: String) = module {
    single { ApiEndpoint.parse(baseUrl) }
    single { networkJson() }
    single { networkClient() }
    single { networkRetrofit(get(), get(), get()) }
    single { get<Retrofit>().create(HealthApi::class.java) }
    single { HealthClient(get(), get()) }
}
