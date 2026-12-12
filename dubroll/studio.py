from pathlib import Path
from threading import Lock
from .device import Device
from .freeze import lock_print
from .wal import Journal
from .monitor import Point
from .recording import install
from .recovery import recover, Session
from .splice import propose


class Roll:
    def __init__(self, directory, hook=None):
        self.root = Path(directory)
        self.root.mkdir(parents=True, exist_ok=True)
        self.gate = Lock()
        self.writer = Lock()
        self.io = Device(hook)
        self.journal = Journal(self.root, self.io)
        self.state = recover(self.root, self.journal)

    def record(self, pcm):
        with self.gate:
            self.state = Session(*install(self.root, self.io, pcm))

    def point(self):
        with self.gate:
            self.state.require()
            return Point(self.state.source, self.state.current, self.journal.count)

    def paste(self, point, start, count, dest):
        with self.gate:
            state = self.state
            state.require()
            new, payload = propose(state.current, state.frozen, state.source,
                                   point, start, count, dest)
            self.journal.append(payload)
            state.current = new
            return self.journal.count

    def lock(self):
        with self.gate:
            s = self.state
            s.require()
            if s.frozen is None:
                lock_print(self.root, self.io, self.journal.count, s.current)
                s.frozen = self.journal.count, s.current
            revision, track = s.frozen
            return Point(s.source, track, revision)

    def collect(self):
        """Last signed work track and the audio only it needs; caller holds gate."""
        s = self.state
        s.require()
        if s.frozen is None:
            raise ValueError('not locked')
        work = Point(s.source, s.current, self.journal.count)
        seen = set(s.frozen[1].ids)
        keys = []
        for key in work.track.ids:
            if key not in seen:
                seen.add(key)
                keys.append(key)
        return work, tuple(keys), b''.join(s.source.frames[key] for key in keys)
