package com.example.prospecta.ui.main

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.prospecta.data.*
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch

enum class ActiveSection {
    HOME, WORLD_MAP, SCOUTING, REPORTS, CLUBS, CALENDAR, INBOX, SETTINGS, STAFF
}

class MainScreenViewModel(private val repository: DataRepository) : ViewModel() {

    fun initContext(context: android.content.Context) {
        repository.initContext(context)
    }

    private val _activeSection = MutableStateFlow(ActiveSection.HOME)
    val activeSection: StateFlow<ActiveSection> = _activeSection.asStateFlow()

    private val _selectedPlayer = MutableStateFlow<Player?>(null)
    val selectedPlayer: StateFlow<Player?> = _selectedPlayer.asStateFlow()

    private val _selectedReport = MutableStateFlow<ScoutReport?>(null)
    val selectedReport: StateFlow<ScoutReport?> = _selectedReport.asStateFlow()

    // Expose repository state flows
    val profile: StateFlow<ScoutProfile> = repository.profile
    val players: StateFlow<List<Player>> = repository.players
    val clubs: StateFlow<List<Club>> = repository.clubs
    val reports: StateFlow<List<ScoutReport>> = repository.reports
    val matches: StateFlow<List<UpcomingMatch>> = repository.matches
    val news: StateFlow<List<NewsItem>> = repository.news
    val messages: StateFlow<List<InboxMessage>> = repository.messages
    val destinations: StateFlow<List<TravelDestination>> = repository.destinations
    val currentDate: StateFlow<String> = repository.currentDate
    val currentActiveCountry: StateFlow<String> = repository.currentActiveCountry
    val staff: StateFlow<List<StaffMember>> = repository.staff

    val unreadMessageCount: Flow<Int> = repository.messages.map { list ->
        list.count { !it.isRead }
    }

    fun selectSection(section: ActiveSection) {
        _activeSection.value = section
        // Clear detail sub-screens when changing main tabs
        _selectedPlayer.value = null
        _selectedReport.value = null
    }

    fun selectPlayer(player: Player?) {
        _selectedPlayer.value = player
    }

    fun selectReport(report: ScoutReport?) {
        _selectedReport.value = report
    }

    fun travelTo(destination: TravelDestination): Boolean {
        return repository.travelTo(destination)
    }

    fun createDraftReport(player: Player) {
        repository.createDraftReport(player)
        // Automatically open the draft in the editor
        viewModelScope.launch {
            repository.reports.value.firstOrNull { it.player.id == player.id && it.status == ReportStatus.DRAFT }?.let {
                _selectedReport.value = it
            }
        }
    }

    fun updateDraftRatings(reportId: String, tech: Int, phys: Int, mental: Int, comments: String) {
        repository.updateDraftRatings(reportId, tech, phys, mental, comments)
        // Refresh selected report value to trigger UI updates
        _selectedReport.value = repository.reports.value.find { it.id == reportId }
    }

    fun submitReport(reportId: String, clubId: String): Boolean {
        val success = repository.submitReport(reportId, clubId)
        if (success) {
            _selectedReport.value = null
            _activeSection.value = ActiveSection.REPORTS
        }
        return success
    }

    fun advanceDay() {
        repository.advanceDay()
    }

    fun togglePlayerWatchlist(playerId: String) {
        repository.togglePlayerWatchlist(playerId)
        val currentSelected = _selectedPlayer.value
        if (currentSelected?.id == playerId) {
            _selectedPlayer.value = repository.players.value.find { it.id == playerId }
        }
    }

    fun createProfile(name: String, agency: String, nationality: String, flagCode: String, specialty: String, scoutingMode: ScoutingMode) {
        repository.setupProfile(name, agency, nationality, flagCode, specialty, scoutingMode)
        _activeSection.value = ActiveSection.HOME
    }

    fun resetProfile() {
        repository.resetProfile()
        _activeSection.value = ActiveSection.HOME
        _selectedPlayer.value = null
        _selectedReport.value = null
    }

    fun cancelReset() {
        repository.cancelReset()
        _activeSection.value = ActiveSection.SETTINGS
    }

    fun updateBackgroundOpacity(opacity: Float) {
        repository.updateBackgroundOpacity(opacity)
    }

    fun updateScoutingMode(mode: ScoutingMode) {
        repository.updateScoutingMode(mode)
    }

    fun updateSoundEnabled(enabled: Boolean) {
        repository.updateSoundEnabled(enabled)
    }

    fun hireStaff(staffId: String): Boolean {
        return repository.hireStaff(staffId)
    }

    fun fireStaff(staffId: String) {
        repository.fireStaff(staffId)
    }
}
