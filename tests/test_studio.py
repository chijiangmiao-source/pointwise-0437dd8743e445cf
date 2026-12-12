import struct
import unittest
from tempfile import TemporaryDirectory
from dubroll import Roll, Unrecorded
from checks.fixtures import SPEECH, audio, ids, booth


class StudioTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name

    def test_empty_and_dimensions(self):
        roll = Roll(self.root)
        for op in (roll.point, roll.lock):
            with self.assertRaises(Unrecorded):
                op()
        with self.assertRaises(ValueError):
            roll.record(SPEECH[:-2])
        roll.record(SPEECH)
        with self.assertRaises(FileExistsError):
            roll.record(SPEECH)
        now = Roll(self.root).point().listen()
        self.assertEqual(now.ids, ids([]))
        self.assertEqual(now.pcm, SPEECH)
        self.assertEqual(now.jump, 1400)
        self.assertTrue(now.relisten)

    def test_invalid_is_atomic(self):
        r, p = booth(self.root)
        prev = r.point().listen()
        for cut in [(0, 0, 0), (-1, 1, 0), (2999, 2, 4), (0, 251, 0), (0, 1, -1), (9, 2, 2999)]:
            with self.assertRaises(ValueError):
                r.paste(p, *cut)
        p.close()
        with self.assertRaises(ValueError):
            r.paste(p, 1, 2, 0)
        self.assertEqual(r.point().listen(), prev)
        self.assertEqual(Roll(self.root).point().listen(), prev)

    def test_overlap_and_freeze(self):
        roll = Roll(self.root)
        roll.record(SPEECH)
        point = roll.point()
        roll.paste(point, 0, 4, 1)
        locked = roll.lock()
        roll.paste(locked, 3, 2, 0)
        self.assertEqual(point.listen().pcm, SPEECH)
        self.assertEqual(locked.listen().ids, ids([0, 0, 1, 2, 3]))
        again = Roll(self.root)
        self.assertEqual(locked.listen(), again.lock().listen())
        self.assertEqual(again.point().listen().pcm, audio(SPEECH, ids([2, 3, 1, 2, 3])))
        self.assertLessEqual(roll.io.total('paste'), 8192)

    def test_inside_frame(self):
        for high, expected in [(999, False), (1000, True), (32767, True)]:
            with TemporaryDirectory() as d:
                r = Roll(d)
                low = -32768 if high == 32767 else 0
                data = struct.pack('<hh', low, high) + bytes(len(SPEECH)-4)
                r.record(data)
                got = r.point().listen()
                self.assertEqual((got.jump, got.relisten), (high-low, expected))
