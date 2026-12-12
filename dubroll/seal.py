from hashlib import sha256
from struct import Struct
from .cardio import CAPACITY
from .errors import BadMedia
from .pcm import RAW

END = Struct('<4sI32s')


def write_image(sink, parts):
    digest = sha256()
    for part in parts:
        digest.update(part)
        sink.push(part)
    sink.push(END.pack(b'DUBC', sink.used, digest.digest()))
    sink.finish()


def read_image(path):
    size = path.stat().st_size
    if not RAW + END.size <= size <= CAPACITY:
        raise BadMedia('card length')
    with path.open('rb') as f:
        body = f.read(size - END.size)
        signature, length, checksum = END.unpack(f.read(END.size))
    if signature != b'DUBC' or length != len(body) or checksum != sha256(body).digest():
        raise BadMedia('unsealed card')
    return body
