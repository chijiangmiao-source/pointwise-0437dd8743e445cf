from hashlib import sha256
from struct import Struct
from .errors import BadMedia

PAGE = 4096
HEAD = Struct('<4sQH')
BODY = PAGE - 32


def seal(number, payload):
    if not payload or len(payload) > BODY - HEAD.size:
        raise ValueError('edit slot overflow')
    data = HEAD.pack(b'DUB1', number, len(payload)) + payload
    data = data.ljust(BODY, bytes(1))
    return data + sha256(data).digest()


def unseal(number, data):
    if len(data) != PAGE or sha256(data[:BODY]).digest() != data[BODY:]:
        raise BadMedia('edit checksum')
    magic, seq, length = HEAD.unpack_from(data)
    if (magic, seq) != (b'DUB1', number) or not 0 < length <= BODY - HEAD.size:
        raise BadMedia('edit sequence')
    return data[HEAD.size:HEAD.size+length]
