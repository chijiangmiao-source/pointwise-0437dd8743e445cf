import sys
from array import array
from operator import sub

FRAMES = 3000
SAMPLES = 1920
WIDTH = 2 * SAMPLES
RAW = FRAMES * WIDTH
LIMIT = 250


def measure(frame):
    if len(frame) != WIDTH:
        raise ValueError('frame length')
    a = array('h', frame)
    if sys.byteorder != 'little':
        a.byteswap()
    return a[0], a[-1], max(map(abs, map(sub, a[1:], a)))


class Meter:
    def __init__(self):
        self.previous = None
        self.jump = 0

    def feed(self, stats):
        first, last, peak = stats
        if self.previous is not None:
            peak = max(peak, abs(first - self.previous))
        self.previous = last
        self.jump = max(self.jump, peak)
