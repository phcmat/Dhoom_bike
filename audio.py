# audio.py
import os
import pygame 

pygame.mixer.init()

ASSETS = os.path.join(os.path.dirname(__file__), "assets")

sound_on = True
music_on = True

# volumes (0.0 to 1.0)
MUSIC_VOL = 0.25
ENGINE_IDLE_VOL = 0.55
ENGINE_ACCEL_VOL = 0.65
DEATH_VOL = 0.90
HIGHSCORE_VOL = 0.85

# channels
engine_idle_ch = pygame.mixer.Channel(0)
engine_accel_ch = pygame.mixer.Channel(1)

# IMPORTANT: match your real filenames exactly
engine_idle_snd  = pygame.mixer.Sound(os.path.join(ASSETS, "engine_idle.mp3"))
engine_accel_snd = pygame.mixer.Sound(os.path.join(ASSETS, "engine_accel.mp3"))
highscore_snd    = pygame.mixer.Sound(os.path.join(ASSETS, "highscore.mp3"))
death_snd        = pygame.mixer.Sound(os.path.join(ASSETS, "death.wav"))

# background music (optional)
music_path = os.path.join(ASSETS, "music.mp3")
has_music = os.path.exists(music_path)

def apply_volumes():
    engine_idle_ch.set_volume(ENGINE_IDLE_VOL if sound_on else 0.0)
    engine_accel_ch.set_volume(ENGINE_ACCEL_VOL if sound_on else 0.0)
    highscore_snd.set_volume(HIGHSCORE_VOL if sound_on else 0.0)
    death_snd.set_volume(DEATH_VOL if sound_on else 0.0)

    if has_music:
        pygame.mixer.music.set_volume(MUSIC_VOL if (sound_on and music_on) else 0.0)

def start_music():
    if not has_music:
        return
    pygame.mixer.music.load(music_path)
    pygame.mixer.music.play(-1)
    apply_volumes()

def toggle_music():
    global music_on
    music_on = not music_on
    apply_volumes()

def toggle_sound():
    global sound_on
    sound_on = not sound_on
    if not sound_on:
        stop_engine()
    apply_volumes()

def stop_engine():
    engine_idle_ch.stop()
    engine_accel_ch.stop()

def engine_set_accelerating(accelerating: bool):
    if not sound_on:
        return

    if accelerating:
        if engine_idle_ch.get_busy():
            engine_idle_ch.fadeout(120)
        if not engine_accel_ch.get_busy():
            engine_accel_ch.play(engine_accel_snd, loops=-1, fade_ms=120)
    else:
        if engine_accel_ch.get_busy():
            engine_accel_ch.fadeout(150)
        if not engine_idle_ch.get_busy():
            engine_idle_ch.play(engine_idle_snd, loops=-1, fade_ms=150)

def play_death():
    if sound_on:
        death_snd.play()

def play_highscore():
    if sound_on:
        highscore_snd.play()
