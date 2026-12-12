import os
from collections import Counter
from dataclasses import dataclass
from threading import Lock


@dataclass(frozen=True)
class Event:
    name: str
    size: int


class Device:
    def __init__(self, hook=None):
        self.hook = hook
        self.guard = Lock()
        self.counts = Counter()

    def write(self, file, data, job):
        view = memoryview(data)
        while view:
            n = file.write(view)
            if not n:
                raise IOError('short write')
            with self.guard:
                self.counts[job] += n
            view = view[n:]

    def mark(self, name, file):
        if self.hook:
            self.hook(Event(name, os.fstat(file.fileno()).st_size))

    def total(self, job):
        with self.guard:
            return self.counts[job]
