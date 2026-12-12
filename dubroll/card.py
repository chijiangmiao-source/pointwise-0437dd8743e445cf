from pathlib import Path
from .cues import decode
from .monitor import Point
from .pcm import RAW
from .seal import read_image
from .source import Source


class Card:
    def __init__(self, path):
        data = read_image(Path(path))
        self.approved, self.latest, keys, audio = decode(data[RAW:])
        self.source = Source(self.approved[1], data[:RAW])
        if keys:
            self.source = self.source.extended(keys, audio)

    def point(self):
        revision, track = self.latest
        return Point(self.source, track, revision)

    def review(self):
        revision, track = self.approved
        return Point(self.source, track, revision)
