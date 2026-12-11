"""Централизованное управление фоновой музыкой и звуковыми эффектами."""

from pathlib import Path

import pygame


class AudioManager:
    """Загружает аудио один раз и предоставляет безопасные методы воспроизведения.

    Если на компьютере нет доступного аудиоустройства или микшер не удалось
    инициализировать, игра продолжит работать без звука.
    """

    MUSIC_TRACKS = {
        "menu": "menu.wav",
        "explore": "explore.wav",
        "exam": "exam.wav",
    }
    SOUND_EFFECTS = (
        "pickup",
        "secret",
        "distractor",
        "distractor_end",
        "correct",
        "wrong",
        "timeout",
        "exam_pass",
        "exam_fail",
        "transition",
    )

    MUSIC_BASE_VOLUME = 0.48
    SFX_BASE_VOLUME = 0.72
    VOLUME_STEP = 0.1

    def __init__(self) -> None:
        self.project_root = Path(__file__).resolve().parents[2]
        self.audio_root = self.project_root / "assets" / "audio"
        self.is_available = False
        self.is_muted = False
        self.master_volume = 0.7
        self.current_track: str | None = None
        self.sounds: dict[str, pygame.mixer.Sound] = {}

        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            pygame.mixer.set_num_channels(16)
            self._load_sound_effects()
            self.is_available = True
            self._apply_volume()
        except pygame.error:
            # Отсутствие аудиоустройства не должно мешать запуску игры.
            self.sounds.clear()
            self.is_available = False

    def _load_sound_effects(self) -> None:
        for name in self.SOUND_EFFECTS:
            path = self.audio_root / "sfx" / f"{name}.wav"
            if path.is_file():
                self.sounds[name] = pygame.mixer.Sound(str(path))

    @property
    def effective_volume(self) -> float:
        return 0.0 if self.is_muted else self.master_volume

    def _apply_volume(self) -> None:
        if not self.is_available:
            return

        pygame.mixer.music.set_volume(self.MUSIC_BASE_VOLUME * self.effective_volume)
        effect_volume = self.SFX_BASE_VOLUME * self.effective_volume
        for sound in self.sounds.values():
            sound.set_volume(effect_volume)

    def play_music(self, track_name: str) -> None:
        """Запускает фоновую дорожку в цикле, не перезапуская ту же самую."""
        if not self.is_available or track_name not in self.MUSIC_TRACKS:
            return
        if self.current_track == track_name and pygame.mixer.music.get_busy():
            return

        path = self.audio_root / "music" / self.MUSIC_TRACKS[track_name]
        if not path.is_file():
            return

        try:
            pygame.mixer.music.load(str(path))
            pygame.mixer.music.set_volume(self.MUSIC_BASE_VOLUME * self.effective_volume)
            pygame.mixer.music.play(-1, fade_ms=650)
            self.current_track = track_name
        except pygame.error:
            self.current_track = None

    def stop_music(self, fade_ms: int = 400) -> None:
        if self.is_available:
            pygame.mixer.music.fadeout(fade_ms)
        self.current_track = None

    def play_sfx(self, name: str) -> None:
        """Проигрывает короткий эффект, если микшер и файл доступны."""
        if not self.is_available or self.is_muted:
            return
        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()

    def toggle_mute(self) -> bool:
        self.is_muted = not self.is_muted
        self._apply_volume()
        return self.is_muted

    def change_volume(self, delta: float) -> float:
        self.master_volume = max(0.0, min(1.0, self.master_volume + delta))
        # Если громкость подняли с нуля, звук автоматически возвращается.
        if self.master_volume > 0.0 and self.is_muted:
            self.is_muted = False
        self._apply_volume()
        return self.master_volume

    def shutdown(self) -> None:
        if self.is_available:
            pygame.mixer.music.stop()
            pygame.mixer.quit()
        self.current_track = None
        self.is_available = False
