package dev.devdigi.inkscroller.core.designsystem

import androidx.compose.material3.ColorScheme
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class DesignSystemTokensTest {
    @Test
    fun historicalBrandAndSurfaceTokensRemainUnchanged() {
        assertEquals(Color(0xFF080F10), InkColors.void)
        assertEquals(Color(0xFF0D1516), InkColors.stage)
        assertEquals(Color(0xFF111416), InkColors.glass)
        assertEquals(Color(0xFF1A2122), InkColors.card)
        assertEquals(Color(0xFF242B2C), InkColors.cardHigh)
        assertEquals(Color(0xFF2F3637), InkColors.cardHighest)
        assertEquals(Color(0xFF333A3C), InkColors.floating)
        assertEquals(Color(0xFF181B1E), InkColors.surfaceHighest)
        assertEquals(Color(0xFFF8FBFA), InkColors.voidLight)
        assertEquals(Color(0xFFDDEBE8), InkColors.stageLight)
        assertEquals(Color(0xFFCFE0DC), InkColors.glassLight)
        assertEquals(Color(0xFFFFFFFF), InkColors.cardLight)
        assertEquals(Color(0xFFC1D7D2), InkColors.cardHighLight)
        assertEquals(Color(0xFF80D5CB), InkColors.primary)
        assertEquals(Color(0xFF4DDCC6), InkColors.secondary)
        assertEquals(Color(0xFF5EEAD4), InkColors.accent)
        assertEquals(Color(0xFF2FAFA3), InkColors.primaryLight)
        assertEquals(Color(0xFF0F766E), InkColors.primaryDeepLight)
        assertEquals(Color(0xFFFF5A6A), InkColors.danger)
        assertEquals(Color(0xFFD94A5B), InkColors.dangerLight)
        assertEquals(Color(0xFFFFC107), InkColors.scoreGold)
        assertEquals(Color(0xFFF4C95D), InkColors.editorialEmberGold)
        assertEquals(Color(0xFFC99A2E), InkColors.editorialEmberGoldLight)
        assertEquals(Color(0xFFE2E4E6), InkColors.textPrimary)
        assertEquals(Color(0xFF888D93), InkColors.textSecondary)
        assertEquals(Color(0xFF4A4F55), InkColors.outline)
        assertEquals(Color(0xFF3E4947), InkColors.outlineVariant)
        assertEquals(Color(0xFF061314), InkColors.textPrimaryLight)
        assertEquals(Color(0xFF5B6769), InkColors.textSecondaryLight)
        assertEquals(Color(0xFF7F918E), InkColors.outlineLight)
        assertEquals(Color(0xFF0F766E), InkColors.legacyGradientStart)
        assertEquals(Color(0xFF1E40AF), InkColors.legacyGradientEnd)
        assertEquals(Color(0xFF80D5CB), InkColors.brandGradientStart)
        assertEquals(Color(0xFF5DA9E9), InkColors.brandGradientEnd)
        assertEquals(0.75f, InkColors.glassOpacity)
    }

    @Test
    fun approvedActiveLightPaletteIsExactAndSourceTokensRemainHistorical() {
        assertEquals(Color(0xFFFAFAF8), InkColors.activeLightVoid)
        assertEquals(Color(0xFFF5F6F4), InkColors.activeLightStage)
        assertEquals(Color(0xFFEEF1EF), InkColors.activeLightGlass)
        assertEquals(Color(0xFFFFFFFF), InkColors.activeLightCard)
        assertEquals(Color(0xFFE8EDE9), InkColors.activeLightCardHigh)
        assertEquals(Color(0xFFDFE6E2), InkColors.activeLightCardHighest)
        assertEquals(Color(0xFFE3E9E5), InkColors.activeLightFloating)
        assertEquals(Color(0xFF102324), InkColors.activeLightPrimaryText)
        assertEquals(Color(0xFF425254), InkColors.activeLightSecondaryText)
        assertEquals(Color(0xFF279C91), InkColors.activeLightPrimaryButtonFill)
        assertEquals(Color(0xFF087366), InkColors.activeLightActionForeground)
        assertEquals(Color(0xFFC02A38), InkColors.activeLightErrorForeground)
        assertEquals(Color(0xFF995400), InkColors.activeLightRatingForeground)
        assertEquals(Color(0xFF566C69), InkColors.activeLightFunctionalOutline)
        assertEquals(Color(0xFFE5E9E6), InkColors.activeLightDisabledContainer)
        assertEquals(Color(0xFF89948F), InkColors.activeLightDisabledContent)
        assertEquals(Color(0xFF095B54), InkColors.lightActionForeground)
        assertEquals(Color(0xFF8E2336), InkColors.lightErrorForeground)
        assertEquals(Color(0xFF735000), InkColors.lightScoreForeground)
        assertEquals(Color(0xFF566C69), InkColors.lightFunctionalOutline)
        assertEquals(Color(0xFFFF8994), InkColors.darkErrorForeground)
        assertEquals(Color(0xFF899395), InkColors.darkFunctionalOutline)
        assertEquals(Color(0xFFF8FBFA), InkColors.voidLight)
        assertEquals(Color(0xFFDDEBE8), InkColors.stageLight)
        assertEquals(Color(0xFFCFE0DC), InkColors.glassLight)
        assertEquals(Color(0xFFC1D7D2), InkColors.cardHighLight)
    }

    @Test
    fun completeDarkPaletteAndSemanticMappingsRemainAtWu14fValues() {
        val colors = DarkInkPalette.colorScheme
        val semantic = DarkInkPalette.semantic
        assertEquals(InkColors.primary, colors.primary)
        assertEquals(InkColors.void, colors.onPrimary)
        assertEquals(InkColors.cardHigh, colors.primaryContainer)
        assertEquals(InkColors.textPrimary, colors.onPrimaryContainer)
        assertEquals(InkColors.lightActionForeground, colors.inversePrimary)
        assertEquals(InkColors.secondary, colors.secondary)
        assertEquals(InkColors.void, colors.onSecondary)
        assertEquals(InkColors.cardHigh, colors.secondaryContainer)
        assertEquals(InkColors.textPrimary, colors.onSecondaryContainer)
        assertEquals(InkColors.scoreGold, colors.tertiary)
        assertEquals(InkColors.void, colors.onTertiary)
        assertEquals(InkColors.cardHigh, colors.tertiaryContainer)
        assertEquals(InkColors.scoreGold, colors.onTertiaryContainer)
        assertEquals(InkColors.darkErrorForeground, colors.error)
        assertEquals(InkColors.void, colors.onError)
        assertEquals(InkColors.cardHigh, colors.errorContainer)
        assertEquals(InkColors.darkErrorForeground, colors.onErrorContainer)
        assertEquals(InkColors.stage, colors.background)
        assertEquals(InkColors.textPrimary, colors.onBackground)
        assertEquals(InkColors.card, colors.surface)
        assertEquals(InkColors.textPrimary, colors.onSurface)
        assertEquals(InkColors.glass, colors.surfaceVariant)
        assertEquals(InkColors.darkTextSecondaryAccessible, colors.onSurfaceVariant)
        assertEquals(Color.Transparent, colors.surfaceTint)
        assertEquals(InkColors.voidLight, colors.inverseSurface)
        assertEquals(InkColors.textPrimaryLight, colors.inverseOnSurface)
        assertEquals(InkColors.void, colors.scrim)
        assertEquals(InkColors.floating, colors.surfaceBright)
        assertEquals(InkColors.void, colors.surfaceDim)
        assertEquals(InkColors.darkFunctionalOutline, colors.outline)
        assertEquals(InkColors.darkFunctionalOutline, colors.outlineVariant)
        assertEquals(InkColors.void, colors.surfaceContainerLowest)
        assertEquals(InkColors.glass, colors.surfaceContainerLow)
        assertEquals(InkColors.card, colors.surfaceContainer)
        assertEquals(InkColors.cardHigh, colors.surfaceContainerHigh)
        assertEquals(InkColors.cardHighest, colors.surfaceContainerHighest)

        assertEquals(InkColors.void, semantic.void)
        assertEquals(InkColors.stage, semantic.stage)
        assertEquals(InkColors.glass, semantic.glass)
        assertEquals(InkColors.cardHigh, semantic.cardHigh)
        assertEquals(InkColors.cardHighest, semantic.cardHighest)
        assertEquals(InkColors.floating, semantic.floating)
        assertEquals(InkColors.surfaceHighest, semantic.surfaceHighest)
        assertEquals(InkColors.accent, semantic.accent)
        assertEquals(InkColors.outlineVariant, semantic.decorativeOutlineVariant)
        assertEquals(InkColors.outline, semantic.decorativeMutedOutline)
        assertEquals(InkColors.textPrimary, semantic.primaryText)
        assertEquals(InkColors.darkTextSecondaryAccessible, semantic.secondaryText)
        assertEquals(InkColors.primary, semantic.primaryActionForeground)
        assertEquals(InkColors.primary, semantic.brandActionFill)
        assertEquals(InkColors.void, semantic.brandActionContent)
        assertEquals(InkColors.void, semantic.brandActionPressedContent)
        assertEquals(InkColors.void, semantic.brandActionPressedContent)
        assertEquals(InkColors.secondary, semantic.secondaryActionForeground)
        assertEquals(InkColors.secondary, semantic.secondaryBrandFill)
        assertEquals(InkColors.void, semantic.secondaryBrandContent)
        assertEquals(InkColors.darkErrorForeground, semantic.errorForeground)
        assertEquals(InkColors.void, semantic.errorFillContent)
        assertEquals(InkColors.danger, semantic.errorBrandFill)
        assertEquals(InkColors.void, semantic.errorBrandContent)
        assertEquals(InkColors.scoreGold, semantic.scoreGoldFill)
        assertEquals(InkColors.scoreGold, semantic.scoreForeground)
        assertEquals(InkColors.void, semantic.scoreFillContent)
        assertEquals(InkColors.editorialEmberGold, semantic.editorialGoldFill)
        assertEquals(InkColors.editorialEmberGold, semantic.editorialGoldForeground)
        assertEquals(InkColors.void, semantic.editorialGoldFillContent)
        assertEquals(InkColors.darkFunctionalOutline, semantic.functionalOutline)
        assertEquals(InkColors.darkFunctionalOutline, semantic.focusIndicator)
        assertEquals(InkColors.primary, semantic.successForeground)
        assertEquals(colors.onSurface.copy(alpha = 0.12f), semantic.disabledContainer)
        assertEquals(colors.onSurface.copy(alpha = 0.38f), semantic.disabledContent)
        assertEquals(Color.Transparent, semantic.interactiveBoundary)
    }

    @Test
    fun approvedFunctionalForegroundTokensAreExactAndSeparateFromBrandFills() {
        assertEquals(Color(0xFFE2E4E6), DarkInkPalette.semantic.primaryText)
        assertEquals(Color(0xFFB0B7BD), DarkInkPalette.semantic.secondaryText)
        assertEquals(Color(0xFF80D5CB), DarkInkPalette.semantic.primaryActionForeground)
        assertEquals(Color(0xFFFF8994), DarkInkPalette.semantic.errorForeground)
        assertEquals(Color(0xFF899395), DarkInkPalette.semantic.functionalOutline)
        assertEquals(Color(0xFFFFC107), DarkInkPalette.semantic.scoreGoldFill)
        assertEquals(Color(0xFFF4C95D), DarkInkPalette.semantic.editorialGoldFill)

        assertEquals(Color(0xFF102324), LightInkPalette.semantic.primaryText)
        assertEquals(Color(0xFF425254), LightInkPalette.semantic.secondaryText)
        assertEquals(Color(0xFF087366), LightInkPalette.semantic.primaryActionForeground)
        assertEquals(Color(0xFF279C91), LightInkPalette.semantic.brandActionFill)
        assertEquals(Color(0xFF102324), LightInkPalette.semantic.brandActionContent)
        assertEquals(Color(0xFF061314), LightInkPalette.semantic.brandActionPressedContent)
        assertEquals(Color(0xFF061314), LightInkPalette.semantic.brandActionPressedContent)
        assertEquals(Color(0xFFC02A38), LightInkPalette.semantic.errorForeground)
        assertEquals(Color(0xFFC02A38), LightInkPalette.semantic.errorBrandFill)
        assertEquals(Color.White, LightInkPalette.semantic.errorBrandContent)
        assertEquals(Color(0xFF995400), LightInkPalette.semantic.scoreForeground)
        assertEquals(Color(0xFF566C69), LightInkPalette.semantic.functionalOutline)
        assertEquals(Color(0xFF4DDCC6), LightInkPalette.semantic.secondaryBrandFill)
        assertEquals(Color(0xFF087366), LightInkPalette.semantic.successForeground)
        assertEquals(Color(0xFF087366), LightInkPalette.semantic.accent)
        assertEquals(Color.White, LightInkPalette.semantic.errorFillContent)
        assertEquals(Color.White, LightInkPalette.semantic.errorBrandContent)
        assertEquals(Color(0xFF102324), LightInkPalette.semantic.scoreFillContent)
        assertEquals(Color(0xFF102324), LightInkPalette.semantic.editorialGoldFillContent)
        assertEquals(Color(0xFF102324), LightInkPalette.semantic.secondaryBrandContent)
        assertEquals(Color(0xFF061314), LightInkPalette.semantic.brandActionPressedContent)
        assertEquals(Color(0xFFE5E9E6), LightInkPalette.semantic.disabledContainer)
        assertEquals(Color(0xFF89948F), LightInkPalette.semantic.disabledContent)
        assertEquals(Color(0xFF102324), LightInkPalette.semantic.interactiveBoundary)
        assertEquals(InkColors.activeLightVoid, LightInkPalette.semantic.void)
        assertEquals(InkColors.activeLightStage, LightInkPalette.semantic.stage)
        assertEquals(InkColors.activeLightGlass, LightInkPalette.semantic.glass)
        assertEquals(InkColors.activeLightCardHigh, LightInkPalette.semantic.cardHigh)
        assertEquals(InkColors.activeLightCardHighest, LightInkPalette.semantic.cardHighest)
        assertEquals(InkColors.activeLightFloating, LightInkPalette.semantic.floating)
        assertEquals(InkColors.activeLightCardHighest, LightInkPalette.semantic.surfaceHighest)
        assertEquals(InkColors.activeLightVoid, LightInkPalette.semantic.void)
        assertEquals(InkColors.activeLightPrimaryText, LightInkPalette.semantic.primaryText)
        assertEquals(InkColors.activeLightSecondaryText, LightInkPalette.semantic.secondaryText)
    }

    @Test
    fun materialColorSchemeMapsEveryUsedForegroundAndContainerPair() {
        assertSchemeMappings(DarkInkPalette.colorScheme, dark = true)
        assertSchemeMappings(LightInkPalette.colorScheme, dark = false)
        assertEquals(Color.Transparent, DarkInkPalette.colorScheme.surfaceTint)
        assertEquals(Color.Transparent, LightInkPalette.colorScheme.surfaceTint)
    }

    @Test
    fun allFifteenMaterialTypographyRolesUseTheLocalFamilyAndReadableScale() {
        val styles = listOf(
            InkTypography.displayLarge,
            InkTypography.displayMedium,
            InkTypography.displaySmall,
            InkTypography.headlineLarge,
            InkTypography.headlineMedium,
            InkTypography.headlineSmall,
            InkTypography.titleLarge,
            InkTypography.titleMedium,
            InkTypography.titleSmall,
            InkTypography.bodyLarge,
            InkTypography.bodyMedium,
            InkTypography.bodySmall,
            InkTypography.labelLarge,
            InkTypography.labelMedium,
            InkTypography.labelSmall,
        )
        assertEquals(15, styles.size)
        styles.forEach { assertEquals(InkFontFamily, it.fontFamily) }
        listOf(
            InkTypography.displayLarge to 32f,
            InkTypography.displayMedium to 28f,
            InkTypography.displaySmall to 24f,
            InkTypography.headlineLarge to 28f,
            InkTypography.headlineMedium to 24f,
            InkTypography.headlineSmall to 20f,
            InkTypography.titleLarge to 22f,
            InkTypography.titleMedium to 18f,
            InkTypography.titleSmall to 16f,
            InkTypography.bodyLarge to 16f,
            InkTypography.bodyMedium to 14f,
            InkTypography.bodySmall to 13f,
            InkTypography.labelLarge to 14f,
            InkTypography.labelMedium to 12f,
            InkTypography.labelSmall to 11f,
        ).forEach { (style, size) -> assertEquals(size, style.fontSize.value) }
        assertEquals(32f, InkTypography.displayLarge.fontSize.value)
        assertEquals(FontWeight.Bold, InkTypography.displayLarge.fontWeight)
        assertEquals(38.4f, InkTypography.displayLarge.lineHeight.value, 0.01f)
        assertEquals(22f, InkTypography.titleLarge.fontSize.value)
        assertEquals(FontWeight.Bold, InkTypography.titleLarge.fontWeight)
        assertEquals(28.6f, InkTypography.titleLarge.lineHeight.value, 0.01f)
        assertEquals(18f, InkTypography.titleMedium.fontSize.value)
        assertEquals(FontWeight.SemiBold, InkTypography.titleMedium.fontWeight)
        assertEquals(14f, InkTypography.bodyMedium.fontSize.value)
        assertEquals(FontWeight.Normal, InkTypography.bodyMedium.fontWeight)
        assertEquals(21f, InkTypography.bodyMedium.lineHeight.value)
        assertEquals(16f, InkTypography.bodyLarge.fontSize.value)
        assertEquals(13f, InkTypography.bodySmall.fontSize.value)
        assertEquals(14f, InkTypography.labelLarge.fontSize.value)
        assertEquals(FontWeight.SemiBold, InkTypography.labelLarge.fontWeight)
        assertEquals(12f, InkTypography.labelMedium.fontSize.value)
        assertEquals(11f, InkTypography.labelSmall.fontSize.value)
        assertEquals(10f, InkTextStyles.compactLabel.fontSize.value)
        listOf(
            InkTypography.displayLarge to 38.4f,
            InkTypography.displayMedium to 33.6f,
            InkTypography.displaySmall to 30f,
            InkTypography.headlineLarge to 35f,
            InkTypography.headlineMedium to 31.2f,
            InkTypography.headlineSmall to 26f,
            InkTypography.titleLarge to 28.6f,
            InkTypography.titleMedium to 25.2f,
            InkTypography.titleSmall to 22.4f,
            InkTypography.bodyLarge to 24f,
            InkTypography.bodyMedium to 21f,
            InkTypography.bodySmall to 19.5f,
            InkTypography.labelLarge to 19.6f,
            InkTypography.labelMedium to 16.8f,
            InkTypography.labelSmall to 15.4f,
        ).forEach { (style, lineHeight) ->
            assertEquals(lineHeight, style.lineHeight.value, 0.01f)
        }
    }

    @Test
    fun primaryAndSecondaryTextMeetMinimumOnEveryOpaqueSurface() {
        DarkInkPalette.surfaceSet().forEach { background ->
            assertContrastAtLeast(DarkInkPalette.semantic.primaryText, background, 4.5)
            assertContrastAtLeast(DarkInkPalette.semantic.primaryText, background, 7.0)
            assertContrastAtLeast(DarkInkPalette.semantic.secondaryText, background, 4.5)
            assertContrastAtLeast(DarkInkPalette.semantic.secondaryText, background, 5.5)
        }
        LightInkPalette.surfaceSet().forEach { background ->
            assertContrastAtLeast(LightInkPalette.semantic.primaryText, background, 4.5)
            assertContrastAtLeast(LightInkPalette.semantic.primaryText, background, 7.0)
            assertContrastAtLeast(LightInkPalette.semantic.secondaryText, background, 4.5)
        }
    }

    @Test
    fun actionErrorGoldAndOutlineForegroundsMeetTheirIntendedSurfaceThresholds() {
        val dark = DarkInkPalette.semantic
        val light = LightInkPalette.semantic
        DarkInkPalette.surfaceSet().forEach { background ->
            assertContrastAtLeast(dark.primaryActionForeground, background, 4.5)
            assertContrastAtLeast(dark.secondaryActionForeground, background, 4.5)
            assertContrastAtLeast(dark.errorForeground, background, 4.5)
            assertContrastAtLeast(dark.successForeground, background, 4.5)
            assertContrastAtLeast(dark.scoreForeground, background, 4.5)
            assertContrastAtLeast(dark.editorialGoldForeground, background, 4.5)
            assertContrastAtLeast(dark.accent, background, 4.5)
            assertContrastAtLeast(dark.functionalOutline, background, 3.0)
        }
        LightInkPalette.surfaceSet().forEach { background ->
            assertContrastAtLeast(light.primaryActionForeground, background, 4.5)
            assertContrastAtLeast(light.secondaryActionForeground, background, 4.5)
            assertContrastAtLeast(light.errorForeground, background, 4.5)
            assertContrastAtLeast(light.successForeground, background, 4.5)
            assertContrastAtLeast(light.scoreForeground, background, 4.5)
            assertContrastAtLeast(light.editorialGoldForeground, background, 4.5)
            assertContrastAtLeast(light.accent, background, 4.5)
            assertContrastAtLeast(light.functionalOutline, background, 3.0)
        }
    }

    @Test
    fun approvedLightPrimaryFillUsesSharedAccessibleBoundaryWhereNeeded() {
        val fill = LightInkPalette.semantic.brandActionFill
        val boundary = LightInkPalette.semantic.interactiveBoundary
        val surfaces = LightInkPalette.surfaceSet()
        assertContrastAtLeast(fill, LightInkPalette.semantic.void, 3.0)
        assertContrastAtLeast(fill, LightInkPalette.semantic.stage, 3.0)
        assertContrastAtLeast(fill, LightInkPalette.colorScheme.surface, 3.0)
        assertBelowContrast(fill, LightInkPalette.semantic.glass, 3.0)
        assertBelowContrast(fill, LightInkPalette.semantic.cardHigh, 3.0)
        assertBelowContrast(fill, LightInkPalette.semantic.cardHighest, 3.0)
        assertBelowContrast(fill, LightInkPalette.semantic.floating, 3.0)
        assertBelowContrast(LightInkPalette.semantic.focusIndicator, fill, 3.0)
        surfaces.forEach { assertContrastAtLeast(boundary, it, 3.0) }
        assertContrastAtLeast(boundary, fill, 3.0)
        assertContrastAtLeast(boundary, LightInkPalette.colorScheme.secondaryContainer, 3.0)
        assertContrastAtLeast(boundary, LightInkPalette.colorScheme.primaryContainer, 3.0)
        assertContrastAtLeast(boundary, LightInkPalette.semantic.disabledContainer, 3.0)
        assertContrastAtLeast(LightInkPalette.semantic.brandActionContent, fill, 4.5)

        DarkInkPalette.surfaceSet().forEach {
            assertContrastAtLeast(DarkInkPalette.semantic.brandActionFill, it, 3.0)
        }
        assertEquals(Color.Transparent, DarkInkPalette.semantic.interactiveBoundary)
        // WU1.4F Dark tonal preview remains immutable; this is a preview-only known boundary exception.
        assertBelowContrast(DarkInkPalette.colorScheme.secondaryContainer, DarkInkPalette.semantic.stage, 3.0)
        // This accepted WU1.4F preview exception is retained for Dark immutability.
        assertBelowContrast(DarkInkPalette.colorScheme.secondaryContainer, DarkInkPalette.semantic.stage, 3.0)
    }

    @Test
    fun standardActionAndContainerOnColorsMeetContrast() {
        listOf(DarkInkPalette.colorScheme, LightInkPalette.colorScheme).forEach { scheme ->
            listOf(
                scheme.primary to scheme.onPrimary,
                scheme.primaryContainer to scheme.onPrimaryContainer,
                scheme.secondary to scheme.onSecondary,
                scheme.secondaryContainer to scheme.onSecondaryContainer,
                scheme.tertiary to scheme.onTertiary,
                scheme.tertiaryContainer to scheme.onTertiaryContainer,
                scheme.error to scheme.onError,
                scheme.errorContainer to scheme.onErrorContainer,
            ).forEach { (container, foreground) ->
                assertContrastAtLeast(foreground, container, 4.5)
            }
        }
        assertContrastAtLeast(DarkInkPalette.semantic.brandActionContent, DarkInkPalette.semantic.brandActionFill, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.brandActionContent, LightInkPalette.semantic.brandActionFill, 4.5)
        assertBelowContrast(
            LightInkPalette.semantic.brandActionContent,
            compositeOver(LightInkPalette.semantic.brandActionContent, LightInkPalette.semantic.brandActionFill, 0.12f),
            4.5,
        )
        assertContrastAtLeast(
            LightInkPalette.semantic.brandActionPressedContent,
            compositeOver(LightInkPalette.semantic.brandActionContent, LightInkPalette.semantic.brandActionFill, 0.12f),
            4.5,
        )
        assertContrastAtLeast(LightInkPalette.semantic.secondaryBrandContent, LightInkPalette.semantic.secondaryBrandFill, 4.5)
        assertContrastAtLeast(DarkInkPalette.semantic.errorBrandContent, DarkInkPalette.semantic.errorBrandFill, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.errorBrandContent, LightInkPalette.semantic.errorBrandFill, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.scoreFillContent, LightInkPalette.semantic.scoreGoldFill, 4.5)
        assertContrastAtLeast(DarkInkPalette.semantic.editorialGoldFillContent, DarkInkPalette.semantic.editorialGoldFill, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.editorialGoldFillContent, LightInkPalette.semantic.editorialGoldFill, 4.5)
    }

    @Test
    fun functionalForegroundsAreNotReusedAsContentOnTheirOwnBrandFills() {
        assertBelowContrast(DarkInkPalette.semantic.primaryActionForeground, DarkInkPalette.semantic.brandActionFill, 4.5)
        assertContrastAtLeast(DarkInkPalette.semantic.brandActionContent, DarkInkPalette.semantic.brandActionFill, 4.5)
        assertBelowContrast(LightInkPalette.semantic.primaryActionForeground, LightInkPalette.semantic.brandActionFill, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.brandActionContent, LightInkPalette.semantic.brandActionFill, 4.5)
        assertBelowContrast(LightInkPalette.semantic.scoreForeground, LightInkPalette.semantic.scoreGoldFill, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.scoreFillContent, LightInkPalette.semantic.scoreGoldFill, 4.5)
        assertBelowContrast(LightInkPalette.semantic.editorialGoldForeground, LightInkPalette.semantic.editorialGoldFill, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.editorialGoldFillContent, LightInkPalette.semantic.editorialGoldFill, 4.5)
        assertBelowContrast(LightInkPalette.semantic.errorForeground, LightInkPalette.semantic.errorBrandFill, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.errorBrandContent, LightInkPalette.semantic.errorBrandFill, 4.5)
        assertBelowContrast(Color.White, InkColors.dangerLight, 4.5)
        assertBelowContrast(InkColors.activeLightPrimaryText, InkColors.dangerLight, 4.5)
        assertBelowContrast(DarkInkPalette.semantic.scoreForeground, DarkInkPalette.semantic.scoreGoldFill, 4.5)
        assertContrastAtLeast(DarkInkPalette.semantic.scoreFillContent, DarkInkPalette.semantic.scoreGoldFill, 4.5)
        assertBelowContrast(DarkInkPalette.semantic.editorialGoldForeground, DarkInkPalette.semantic.editorialGoldFill, 4.5)
        assertContrastAtLeast(DarkInkPalette.semantic.editorialGoldFillContent, DarkInkPalette.semantic.editorialGoldFill, 4.5)
        assertBelowContrast(DarkInkPalette.semantic.errorForeground, DarkInkPalette.semantic.errorBrandFill, 4.5)
        assertContrastAtLeast(DarkInkPalette.semantic.errorBrandContent, DarkInkPalette.semantic.errorBrandFill, 4.5)
    }

    @Test
    fun glassSelectedAndStateLayerCompositesRetainContrast() {
        val darkGlass = compositeOver(
            DarkInkPalette.semantic.glass,
            DarkInkPalette.semantic.stage,
            DarkInkPalette.semantic.glassOpacity,
        )
        assertContrastAtLeast(DarkInkPalette.semantic.primaryText, darkGlass, 7.0)
        assertContrastAtLeast(DarkInkPalette.semantic.secondaryText, darkGlass, 4.5)
        assertContrastAtLeast(DarkInkPalette.semantic.functionalOutline, darkGlass, 3.0)

        val lightGlass = compositeOver(
            LightInkPalette.semantic.glass,
            LightInkPalette.semantic.stage,
            LightInkPalette.semantic.glassOpacity,
        )
        assertContrastAtLeast(LightInkPalette.semantic.primaryText, lightGlass, 7.0)
        assertContrastAtLeast(LightInkPalette.semantic.secondaryText, lightGlass, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.functionalOutline, lightGlass, 3.0)

        val darkSelected = compositeOver(DarkInkPalette.semantic.brandActionFill, InkColors.cardHigh, 0.16f)
        assertContrastAtLeast(DarkInkPalette.semantic.primaryText, darkSelected, 4.5)
        assertContrastAtLeast(DarkInkPalette.semantic.primaryText, darkSelected, 7.0)
        assertContrastAtLeast(DarkInkPalette.semantic.secondaryText, darkSelected, 4.5)
        assertContrastAtLeast(DarkInkPalette.semantic.primaryActionForeground, darkSelected, 4.5)
        assertContrastAtLeast(DarkInkPalette.semantic.functionalOutline, darkSelected, 3.0)
        val lightSelected = compositeOver(LightInkPalette.semantic.brandActionFill, LightInkPalette.semantic.cardHigh, 0.16f)
        assertContrastAtLeast(LightInkPalette.semantic.primaryText, lightSelected, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.primaryText, lightSelected, 7.0)
        assertContrastAtLeast(LightInkPalette.semantic.secondaryText, lightSelected, 4.5)
        assertBelowContrast(LightInkPalette.semantic.primaryActionForeground, lightSelected, 4.5)
        assertBelowContrast(LightInkPalette.semantic.successForeground, lightSelected, 4.5)
        assertBelowContrast(LightInkPalette.semantic.errorForeground, lightSelected, 4.5)
        assertBelowContrast(LightInkPalette.semantic.scoreForeground, lightSelected, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.editorialGoldForeground, lightSelected, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.functionalOutline, lightSelected, 3.0)

        // On alpha-tinted selection, use the selected state's on-color for every text role.
        assertContrastAtLeast(LightInkPalette.colorScheme.onPrimaryContainer, lightSelected, 4.5)

        val darkButtonState = compositeOver(DarkInkPalette.semantic.brandActionContent, DarkInkPalette.semantic.brandActionFill, 0.12f)
        assertContrastAtLeast(DarkInkPalette.semantic.brandActionContent, darkButtonState, 4.5)
        val lightButtonState = compositeOver(LightInkPalette.semantic.brandActionContent, LightInkPalette.semantic.brandActionFill, 0.12f)
        assertBelowContrast(LightInkPalette.semantic.brandActionContent, lightButtonState, 4.5)
        assertContrastAtLeast(LightInkPalette.semantic.brandActionPressedContent, lightButtonState, 4.5)
        val lightSecondaryButtonState = compositeOver(LightInkPalette.semantic.secondaryBrandContent, LightInkPalette.semantic.secondaryBrandFill, 0.12f)
        assertContrastAtLeast(LightInkPalette.semantic.secondaryBrandContent, lightSecondaryButtonState, 4.5)
        val darkErrorButtonState = compositeOver(DarkInkPalette.semantic.errorBrandContent, DarkInkPalette.semantic.errorBrandFill, 0.12f)
        assertContrastAtLeast(DarkInkPalette.semantic.errorBrandContent, darkErrorButtonState, 4.5)
        val lightErrorButtonState = compositeOver(LightInkPalette.semantic.errorBrandContent, LightInkPalette.semantic.errorBrandFill, 0.12f)
        assertContrastAtLeast(LightInkPalette.semantic.errorBrandContent, lightErrorButtonState, 4.5)
    }

    @Test
    fun semanticOutlineAndSurfaceRolesAreExplicitlyMapped() {
        listOf(DarkInkPalette.colorScheme, LightInkPalette.colorScheme).forEach { scheme ->
            val palette = if (scheme == DarkInkPalette.colorScheme) DarkInkPalette else LightInkPalette
            palette.surfaceSet().forEach { background ->
                assertContrastAtLeast(scheme.onSurface, background, 4.5)
                assertContrastAtLeast(scheme.onSurfaceVariant, background, 4.5)
                assertContrastAtLeast(scheme.outline, background, 3.0)
                assertContrastAtLeast(scheme.outlineVariant, background, 3.0)
            }
            listOf(
                scheme.surfaceContainerLowest,
                scheme.surfaceContainerLow,
                scheme.surfaceContainer,
                scheme.surfaceContainerHigh,
                scheme.surfaceContainerHighest,
            ).forEach { assertContrastAtLeast(scheme.onSurface, it, 4.5) }
        }
        assertContrastAtLeast(DarkInkPalette.colorScheme.inverseOnSurface, DarkInkPalette.colorScheme.inverseSurface, 4.5)
        assertContrastAtLeast(DarkInkPalette.colorScheme.inversePrimary, DarkInkPalette.colorScheme.inverseSurface, 4.5)
        assertContrastAtLeast(LightInkPalette.colorScheme.inverseOnSurface, LightInkPalette.colorScheme.inverseSurface, 4.5)
        assertContrastAtLeast(LightInkPalette.colorScheme.inversePrimary, LightInkPalette.colorScheme.inverseSurface, 4.5)
    }

    @Test
    fun spacingAndMinimumTouchTargetRemainAccessible() {
        assertEquals(listOf(4f, 8f, 12f, 16f, 24f, 32f, 48f), listOf(
            InkSpacing.xs, InkSpacing.sm, InkSpacing.md, InkSpacing.lg,
            InkSpacing.xl, InkSpacing.xxl, InkSpacing.xxxl,
        ))
        assertEquals(40f, InkSpacing.editorial)
        assertTrue(InkDimensions.minimumTouchTarget >= 48f)
        assertEquals(48f, InkDimensions.minimumTouchTarget)
    }

    private fun assertSchemeMappings(scheme: ColorScheme, dark: Boolean) {
        val palette = if (dark) DarkInkPalette else LightInkPalette
        val semantic = palette.semantic
        assertEquals(semantic.primaryText, scheme.onSurface)
        assertEquals(semantic.secondaryText, scheme.onSurfaceVariant)
        assertEquals(semantic.functionalOutline, scheme.outline)
        assertEquals(semantic.focusIndicator, scheme.outlineVariant)
        assertEquals(semantic.errorForeground, scheme.error)
        assertEquals(semantic.errorFillContent, scheme.onError)
        assertEquals(semantic.primaryActionForeground, scheme.primary)
        assertEquals(semantic.secondaryActionForeground, scheme.secondary)
        assertEquals(if (dark) InkColors.scoreGold else InkColors.activeLightRatingForeground, scheme.tertiary)
        assertEquals(if (dark) InkColors.card else InkColors.cardLight, scheme.surface)
        assertEquals(semantic.glass, scheme.surfaceVariant)
        assertEquals(semantic.glass, scheme.surfaceContainerLow)
        assertEquals(if (dark) semantic.floating else InkColors.cardLight, scheme.surfaceBright)
        assertEquals(if (dark) semantic.void else semantic.stage, scheme.surfaceDim)
        assertEquals(semantic.cardHigh, scheme.surfaceContainerHigh)
        assertEquals(semantic.cardHighest, scheme.surfaceContainerHighest)
        assertEquals(semantic.functionalOutline, scheme.outlineVariant)
        assertEquals(semantic.primaryText, scheme.onPrimaryContainer)
        assertEquals(semantic.primaryText, scheme.onSecondaryContainer)
        assertEquals(if (dark) InkColors.scoreGold else InkColors.activeLightRatingForeground, scheme.onTertiaryContainer)
        assertEquals(semantic.errorForeground, scheme.onErrorContainer)
        if (dark) {
            assertEquals(InkColors.void, scheme.onPrimary)
            assertEquals(InkColors.void, scheme.onSecondary)
            assertEquals(InkColors.void, scheme.onTertiary)
            assertEquals(InkColors.void, scheme.onError)
            assertEquals(InkColors.voidLight, scheme.inverseSurface)
            assertEquals(InkColors.textPrimaryLight, scheme.inverseOnSurface)
            assertEquals(InkColors.lightActionForeground, scheme.inversePrimary)
        } else {
            assertEquals(Color.White, scheme.onPrimary)
            assertEquals(Color.White, scheme.onSecondary)
            assertEquals(Color.White, scheme.onTertiary)
            assertEquals(Color.White, scheme.onError)
            assertEquals(InkColors.card, scheme.inverseSurface)
            assertEquals(InkColors.textPrimary, scheme.inverseOnSurface)
            assertEquals(InkColors.primary, scheme.inversePrimary)
        }
        assertEquals(semantic.stage, scheme.background)
        assertEquals(semantic.primaryText, scheme.onBackground)
        assertEquals(semantic.void, scheme.surfaceContainerLowest)
        assertEquals(semantic.stage, scheme.background)
        assertEquals(if (dark) InkColors.card else InkColors.cardLight, scheme.surfaceContainer)
        assertEquals(semantic.cardHigh, scheme.primaryContainer)
        assertEquals(semantic.cardHigh, scheme.secondaryContainer)
        assertEquals(semantic.cardHigh, scheme.tertiaryContainer)
        assertEquals(semantic.cardHigh, scheme.errorContainer)
    }

    private fun InkPalette.surfaceSet(): List<Color> = listOf(
        semantic.void,
        semantic.stage,
        semantic.glass,
        colorScheme.surface,
        semantic.cardHigh,
        semantic.cardHighest,
        semantic.floating,
        semantic.surfaceHighest,
    ).distinct()

    private fun assertContrastAtLeast(foreground: Color, background: Color, threshold: Double) {
        val ratio = contrast(foreground, background)
        assertTrue("Expected $threshold:1, measured $ratio:1 for $foreground on $background", ratio >= threshold)
    }

    private fun assertBelowContrast(foreground: Color, background: Color, threshold: Double) {
        val ratio = contrast(foreground, background)
        assertTrue("Expected this unsupported pairing to remain below $threshold:1, measured $ratio:1", ratio < threshold)
    }

    private fun contrast(foreground: Color, background: Color): Double {
        val first = luminance(foreground)
        val second = luminance(background)
        return (maxOf(first, second) + 0.05) / (minOf(first, second) + 0.05)
    }

    private fun luminance(color: Color): Double {
        fun linear(channel: Float): Double =
            if (channel <= 0.04045f) channel / 12.92 else Math.pow(((channel + 0.055f) / 1.055f).toDouble(), 2.4)
        return 0.2126 * linear(color.red) + 0.7152 * linear(color.green) + 0.0722 * linear(color.blue)
    }

    private fun compositeOver(foreground: Color, background: Color, alpha: Float): Color = Color(
        red = foreground.red * alpha + background.red * (1f - alpha),
        green = foreground.green * alpha + background.green * (1f - alpha),
        blue = foreground.blue * alpha + background.blue * (1f - alpha),
        alpha = 1f,
    )
}
