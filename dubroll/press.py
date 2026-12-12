from hashlib import sha256
from .cardio import CardWriter
from .commit import publish, stage
from .cues import encode
from .seal import END


def deliver(roll):
    with roll.writer:
        path = roll.root / 'review.card'
        if path.exists():
            return path
        review = roll.lock()
        approved = b''.join(review.source.render(review.track))
        while True:
            with roll.gate:
                work, keys, audio = roll.collect()
                stamp = roll.journal.count
            body = encode(review, work, keys) + audio
            with stage(path) as f:
                sink = CardWriter(f, roll.io)
                sink.push(approved)
                sink.push(body)
                sink.push(END.pack(b'DUBC', sink.used, sha256(approved + body).digest()))
                sink.finish()
                with roll.gate:
                    if roll.journal.count != stamp:
                        continue
                    publish(f, path)
                    roll.io.mark('card.durable', f)
                    return path
