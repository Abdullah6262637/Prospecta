package com.example.prospecta

import android.media.MediaPlayer
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import com.example.prospecta.theme.ProspectaTheme

class MainActivity : ComponentActivity() {
  private var mediaPlayer: MediaPlayer? = null
  private val playlist = listOf(R.raw.music1, R.raw.music2)
  private var currentTrackIndex = 0
  private var fadeJob: Job? = null
  private var currentVolume = 0f

  override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)

    enableEdgeToEdge()

    // Hide status bar and system bars (immersive mode)
    WindowCompat.setDecorFitsSystemWindows(window, false)
    val controller = WindowInsetsControllerCompat(window, window.decorView)
    controller.hide(WindowInsetsCompat.Type.systemBars())
    controller.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE

    // Do NOT start music automatically here; we will fade it in on the character screen.

    setContent {
      ProspectaTheme { Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) { MainNavigation() } }
    }
  }

  fun setMusicVolume(volume: Float) {
    currentVolume = volume.coerceIn(0f, 1f)
    mediaPlayer?.setVolume(currentVolume, currentVolume)
  }

  fun muteMusic(mute: Boolean) {
    GameSettings.isMusicMuted = mute
    if (mute) {
      fadeOutMusic(1000)
    } else {
      fadeInMusic(1500)
    }
  }

  fun startMusic() {
    playTrack(currentTrackIndex)
  }

  private fun playTrack(index: Int) {
    if (GameSettings.isMusicMuted) return
    mediaPlayer?.release()
    mediaPlayer = MediaPlayer.create(this, playlist[index]).apply {
      setOnCompletionListener {
        currentTrackIndex = (currentTrackIndex + 1) % playlist.size
        playTrack(currentTrackIndex)
      }
      setVolume(currentVolume, currentVolume)
      start()
    }
  }

  fun fadeInMusic(durationMs: Int = 2000) {
    if (GameSettings.isMusicMuted) return
    if (mediaPlayer == null) {
      startMusic()
    } else if (mediaPlayer?.isPlaying == false) {
      mediaPlayer?.start()
    }
    fadeJob?.cancel()
    fadeJob = lifecycleScope.launch {
      val steps = 20
      val delayTime = (durationMs / steps).toLong()
      for (i in 1..steps) {
        val vol = i.toFloat() / steps
        setMusicVolume(vol)
        delay(delayTime)
      }
    }
  }

  fun fadeOutMusic(durationMs: Int = 1500, onComplete: () -> Unit = {}) {
    fadeJob?.cancel()
    fadeJob = lifecycleScope.launch {
      val steps = 15
      val delayTime = (durationMs / steps).toLong()
      val startVol = currentVolume
      for (i in steps downTo 0) {
        val vol = (i.toFloat() / steps) * startVol
        setMusicVolume(vol)
        delay(delayTime)
      }
      mediaPlayer?.pause()
      onComplete()
    }
  }

  override fun onPause() {
    super.onPause()
    mediaPlayer?.pause()
  }

  override fun onResume() {
    super.onResume()
    if (!GameSettings.isMusicMuted) {
      mediaPlayer?.start()
    }
  }

  override fun onDestroy() {
    super.onDestroy()
    mediaPlayer?.release()
    mediaPlayer = null
  }
}

object GameSettings {
  var isMusicMuted: Boolean = false
}
