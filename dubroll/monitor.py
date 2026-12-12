from dataclasses import dataclass, field
from .pcm import Meter
from .track import span


@dataclass(frozen=True)
class Report:
    ids: tuple
    pcm: bytes = field(repr=False)
    jump: int

    @property
    def relisten(self):
        return self.jump >= 1000


class Point:
    def __init__(self, source, track, revision):
        self.source = source
        self.track = track
        self.revision = revision

    def close(self):
        self.source = None

    def pick(self, owner, start, count):
        if self.source is None or self.source is not owner:
            raise ValueError('inactive or foreign point')
        return self.track.ids[span(start, count)]

    def listen(self):
        source = self.source
        if source is None:
            raise ValueError('closed point')
        audio = b''.join(source.render(self.track))
        meter = Meter()
        for key in self.track.ids:
            meter.feed(source.stats(key))
        return Report(self.track.ids, audio, meter.jump)
