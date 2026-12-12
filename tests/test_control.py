import unittest
from checks.scene import handoff, matches, partial


class Controls(unittest.TestCase):
    def test_half(self):
        partial()

    def test_lost_reply(self):
        self.assertTrue(matches(handoff(True), True))
