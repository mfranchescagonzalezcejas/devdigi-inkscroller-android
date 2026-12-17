package dev.devdigi.inkscroller.ci

import org.junit.Assert.assertEquals
import org.junit.Test

/** Synthetic CI acceptance fixture. Never merge this intentionally failing test. */
class CiFailureFixtureTest {
    @Test
    fun intentionalFailure() {
        assertEquals("INKSCROLLER_CI_INTENTIONAL_FAILURE", 1, 0)
    }
}
