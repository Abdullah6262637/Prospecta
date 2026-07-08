package com.example.prospecta.ui.main.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.prospecta.data.Club
import com.example.prospecta.theme.*
import com.example.prospecta.ui.components.GlassCard

@Composable
fun ClubsScreen(
    clubs: List<Club>,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        Column {
            Text(
                text = "ALICI KULÜPLER VE TALEPLER",
                color = TextPrimary,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
            Text(
                text = "Kulüplerin güncel kadro eksiklerini ve transfer tercihlerini takip edin.",
                color = TextSecondary,
                fontSize = 12.sp
            )
        }

        Spacer(modifier = Modifier.height(16.dp))

        GlassCard(modifier = Modifier.weight(1f).fillMaxWidth()) {
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier
                    .fillMaxSize()
                    .padding(12.dp)
            ) {
                items(clubs) { club ->
                    ClubRow(club = club)
                }
            }
        }
    }
}

@Composable
fun ClubRow(club: Club) {
    val flagEmoji = if (club.country == "Brezilya") "🇧🇷" else if (club.country == "Türkiye") "🇹🇷" else if (club.country == "Hollanda") "🇳🇱" else if (club.country == "Portekiz") "🇵🇹" else "🇪🇸"

    Surface(
        color = Color.White.copy(alpha = 0.02f),
        shape = RoundedCornerShape(8.dp),
        border = BorderStroke(1.dp, CardBorder),
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(
                    modifier = Modifier
                        .size(40.dp)
                        .background(Color.White.copy(alpha = 0.05f), RoundedCornerShape(8.dp)),
                    contentAlignment = Alignment.Center
                ) {
                    Text(text = flagEmoji, fontSize = 20.sp)
                }
                Spacer(modifier = Modifier.width(12.dp))
                Column {
                    Text(
                        text = club.name,
                        color = TextPrimary,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        text = "${club.league} | ${club.country}",
                        color = TextSecondary,
                        fontSize = 11.sp
                    )
                }
            }

            // Transfer constraints
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(text = "BÜTÇE GÜCÜ", color = TextSecondary, fontSize = 9.sp)
                    Text(
                        text = club.budgetLevel,
                        color = AccentYellow,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.Bold
                    )
                }
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(text = "ARAYIŞ POLİTİKASI", color = TextSecondary, fontSize = 9.sp)
                    Text(
                        text = club.preferredStyle,
                        color = MutedGold,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold
                    )
                }
                Column(horizontalAlignment = Alignment.End) {
                    Text(text = "EKSİK POZİSYON", color = TextSecondary, fontSize = 9.sp)
                    Badge(
                        containerColor = MutedGold.copy(alpha = 0.15f),
                        contentColor = MutedGold
                    ) {
                        Text(
                            text = club.neededPosition,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp)
                        )
                    }
                }
            }
        }
    }
}
