package dev.devdigi.inkscroller.core.designsystem

import android.content.res.Configuration
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import dev.devdigi.inkscroller.core.designsystem.components.InkCard
import dev.devdigi.inkscroller.core.designsystem.components.InkPrimaryButton
import dev.devdigi.inkscroller.core.designsystem.components.InkSecondaryButton
import dev.devdigi.inkscroller.core.designsystem.components.InkSurface

@Preview(name = "Dark compact", widthDp = 360, uiMode = Configuration.UI_MODE_NIGHT_YES)
@Preview(name = "Light compact", widthDp = 360, uiMode = Configuration.UI_MODE_NIGHT_NO)
@Preview(name = "Dark expanded", widthDp = 840, uiMode = Configuration.UI_MODE_NIGHT_YES)
@Preview(name = "Light expanded", widthDp = 840, uiMode = Configuration.UI_MODE_NIGHT_NO)
@Preview(name = "Dark 200%", widthDp = 360, fontScale = 2f, uiMode = Configuration.UI_MODE_NIGHT_YES)
@Preview(name = "Light 200%", widthDp = 360, fontScale = 2f, uiMode = Configuration.UI_MODE_NIGHT_NO)
private annotation class InkComponentPreview

@Composable
private fun ComponentFixture(content: @Composable () -> Unit) {
    val mode = if (isSystemInDarkTheme()) InkThemeMode.Dark else InkThemeMode.Light
    InkScrollerTheme(mode) {
        InkSurface(color = MaterialTheme.inkSemanticColors.stage) {
            Column(
                modifier = Modifier.fillMaxWidth().padding(InkSpacing.lg.dp),
                verticalArrangement = Arrangement.spacedBy(InkSpacing.md.dp),
            ) { content() }
        }
    }
}

@InkComponentPreview
@Composable
private fun PrimaryButtonPreview() = ComponentFixture {
    InkPrimaryButton("Continue", {}, Modifier.fillMaxWidth())
    InkPrimaryButton("Unavailable", {}, Modifier.fillMaxWidth(), enabled = false)
    InkCard(modifier = Modifier.fillMaxWidth()) {
        InkPrimaryButton(
            text = "Continue on Card High",
            onClick = {},
            modifier = Modifier.fillMaxWidth(),
            surroundingColor = MaterialTheme.inkSemanticColors.cardHigh,
        )
    }
}

@InkComponentPreview
@Composable
private fun SecondaryButtonPreview() = ComponentFixture {
    InkSecondaryButton("Secondary action", {}, Modifier.fillMaxWidth())
    InkSecondaryButton("Unavailable", {}, Modifier.fillMaxWidth(), enabled = false)
    InkSecondaryButton("Explicit boundary", {}, Modifier.fillMaxWidth(), requireVisibleBoundary = true)
}

@InkComponentPreview
@Composable
private fun CardPreview() = ComponentFixture {
    InkCard(modifier = Modifier.fillMaxWidth()) {
        Text("Sample title", style = MaterialTheme.typography.titleMedium)
        Text("Latest chapter · 2 days ago", color = MaterialTheme.inkSemanticColors.secondaryText)
    }
}

@InkComponentPreview
@Composable
private fun SurfacePreview() = ComponentFixture {
    InkSurface(modifier = Modifier.fillMaxWidth()) {
        Text("Card · content surface", Modifier.padding(InkSpacing.md.dp))
    }
    InkSurface(modifier = Modifier.fillMaxWidth(), color = MaterialTheme.inkSemanticColors.floating) {
        Text("Floating · controls", Modifier.padding(InkSpacing.md.dp))
    }
}
