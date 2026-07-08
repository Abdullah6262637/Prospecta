package com.example.prospecta.ui.main

import com.example.prospecta.data.DefaultDataRepository
import junit.framework.TestCase.assertEquals
import junit.framework.TestCase.assertNotNull
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.delay
import org.junit.Test

class MainScreenViewModelTest {
    @Test
    fun testInitialState() = runTest {
        val repository = DefaultDataRepository()
        while (repository.players.value.isEmpty()) delay(10)
        val viewModel = MainScreenViewModel(repository)
        
        assertEquals(ActiveSection.HOME, viewModel.activeSection.first())
        assertNotNull(viewModel.profile.first())
        assertEquals(3, viewModel.players.first().filter { it.isDiscovered }.size)
    }

    @Test
    fun testSelectSection() = runTest {
        val repository = DefaultDataRepository()
        val viewModel = MainScreenViewModel(repository)
        
        viewModel.selectSection(ActiveSection.WORLD_MAP)
        assertEquals(ActiveSection.WORLD_MAP, viewModel.activeSection.first())
    }

    @Test
    fun testCreateDraftReport() = runTest {
        val repository = DefaultDataRepository()
        while (repository.players.value.isEmpty()) delay(10)
        val viewModel = MainScreenViewModel(repository)
        
        val player = viewModel.players.first().first { !it.isDiscovered }
        // Discover player
        repository.travelTo(repository.destinations.value.first { it.countryName == player.nationality })
        
        val discoveredPlayer = viewModel.players.first().first { it.id == player.id }
        viewModel.createDraftReport(discoveredPlayer)
        
        val reports = viewModel.reports.first()
        val hasDraft = reports.any { it.player.id == player.id }
        assertEquals(true, hasDraft)
    }
}
