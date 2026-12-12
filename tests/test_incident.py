import random
import unittest
from tempfile import TemporaryDirectory
from dubroll import Card, NoSpace, Roll, deliver, play
from checks.fixtures import SPEECH, Hold, audio, booth, ids


class IncidentTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name

    def test_cross_version_reopen(self):
        r, p = booth(self.root)
        r.paste(p, 1, 2, 2)
        q = r.point()
        r.paste(q, 2, 2, 3)
        p.close()
        q.close()
        for roll in (r, Roll(self.root)):
            got = roll.point().listen()
            self.assertEqual(got.ids[:5], (0, 0, 1, 1, 2))
            self.assertEqual(got.pcm, audio(SPEECH, ids([0, 0, 1, 1, 2])))
            self.assertEqual((got.jump, got.relisten), (1400, True))

    def test_cold_audio_without_restart(self):
        r, p = booth(self.root)
        r.paste(p, 1, 2, 2)
        want = r.point().listen()
        self.assertEqual(want.ids[:5], (0, 0, 1, 2, 4))
        card = Card(deliver(r))
        self.assertEqual(card.point().listen(), want)
        self.assertEqual(card.review().listen().jump, 200)

    def test_while_writing(self):
        pause = Hold()
        r, p = booth(self.root, pause)
        old = r.point()
        with pause.printing(r):
            r.paste(p, 1, 2, 2)
            mid = r.point()
            r.paste(mid, 2, 2, 3)
            self.assertEqual(old.listen().jump, 200)
            self.assertEqual(mid.listen().ids[:5], (0, 0, 1, 2, 4))
            self.assertEqual(r.point().listen().jump, 1400)
        self.assertEqual(Card(deliver(r)).point().listen().ids[:5], (0, 0, 1, 1, 2))

    def test_full_replace(self):
        original = random.Random(17).randbytes(len(SPEECH))
        hold = Hold(len(SPEECH) + 4096)
        roll = Roll(self.root, hold)
        roll.record(original)
        p = roll.point()
        for dest in (0, 250):
            roll.paste(p, 500, 250, dest)
        locked = roll.lock()
        roll.paste(p, 0, 250, 0)
        first = roll.point()
        with hold.printing(roll):
            for src, n, dst in [(250, 250, 0), (250, 1, 250)]:
                before = roll.io.total('paste')
                roll.paste(p, src, n, dst)
                self.assertLessEqual(roll.io.total('paste') - before, 4096)
            self.assertEqual(first.listen().ids[:250], tuple(range(250)))
            before = roll.point().listen()
            self.assertEqual(before.ids[:251], tuple(range(250, 500)) + (250,))
            self.assertEqual(before.pcm, audio(original, before.ids))
        path = deliver(roll)
        self.assertLessEqual(path.stat().st_size, 12 * 1024 * 1024)
        self.assertEqual(play(path), locked.listen().pcm)
        cold = Card(path).point().listen()
        self.assertEqual(cold.ids[:3], (250, 251, 252))
        self.assertEqual(cold, before)

    def test_one_too_many(self):
        r = Roll(self.root)
        r.record(bytes(len(SPEECH)))
        p = r.point()
        r.paste(p, 500, 250, 0)
        r.paste(p, 500, 250, 250)
        r.lock()
        r.paste(p, 250, 250, 0)
        r.paste(p, 250, 1, 250)
        before = r.point().listen()
        with self.assertRaises(NoSpace):
            r.paste(p, 0, 1, 251)
        self.assertEqual(r.point().listen(), before)
        self.assertEqual(Roll(self.root).point().listen(), before)
