// Enamel Utility Mode — Reference Jetpack Compose Screen
// Quiet ivory canvas, crisp white cards with 1dp hairline border,
// one steady primary (Oxford Navy), one earned accent (Amber), zero subtitles.
package com.example.enamel

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp

data class DocumentRow(val id: String, val title: String, val meta: String)

@Composable
fun EnamelLibraryScreen(
    documents: List<DocumentRow>,
    onScan: () -> Unit,
    onOpen: (DocumentRow) -> Unit,
) {
    val canvas = Color(0xFFF7F6F2)
    val surface = Color(0xFFFFFFFF)
    val ink = Color(0xFF172030)
    val muted = Color(0xFF5B6472)
    val hairline = Color(0xFFE6E4DC)
    val primary = Color(0xFF1B3B73)

    Scaffold(
        containerColor = canvas,
        bottomBar = {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(canvas)
                    .padding(horizontal = 16.dp, vertical = 12.dp),
                horizontalArrangement = Arrangement.End,
            ) {
                Button(
                    onClick = onScan,
                    shape = RoundedCornerShape(999.dp),
                    colors = ButtonDefaults.buttonColors(
                        containerColor = primary,
                        contentColor = Color.White,
                    ),
                ) {
                    Text("Scan", fontWeight = FontWeight.SemiBold)
                }
            }
        },
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .padding(horizontal = 16.dp),
        ) {
            Text(
                text = "Documents",
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.Bold,
                color = ink,
                modifier = Modifier.padding(top = 16.dp, bottom = 12.dp),
            )

            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(10.dp),
                contentPadding = PaddingValues(bottom = 24.dp),
            ) {
                items(documents, key = { it.id }) { doc ->
                    Surface(
                        onClick = { onOpen(doc) },
                        color = surface,
                        shape = RoundedCornerShape(14.dp),
                        border = BorderStroke(1.dp, hairline),
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Row(
                            modifier = Modifier.padding(horizontal = 16.dp, vertical = 14.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.SpaceBetween,
                        ) {
                            Text(doc.title, color = ink, fontWeight = FontWeight.SemiBold)
                            Text(doc.meta, color = muted, style = MaterialTheme.typography.labelMedium)
                        }
                    }
                }
            }
        }
    }
}
