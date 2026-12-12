from struct import Struct
from .errors import BadMedia, NoSpace
from .pcm import LIMIT
from .track import span

CUT = Struct('<HH')


def payload(dest, clip):
    return CUT.pack(dest, len(clip)) + Struct('<%dH' % len(clip)).pack(*clip)


def replay(track, payload):
    if len(payload) < CUT.size:
        raise BadMedia('cut header')
    dest, count = CUT.unpack_from(payload)
    if not 1 <= count <= LIMIT or len(payload) != CUT.size + 2 * count:
        raise BadMedia('cut length')
    ids = Struct('<%dH' % count).unpack_from(payload, CUT.size)
    try:
        return track.cover(dest, ids)
    except ValueError as exc:
        raise BadMedia('cut range') from exc


def propose(current, frozen, source, point, start, count, dest):
    clip = point.pick(source, start, count)
    new = current.cover(dest, clip)
    if frozen and len(set(new.ids).difference(frozen[1].ids)) > LIMIT:
        raise NoSpace('supplement full')
    return new, payload(dest, clip)
