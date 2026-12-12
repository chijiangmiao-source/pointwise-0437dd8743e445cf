import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from dubroll import Card, Roll, deliver, play, takeover
from .fixtures import SPEECH, audio, ids, sample
from .stops import interrupt


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def partial():
    with TemporaryDirectory() as d:
        root = Path(d) / 'booth'
        event = interrupt(root, 'half')
        current = Roll(root)
        now = current.point().listen()
        expected = ids([0, 0, 2, 3, 4])
        require(event['written'] == 2048 and now.ids == expected and
                now.pcm == audio(SPEECH, expected), 'partial edit became visible')
        print('回贴中断实写%d字节 重开前五帧=%s' % (event['written'], list(now.ids[:5])))
        current.paste(current.point(), 2, 1, 0)
        path = deliver(current)
        require(Card(path).point().listen().ids == ids([2, 0, 2, 3, 4]), 'retry lost')
        require(play(path) == now.pcm, 'approval changed')


def handoff(control=False, action='ink'):
    with TemporaryDirectory() as d:
        root = Path(d) / 'booth'
        event = interrupt(root, action, control)
        print('压实停在%d字节 旧点第1帧=%d 新点第2帧=%d' %
              (event['paused'], event['old'], event['new']))
        require(event['paused'] == 2048 and (event['old'], event['new']) == (1500, 1500), 'points')
        require(0 < event['first'] <= 4096 and 0 < event['written'] <= 4096, 'write budget')
        recovered = Roll(root).point().listen()
        print('原卷重开 前五帧=%s 跳差=%d码' % (list(recovered.ids[:5]), recovered.jump))
        seal = interrupt(root, 'publish')
        path = (root / 'review.card').replace(Path(d) / 'night.card')
        shutil.rmtree(root)
        require(seal['size'] == path.stat().st_size <= 12 * 1024 * 1024, 'card size')
        raw = play(path)
        card = Card(path)
        locked = card.review().listen()
        approved = ids([0, 1, 2, 3, 0] if control else [0, 0, 2, 3, 4])
        require(locked.ids == approved and raw == locked.pcm == audio(SPEECH, approved), 'projection')
        print('交卡生效未回执 离卷顺播%d字节 送审第1帧=%d' % (len(raw), sample(locked, 1)))
        work = card.point().listen()
        print('接班前五帧=%s 跳差=%d码 复听=%s' % (list(work.ids[:5]), work.jump, work.relisten))
        night = Path(d) / 'night'
        desk = takeover(path, night)
        carried = desk.point().listen()
        desk.paste(desk.point(), 2, 1, 5)
        resumed = Roll(night).point().listen()
        print('夜班再贴 重开第5帧=%d' % sample(resumed, 5))
        return recovered, work, carried, resumed


def matches(result, control=False):
    expected = ids([0, 1 if control else 0, 1, 1, 2])
    for report in result[:3]:
        if (report.ids != expected or report.pcm != audio(SPEECH, expected)
                or report.jump != 1400 or not report.relisten):
            return False
    final = expected[:5] + (1,) + expected[6:]
    return result[3].ids == final and result[3].pcm == audio(SPEECH, final)
