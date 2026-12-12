import os
from contextlib import contextmanager


def sync_dir(root):
    fd = os.open(root, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


@contextmanager
def stage(path):
    tmp = path.with_name(path.name + '.part')
    try:
        with tmp.open('wb', buffering=0) as f:
            yield f
    finally:
        tmp.unlink(missing_ok=True)


def publish(file, path):
    os.fsync(file.fileno())
    os.replace(file.name, path)
    sync_dir(path.parent)
