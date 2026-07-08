package com.example.prospecta.ui.main

import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.graphics.graphicsLayer
import kotlinx.coroutines.delay
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation3.runtime.NavKey
import com.example.prospecta.data.*
import com.example.prospecta.theme.*
import com.example.prospecta.ui.components.GlassCard
import com.example.prospecta.ui.components.findActivity
import com.example.prospecta.ui.components.StatusBar
import com.example.prospecta.ui.components.StatusPill
import com.example.prospecta.ui.main.screens.*

@Composable
fun MainScreen(
    onItemClick: (NavKey) -> Unit,
    modifier: Modifier = Modifier,
    viewModel: MainScreenViewModel = viewModel { MainScreenViewModel(DefaultDataRepository()) }
) {
    val activeSection by viewModel.activeSection.collectAsState()
    val profile by viewModel.profile.collectAsState()
    val players by viewModel.players.collectAsState()
    val clubs by viewModel.clubs.collectAsState()
    val reports by viewModel.reports.collectAsState()
    val matches by viewModel.matches.collectAsState()
    val news by viewModel.news.collectAsState()
    val messages by viewModel.messages.collectAsState()
    val destinations by viewModel.destinations.collectAsState()
    val currentDate by viewModel.currentDate.collectAsState()
    val currentActiveCountry by viewModel.currentActiveCountry.collectAsState()
    val selectedPlayer by viewModel.selectedPlayer.collectAsState()
    val selectedReport by viewModel.selectedReport.collectAsState()
    val unreadMessages by viewModel.unreadMessageCount.collectAsState(initial = 0)
    val staffList by viewModel.staff.collectAsState()

    val context = LocalContext.current
    val activity = findActivity()
    var showSplash by remember { mutableStateOf(true) }
    val splashAlpha = remember { Animatable(0f) }

    LaunchedEffect(profile.soundEnabled) {
        activity?.muteMusic(!profile.soundEnabled)
    }

    LaunchedEffect(Unit) {
        viewModel.initContext(context)
        // Fade in logo from black background slowly
        splashAlpha.animateTo(1f, animationSpec = tween(1800, easing = LinearOutSlowInEasing))
        delay(1200)
        // Fade out logo back to black background slowly
        splashAlpha.animateTo(0f, animationSpec = tween(1500, easing = FastOutLinearInEasing))
        showSplash = false
    }

    if (showSplash) {
        Box(
            modifier = modifier
                .fillMaxSize()
                .background(Color.Black),
            contentAlignment = Alignment.Center
        ) {
            Image(
                painter = painterResource(id = com.example.prospecta.R.drawable.logo),
                contentDescription = "Prospecta Logo",
                modifier = Modifier
                    .size(160.dp)
                    .graphicsLayer(alpha = splashAlpha.value)
            )
        }
    } else {
        if (!profile.isSetup) {
            CharacterCreationScreen(
                onStartCareer = { name, agency, nationality, flagCode, specialty, scoutingMode ->
                    viewModel.createProfile(name, agency, nationality, flagCode, specialty, scoutingMode)
                },
                onBackClick = if (profile.name.isNotEmpty()) {
                    { viewModel.cancelReset() }
                } else null,
                modifier = modifier
            )
        } else {
            val gameScreenAlpha = remember { Animatable(0f) }
            val activity = findActivity()
            LaunchedEffect(Unit) {
                gameScreenAlpha.animateTo(1f, animationSpec = tween(1500))
                activity?.fadeInMusic(2000)
            }
            Box(
                modifier = modifier
                    .fillMaxSize()
                    .graphicsLayer { alpha = gameScreenAlpha.value }
            ) {
                Image(
                    painter = painterResource(id = com.example.prospecta.R.drawable.arka_plan),
                    contentDescription = null,
                    modifier = Modifier.fillMaxSize(),
                    contentScale = androidx.compose.ui.layout.ContentScale.Crop
                )
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .background(Color.Black.copy(alpha = profile.backgroundOpacity))
                )

                Row(
                    modifier = Modifier.fillMaxSize()
                ) {
                // 1. Sidebar Navigation (Left Column)
                SidebarNavigation(
                    activeSection = activeSection,
                    unreadCount = unreadMessages,
                    onSectionSelected = { viewModel.selectSection(it) },
                    modifier = Modifier
                        .width(60.dp)
                        .fillMaxHeight()
                )

                // 2. Right Pane: Header + Active Screen
                Column(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxHeight()
                ) {
                    // Top Header Row
                    HeaderRow(
                        level = profile.level,
                        name = profile.name,
                        title = profile.title,
                        xp = profile.xp,
                        maxXp = profile.maxXp,
                        energy = profile.energy,
                        balance = profile.balance,
                        reputation = profile.reputation,
                        reputationChange = profile.reputationChange,
                        unreadNotifications = unreadMessages,
                        onNotificationClick = { viewModel.selectSection(ActiveSection.INBOX) },
                        onSettingsClick = { viewModel.selectSection(ActiveSection.SETTINGS) },
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(48.dp)
                            .padding(horizontal = 12.dp, vertical = 4.dp)
                    )

                    // Dynamic Active Content Screen
                    Box(
                        modifier = Modifier
                            .weight(1f)
                            .fillMaxWidth()
                    ) {
                        // If a player report is currently selected, display the editor overlay
                        val currentReport = selectedReport
                        if (currentReport != null) {
                            ReportEditorScreen(
                                report = currentReport,
                                clubs = clubs,
                                onUpdateRatings = { tech, phys, mental, comments ->
                                    viewModel.updateDraftRatings(currentReport.id, tech, phys, mental, comments)
                                },
                                onSubmitReport = { clubId ->
                                    viewModel.submitReport(currentReport.id, clubId)
                                },
                                onClose = { viewModel.selectReport(null) }
                            )
                        } else {
                            AnimatedContent(
                                targetState = activeSection,
                                transitionSpec = {
                                    fadeIn(animationSpec = tween(220)) + scaleIn(initialScale = 0.98f, animationSpec = tween(220)) togetherWith
                                            fadeOut(animationSpec = tween(150))
                                },
                                label = "ScreenTransition"
                            ) { section ->
                                when (section) {
                                    ActiveSection.HOME -> {
                                        HomeScreen(
                                            profile = profile,
                                            players = players,
                                            matches = matches,
                                            news = news,
                                            currentDate = currentDate,
                                            onContinueClick = { viewModel.advanceDay() },
                                            onShortcutClick = { viewModel.selectSection(it) },
                                            onPlayerClick = {
                                                viewModel.selectPlayer(it)
                                                viewModel.selectSection(ActiveSection.SCOUTING)
                                            }
                                        )
                                    }
                                    ActiveSection.WORLD_MAP -> {
                                        MapScreen(
                                            destinations = destinations,
                                            currentActiveCountry = currentActiveCountry,
                                            profile = profile,
                                            onTravelClick = { viewModel.travelTo(it) }
                                        )
                                    }
                                    ActiveSection.SCOUTING -> {
                                        PlayersScreen(
                                            players = players,
                                            selectedPlayer = selectedPlayer,
                                            onPlayerSelect = { viewModel.selectPlayer(it) },
                                            onToggleWatchlist = { viewModel.togglePlayerWatchlist(it.id) },
                                            onCreateDraftClick = { viewModel.createDraftReport(it) },
                                            profile = profile,
                                            staffList = staffList
                                        )
                                    }
                                    ActiveSection.REPORTS -> {
                                        ReportsListScreen(
                                            reports = reports,
                                            onReportClick = {
                                                if (it.status == ReportStatus.DRAFT) {
                                                    viewModel.selectReport(it)
                                                }
                                            }
                                        )
                                    }
                                    ActiveSection.CLUBS -> {
                                        ClubsScreen(clubs = clubs)
                                    }
                                    ActiveSection.CALENDAR -> {
                                        // Can show home dashboard calendar details
                                        HomeScreen(
                                            profile = profile,
                                            players = players,
                                            matches = matches,
                                            news = news,
                                            currentDate = currentDate,
                                            onContinueClick = { viewModel.advanceDay() },
                                            onShortcutClick = { viewModel.selectSection(it) },
                                            onPlayerClick = { viewModel.selectPlayer(it) }
                                        )
                                    }
                                    ActiveSection.INBOX -> {
                                        InboxScreen(messages = messages)
                                    }
                                    ActiveSection.SETTINGS -> {
                                        SettingsScreen(
                                            profile = profile,
                                            onUpdateBackgroundOpacity = { viewModel.updateBackgroundOpacity(it) },
                                            onUpdateScoutingMode = { viewModel.updateScoutingMode(it) },
                                            onUpdateSoundEnabled = { viewModel.updateSoundEnabled(it) },
                                            onResetCareer = { viewModel.resetProfile() }
                                        )
                                    }
                                    ActiveSection.STAFF -> {
                                        StaffScreen(
                                            staffList = staffList,
                                            profile = profile,
                                            onHireClick = { viewModel.hireStaff(it.id) },
                                            onFireClick = { viewModel.fireStaff(it.id) }
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
}

@Composable
fun SidebarNavigation(
    activeSection: ActiveSection,
    unreadCount: Int,
    onSectionSelected: (ActiveSection) -> Unit,
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .background(BackgroundDark)
            .border(BorderStroke(1.dp, CardBorder), shape = RoundedCornerShape(0.dp))
            .padding(vertical = 12.dp, horizontal = 4.dp)
    ) {
        Column(
            modifier = Modifier.fillMaxSize(),
            verticalArrangement = Arrangement.spacedBy(10.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {

            // Sidebar items (Icon-only)
            SidebarItem(
                label = "Ana Sayfa",
                icon = Icons.Default.Home,
                isSelected = activeSection == ActiveSection.HOME,
                onClick = { onSectionSelected(ActiveSection.HOME) }
            )
            SidebarItem(
                label = "Dünya Haritası",
                icon = Icons.Default.LocationOn,
                isSelected = activeSection == ActiveSection.WORLD_MAP,
                onClick = { onSectionSelected(ActiveSection.WORLD_MAP) }
            )
            SidebarItem(
                label = "Oyuncu İzleme",
                icon = Icons.Default.Search,
                isSelected = activeSection == ActiveSection.SCOUTING,
                onClick = { onSectionSelected(ActiveSection.SCOUTING) }
            )
            SidebarItem(
                label = "Ekip",
                icon = Icons.Default.Face,
                isSelected = activeSection == ActiveSection.STAFF,
                onClick = { onSectionSelected(ActiveSection.STAFF) }
            )
            SidebarItem(
                label = "Raporlarım",
                icon = Icons.Default.Edit,
                isSelected = activeSection == ActiveSection.REPORTS,
                onClick = { onSectionSelected(ActiveSection.REPORTS) }
            )
            SidebarItem(
                label = "Kulüpler",
                icon = Icons.Default.Share,
                isSelected = activeSection == ActiveSection.CLUBS,
                onClick = { onSectionSelected(ActiveSection.CLUBS) }
            )
            SidebarItem(
                label = "Takvim",
                icon = Icons.Default.DateRange,
                isSelected = activeSection == ActiveSection.CALENDAR,
                onClick = { onSectionSelected(ActiveSection.CALENDAR) }
            )
            SidebarItem(
                label = "Gelen Kutusu",
                icon = Icons.Default.MailOutline,
                isSelected = activeSection == ActiveSection.INBOX,
                badgeCount = unreadCount,
                onClick = { onSectionSelected(ActiveSection.INBOX) }
            )
            SidebarItem(
                label = "Ayarlar",
                icon = Icons.Default.Settings,
                isSelected = activeSection == ActiveSection.SETTINGS,
                onClick = { onSectionSelected(ActiveSection.SETTINGS) }
            )
        }
    }
}

@Composable
fun SidebarItem(
    label: String,
    icon: ImageVector,
    isSelected: Boolean,
    onClick: () -> Unit,
    badgeCount: Int = 0
) {
    val containerBrush = if (isSelected) {
        Brush.horizontalGradient(
            colors = listOf(MutedGold, AccentYellow)
        )
    } else {
        Brush.horizontalGradient(colors = listOf(Color.Transparent, Color.Transparent))
    }

    val contentColor = if (isSelected) BackgroundDark else TextSecondary

    Surface(
        onClick = onClick,
        shape = RoundedCornerShape(8.dp),
        color = Color.Transparent,
        modifier = Modifier.size(40.dp)
    ) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(containerBrush, RoundedCornerShape(8.dp)),
            contentAlignment = Alignment.Center
        ) {
            Box {
                Icon(
                    imageVector = icon,
                    contentDescription = label,
                    tint = contentColor,
                    modifier = Modifier.size(20.dp)
                )

                if (badgeCount > 0) {
                    Box(
                        modifier = Modifier
                            .size(6.dp)
                            .clip(CircleShape)
                            .background(if (isSelected) BackgroundDark else AccentYellow)
                            .align(Alignment.TopEnd)
                    )
                }
            }
        }
    }
}

@Composable
fun HeaderRow(
    level: Int,
    name: String,
    title: String,
    xp: Int,
    maxXp: Int,
    energy: Int,
    balance: Double,
    reputation: Int,
    reputationChange: Int,
    unreadNotifications: Int,
    onNotificationClick: () -> Unit,
    onSettingsClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Row(
        modifier = modifier,
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        // Left Side: Profile info
        Row(verticalAlignment = Alignment.CenterVertically) {
            // Circle Level Badge
            Box(
                modifier = Modifier
                    .size(28.dp)
                    .clip(CircleShape)
                    .background(Color.White.copy(alpha = 0.05f))
                    .border(BorderStroke(1.2.dp, MutedGold), CircleShape),
                contentAlignment = Alignment.Center
            ) {
                Text(
                    text = level.toString(),
                    color = MutedGold,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold
                )
            }
            Spacer(modifier = Modifier.width(6.dp))
            Column(verticalArrangement = Arrangement.Center) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = name,
                        color = TextPrimary,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Spacer(modifier = Modifier.width(4.dp))
                    Icon(
                        imageVector = Icons.Default.Info,
                        contentDescription = null,
                        tint = MutedGold,
                        modifier = Modifier.size(10.dp)
                    )
                }
                Text(
                    text = title,
                    color = AccentYellow,
                    fontSize = 9.sp,
                    fontWeight = FontWeight.SemiBold
                )
                Spacer(modifier = Modifier.height(1.dp))
                // XP Progress Bar
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(3.dp)
                ) {
                    StatusBar(
                        progress = xp.toFloat() / maxXp.toFloat(),
                        color = AccentYellow,
                        height = 2.dp,
                        modifier = Modifier.width(70.dp)
                    )
                    Text(
                        text = "$xp/$maxXp XP",
                        color = TextSecondary,
                        fontSize = 7.sp,
                        fontWeight = FontWeight.Bold
                    )
                }
            }
        }

        // Right Side: Compact Status Pills + Icons
        Row(
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            StatusPill(
                value = "€${String.format("%,.0f", balance)}",
                icon = { Icon(imageVector = Icons.Default.PlayArrow, contentDescription = null, tint = AccentYellow, modifier = Modifier.size(12.dp)) },
                onAddClick = {}
            )
            StatusPill(
                value = "$reputation",
                icon = { Icon(imageVector = Icons.Default.Star, contentDescription = null, tint = MutedGold, modifier = Modifier.size(12.dp)) },
                reputationChange = reputationChange,
                onAddClick = {}
            )

            // Notifications bell icon
            IconButton(
                onClick = onNotificationClick,
                modifier = Modifier
                    .size(28.dp)
                    .clip(CircleShape)
                    .background(Color.White.copy(alpha = 0.05f))
            ) {
                Box {
                    Icon(
                        imageVector = Icons.Default.MailOutline,
                        contentDescription = null,
                        tint = TextPrimary,
                        modifier = Modifier.size(16.dp)
                    )
                    if (unreadNotifications > 0) {
                        Box(
                            modifier = Modifier
                                .size(5.dp)
                                .clip(CircleShape)
                                .background(AccentYellow)
                                .align(Alignment.TopEnd)
                        )
                    }
                }
            }

            // Settings cog icon
            IconButton(
                onClick = onSettingsClick,
                modifier = Modifier
                    .size(28.dp)
                    .clip(CircleShape)
                    .background(Color.White.copy(alpha = 0.05f))
            ) {
                Icon(
                    imageVector = Icons.Default.Settings,
                    contentDescription = null,
                    tint = TextPrimary,
                    modifier = Modifier.size(16.dp)
                )
            }
        }
    }
}
