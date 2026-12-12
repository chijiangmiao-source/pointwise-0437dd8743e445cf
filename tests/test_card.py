import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from dubroll import Card, Roll, BadMedia, deliver, play, takeover
from checks.fixtures import booth, ids, audio, SPEECH, Hold


class CardTests(unittest.TestCase):
    def test_offline(self):
        with TemporaryDirectory() as d:
            r, _ = booth(Path(d) / 'day')
            r.paste(r.point(), 2, 2, 0)
            path = deliver(r)
            self.assertEqual(path, deliver(Roll(r.root)))
            self.assertLessEqual(path.stat().st_size, 12 * 1024 * 1024)
            self.assertEqual(play(path), audio(SPEECH, ids([0, 0, 2, 3, 4])))
            self.assertEqual(Card(path).point().listen(), r.point().listen())
            desk = takeover(path, Path(d) / 'new')
            desk.paste(desk.point(), 4, 1, 1)
            self.assertEqual(Roll(desk.root).point().listen().ids, ids([2, 4, 2, 3, 4]))
            self.assertEqual(desk.point().listen().ids, ids([2, 4, 2, 3, 4]))

    def test_checksum(self):
        with TemporaryDirectory() as d:
            r, _ = booth(d)
            path = deliver(r)
            with path.open('r+b') as f:
                f.write(b'xx')
            with self.assertRaises(BadMedia):
                Card(path)

    def test_readers(self):
        with TemporaryDirectory() as d:
            hold = Hold()
            r, p = booth(d, hold)
            q = r.point()
            with hold.printing(r):
                self.assertEqual(hold.size, 2048)
                self.assertEqual(q.listen().jump, 200)
                self.assertEqual(p.listen().jump, 1400)
            self.assertEqual(Card(deliver(r)).review().listen(), q.listen())
