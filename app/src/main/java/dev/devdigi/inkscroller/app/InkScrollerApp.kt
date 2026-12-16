package dev.devdigi.inkscroller.app

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import dev.devdigi.inkscroller.core.designsystem.InkScrollerTheme
import dev.devdigi.inkscroller.core.designsystem.InkThemeMode
import dev.devdigi.inkscroller.core.navigation.InkNavHost
import dev.devdigi.inkscroller.core.navigation.InkTab
import dev.devdigi.inkscroller.core.navigation.inkTab
import dev.devdigi.inkscroller.core.navigation.selectInkTab
import dev.devdigi.inkscroller.feature.shell.presentation.InkAppShell

@Composable
fun InkScrollerApp() {
    InkScrollerTheme(if (isSystemInDarkTheme()) InkThemeMode.Dark else InkThemeMode.Light) {
        val controller = rememberNavController()
        val entry by controller.currentBackStackEntryAsState()
        InkAppShell(
            selectedTab = entry?.destination.inkTab() ?: InkTab.Home,
            onTabSelected = controller::selectInkTab,
        ) {
            InkNavHost(controller, Modifier.fillMaxSize())
        }
    }
}
