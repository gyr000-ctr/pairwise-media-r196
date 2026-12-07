import math

import pytest

import lootpitylock

def _raises(fn):
    try:
        fn()
    except Exception:
        return True
    return False


def _under(fn, limit):
    import time
    t0 = time.perf_counter()
    fn()
    return (time.perf_counter() - t0) <= limit


def _l():
    return lootpitylock.LootPityLock(2, 2)

CASES = [
    ('add_bool', lambda: isinstance(_l().add('a', 1.0, False), bool)),
    ('roll_normal', lambda: (_l().add('a', 1.0, False), _l().roll(0.0))[1] == 'a'),
    ('rare_direct', lambda: (_l().add('a', 1.0, False), _l().add('r', 1.0, True), _l().roll(0.75))[2] == 'r'),
    ('lock_after_rare', lambda: (_l().add('a', 1.0, False), _l().add('r', 1.0, True), _l().roll(0.75), _l().lock())[3] == 2),
    ('locked_no_rare', lambda: (_l().add('a', 1.0, False), _l().add('r', 1.0, True), _l().roll(0.75), _l().roll(0.75))[3] == 'a'),
    ('pity_grows', lambda: (_l().add('a', 1.0, False), _l().add('r', 1.0, True), _l().roll(0.75), _l().roll(0.0), _l().pity())[4] >= 1),
    ('pity_forced_after_lock', lambda: ([_l().add('a', 1.0, False), _l().add('r', 1.0, True), _l().roll(0.75)] and [_l().roll(0.0) for _ in range(4)], _l().roll(0.0))[1] == 'r'),
    ('lock_decrements', lambda: (_l().add('a', 1.0, False), _l().add('r', 1.0, True), _l().roll(0.75), _l().roll(0.0), _l().lock())[4] == 1),
    ('items_count', lambda: (_l().add('a', 1.0, False), _l().items())[1] == 1),
    ('dup_add', lambda: (_l().add('a', 1.0, False), _l().add('a', 1.0, False))[1] is False),
    ('empty_item', lambda: (_l().add('a', 1.0, False), _raises(lambda: _l().add('', 1.0, False)))[1]),
    ('bad_weight', lambda: (_l().add('a', 1.0, False), _raises(lambda: _l().add('b', 0.0, False)))[1]),
    ('bad_cap', lambda: (_l().items(), _raises(lambda: lootpitylock.LootPityLock(0, 2)))[1]),
    ('bad_lock', lambda: (_l().items(), _raises(lambda: lootpitylock.LootPityLock(2, 0)))[1]),
    ('perf_100k', lambda: _under(lambda: ([_l().add('i%d' % i, 1.0 + (i % 5), i % 50 == 0) for i in range(10000)] and [_l().roll((i % 100) / 100.0) for i in range(100000)] and 1), 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
