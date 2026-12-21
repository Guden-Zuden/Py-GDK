import pathlib as _pathlib
from typing import ClassVar as _ClassVar

import pygame as _pygame


class AudioManager:
    """
    Default volume:
        \tSE - 0.1\n
        \tBGM - 0.1\n
    Be careful with your ears.
    """

    se_stack: _ClassVar[list[tuple[str, _pygame.mixer.Sound]]] = []
    bgm_stack: _ClassVar[list[tuple[str, _pygame.mixer.Sound]]] = []
    playing_bgm_index: _ClassVar[int] = -1

    __se_volume: _ClassVar[float] = 0.1
    __bgm_volume: _ClassVar[float] = 0.1

    @staticmethod
    def load_se(name: str, filepath: str | _pathlib.Path):
        sound = _pygame.mixer.Sound(filepath)
        AudioManager.se_stack.append((name, sound))

    @staticmethod
    def load_bgm(name: str, filepath: str | _pathlib.Path):
        sound = _pygame.mixer.Sound(filepath)
        AudioManager.bgm_stack.append((name, sound))

    @staticmethod
    def play_se(name: str, max_time: int = 0, fade_ms: int = 0):
        index = [loaded_name for loaded_name, _ in AudioManager.se_stack].index(name)
        sound = AudioManager.se_stack[index][1]

        sound.stop()
        sound.set_volume(AudioManager.__se_volume)
        sound.play(maxtime=max_time, fade_ms=fade_ms)

    @staticmethod
    def play_bgm(name: str):
        if AudioManager.playing_bgm_index != -1:
            AudioManager.bgm_stack[AudioManager.playing_bgm_index][1].stop()
        index = [loaded_name for loaded_name, _ in AudioManager.bgm_stack].index(name)
        sound = AudioManager.bgm_stack[index][1]

        sound.set_volume(AudioManager.__bgm_volume)
        sound.play(-1)
        AudioManager.playing_bgm_index = index

    @staticmethod
    def stop_se(name: str):
        try:
            index = [loaded_name for loaded_name, _ in AudioManager.se_stack].index(
                name
            )
            sound = AudioManager.se_stack[index][1]
            sound.stop()
        except ValueError:
            print(f'[AudioManager.stop_se] Not found "{name}"')

    @staticmethod
    def stop_bgm():
        if AudioManager.playing_bgm_index == -1:
            print("[AudioManager.stop_bgm] No BGM is played yet.")
            return
        AudioManager.bgm_stack[AudioManager.playing_bgm_index][1].stop()

    @staticmethod
    def set_se_volume(value: float):
        """
        Be careful with your ears.
        """
        if value > 1:
            print(f"[AudioManager.set_se_volume] invalid value: {value} > 1")
            return
        AudioManager.__se_volume = value

    @staticmethod
    def set_bgm_volume(value: float):
        """
        Be careful with your ears.
        """
        if value > 1:
            print(f"[AudioManager.set_bgm_volume] invalid value: {value} > 1")
            return
        AudioManager.__bgm_volume = value


load_se = AudioManager.load_se
load_bgm = AudioManager.load_bgm
play_se = AudioManager.play_se
play_bgm = AudioManager.play_bgm
stop_se = AudioManager.stop_se
stop_bgm = AudioManager.stop_bgm
set_se_volume = AudioManager.set_se_volume
set_bgm_volume = AudioManager.set_bgm_volume
