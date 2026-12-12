from .errors import NoSpace

CAPACITY = 12 * 1024 * 1024
BLOCK = 4096


class CardWriter:
    def __init__(self, file, device):
        self.file = file
        self.io = device
        self.buf = bytearray()
        self.used = 0

    def _flush(self):
        mid = BLOCK // 2
        self.io.write(self.file, self.buf[:mid], 'card')
        if len(self.buf) >= mid:
            self.io.mark('press.half', self.file)
            self.io.write(self.file, self.buf[mid:], 'card')
        self.buf.clear()

    def push(self, data):
        if self.used + len(data) > CAPACITY:
            raise NoSpace('card full')
        self.used += len(data)
        view = memoryview(data)
        while view:
            n = min(len(view), BLOCK - len(self.buf))
            self.buf.extend(view[:n])
            view = view[n:]
            if len(self.buf) == BLOCK:
                self._flush()

    def finish(self):
        if self.buf:
            self._flush()
