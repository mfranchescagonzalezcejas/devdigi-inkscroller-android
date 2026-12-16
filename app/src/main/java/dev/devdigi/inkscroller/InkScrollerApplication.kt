package dev.devdigi.inkscroller

import android.app.Application
import dev.devdigi.inkscroller.core.network.networkModule
import org.koin.android.ext.koin.androidContext
import org.koin.core.context.startKoin

class InkScrollerApplication : Application() {
    override fun onCreate() {
        super.onCreate()

        startKoin {
            androidContext(this@InkScrollerApplication)
            modules(networkModule(BuildConfig.API_BASE_URL))
        }
    }
}
