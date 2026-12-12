from pathlib import Path
from .card import Card
from .device import Device
from .recording import install
from .studio import Roll


def takeover(path, directory):
    point = Card(path).point()
    audio = b''.join(point.source.render(point.track))
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=True)
    if any(root.iterdir()):
        raise FileExistsError(root)
    install(root, Device(), audio, point.track)
    return Roll(root)
