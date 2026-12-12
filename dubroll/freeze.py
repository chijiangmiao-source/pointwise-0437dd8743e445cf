from hashlib import sha256
from struct import Struct
from .commit import stage, publish
from .errors import BadMedia
from .track import LABELS, Track

STAMP = Struct('<Q')


def lock_print(root, io, revision, track):
    body = STAMP.pack(revision) + track.pack()
    path = root / 'approved'
    with stage(path) as f:
        io.write(f, body + sha256(body).digest(), 'lock')
        publish(f, path)


def read_print(root):
    path = root / 'approved'
    if not path.exists():
        return None
    data = path.read_bytes()
    if len(data) != STAMP.size + LABELS.size + 32 or sha256(data[:-32]).digest() != data[-32:]:
        raise BadMedia('approval checksum')
    return STAMP.unpack_from(data)[0], Track.read(data[STAMP.size:-32])
