package dev.devdigi.inkscroller.feature.shell.presentation

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import dev.devdigi.inkscroller.R
import dev.devdigi.inkscroller.core.designsystem.InkSpacing
import dev.devdigi.inkscroller.core.designsystem.components.InkCard
import dev.devdigi.inkscroller.core.designsystem.inkSemanticColors
import dev.devdigi.inkscroller.core.navigation.InkTab

/** Deliberately non-functional content for WU1.5. No fake catalogue or session. */
@Composable
internal fun InkPlaceholderScreen(tab: InkTab) {
    Column(
        Modifier.fillMaxSize().testTag("ink-screen-${tab.key}")
            .verticalScroll(rememberScrollState()).padding(InkSpacing.lg.dp),
        verticalArrangement = Arrangement.spacedBy(InkSpacing.lg.dp),
    ) {
        Text(stringResource(tab.label), Modifier.semantics { heading() },
            style = MaterialTheme.typography.headlineLarge, color = MaterialTheme.inkSemanticColors.primaryText)
        InkCard(Modifier.fillMaxWidth()) {
            Text(stringResource(R.string.shell_placeholder), color = MaterialTheme.inkSemanticColors.secondaryText)
        }
    }
}
