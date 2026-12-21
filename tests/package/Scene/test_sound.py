import unittest
from unittest.mock import Mock, patch

from pygdk.sound import AudioManager


class TestAudioManager(unittest.TestCase):
    def test_play_se_plays_loaded_sound_once(self):
        sound = Mock()
        with (
            patch.object(AudioManager, "se_stack", [("confirm", sound)]),
            patch.object(AudioManager, "_AudioManager__se_volume", 0.1),
        ):
            AudioManager.play_se("confirm")

        sound.stop.assert_called_once_with()
        sound.set_volume.assert_called_once_with(0.1)
        sound.play.assert_called_once_with(maxtime=0, fade_ms=0)


if __name__ == "__main__":
    unittest.main()
