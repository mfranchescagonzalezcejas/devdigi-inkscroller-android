package dev.devdigi.inkscroller.core.designsystem

import androidx.compose.ui.unit.dp
import dev.devdigi.inkscroller.core.designsystem.components.buttonBoundary
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

class InkButtonBoundaryTest {
    @Test
    fun primaryStageNeedsNoPermanentBoundaryInEitherTheme() {
        for (palette in listOf(DarkInkPalette, LightInkPalette)) {
            val s = palette.semantic
            assertNull(buttonBoundary(s.brandActionFill, s.stage, s.interactiveBoundary, s.functionalOutline))
        }
    }

    @Test
    fun lightPrimaryOnCardHighUsesApprovedBoundary() {
        val s = LightInkPalette.semantic
        val boundary = buttonBoundary(s.brandActionFill, s.cardHigh, s.interactiveBoundary, s.functionalOutline)
        assertNotNull(boundary)
        assertEquals(2.dp, boundary!!.width)
        assertEquals(s.interactiveBoundary, boundary.brush.let { (it as androidx.compose.ui.graphics.SolidColor).value })
    }

    @Test
    fun darkTonalCanRequestFunctionalBoundary() {
        val palette = DarkInkPalette
        val s = palette.semantic
        val boundary = buttonBoundary(palette.colorScheme.secondaryContainer, s.stage, s.interactiveBoundary, s.functionalOutline)
        assertNotNull(boundary)
        assertEquals(s.functionalOutline, (boundary!!.brush as androidx.compose.ui.graphics.SolidColor).value)
    }
}
