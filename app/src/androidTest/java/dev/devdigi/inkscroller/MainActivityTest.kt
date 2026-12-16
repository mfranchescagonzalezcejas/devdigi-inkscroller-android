package dev.devdigi.inkscroller

import android.content.Context
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsSelected
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.espresso.Espresso.pressBack
import androidx.compose.ui.test.junit4.v2.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import org.junit.Assert.assertSame
import org.koin.core.context.GlobalContext
import org.junit.Rule
import org.junit.Test

class MainActivityTest {
    @get:Rule
    val composeTestRule = createAndroidComposeRule<MainActivity>()

    @Test
    fun koinProvidesApplicationContext() {
        val application = composeTestRule.activity.applicationContext
        val injectedContext = GlobalContext.get().get<Context>()

        assertSame(application, injectedContext)
    }

    @Test
    fun allFourTabsAreReachableAndSelected() {
        for (tab in listOf("home", "explore", "library", "profile", "home")) {
            composeTestRule.onNodeWithTag("ink-tab-$tab").performClick().assertIsSelected()
            composeTestRule.onNodeWithTag("ink-screen-$tab").assertIsDisplayed()
        }
    }

    @Test
    fun tabReselectionDoesNotAddDuplicateDestination() {
        composeTestRule.onNodeWithTag("ink-tab-explore").performClick()
        composeTestRule.onNodeWithTag("ink-tab-explore").performClick().assertIsSelected()
        pressBack()
        composeTestRule.onNodeWithTag("ink-tab-home").assertIsSelected()
        composeTestRule.onNodeWithTag("ink-screen-home").assertIsDisplayed()
    }

    @Test
    fun starterTextIsVisible() {
        val starterText = composeTestRule.activity.getString(R.string.app_name)

        composeTestRule.onNodeWithText(starterText).assertIsDisplayed()
    }
}
