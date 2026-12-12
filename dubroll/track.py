from dataclasses import dataclass
from struct import Struct
from .pcm import FRAMES, LIMIT

LABELS = Struct('<%dH' % FRAMES)


def span(start, count):
    if type(start) is not int or type(count) is not int:
        raise ValueError('frame range')
    if not 1 <= count <= LIMIT or not 0 <= start <= FRAMES - count:
        raise ValueError('frame range')
    return slice(start, start + count)


@dataclass(frozen=True)
class Track:
    ids: tuple

    def __post_init__(self):
        if len(self.ids) != FRAMES or min(self.ids) < 0 or max(self.ids) >= FRAMES:
            raise ValueError('track labels')

    def cover(self, start, clip):
        s = span(start, len(clip))
        return Track(self.ids[:s.start] + clip + self.ids[s.stop:])

    def pack(self):
        return LABELS.pack(*self.ids)

    @classmethod
    def read(cls, data):
        return cls(LABELS.unpack(data))
