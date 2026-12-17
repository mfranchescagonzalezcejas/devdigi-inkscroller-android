package dev.devdigi.inkscroller

import org.junit.Assert.fail
import org.junit.Test

class CIRealAcceptanceFailureTest {
    @Test
    fun disposableFailure() {
        fail("deliberate CI acceptance failure")
    }
}
