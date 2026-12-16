package dev.devdigi.inkscroller.core.designsystem

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import androidx.compose.ui.ExperimentalComposeUiApi
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.input.InputMode
import androidx.compose.ui.input.InputModeManager
import androidx.compose.ui.input.key.Key
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalInputModeManager
import androidx.compose.ui.test.ExperimentalTestApi
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsEnabled
import androidx.compose.ui.test.assertIsFocused
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.click
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performKeyInput
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.pressKey
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.dp
import dev.devdigi.inkscroller.core.designsystem.components.InkPrimaryButton
import dev.devdigi.inkscroller.core.designsystem.components.InkSecondaryButton
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test

class InkComponentsTest {
    @get:Rule
    val compose = createComposeRule()

    @Test
    fun actionsAndDisabledSemantics() {
        var primaryClicks = 0
        var secondaryClicks = 0
        var disabledClicks = 0
        compose.setContent {
            InkScrollerTheme(InkThemeMode.Light) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    InkPrimaryButton("Primary", { primaryClicks++ })
                    InkSecondaryButton("Secondary", { secondaryClicks++ })
                    InkPrimaryButton("Disabled primary", { disabledClicks++ }, enabled = false)
                    InkSecondaryButton("Disabled secondary", { disabledClicks++ }, enabled = false)
                }
            }
        }
        compose.onNodeWithText("Primary").assertIsEnabled().performClick()
        compose.onNodeWithText("Secondary").assertIsEnabled().performClick()
        compose.onNodeWithText("Disabled primary").assertIsNotEnabled().performTouchInput { click() }
        compose.onNodeWithText("Disabled secondary").assertIsNotEnabled().performTouchInput { click() }
        compose.runOnIdle {
            assertEquals(1, primaryClicks)
            assertEquals(1, secondaryClicks)
            assertEquals(0, disabledClicks)
        }
    }

    @OptIn(ExperimentalTestApi::class, ExperimentalComposeUiApi::class)
    @Test
    fun enabledActionReceivesKeyboardFocus() {
        val requester = FocusRequester()
        lateinit var inputModeManager: InputModeManager
        compose.setContent {
            inputModeManager = LocalInputModeManager.current
            InkScrollerTheme(InkThemeMode.Dark) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    InkPrimaryButton("Focus target", {}, Modifier.focusRequester(requester))
                    InkPrimaryButton("Disabled target", {}, enabled = false)
                    InkSecondaryButton("Next focus target", {})
                }
            }
        }
        compose.runOnIdle {
            inputModeManager.requestInputMode(InputMode.Keyboard)
            requester.requestFocus()
        }
        compose.onNodeWithText("Focus target").assertIsFocused()
            .performKeyInput { pressKey(Key.Tab) }
        compose.onNodeWithText("Next focus target").assertIsFocused()
    }

    @Test
    fun darkLargeTextReachesLastContent() = assertScrollable(InkThemeMode.Dark)

    @Test
    fun lightLargeTextReachesLastContent() = assertScrollable(InkThemeMode.Light)

    private fun assertScrollable(mode: InkThemeMode) {
        compose.setContent {
            val density = LocalDensity.current.density
            CompositionLocalProvider(LocalDensity provides Density(density, 2f)) {
                Box(Modifier.size(width = 320.dp, height = 360.dp)) {
                    DesignSystemPreview(mode)
                }
            }
        }
        compose.onNodeWithText("Unavailable").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Rating 8.7 · not communicated by color alone")
            .performScrollTo().assertIsDisplayed()
    }
}
