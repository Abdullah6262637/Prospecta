package com.example.prospecta.ui.main.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.prospecta.data.*
import com.example.prospecta.theme.*
import com.example.prospecta.ui.components.fadeInSlideUp
import com.example.prospecta.ui.components.*
import com.example.prospecta.ui.main.ActiveSection

@Composable
fun HomeScreen(
    profile: ScoutProfile,
    players: List<Player>,
    matches: List<UpcomingMatch>,
    news: List<NewsItem>,
    currentDate: String,
    onContinueClick: () -> Unit,
    onShortcutClick: (ActiveSection) -> Unit,
    onPlayerClick: (Player) -> Unit,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(8.dp)
    ) {
        // Main Workspace Grid (3 columns, 2 rows of equal height cards)
        Row(
            modifier = Modifier.fillMaxSize(),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            // Column 1: Watchlist & Matches
            Column(
                modifier = Modifier
                    .weight(1.05f)
                    .fillMaxHeight(),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                WatchlistPanel(
                    players = players.filter { it.isDiscovered }.take(3),
                    onPlayerClick = onPlayerClick,
                    modifier = Modifier
                        .weight(0.52f)
                        .fadeInSlideUp(delayMs = 50)
                )
                MatchesCard(
                    matches = matches.take(2),
                    modifier = Modifier
                        .weight(0.48f)
                        .fadeInSlideUp(delayMs = 150)
                )
            }

            // Column 2: Mission & Media
            Column(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxHeight(),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                MissionCard(
                    onContinueClick = { onShortcutClick(ActiveSection.WORLD_MAP) },
                    modifier = Modifier
                        .weight(0.52f)
                        .fadeInSlideUp(delayMs = 250)
                )
                NewsInboxCard(
                    newsItem = news.firstOrNull(),
                    unreadCount = 3,
                    onInboxClick = { onShortcutClick(ActiveSection.INBOX) },
                    modifier = Modifier
                        .weight(0.48f)
                        .fadeInSlideUp(delayMs = 350)
                )
            }

            // Column 3: Shortcuts & Calendar
            Column(
                modifier = Modifier
                    .weight(0.95f)
                    .fillMaxHeight(),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                ShortcutsCard(
                    onShortcutClick = onShortcutClick,
                    modifier = Modifier
                        .weight(0.52f)
                        .fadeInSlideUp(delayMs = 450)
                )
                CalendarContinueCard(
                    currentDate = currentDate,
                    onContinueClick = onContinueClick,
                    isBankrupt = profile.isBankrupt,
                    modifier = Modifier
                        .weight(0.48f)
                        .fadeInSlideUp(delayMs = 550)
                )
            }
        }
    }
}

@Composable
fun WatchlistPanel(
    players: List<Player>,
    onPlayerClick: (Player) -> Unit,
    modifier: Modifier = Modifier
) {
    GlassCard(modifier = modifier) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(8.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "TAKİPTEKİ OYUNCULAR",
                    color = TextPrimary,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )
                Text(
                    text = "TÜMÜNÜ GÖR",
                    color = TextSecondary,
                    fontSize = 9.sp,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.clickable { }
                )
            }
            Spacer(modifier = Modifier.height(6.dp))

            // Table Header Row
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp, vertical = 2.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Spacer(modifier = Modifier.width(28.dp)) // avatar offset
                Text(
                    text = "OYUNCU",
                    color = TextSecondary,
                    fontSize = 8.sp,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1.4f)
                )
                Text(
                    text = "POT.",
                    color = TextSecondary,
                    fontSize = 8.sp,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f),
                    textAlign = TextAlign.Center
                )
                Text(
                    text = "DEĞ.",
                    color = TextSecondary,
                    fontSize = 8.sp,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(0.8f),
                    textAlign = TextAlign.Center
                )
                Spacer(modifier = Modifier.width(26.dp)) // compatibility circle offset
            }
            Spacer(modifier = Modifier.height(2.dp))

            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(4.dp),
                modifier = Modifier.fillMaxSize()
            ) {
                items(players) { player ->
                    WatchlistRow(player = player, onClick = { onPlayerClick(player) })
                }
            }
        }
    }
}

@Composable
fun WatchlistRow(
    player: Player,
    onClick: () -> Unit
) {
    Surface(
        onClick = onClick,
        color = Color.White.copy(alpha = 0.02f),
        shape = RoundedCornerShape(6.dp),
        border = BorderStroke(1.dp, CardBorder),
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(vertical = 3.dp, horizontal = 6.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            // Player Avatar Box (size 22.dp)
            Box(
                modifier = Modifier
                    .size(22.dp)
                    .clip(CircleShape)
                    .background(Color.White.copy(alpha = 0.05f)),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = Icons.Default.Person,
                    contentDescription = null,
                    tint = TextSecondary,
                    modifier = Modifier.size(12.dp)
                )
            }

            Spacer(modifier = Modifier.width(4.dp))

            // Player Basic Info (weight 1.4f)
            Column(modifier = Modifier.weight(1.4f)) {
                Text(
                    text = player.name,
                    color = TextPrimary,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = "${player.position} | ${player.age} Yaş",
                        color = TextSecondary,
                        fontSize = 8.sp
                    )
                    Spacer(modifier = Modifier.width(3.dp))
                    Text(
                        text = if (player.flagCode == "br") "🇧🇷" else if (player.flagCode == "ar") "🇦🇷" else if (player.flagCode == "fr") "🇫🇷" else "🇷🇸",
                        fontSize = 9.sp
                    )
                }
            }

            // Ratings (weight 1f)
            Row(
                modifier = Modifier.weight(1f),
                horizontalArrangement = Arrangement.spacedBy(4.dp, Alignment.CenterHorizontally),
                verticalAlignment = Alignment.CenterVertically
            ) {
                // OVR
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(4.dp))
                        .background(MutedGold.copy(alpha = 0.15f))
                        .padding(horizontal = 4.dp, vertical = 2.dp)
                ) {
                    Text(
                        text = "${player.overallRating}",
                        color = MutedGold,
                        fontSize = 9.sp,
                        fontWeight = FontWeight.Bold
                    )
                }

                // POT
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(4.dp))
                        .background(AccentYellow.copy(alpha = 0.15f))
                        .padding(horizontal = 4.dp, vertical = 2.dp)
                ) {
                    Text(
                        text = "${player.potentialRating}",
                        color = AccentYellow,
                        fontSize = 9.sp,
                        fontWeight = FontWeight.Bold
                    )
                }
            }

            // Value (weight 0.8f)
            Text(
                text = "€${String.format("%.1f", player.marketValue / 1000000.0)}M",
                color = AccentYellow,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.weight(0.8f),
                textAlign = TextAlign.Center
            )

            Spacer(modifier = Modifier.width(4.dp))

            // Compatibility circle (26.dp)
            CircularCompatChart(
                percentage = player.compatibility,
                size = 26.dp,
                strokeWidth = 2.5.dp
            )
        }
    }
}

@Composable
fun MissionCard(
    onContinueClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    GlassCard(modifier = modifier.fillMaxHeight()) {
        // Sunset Skyline procedural design using standard Compose drawings/gradients
        Box(modifier = Modifier.fillMaxSize()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(
                        Brush.verticalGradient(
                            colors = listOf(Color(0xFF2E1A47), Color(0xFF0F1E2A))
                        )
                    )
            )

            // Skyline outline (drawn as overlapping dark boxes representing buildings)
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(60.dp)
                    .align(Alignment.BottomCenter)
                    .background(
                        Brush.verticalGradient(
                            colors = listOf(Color.Black.copy(alpha = 0.4f), Color.Black)
                        )
                    )
            )

            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(8.dp),
                verticalArrangement = Arrangement.SpaceBetween
            ) {
                Column {
                    Text(
                        text = "SON GÖREVİN",
                        color = MutedGold,
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 1.sp
                    )
                    Text(
                        text = "Brezilya - São Paulo",
                        color = TextPrimary,
                        fontSize = 20.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.padding(top = 4.dp)
                    ) {
                        Icon(
                            imageVector = Icons.Default.DateRange,
                            contentDescription = null,
                            tint = TextSecondary,
                            modifier = Modifier.size(12.dp)
                        )
                        Spacer(modifier = Modifier.width(4.dp))
                        Text(
                            text = "Bitiş Süresi: 2 Gün",
                            color = TextSecondary,
                            fontSize = 11.sp
                        )
                    }
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.padding(top = 6.dp)
                    ) {
                        Text(text = "🇧🇷", fontSize = 14.sp)
                        Spacer(modifier = Modifier.width(4.dp))
                        Text(
                            text = "Brezilya",
                            color = TextPrimary,
                            fontSize = 11.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = "Bölge Bilgisi: ",
                            color = TextSecondary,
                            fontSize = 10.sp
                        )
                        Row(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                            Box(modifier = Modifier.size(4.dp, 8.dp).background(AccentYellow))
                            Box(modifier = Modifier.size(4.dp, 12.dp).background(AccentYellow))
                            Box(modifier = Modifier.size(4.dp, 16.dp).background(AccentYellow))
                            Box(modifier = Modifier.size(4.dp, 10.dp).background(Color.White.copy(alpha = 0.2f)))
                        }
                    }
                }

                Button(
                    onClick = onContinueClick,
                    colors = ButtonDefaults.buttonColors(containerColor = MutedGold),
                    shape = RoundedCornerShape(8.dp),
                    contentPadding = PaddingValues(horizontal = 14.dp, vertical = 6.dp),
                    modifier = Modifier.height(32.dp)
                ) {
                    Text(
                        text = "DEVAM ET >",
                        color = BackgroundDark,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold
                    )
                }
            }
        }
    }
}

@Composable
fun ShortcutsCard(
    onShortcutClick: (ActiveSection) -> Unit,
    modifier: Modifier = Modifier
) {
    GlassCard(modifier = modifier.fillMaxHeight()) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(8.dp)
        ) {
            Text(
                text = "KISAYOLLAR",
                color = TextSecondary,
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 0.5.sp
            )
            Spacer(modifier = Modifier.height(4.dp))

            Column(
                verticalArrangement = Arrangement.spacedBy(4.dp),
                modifier = Modifier.fillMaxSize()
            ) {
                ShortcutButton(
                    label = "Oyuncu Ara",
                    icon = Icons.Default.Search,
                    onClick = { onShortcutClick(ActiveSection.SCOUTING) },
                    modifier = Modifier.weight(1f)
                )
                ShortcutButton(
                    label = "Maç İzle",
                    icon = Icons.Default.PlayArrow,
                    onClick = { onShortcutClick(ActiveSection.HOME) },
                    modifier = Modifier.weight(1f)
                )
                ShortcutButton(
                    label = "Rapor Oluştur",
                    icon = Icons.Default.Edit,
                    onClick = { onShortcutClick(ActiveSection.REPORTS) },
                    modifier = Modifier.weight(1f)
                )
                ShortcutButton(
                    label = "Kulüplerle Görüş",
                    icon = Icons.Default.Share,
                    onClick = { onShortcutClick(ActiveSection.CLUBS) },
                    modifier = Modifier.weight(1f)
                )
            }
        }
    }
}

@Composable
fun ShortcutButton(
    label: String,
    icon: ImageVector,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Surface(
        onClick = onClick,
        color = Color.White.copy(alpha = 0.02f),
        border = BorderStroke(1.dp, CardBorder),
        shape = RoundedCornerShape(6.dp),
        modifier = modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxSize()
                .padding(horizontal = 8.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Box(
                modifier = Modifier
                    .size(20.dp)
                    .clip(CircleShape)
                    .background(Color.White.copy(alpha = 0.05f)),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = icon,
                    contentDescription = null,
                    tint = AccentYellow,
                    modifier = Modifier.size(10.dp)
                )
            }
            Spacer(modifier = Modifier.width(6.dp))
            Text(
                text = label,
                color = TextPrimary,
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
        }
    }
}

@Composable
fun MatchesCard(
    matches: List<UpcomingMatch>,
    modifier: Modifier = Modifier
) {
    GlassCard(modifier = modifier) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(8.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "YAKLAŞAN MAÇLAR",
                    color = TextPrimary,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )
                Text(
                    text = "TÜMÜNÜ GÖR",
                    color = TextSecondary,
                    fontSize = 9.sp,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.clickable { }
                )
            }
            Spacer(modifier = Modifier.height(4.dp))

            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(3.dp),
                modifier = Modifier.fillMaxSize()
            ) {
                items(matches) { match ->
                    MatchRow(match = match)
                }
            }
        }
    }
}

@Composable
fun MatchRow(match: UpcomingMatch) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(6.dp))
            .background(Color.White.copy(alpha = 0.01f))
            .border(1.dp, CardBorder, RoundedCornerShape(6.dp))
            .padding(vertical = 3.dp, horizontal = 6.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        // Time Box (e.g. "2 SA")
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.weight(0.8f)
        ) {
            Icon(
                imageVector = Icons.Default.DateRange,
                contentDescription = null,
                tint = AccentYellow,
                modifier = Modifier.size(11.dp)
            )
            Spacer(modifier = Modifier.width(4.dp))
            Text(
                text = "${match.hoursRemaining} SA",
                color = AccentYellow,
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                maxLines = 1
            )
        }

        // Match Teams
        Row(
            modifier = Modifier.weight(2.6f),
            horizontalArrangement = Arrangement.Center,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = match.homeTeam,
                color = TextPrimary,
                fontSize = 10.sp,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f, fill = false)
            )
            Text(
                text = " vs ",
                color = TextSecondary,
                fontSize = 9.sp,
                maxLines = 1
            )
            Text(
                text = match.awayTeam,
                color = TextPrimary,
                fontSize = 10.sp,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f, fill = false)
            )
        }

        // League Name
        Row(
            modifier = Modifier.weight(1.1f),
            horizontalArrangement = Arrangement.End,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = match.leagueName,
                color = TextSecondary,
                fontSize = 9.sp,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f, fill = false)
            )
        }
    }
}

@Composable
fun NewsInboxCard(
    newsItem: NewsItem?,
    unreadCount: Int,
    onInboxClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    GlassCard(modifier = modifier) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(8.dp),
            verticalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "MEDYA & İLETİŞİM",
                color = TextPrimary,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 0.5.sp
            )

            // News Row
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(6.dp))
                    .background(Color.White.copy(alpha = 0.01f))
                    .border(1.dp, CardBorder, RoundedCornerShape(6.dp))
                    .padding(6.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Box(
                    modifier = Modifier
                        .size(18.dp)
                        .clip(CircleShape)
                        .background(MutedGold.copy(alpha = 0.1f)),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        imageVector = Icons.Default.Info,
                        contentDescription = null,
                        tint = MutedGold,
                        modifier = Modifier.size(10.dp)
                    )
                }
                Spacer(modifier = Modifier.width(4.dp))
                Text(
                    text = newsItem?.text ?: "Sakin bir gün...",
                    color = TextPrimary,
                    fontSize = 10.sp,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.weight(1f)
                )
            }

            // Inbox Row
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(6.dp))
                    .background(Color.White.copy(alpha = 0.01f))
                    .border(1.dp, CardBorder, RoundedCornerShape(6.dp))
                    .clickable { onInboxClick() }
                    .padding(6.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Box(
                    modifier = Modifier
                        .size(18.dp)
                        .clip(CircleShape)
                        .background(AccentYellow.copy(alpha = 0.1f)),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        imageVector = Icons.Default.Email,
                        contentDescription = null,
                        tint = AccentYellow,
                        modifier = Modifier.size(10.dp)
                    )
                }
                Spacer(modifier = Modifier.width(4.dp))
                Text(
                    text = if (unreadCount > 0) "Yeni mesajlar var ($unreadCount)" else "Mesaj yok",
                    color = TextPrimary,
                    fontSize = 10.sp,
                    fontWeight = if (unreadCount > 0) FontWeight.Bold else FontWeight.Normal,
                    modifier = Modifier.weight(1f)
                )
                if (unreadCount > 0) {
                    Box(
                        modifier = Modifier
                            .size(12.dp)
                            .clip(CircleShape)
                            .background(AccentYellow),
                        contentAlignment = Alignment.Center
                    ) {
                        Text(
                            text = unreadCount.toString(),
                            color = BackgroundDark,
                            fontSize = 8.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun CalendarContinueCard(
    currentDate: String,
    onContinueClick: () -> Unit,
    isBankrupt: Boolean,
    modifier: Modifier = Modifier
) {
    GlassCard(modifier = modifier) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(8.dp),
            verticalArrangement = Arrangement.SpaceBetween
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Box(
                    modifier = Modifier
                        .size(20.dp)
                        .clip(CircleShape)
                        .background(Color.White.copy(alpha = 0.05f)),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        imageVector = Icons.Default.DateRange,
                        contentDescription = null,
                        tint = TextSecondary,
                        modifier = Modifier.size(10.dp)
                    )
                }
                Spacer(modifier = Modifier.width(6.dp))
                Column {
                    Text(
                        text = "TAKVİM",
                        color = TextSecondary,
                        fontSize = 8.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        text = currentDate,
                        color = TextPrimary,
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis
                    )
                }
            }

            Button(
                onClick = onContinueClick,
                enabled = !isBankrupt,
                colors = ButtonDefaults.buttonColors(
                    containerColor = if (isBankrupt) AccentRed else AccentYellow,
                    disabledContainerColor = AccentRed.copy(alpha = 0.3f),
                    disabledContentColor = TextSecondary
                ),
                shape = RoundedCornerShape(6.dp),
                contentPadding = PaddingValues(0.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .height(30.dp)
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.Center
                ) {
                    Text(
                        text = if (isBankrupt) "İFLAS DURUMU" else "DEVAM ET",
                        color = if (isBankrupt) TextPrimary else BackgroundDark,
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 0.5.sp
                    )
                    Spacer(modifier = Modifier.width(3.dp))
                    Icon(
                        imageVector = Icons.Default.PlayArrow,
                        contentDescription = null,
                        tint = BackgroundDark,
                        modifier = Modifier.size(11.dp)
                    )
                }
            }
        }
    }
}
