// Enamel Optional Adapter Example — Jetpack Compose (Quiet Posture)
// Domain: Botanical Field Journal (completely independent of any specific app)
// Passes: python3 skills/enamel/scripts/audit.py skills/enamel/adapters/examples/quiet-compose.kt --mode native --strict

package example.enamel.fieldjournal

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private object FieldPalette {
    val Ground = Color(0xFFF6F7F2)
    val Card = Color(0xFFFFFFFF)
    val Ink = Color(0xFF142117)
    val InkMuted = Color(0xFF47574B)
    val Hairline = Color(0xFFD9DFD4)
    val Primary = Color(0xFF1F6F50)
    val PrimaryInk = Color(0xFFFFFFFF)
    val Blossom = Color(0xFFE05D44)
    val Clay = Color(0xFFD4A344)
}

data class SpecimenEntry(
    val id: String,
    val name: String,
    val meta: String,
    val pigment: Color,
)

@Composable
fun FieldJournalScreen(
    specimens: List<SpecimenEntry>,
    onPressLeaf: () -> Unit,
    onOpenEntry: (String) -> Unit,
) {
    // 85%+ calm paper ground. No top-bar gradient, no subtitle lecture, no neon glow.
    Scaffold(
        containerColor = FieldPalette.Ground,
        bottomBar = {
            Surface(
                color = FieldPalette.Ground,
                modifier = Modifier.fillMaxWidth()
            ) {
                Button(
                    onClick = onPressLeaf,
                    shape = RoundedCornerShape(16.dp),
                    colors = ButtonDefaults.buttonColors(
                        containerColor = FieldPalette.Primary,
                        contentColor = FieldPalette.PrimaryInk,
                    ),
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 20.dp, vertical = 14.dp)
                        .height(52.dp),
                ) {
                    Text(
                        text = "Press specimen",
                        fontSize = 15.sp,
                        fontWeight = FontWeight.SemiBold,
                    )
                }
            }
        }
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .padding(horizontal = 20.dp)
        ) {
            Spacer(Modifier.height(16.dp))
            Text(
                text = "Field notes",
                color = FieldPalette.Ink,
                fontSize = 26.sp,
                fontWeight = FontWeight.Bold,
            )
            Spacer(Modifier.height(16.dp))

            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(10.dp),
                modifier = Modifier.fillMaxSize(),
            ) {
                items(specimens, key = { it.id }) { entry ->
                    SpecimenRow(entry = entry, onClick = { onOpenEntry(entry.id) })
                }
            }
        }
    }
}

@Composable
private fun SpecimenRow(
    entry: SpecimenEntry,
    onClick: () -> Unit,
) {
    // Crisp 1dp hairline card with a small pigment dot — no heavy elevation shadows or stripes.
    Surface(
        onClick = onClick,
        color = FieldPalette.Card,
        shape = RoundedCornerShape(14.dp),
        border = BorderStroke(1.dp, FieldPalette.Hairline),
        shadowElevation = 0.dp,
        modifier = Modifier.fillMaxWidth(),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(horizontal = 16.dp, vertical = 14.dp),
        ) {
            Box(
                modifier = Modifier
                    .size(10.dp)
                    .background(entry.pigment, CircleShape)
            )
            Column(modifier = Modifier.padding(start = 14.dp)) {
                Text(
                    text = entry.name,
                    color = FieldPalette.Ink,
                    fontSize = 16.sp,
                    fontWeight = FontWeight.SemiBold,
                )
                Spacer(Modifier.height(2.dp))
                Text(
                    text = entry.meta,
                    color = FieldPalette.InkMuted,
                    fontSize = 13.sp,
                )
            }
        }
    }
}
