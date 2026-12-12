import unittest
from checks.scene import handoff, matches


class Interruptions(unittest.TestCase):
    def test_durable(self):
        self.assertTrue(matches(handoff()))

    def test_interrupted_press(self):
        self.assertTrue(matches(handoff(action='during')))
