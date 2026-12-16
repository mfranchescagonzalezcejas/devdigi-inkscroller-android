package dev.devdigi.inkscroller.core.designsystem

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import dev.devdigi.inkscroller.core.designsystem.components.InkCard
import dev.devdigi.inkscroller.core.designsystem.components.InkPrimaryButton
import dev.devdigi.inkscroller.core.designsystem.components.InkSecondaryButton
import dev.devdigi.inkscroller.core.designsystem.components.InkSurface

@Preview(name = "Dark · narrow compact", widthDp = 320, showBackground = true)
@Composable
private fun DarkNarrowCompactPreview() = DesignSystemPreview(InkThemeMode.Dark)

@Preview(name = "Light · compact", widthDp = 360, showBackground = true)
@Composable
private fun LightCompactPreview() = DesignSystemPreview(InkThemeMode.Light)

@Preview(name = "Dark · expanded", widthDp = 840, showBackground = true)
@Composable
private fun DarkExpandedPreview() = DesignSystemPreview(InkThemeMode.Dark)

@Preview(name = "Light · expanded", widthDp = 840, showBackground = true)
@Composable
private fun LightExpandedPreview() = DesignSystemPreview(InkThemeMode.Light)

@Preview(name = "Dark · font scale 200%", widthDp = 360, fontScale = 2f, showBackground = true)
@Composable
private fun DarkLargeFontPreview() = DesignSystemPreview(InkThemeMode.Dark)

@Preview(name = "Light · font scale 200%", widthDp = 360, fontScale = 2f, showBackground = true)
@Composable
private fun LightLargeFontPreview() = DesignSystemPreview(InkThemeMode.Light)

@Preview(name = "Dark · landscape", widthDp = 800, heightDp = 360, showBackground = true)
@Composable
private fun DarkLandscapePreview() = DesignSystemPreview(InkThemeMode.Dark)

@Preview(name = "Light · landscape", widthDp = 800, heightDp = 360, showBackground = true)
@Composable
private fun LightLandscapePreview() = DesignSystemPreview(InkThemeMode.Light)

@Composable
internal fun DesignSystemPreview(mode: InkThemeMode) {
    InkScrollerTheme(mode) {
        val semantic = MaterialTheme.inkSemanticColors
        Surface(color = semantic.stage) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .verticalScroll(rememberScrollState())
                    .padding(InkSpacing.lg.dp),
                verticalArrangement = Arrangement.spacedBy(InkSpacing.md.dp),
            ) {
                Text("The Silent Frame", style = MaterialTheme.typography.displayLarge)
                Text("Artwork first", style = MaterialTheme.typography.titleLarge)
                Text(
                    "A quiet editorial frame for the work, reader progress and useful metadata.",
                    style = MaterialTheme.typography.bodyMedium,
                )
                Text("CHAPTER 12 · UPDATED TODAY", style = MaterialTheme.typography.labelMedium)

                InkSurface(
                    modifier = Modifier
                        .fillMaxWidth(),
                    color = MaterialTheme.colorScheme.primaryContainer,
                    shape = MaterialTheme.shapes.small,
                ) {
                    Text(
                        "✓ Selected chapter",
                        modifier = Modifier.padding(InkSpacing.sm.dp),
                        color = MaterialTheme.colorScheme.onPrimaryContainer,
                    )
                }

                InkSurface(
                    modifier = Modifier.fillMaxWidth(),
                    color = semantic.glass.copy(alpha = semantic.glassOpacity),
                    shape = MaterialTheme.shapes.medium,
                ) {
                    Text(
                        "Glass over Stage · readable semantic text",
                        modifier = Modifier.padding(InkSpacing.md.dp),
                        color = semantic.primaryText,
                    )
                }

                InkSurface(
                    modifier = Modifier.fillMaxWidth(),
                    color = semantic.void,
                    shape = MaterialTheme.shapes.small,
                ) {
                    Text("Void · immersive base", Modifier.padding(InkSpacing.sm.dp), color = semantic.primaryText)
                }
                InkSurface(
                    modifier = Modifier.fillMaxWidth(),
                    color = MaterialTheme.colorScheme.surface,
                    shape = MaterialTheme.shapes.small,
                ) {
                    Text("Card · content surface", Modifier.padding(InkSpacing.sm.dp), color = semantic.primaryText)
                }
                InkSurface(
                    modifier = Modifier.fillMaxWidth(),
                    color = semantic.cardHighest,
                    shape = MaterialTheme.shapes.small,
                ) {
                    Text("Card Highest · elevated selection", Modifier.padding(InkSpacing.sm.dp), color = semantic.primaryText)
                }
                InkSurface(
                    modifier = Modifier.fillMaxWidth(),
                    color = semantic.floating,
                    shape = MaterialTheme.shapes.small,
                ) {
                    Text("Floating · prominent controls", Modifier.padding(InkSpacing.sm.dp), color = semantic.primaryText)
                }

                InkCard(modifier = Modifier.fillMaxWidth()) {
                    Text("Sample title", style = MaterialTheme.typography.titleMedium)
                    Text("Local preview fixture · no DI or network", style = MaterialTheme.typography.bodySmall)
                    Text("Latest chapter · 2 days ago", style = MaterialTheme.typography.labelMedium, color = semantic.secondaryText)
                    Text("★ 8.7 · Reader rating", style = MaterialTheme.typography.labelLarge, color = semantic.scoreForeground)
                    InkSurface(
                        color = MaterialTheme.colorScheme.surface,
                        shape = RoundedCornerShape(InkDimensions.buttonRadius.dp),
                    ) {
                        Text("Keyboard focus: use Tab on buttons", Modifier.padding(InkSpacing.sm.dp))
                    }
                }

                Text("Primary action uses the accessible on-color", style = MaterialTheme.typography.labelLarge)
                InkPrimaryButton(
                    text = "Continue",
                    onClick = {},
                    modifier = Modifier.fillMaxWidth(),
                )
                InkSecondaryButton(
                    text = "Secondary action",
                    onClick = {},
                    modifier = Modifier.fillMaxWidth(),
                )
                InkPrimaryButton(
                    text = "Unavailable",
                    onClick = {},
                    enabled = false,
                    modifier = Modifier.fillMaxWidth(),
                )

                Text("Error · Retry available", color = semantic.errorForeground, style = MaterialTheme.typography.bodyMedium)
                Text("Saved · state also has a label", color = semantic.successForeground, style = MaterialTheme.typography.bodyMedium)
                Text("Rating 8.7 · not communicated by color alone", color = semantic.scoreForeground, style = MaterialTheme.typography.labelLarge)
            }
        }
    }
}
