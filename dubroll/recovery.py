from dataclasses import dataclass
from .errors import BadMedia, Unrecorded
from .freeze import read_print
from .recording import load
from .splice import replay


@dataclass
class Session:
    source: object = None
    current: object = None
    frozen: object = None

    def require(self):
        if self.source is None:
            raise Unrecorded('未录音')


def recover(root, journal):
    frozen = read_print(root)
    if not (root / 'session').exists():
        if frozen or journal.count:
            raise BadMedia('lost recording')
        return Session()
    source, original = load(root)
    revision, track = frozen or (0, original)
    for payload in journal.since(revision):
        track = replay(track, payload)
    if not set(track.ids).issubset(source.frames):
        raise BadMedia('incomplete timeline')
    return Session(source, track, frozen)
