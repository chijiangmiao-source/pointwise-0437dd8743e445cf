from hashlib import sha256
from .commit import publish, stage
from .errors import BadMedia
from .pcm import FRAMES, RAW
from .source import Source
from .track import LABELS, Track


def install(root, device, audio, track=None):
    path = root / 'session'
    if path.exists():
        raise FileExistsError(path)
    if not isinstance(audio, bytes) or len(audio) != RAW:
        raise ValueError('two minutes of PCM required')
    track = track or Track(tuple(range(FRAMES)))
    source = Source(track, audio)
    body = track.pack() + audio
    with stage(path) as f:
        device.write(f, body, 'record')
        device.write(f, sha256(body).digest(), 'record')
        publish(f, path)
    return source, track


def load(root):
    data = (root / 'session').read_bytes()
    if len(data) != LABELS.size + RAW + 32 or sha256(data[:-32]).digest() != data[-32:]:
        raise BadMedia('recording checksum')
    track = Track.read(data[:LABELS.size])
    return Source(track, data[LABELS.size:-32]), track
