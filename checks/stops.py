import json
import os
import signal
import subprocess
import sys
from dubroll import Roll, deliver
from .fixtures import Hold, booth, sample


def child(root, action, control):
    hold = Hold()
    observed = {}
    target = None
    before = 0

    def stop(name, size):
        observed.update(stop=name, size=size, written=roll.io.total('paste') - before)
        print(json.dumps(observed), flush=True)
        os.kill(os.getpid(), signal.SIGKILL)

    def hook(event):
        hold(event)
        if event.name == target:
            stop(event.name, event.size)

    if action == 'publish':
        hold.release.set()
        roll = Roll(root, hook)
        target = 'card.durable'
        deliver(roll)
    else:
        roll, p = booth(root, hook, control)
        with hold.printing(roll):
            observed['paused'] = hold.size
            before = roll.io.total('paste')
            if action == 'half':
                target = 'paste.half'
            roll.paste(p, 1, 2, 2)
            q = roll.point()
            observed.update(old=sample(p.listen(), 1), new=sample(q.listen(), 2),
                            first=roll.io.total('paste') - before)
            before = roll.io.total('paste')
            if action == 'ink':
                target = 'paste.durable'
            roll.paste(q, 2, 2, 3)
            if action == 'during':
                stop('press.half', hold.size)
    raise RuntimeError('interruption not reached')


def interrupt(root, action, control=False):
    command = [sys.executable, '-B', '-m', 'checks.stops', str(root), action, str(int(control))]
    proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=60, text=True)
    if proc.returncode != -signal.SIGKILL:
        raise RuntimeError((proc.returncode, proc.stdout, proc.stderr))
    got = json.loads(proc.stdout)
    expected = {'half': 'paste.half', 'ink': 'paste.durable',
                'during': 'press.half', 'publish': 'card.durable'}
    if got['stop'] != expected[action]:
        raise RuntimeError(got)
    return got


if __name__ == '__main__':
    child(sys.argv[1], sys.argv[2], sys.argv[3] == '1')
