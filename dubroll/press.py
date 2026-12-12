from .cardio import CardWriter
from .commit import publish, stage
from .cues import encode
from .seal import write_image


def parts(review, work):
    yield from review.source.render(review.track)
    yield encode(review, work)


def deliver(roll):
    with roll.writer:
        path = roll.root / 'review.card'
        if path.exists():
            return path
        review = roll.lock()
        work = roll.point()
        with stage(path) as f:
            write_image(CardWriter(f, roll.io), parts(review, work))
            with roll.gate:
                publish(f, path)
                roll.io.mark('card.durable', f)
        return path
