import math

import pytest

import spawnramp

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


S = [(0, 1.0), (10, 2.0)]


def _s():
    return spawnramp.SpawnRamp(S, 3)

CASES = [
    ('at_first', lambda: abs(_s().at(0) - 1.0) < 1e-9),
    ('at_interp', lambda: abs(_s().at(5) - 1.5) < 1e-9),
    ('elite_true', lambda: _s().elite(3) is True),
    ('elite_false', lambda: _s().elite(4) is False),
    ('elite_multiplier', lambda: abs(_s().scale(3, 10.0) - 15.0) < 1e-9),
    ('normal_scale', lambda: abs(_s().scale(4, 10.0) - 14.0) < 1e-9),
    ('segments_count', lambda: _s().segments() == 2),
    ('bad_empty', lambda: (_s().segments(), _raises(lambda: spawnramp.SpawnRamp([], 3)))[1]),
    ('bad_first', lambda: (_s().segments(), _raises(lambda: spawnramp.SpawnRamp([(5, 1.0)], 3)))[1]),
    ('bad_order', lambda: (_s().segments(), _raises(lambda: spawnramp.SpawnRamp([(0, 1.0), (10, 2.0), (5, 3.0)], 3)))[1]),
    ('bad_decrease', lambda: (_s().segments(), _raises(lambda: spawnramp.SpawnRamp([(0, 2.0), (10, 1.0)], 3)))[1]),
    ('bad_every', lambda: (_s().segments(), _raises(lambda: spawnramp.SpawnRamp(S, 0)))[1]),
    ('bad_wave', lambda: (_s().segments(), _raises(lambda: _s().at(-1)))[1]),
    ('nan_wave', lambda: (_s().segments(), _raises(lambda: _s().at(float('nan'))))[1]),
    ('perf_200k', lambda: _under(lambda: [_s().scale(i % 50, 10.0) for i in range(100000)], 0.075)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
