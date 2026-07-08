package com.example.prospecta.ui.main.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.prospecta.data.ScoutProfile
import com.example.prospecta.data.TravelDestination
import com.example.prospecta.theme.*
import com.example.prospecta.ui.components.GlassCard

@Composable
fun MapScreen(
    destinations: List<TravelDestination>,
    currentActiveCountry: String,
    profile: ScoutProfile,
    onTravelClick: (TravelDestination) -> Unit,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column {
                Text(
                    text = "DÜNYA HARİTASI",
                    color = TextPrimary,
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "Yeni yetenekler keşfetmek için hedef ülkeyi seçip seyahat edin.",
                    color = TextSecondary,
                    fontSize = 12.sp
                )
            }
            GlassCard(
                cornerRadius = 8.dp,
                backgroundColor = SurfaceDark.copy(alpha = 0.5f)
            ) {
                Row(
                    modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        imageVector = Icons.Default.LocationOn,
                        contentDescription = null,
                        tint = AccentYellow,
                        modifier = Modifier.size(16.dp)
                    )
                    Spacer(modifier = Modifier.width(6.dp))
                    Text(
                        text = "Mevcut Konum: $currentActiveCountry",
                        color = TextPrimary,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold
                    )
                }
            }
        }

        Spacer(modifier = Modifier.height(16.dp))

        LazyVerticalGrid(
            columns = GridCells.Fixed(2),
            horizontalArrangement = Arrangement.spacedBy(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp),
            modifier = Modifier.fillMaxSize()
        ) {
            items(destinations) { dest ->
                val isCurrent = dest.countryName == currentActiveCountry
                val canAfford = profile.balance >= dest.travelCost

                DestinationCard(
                    destination = dest,
                    isCurrent = isCurrent,
                    canAfford = canAfford,
                    onTravelClick = { onTravelClick(dest) }
                )
            }
        }
    }
}

@Composable
fun DestinationCard(
    destination: TravelDestination,
    isCurrent: Boolean,
    canAfford: Boolean,
    onTravelClick: () -> Unit
) {
    val borderColor = if (isCurrent) MutedGold else CardBorder
    val flagEmoji = when (destination.flagCode) {
        "br" -> "🇧🇷"
        "ar" -> "🇦🇷"
        "tr" -> "🇹🇷"
        "pt" -> "🇵🇹"
        else -> "🌐"
    }

    GlassCard(
        cornerRadius = 16.dp,
        borderColor = borderColor,
        modifier = Modifier.fillMaxWidth().height(160.dp)
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(16.dp),
            verticalArrangement = Arrangement.SpaceBetween
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(text = flagEmoji, fontSize = 28.sp)
                    Spacer(modifier = Modifier.width(10.dp))
                    Column {
                        Text(
                            text = destination.countryName,
                            color = TextPrimary,
                            fontSize = 16.sp,
                            fontWeight = FontWeight.Bold
                        )
                        Text(
                            text = if (destination.flagCode == "br") "Güney Amerika" else if (destination.flagCode == "ar") "Güney Amerika" else "Avrupa",
                            color = TextSecondary,
                            fontSize = 11.sp
                        )
                    }
                }

                if (isCurrent) {
                    Badge(
                        containerColor = AccentYellow.copy(alpha = 0.15f),
                        contentColor = AccentYellow
                    ) {
                        Text(
                            text = "MEVCUT KONUM",
                            fontSize = 9.sp,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.padding(4.dp)
                        )
                    }
                }
            }

            // Stats
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                Column(horizontalAlignment = Alignment.Start) {
                    Text(text = "ORT. POTANSİYEL", color = TextSecondary, fontSize = 9.sp)
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.padding(top = 2.dp)
                    ) {
                        Icon(
                            imageVector = Icons.Default.Star,
                            contentDescription = null,
                            tint = MutedGold,
                            modifier = Modifier.size(12.dp)
                        )
                        Spacer(modifier = Modifier.width(4.dp))
                        Text(
                            text = "${destination.avgPotential} Yıldız",
                            color = TextPrimary,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }
                }
                Column(horizontalAlignment = Alignment.Start) {
                    Text(text = "ORT. PİYASA DEĞERİ", color = TextSecondary, fontSize = 9.sp)
                    Text(
                        text = "€${String.format("%.1f", destination.avgValue / 1000000.0)}M",
                        color = AccentYellow,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.padding(top = 2.dp)
                    )
                }
            }

            // Action / Cost details
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                if (!isCurrent) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(
                            text = "Maliyet: €${destination.travelCost.toInt()}",
                            color = TextPrimary,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }
                    Button(
                        onClick = onTravelClick,
                        enabled = canAfford,
                        colors = ButtonDefaults.buttonColors(
                            containerColor = MutedGold,
                            disabledContainerColor = Color.White.copy(alpha = 0.05f)
                        ),
                        shape = RoundedCornerShape(8.dp),
                        contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp),
                        modifier = Modifier.height(30.dp)
                    ) {
                        Text(
                            text = "SEYAHAT ET",
                            color = if (canAfford) BackgroundDark else TextSecondary,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }
                } else {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            imageVector = Icons.Default.Info,
                            contentDescription = null,
                            tint = AccentYellow,
                            modifier = Modifier.size(12.dp)
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(
                            text = "Bu bölgedeki tüm genç yetenekler listelendi.",
                            color = AccentYellow,
                            fontSize = 10.sp
                        )
                    }
                }
            }
        }
    }
}
