import os
from .commit import sync_dir
from .errors import BadMedia
from .slots import PAGE, seal, unseal


class Journal:
    def __init__(self, root, device):
        self.path = root / 'cuts'
        self.io = device
        if not self.path.exists():
            self.path.touch()
            sync_dir(root)
        with self.path.open('r+b', buffering=0) as f:
            self.count, tail = divmod(os.fstat(f.fileno()).st_size, PAGE)
            if tail:
                f.truncate(self.count * PAGE)
                os.fsync(f.fileno())

    def since(self, revision):
        if not 0 <= revision <= self.count:
            raise BadMedia('lost cuts')
        with self.path.open('rb') as f:
            f.seek(revision * PAGE)
            for seq in range(revision + 1, self.count + 1):
                yield unseal(seq, f.read(PAGE))

    def append(self, payload):
        page = seal(self.count + 1, payload)
        with self.path.open('ab', buffering=0) as f:
            self.io.write(f, page[:PAGE//2], 'paste')
            self.io.mark('paste.half', f)
            self.io.write(f, page[PAGE//2:], 'paste')
            os.fsync(f.fileno())
            self.count += 1
            self.io.mark('paste.durable', f)
