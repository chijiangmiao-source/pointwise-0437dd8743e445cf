from checks.scene import partial, handoff, matches, require


def main():
    partial()
    require(matches(handoff(True), True), 'control handoff')
    original, card, night, _ = handoff()
    require(original == card == night, 'handoff disagreement')


if __name__ == '__main__':
    main()
