import unittest
from unittest.mock import Mock

from pygdk.animator import AnimEnd, AnimFrame, EAnimator, EAnimData
from pygdk.time import Timer


class ManualTimer(Timer):
    def __init__(self) -> None:
        self.time = 0.0

    def update(self) -> None:
        pass

    def reset(self) -> None:
        self.time = 0.0


def make_animator() -> tuple[EAnimator, EAnimData]:
    animation = EAnimData(
        [
            AnimFrame(sprite_index=0, time=0.0),
            AnimFrame(sprite_index=1, time=0.1),
            AnimEnd(time=0.2),
        ]
    )
    animation._timer = ManualTimer()
    return EAnimator({"test": animation}), animation


class TestEntityAnimator(unittest.TestCase):
    def test_non_looping_animation_calls_completion_once_and_holds_last_frame(self):
        animator, animation = make_animator()
        on_complete = Mock()
        animator.play("test", loop=False, on_complete=on_complete)
        animation._timer.time = 0.21

        animator.update()

        on_complete.assert_called_once_with()
        self.assertEqual(animator.get_index(), 1)
        self.assertFalse(animator.is_playing("test"))

        animator.update()

        on_complete.assert_called_once_with()

    def test_looping_is_default_and_does_not_call_completion(self):
        animator, animation = make_animator()
        on_complete = Mock()
        animator.play("test", on_complete=on_complete)
        animation._timer.time = 0.21

        animator.update()

        self.assertEqual(animation.current_index, 0)
        self.assertEqual(animation._timer.time, 0.0)
        self.assertTrue(animator.is_playing("test"))
        on_complete.assert_not_called()

    def test_replaying_restarts_animation_and_replaces_completion_callback(self):
        animator, animation = make_animator()
        previous_callback = Mock()
        next_callback = Mock()
        animator.play("test", loop=False, on_complete=previous_callback)
        animation.current_index = 1
        animator.play("test", loop=False, on_complete=next_callback)

        self.assertEqual(animation.current_index, 0)
        self.assertEqual(animation._timer.time, 0.0)

        animation._timer.time = 0.21
        animator.update()

        previous_callback.assert_not_called()
        next_callback.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
