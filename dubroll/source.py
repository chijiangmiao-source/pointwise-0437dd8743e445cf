from .errors import BadMedia, MissingAudio
from .pcm import RAW, WIDTH, measure


class Source:
    def __init__(self, track, audio):
        if len(audio) != RAW:
            raise BadMedia('short recording')
        self.frames = {}
        self.levels = {}
        for i, key in enumerate(track.ids):
            frame = audio[i*WIDTH:(i+1)*WIDTH]
            if self.frames.setdefault(key, frame) != frame:
                raise BadMedia('conflicting originals')

    def extended(self, keys, audio):
        if len(audio) != len(keys) * WIDTH:
            raise BadMedia('short supplement')
        extra = {}
        for i, key in enumerate(keys):
            frame = audio[i*WIDTH:(i+1)*WIDTH]
            known = self.frames.get(key, extra.get(key))
            if known is not None and known != frame:
                raise BadMedia('conflicting originals')
            extra[key] = frame
        grown = Source.__new__(Source)
        grown.frames = dict(self.frames)
        grown.frames.update(extra)
        grown.levels = dict(self.levels)
        return grown

    def render(self, track):
        for key in track.ids:
            if key not in self.frames:
                raise MissingAudio(key)
            yield self.frames[key]

    def stats(self, key):
        frame = self.frames[key]
        if frame not in self.levels:
            self.levels[frame] = measure(frame)
        return self.levels[frame]
