package dev.devdigi.inkscroller.feature.shell.presentation

import android.content.res.Configuration
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.tooling.preview.Preview
import dev.devdigi.inkscroller.core.designsystem.InkScrollerTheme
import dev.devdigi.inkscroller.core.designsystem.InkThemeMode
import dev.devdigi.inkscroller.core.navigation.InkTab

@Preview(name = "Dark compact", widthDp = 320, heightDp = 640, uiMode = Configuration.UI_MODE_NIGHT_YES)
@Preview(name = "Light compact", widthDp = 360, heightDp = 720, uiMode = Configuration.UI_MODE_NIGHT_NO)
@Preview(name = "Dark expanded", widthDp = 840, heightDp = 640, uiMode = Configuration.UI_MODE_NIGHT_YES)
@Preview(name = "Light expanded", widthDp = 840, heightDp = 640, uiMode = Configuration.UI_MODE_NIGHT_NO)
@Preview(name = "Dark 200%", widthDp = 360, heightDp = 720, fontScale = 2f, uiMode = Configuration.UI_MODE_NIGHT_YES)
@Preview(name = "Light 200%", widthDp = 360, heightDp = 720, fontScale = 2f, uiMode = Configuration.UI_MODE_NIGHT_NO)
@Preview(name = "Dark landscape", widthDp = 800, heightDp = 360, uiMode = Configuration.UI_MODE_NIGHT_YES)
@Preview(name = "Light landscape", widthDp = 800, heightDp = 360, uiMode = Configuration.UI_MODE_NIGHT_NO)
private annotation class InkShellPreview

@Composable
private fun ShellFixture(tab: InkTab) {
    InkScrollerTheme(if (isSystemInDarkTheme()) InkThemeMode.Dark else InkThemeMode.Light) {
        InkAppShell(tab, {}) { InkPlaceholderScreen(tab) }
    }
}

@InkShellPreview @Composable private fun HomeShellPreview() = ShellFixture(InkTab.Home)
@InkShellPreview @Composable private fun ExploreShellPreview() = ShellFixture(InkTab.Explore)
@InkShellPreview @Composable private fun LibraryShellPreview() = ShellFixture(InkTab.Library)
@InkShellPreview @Composable private fun ProfileShellPreview() = ShellFixture(InkTab.Profile)
