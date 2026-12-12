class Unrecorded(LookupError):
    pass


class NoSpace(ValueError):
    pass


class BadMedia(IOError):
    pass


class MissingAudio(BadMedia):
    pass
