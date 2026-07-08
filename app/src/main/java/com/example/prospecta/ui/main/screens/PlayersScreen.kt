package com.example.prospecta.ui.main.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import kotlinx.coroutines.delay
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.prospecta.data.Player
import com.example.prospecta.data.ScoutProfile
import com.example.prospecta.data.StaffMember
import com.example.prospecta.theme.*
import com.example.prospecta.ui.components.GlassCard
import com.example.prospecta.ui.components.MiniRadarChart

data class SeasonStats(
    val season: String,
    val matches: Int,
    val goals: Int,
    val assists: Int
)

fun getPastSeasonsStats(player: Player): List<SeasonStats> {
    val seed = Math.abs(player.id.hashCode())
    val isStriker = player.position == "SAN" || player.position == "OOS"
    val isMidfielder = player.position == "MDO"
    
    return listOf(
        SeasonStats(
            season = "2024/25",
            matches = 26 + (seed % 10),
            goals = if (isStriker) 10 + (seed % 15) else if (isMidfielder) 1 + (seed % 4) else seed % 2,
            assists = if (isStriker) 3 + (seed % 8) else if (isMidfielder) 2 + (seed % 6) else seed % 3
        ),
        SeasonStats(
            season = "2023/24",
            matches = 24 + (seed % 12),
            goals = if (isStriker) 8 + (seed % 12) else if (isMidfielder) 0 + (seed % 4) else seed % 2,
            assists = if (isStriker) 2 + (seed % 7) else if (isMidfielder) 1 + (seed % 5) else seed % 3
        )
    )
}

@Composable
fun PlayersScreen(
    players: List<Player>,
    selectedPlayer: Player?,
    onPlayerSelect: (Player?) -> Unit,
    onToggleWatchlist: (Player) -> Unit,
    onCreateDraftClick: (Player) -> Unit,
    profile: ScoutProfile,
    staffList: List<StaffMember>,
    modifier: Modifier = Modifier
) {
    var searchQueryInput by remember { mutableStateOf("") }
    var searchQueryDebounced by remember { mutableStateOf("") }
    var selectedPositionFilter by remember { mutableStateOf("HEPSİ") }

    LaunchedEffect(searchQueryInput) {
        delay(300)
        searchQueryDebounced = searchQueryInput
    }

    val positions = listOf("HEPSİ", "SAN", "MDO", "STP", "SLA", "OOS")

    val filteredPlayers = remember(players, searchQueryDebounced, selectedPositionFilter) {
        players.filter { player ->
            (player.isDiscovered || searchQueryDebounced.isNotEmpty()) &&
            (searchQueryDebounced.isEmpty() || player.name.contains(searchQueryDebounced, ignoreCase = true)) &&
            (selectedPositionFilter == "HEPSİ" || player.position == selectedPositionFilter)
        }
    }

    // Determine unlocks based on staff specialty
    val isOvrUnlocked = profile.hiredStaffIds.any { id ->
        staffList.find { it.id == id }?.specialty == "OVR"
    }
    val isStatsUnlocked = profile.hiredStaffIds.any { id ->
        staffList.find { it.id == id }?.specialty == "STATS"
    }
    val isIntelUnlocked = profile.hiredStaffIds.any { id ->
        staffList.find { it.id == id }?.specialty == "AGENCY"
    }

    Box(
        modifier = modifier
            .fillMaxSize()
            .padding(8.dp)
    ) {
        if (selectedPlayer != null) {
            // Full screen detailed player view
            PlayerDetailScreen(
                player = selectedPlayer,
                onClose = { onPlayerSelect(null) },
                onCreateDraft = { onCreateDraftClick(selectedPlayer) },
                isOvrUnlocked = isOvrUnlocked,
                isStatsUnlocked = isStatsUnlocked,
                isIntelUnlocked = isIntelUnlocked,
                onToggleWatchlist = { onToggleWatchlist(selectedPlayer) },
                modifier = Modifier.fillMaxSize()
            )
        } else {
            // List screen
            Column(
                modifier = Modifier.fillMaxSize()
            ) {
                Text(
                    text = "OYUNCU ARAMA VE DETAYLARI",
                    color = TextPrimary,
                    fontSize = 15.sp,
                    fontWeight = FontWeight.Bold
                )
                Spacer(modifier = Modifier.height(6.dp))

                // Search and Filters Row
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    OutlinedTextField(
                        value = searchQueryInput,
                        onValueChange = { searchQueryInput = it },
                        placeholder = { Text("Oyuncu ismi ara...", color = TextSecondary, fontSize = 12.sp) },
                        singleLine = true,
                        colors = OutlinedTextFieldDefaults.colors(
                            focusedTextColor = TextPrimary,
                            unfocusedTextColor = TextPrimary,
                            focusedBorderColor = MutedGold,
                            unfocusedBorderColor = CardBorder,
                            focusedContainerColor = SurfaceDark.copy(alpha = 0.5f),
                            unfocusedContainerColor = SurfaceDark.copy(alpha = 0.5f)
                        ),
                        modifier = Modifier
                            .weight(1f)
                            .height(50.dp)
                    )

                    // Position filter chips
                    Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        positions.forEach { pos ->
                            FilterChip(
                                selected = selectedPositionFilter == pos,
                                onClick = { selectedPositionFilter = pos },
                                label = { Text(pos, fontSize = 10.sp) },
                                colors = FilterChipDefaults.filterChipColors(
                                    selectedContainerColor = MutedGold,
                                    selectedLabelColor = BackgroundDark,
                                    labelColor = TextSecondary
                                ),
                                border = FilterChipDefaults.filterChipBorder(
                                    enabled = true,
                                    selected = selectedPositionFilter == pos,
                                    borderColor = CardBorder,
                                    selectedBorderColor = MutedGold
                                )
                            )
                        }
                    }
                }

                Spacer(modifier = Modifier.height(10.dp))

                // Players list
                GlassCard(modifier = Modifier.weight(1f).fillMaxWidth()) {
                    if (filteredPlayers.isEmpty()) {
                        Box(
                            modifier = Modifier.fillMaxSize(),
                            contentAlignment = Alignment.Center
                        ) {
                            Text("Eşleşen oyuncu bulunamadı.", color = TextSecondary, fontSize = 12.sp)
                        }
                    } else {
                        LazyColumn(
                            verticalArrangement = Arrangement.spacedBy(8.dp),
                            modifier = Modifier
                                .fillMaxSize()
                                .padding(12.dp)
                        ) {
                            items(filteredPlayers) { player ->
                                PlayerListRow(
                                    player = player,
                                    isSelected = false,
                                    onClick = { onPlayerSelect(player) },
                                    isOvrUnlocked = isOvrUnlocked
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun PlayerListRow(
    player: Player,
    isSelected: Boolean,
    onClick: () -> Unit,
    isOvrUnlocked: Boolean
) {
    val borderColor = if (isSelected) MutedGold else CardBorder
    val flagEmoji = if (player.flagCode == "br") "🇧🇷" else if (player.flagCode == "ar") "🇦🇷" else if (player.flagCode == "fr") "🇫🇷" else "🇷🇸"

    // If unlocked show exact, otherwise show +/- 5 range
    val ovrStr = if (isOvrUnlocked) "${player.overallRating}" else "${player.overallRating - 4}-${player.overallRating + 4}"
    val potStr = if (isOvrUnlocked) "${player.potentialRating}" else "${player.potentialRating - 4}-${player.potentialRating + 4}"

    Surface(
        onClick = onClick,
        color = if (isSelected) Color.White.copy(alpha = 0.05f) else Color.White.copy(alpha = 0.02f),
        shape = RoundedCornerShape(8.dp),
        border = BorderStroke(1.dp, borderColor),
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Box(
                modifier = Modifier
                    .size(36.dp)
                    .clip(CircleShape)
                    .background(Color.White.copy(alpha = 0.05f)),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = Icons.Default.Person,
                    contentDescription = null,
                    tint = TextSecondary,
                    modifier = Modifier.size(24.dp)
                )
            }
            Spacer(modifier = Modifier.width(10.dp))
            Column(modifier = Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = player.name,
                        color = TextPrimary,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Bold
                    )
                    if (player.isWatchlisted) {
                        Spacer(modifier = Modifier.width(4.dp))
                        Icon(
                            imageVector = Icons.Default.Star,
                            contentDescription = "Takip Listesinde",
                            tint = MutedGold,
                            modifier = Modifier.size(12.dp)
                        )
                    }
                }
                Text(
                    text = "${player.position} | ${player.currentClub} ($flagEmoji)",
                    color = TextSecondary,
                    fontSize = 11.sp
                )
            }
            Column(horizontalAlignment = Alignment.End) {
                Text(
                    text = "€${String.format("%.1f", player.marketValue / 1000000.0)}M",
                    color = AccentYellow,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "OVR: $ovrStr | POT: $potStr",
                    color = MutedGold,
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Bold
                )
            }
        }
    }
}

@Composable
fun PlayerDetailScreen(
    player: Player,
    onClose: () -> Unit,
    onCreateDraft: () -> Unit,
    isOvrUnlocked: Boolean,
    isStatsUnlocked: Boolean,
    isIntelUnlocked: Boolean,
    onToggleWatchlist: () -> Unit,
    modifier: Modifier = Modifier
) {
    val flagEmoji = if (player.flagCode == "br") "🇧🇷" else if (player.flagCode == "ar") "🇦🇷" else if (player.flagCode == "fr") "🇫🇷" else "🇷🇸"

    val ovrStr = if (isOvrUnlocked) "${player.overallRating}" else "${player.overallRating - 4}-${player.overallRating + 4}"
    val potStr = if (isOvrUnlocked) "${player.potentialRating}" else "${player.potentialRating - 4}-${player.potentialRating + 4}"

    GlassCard(modifier = modifier) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.SpaceBetween
        ) {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                // Top Header Row with Close
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        // Back Icon to close
                        Icon(
                            imageVector = Icons.Default.ArrowBack,
                            contentDescription = "Geri Dön",
                            tint = TextSecondary,
                            modifier = Modifier
                                .size(24.dp)
                                .clickable { onClose() }
                        )
                        Spacer(modifier = Modifier.width(12.dp))
                        Text(
                            text = "OYUNCU DETAYI",
                            color = TextPrimary,
                            fontSize = 16.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        val isStarred = player.isWatchlisted
                        IconButton(onClick = onToggleWatchlist, modifier = Modifier.size(24.dp)) {
                            Icon(
                                imageVector = if (isStarred) Icons.Default.Star else Icons.Default.StarBorder,
                                contentDescription = "Takip Listesi",
                                tint = if (isStarred) MutedGold else TextSecondary
                            )
                        }
                        IconButton(onClick = onClose, modifier = Modifier.size(24.dp)) {
                            Icon(imageVector = Icons.Default.Close, contentDescription = null, tint = TextSecondary)
                        }
                    }
                }

                // Main Info Section
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(16.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Box(
                        modifier = Modifier
                            .size(54.dp)
                            .clip(CircleShape)
                            .background(Color.White.copy(alpha = 0.05f)),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(
                            imageVector = Icons.Default.Person,
                            contentDescription = null,
                            tint = MutedGold,
                            modifier = Modifier.size(36.dp)
                        )
                    }

                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = player.name,
                            color = TextPrimary,
                            fontSize = 18.sp,
                            fontWeight = FontWeight.Bold
                        )
                        Text(
                            text = "${player.position} | ${player.age} Yaş | $flagEmoji ${player.nationality} | ${player.currentClub}",
                            color = TextSecondary,
                            fontSize = 12.sp
                        )
                        Text(
                            text = "GÜÇ: $ovrStr | POTANSİYEL: $potStr",
                            color = MutedGold,
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }

                    Column(horizontalAlignment = Alignment.End) {
                        Text(text = "PİYASA DEĞERİ", color = TextSecondary, fontSize = 9.sp)
                        Text(
                            text = "€${String.format("%,.0f", player.marketValue)}",
                            color = AccentYellow,
                            fontSize = 16.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }
                }

                Divider(color = CardBorder)

                // Layout with columns: Left column has Stats & Radar (or lock), Right column has past seasons & intel (or lock)
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .wrapContentHeight(),
                    horizontalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    // Left Column: Attributes
                    Column(
                        modifier = Modifier.weight(0.5f),
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        Text(
                            text = "TEKNİK VE FİZİKSEL RAPOR",
                            color = TextPrimary,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold
                        )

                        if (isStatsUnlocked) {
                            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                AttributeRow(label = "TEKNİK KAPASİTE", value = player.technical)
                                AttributeRow(label = "FİZİKSEL MÜCADELE", value = player.physical)
                                AttributeRow(label = "MENTAL BİLİNÇ", value = player.mental)

                                Spacer(modifier = Modifier.height(4.dp))
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Column {
                                        Text(text = "RİSK SKORU", color = TextSecondary, fontSize = 8.sp)
                                        Text(
                                            text = "%${player.riskScore}",
                                            color = if (player.riskScore > 35) AccentRed else AccentYellow,
                                            fontSize = 12.sp,
                                            fontWeight = FontWeight.Bold
                                        )
                                    }
                                    Column(horizontalAlignment = Alignment.End) {
                                        Text(text = "SCOUT UYUMU", color = TextSecondary, fontSize = 8.sp)
                                        Text(
                                            text = "%${player.compatibility}",
                                            color = MutedGold,
                                            fontSize = 12.sp,
                                            fontWeight = FontWeight.Bold
                                        )
                                    }
                                }

                                Spacer(modifier = Modifier.height(4.dp))
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .height(90.dp),
                                    contentAlignment = Alignment.Center
                                ) {
                                    MiniRadarChart(
                                        technical = player.technical,
                                        physical = player.physical,
                                        mental = player.mental,
                                        size = 85.dp
                                    )
                                }
                            }
                        } else {
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .heightIn(min = 120.dp)
                                    .clip(RoundedCornerShape(8.dp))
                                    .background(Color.White.copy(alpha = 0.02f))
                                    .border(1.dp, CardBorder, RoundedCornerShape(8.dp))
                                    .padding(12.dp),
                                contentAlignment = Alignment.Center
                            ) {
                                Column(
                                    horizontalAlignment = Alignment.CenterHorizontally,
                                    verticalArrangement = Arrangement.spacedBy(6.dp)
                                ) {
                                    Icon(imageVector = Icons.Default.Lock, contentDescription = null, tint = MutedGold, modifier = Modifier.size(24.dp))
                                    Text(
                                        text = "Yetenek statları ve radar grafiği kilitli.\nDetayları açmak için bir Gözlemci (Scout) işe alın.",
                                        color = TextSecondary,
                                        fontSize = 10.sp,
                                        fontWeight = FontWeight.Medium,
                                        textAlign = androidx.compose.ui.text.style.TextAlign.Center
                                    )
                                }
                            }
                        }
                    }

                    // Right Column: Deterministic Past Seasons (Always visible!) & Intelligence Info
                    Column(
                        modifier = Modifier.weight(0.5f),
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        Text(
                            text = "GEÇMİŞ SEZON İSTATİSTİKLERİ",
                            color = TextPrimary,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold
                        )

                        // Past seasons
                        val seasons = getPastSeasonsStats(player)
                        Column(
                            verticalArrangement = Arrangement.spacedBy(6.dp),
                            modifier = Modifier
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(8.dp))
                                .background(Color.White.copy(alpha = 0.02f))
                                .border(1.dp, CardBorder, RoundedCornerShape(8.dp))
                                .padding(8.dp)
                        ) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween
                            ) {
                                Text("SEZON", color = TextSecondary, fontSize = 8.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
                                Text("MAÇ", color = TextSecondary, fontSize = 8.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(0.8f))
                                Text("GOL", color = TextSecondary, fontSize = 8.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(0.8f))
                                Text("ASİST", color = TextSecondary, fontSize = 8.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(0.8f))
                            }
                            seasons.forEach { s ->
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween
                                ) {
                                    Text(s.season, color = TextPrimary, fontSize = 10.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
                                    Text(s.matches.toString(), color = TextPrimary, fontSize = 10.sp, modifier = Modifier.weight(0.8f))
                                    Text(s.goals.toString(), color = AccentYellow, fontSize = 10.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(0.8f))
                                    Text(s.assists.toString(), color = MutedGold, fontSize = 10.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(0.8f))
                                }
                            }
                        }

                        Spacer(modifier = Modifier.height(4.dp))

                        Text(
                            text = "İSTİHBARAT VE İZLEME VERİLERİ",
                            color = TextPrimary,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold
                        )

                        if (isIntelUnlocked) {
                            Column(
                                verticalArrangement = Arrangement.spacedBy(4.dp),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clip(RoundedCornerShape(8.dp))
                                    .background(Color.White.copy(alpha = 0.02f))
                                    .border(1.dp, CardBorder, RoundedCornerShape(8.dp))
                                    .padding(8.dp)
                            ) {
                                Text(text = "TEMSİLCİ AJANS", color = TextSecondary, fontSize = 8.sp)
                                Text(text = player.managingAgency, color = TextPrimary, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                                Spacer(modifier = Modifier.height(4.dp))
                                Text(text = "İZLEYEN DİĞER KULÜPLER", color = TextSecondary, fontSize = 8.sp)
                                Text(
                                    text = player.watchingClubs.joinToString(", ").ifEmpty { "İzleyen kulüp yok" },
                                    color = TextPrimary,
                                    fontSize = 11.sp,
                                    fontWeight = FontWeight.Bold
                                )
                            }
                        } else {
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .heightIn(min = 120.dp)
                                    .clip(RoundedCornerShape(8.dp))
                                    .background(Color.White.copy(alpha = 0.02f))
                                    .border(1.dp, CardBorder, RoundedCornerShape(8.dp))
                                    .padding(12.dp),
                                contentAlignment = Alignment.Center
                            ) {
                                Column(
                                    horizontalAlignment = Alignment.CenterHorizontally,
                                    verticalArrangement = Arrangement.spacedBy(6.dp)
                                ) {
                                    Icon(imageVector = Icons.Default.Lock, contentDescription = null, tint = MutedGold, modifier = Modifier.size(24.dp))
                                    Text(
                                        text = "Temsilci ajans ve kulüp takipleri kilitli.\nDetayları açmak için bir İstihbarat Elemanı işe alın.",
                                        color = TextSecondary,
                                        fontSize = 10.sp,
                                        fontWeight = FontWeight.Medium,
                                        textAlign = androidx.compose.ui.text.style.TextAlign.Center
                                    )
                                }
                            }
                        }
                    }
                }
            }

            Spacer(modifier = Modifier.height(8.dp))

            // Action CTA Button
            Button(
                onClick = onCreateDraft,
                colors = ButtonDefaults.buttonColors(containerColor = MutedGold),
                shape = RoundedCornerShape(8.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .height(38.dp)
            ) {
                Icon(
                    imageVector = Icons.Default.Edit,
                    contentDescription = null,
                    tint = BackgroundDark,
                    modifier = Modifier.size(16.dp)
                )
                Spacer(modifier = Modifier.width(6.dp))
                Text(
                    text = "RAPOR TASLAĞI OLUŞTUR",
                    color = BackgroundDark,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold
                )
            }
        }
    }
}

@Composable
fun AttributeRow(label: String, value: Int) {
    Column {
        Text(text = label, color = TextSecondary, fontSize = 9.sp)
        Row(
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(4.dp)
        ) {
            Text(
                text = "$value/20",
                color = TextPrimary,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold
            )
            // Progress Bar
            Box(
                modifier = Modifier
                    .width(80.dp)
                    .height(4.dp)
                    .clip(CircleShape)
                    .background(Color.White.copy(alpha = 0.1f))
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth(value.toFloat() / 20f)
                        .fillMaxHeight()
                        .clip(CircleShape)
                        .background(MutedGold)
                )
            }
        }
    }
}
