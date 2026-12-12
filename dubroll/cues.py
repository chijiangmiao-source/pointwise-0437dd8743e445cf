from struct import Struct
from .errors import BadMedia
from .pcm import FRAMES, WIDTH
from .track import Track, LABELS

HEAD = Struct('<QQ')
COUNT = Struct('<H')
FIXED = HEAD.size + 2 * LABELS.size


def encode(review, work, keys=()):
    keys = tuple(keys)
    body = HEAD.pack(review.revision, work.revision)
    body += review.track.pack() + work.track.pack() + COUNT.pack(len(keys))
    return body + Struct('<%dH' % len(keys)).pack(*keys)


def decode(data):
    if len(data) < FIXED + COUNT.size:
        raise BadMedia('cue length')
    lock, final = HEAD.unpack_from(data)
    if final < lock:
        raise BadMedia('cue order')
    first = Track.read(data[HEAD.size:HEAD.size+LABELS.size])
    last = Track.read(data[HEAD.size+LABELS.size:FIXED])
    count, = COUNT.unpack_from(data, FIXED)
    cut = FIXED + COUNT.size
    if cut + 2 * count > len(data) or count > FRAMES:
        raise BadMedia('cue length')
    keys = Struct('<%dH' % count).unpack(data[cut:cut+2*count]) if count else ()
    if len(set(keys)) != len(keys) or any(key >= FRAMES for key in keys):
        raise BadMedia('cue originals')
    audio = data[cut+2*count:]
    if len(audio) != count * WIDTH:
        raise BadMedia('cue audio')
    return (lock, first), (final, last), keys, audio
