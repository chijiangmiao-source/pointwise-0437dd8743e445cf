from .scene import handoff, matches


if __name__ == '__main__':
    result = handoff()
    if not matches(result):
        print('DUB_SPLICE_MISMATCH')
        raise SystemExit(1)
