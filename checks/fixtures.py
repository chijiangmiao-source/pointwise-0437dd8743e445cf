import struct
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Event
from dubroll import Roll, deliver
from dubroll.pcm import WIDTH, FRAMES, SAMPLES

LEVELS = [100, 1500, 200, 300, 400] + [200] * (FRAMES - 5)
SPEECH = b''.join(struct.pack('<h', n) * SAMPLES for n in LEVELS)


def ids(head):
    return tuple(head) + tuple(range(len(head), FRAMES))


def audio(original, order):
    return b''.join(original[i*WIDTH:(i+1)*WIDTH] for i in order)


def sample(report, index):
    return struct.unpack_from('<h', report.pcm, WIDTH*index)[0]


def booth(directory, hook=None, control=False):
    roll = Roll(directory, hook)
    roll.record(SPEECH)
    p = roll.point()
    roll.paste(p, 0, 1, 4 if control else 1)
    roll.lock()
    return roll, p


class Hold:
    def __init__(self, offset=2048):
        self.offset = offset
        self.ready = Event()
        self.release = Event()
        self.size = 0

    def __call__(self, event):
        if event.name == 'press.half' and event.size == self.offset and not self.ready.is_set():
            self.size = event.size
            self.ready.set()
            if not self.release.wait(30):
                raise TimeoutError('editing did not finish')

    @contextmanager
    def printing(self, roll):
        with ThreadPoolExecutor(max_workers=1) as pool:
            job = pool.submit(deliver, roll)
            try:
                if not self.ready.wait(10):
                    if job.done():
                        job.result()
                    raise TimeoutError('no page pause')
                yield
            finally:
                self.release.set()
                job.result(timeout=30)
