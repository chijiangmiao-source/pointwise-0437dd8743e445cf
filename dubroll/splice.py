from struct import Struct
from .errors import NoSpace
from .pcm import LIMIT
from .track import span

CUT = Struct('<HHH')


def replay(track, payload):
    start, count, dest = CUT.unpack(payload)
    clip = track.ids[span(start, count)]
    return track.cover(dest, clip)


def propose(current, frozen, source, point, start, count, dest):
    clip = point.pick(source, start, count)
    new = current.cover(dest, clip)
    payload = CUT.pack(start, count, dest)
    if frozen:
        on_disk = replay(current, payload)
        if len(set(on_disk.ids).difference(frozen[1].ids)) > LIMIT:
            raise NoSpace('supplement full')
    return new, payload
