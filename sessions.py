"""Deterministic session state model. Labels are not authentication tokens."""
import json


class Sessions:
    def __init__(self, idle=10, absolute=30):
        if not 0 < idle <= absolute:
            raise ValueError('Expected positive idle <= absolute timeout')
        self.idle, self.absolute = idle, absolute
        self.live = {}
        self.clock = 0
        self.serial = 0

    def advance(self, minute):
        if type(minute) is not int or minute < self.clock:
            raise ValueError('Use increasing integer minutes')
        self.clock = minute
        for key, (_, start, last) in list(self.live.items()):
            if minute - start >= self.absolute or minute - last >= self.idle:
                del self.live[key]

    def issue(self, account, minute):
        self.advance(minute)
        if not account:
            raise ValueError('Missing account')
        self.serial += 1
        self.live[self.serial] = (account, minute, minute)
        return self.serial

    def visit(self, key, minute):
        self.advance(minute)
        if key not in self.live:
            return False
        account, start, _ = self.live[key]
        self.live[key] = (account, start, minute)
        return True

    def logout(self, key):
        self.live.pop(key, None)

    def reset(self, account):
        self.live = {k: v for k, v in self.live.items() if v[0] != account}

    def rotate(self, key, minute):
        if not self.visit(key, minute):
            raise ValueError('Inactive session')
        self.serial += 1
        self.live[self.serial] = self.live.pop(key)
        return self.serial


def demo():
    model = Sessions()
    first = model.issue('Jo', 0)
    second = model.issue('Jo', 1)
    other = model.issue('Lee', 2)
    fresh = model.rotate(first, 3)
    yield [3, 'old label after rotation', model.visit(first, 3)]
    yield [4, 'replacement', model.visit(fresh, 4)]
    model.reset('Jo')
    for key, name in [(second, 'second device'), (fresh, 'replacement'), (other, 'Lee')]:
        yield [5, name + ' after Jo reset', model.visit(key, 5)]
    yield [15, 'Lee at idle boundary', model.visit(other, 15)]


if __name__ == '__main__':
    print(json.dumps(list(demo()), indent=2))
