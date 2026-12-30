"""The in-page hub prompt must hold the HIL run until the user answers it."""

import threading
import unittest
from unittest.mock import Mock

from src.gui.desktop.backend.dialogs import _page_disconnect_hub_dialog


class Window:
    """A pywebview window whose evaluate_js() returns before the promise settles."""

    def __init__(self):
        self.on_top = False
        self.restore, self.show = Mock(), Mock()
        self.events = Mock()
        self.events.closed.is_set.return_value = False
        self.evaluated = threading.Event()
        self.script = self.settle = None

    def evaluate_js(self, script, callback=None):
        self.script, self.settle = script, callback
        self.evaluated.set()
        return True


class PageDisconnectHubDialogTests(unittest.TestCase):
    def ask(self, window):
        outcome = []
        thread = threading.Thread(
            target=lambda: outcome.append(_page_disconnect_hub_dialog(window, "Disconnect")),
            daemon=True,
        )
        thread.start()
        self.assertTrue(window.evaluated.wait(5))
        return thread, outcome

    def test_waits_for_the_answer(self):
        for answer, expected in (
            (dict(accepted=True, dontRemind=False), (True, False)),
            (dict(accepted=True, dontRemind=True), (True, True)),
            (dict(accepted=False, dontRemind=True), (False, False)),
            (dict(name="Error", message="rejected"), (False, False)),
        ):
            with self.subTest(answer=answer):
                window = Window()
                thread, outcome = self.ask(window)
                thread.join(0.5)
                self.assertTrue(thread.is_alive(), "returned before the user answered")
                self.assertTrue(window.on_top)
                self.assertIn('"Disconnect"', window.script)

                window.settle(answer)
                thread.join(5)
                self.assertEqual(outcome, [expected])
                self.assertFalse(window.on_top)

    def test_closed_window_declines(self):
        window = Window()
        thread, outcome = self.ask(window)
        window.events.closed.is_set.return_value = True
        thread.join(5)
        self.assertEqual(outcome, [(False, False)])
        self.assertFalse(window.on_top)


if __name__ == "__main__":
    unittest.main()
