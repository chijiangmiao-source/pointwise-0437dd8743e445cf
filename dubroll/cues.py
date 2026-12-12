from struct import Struct
from .errors import BadMedia
from .track import Track, LABELS

HEAD = Struct('<QQ')
SIZE = HEAD.size + 2 * LABELS.size


def encode(review, work):
    epochs = HEAD.pack(review.revision, work.revision)
    return epochs + review.track.pack() + work.track.pack()


def decode(data):
    if len(data) != SIZE:
        raise BadMedia('cue length')
    lock, final = HEAD.unpack_from(data)
    if final < lock:
        raise BadMedia('cue order')
    first = Track.read(data[HEAD.size:HEAD.size+LABELS.size])
    last = Track.read(data[-LABELS.size:])
    return (lock, first), (final, last)
