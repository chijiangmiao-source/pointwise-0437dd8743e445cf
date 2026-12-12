from pathlib import Path
from .errors import BadMedia
from .pcm import FRAMES, WIDTH


def frames(path):
    with Path(path).open('rb') as f:
        left = FRAMES
        while left:
            count = min(25, left)
            second = f.read(count * WIDTH)
            if len(second) != count * WIDTH:
                raise BadMedia('short projection')
            for offset in range(0, len(second), WIDTH):
                yield second[offset:offset+WIDTH]
            left -= count


def play(path):
    return b''.join(frames(path))
