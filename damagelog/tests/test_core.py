import math

import pytest

import damagelog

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


def _d():
    return damagelog.DamageLog(10.0)

CASES = [
    ('hit_bool', lambda: isinstance(_d().hit('a', 5.0, 0.0), bool)),
    ('dps_one', lambda: (_d().hit('a', 5.0, 0.0), abs(_d().dps(0.0) - 0.5) < 1e-9)[1]),
    ('dps_two', lambda: (_d().hit('a', 5.0, 0.0), _d().hit('b', 5.0, 0.0), abs(_d().dps(0.0) - 1.0) < 1e-9)[2]),
    ('expired_excluded', lambda: (_d().hit('a', 5.0, 0.0), abs(_d().dps(20.0)) < 1e-9)[1]),
    ('window_edge', lambda: (_d().hit('a', 5.0, 0.0), abs(_d().dps(10.0) - 0.5) < 1e-9)[1]),
    ('total_accumulates', lambda: (_d().hit('a', 5.0, 0.0), _d().hit('a', 3.0, 1.0), _d().total('a'))[2] == 8.0),
    ('total_unknown', lambda: _d().total('zz') == 0.0),
    ('prune_counts', lambda: (_d().hit('a', 1.0, 0.0), _d().prune(100.0))[1] >= 1),
    ('entries_grow', lambda: (_d().hit('a', 1.0, 0.0), _d().entries())[1] == 1),
    ('empty_dps', lambda: _d().dps(0.0) == 0.0),
    ('empty_source', lambda: (_d().hit('a', 1.0, 0.0), _raises(lambda: _d().hit('', 1.0, 0.0)))[1]),
    ('negative_amount', lambda: (_d().hit('a', 1.0, 0.0), _raises(lambda: _d().hit('a', -1.0, 0.0)))[1]),
    ('negative_time', lambda: (_d().hit('a', 1.0, 0.0), _raises(lambda: _d().hit('a', 1.0, -1.0)))[1]),
    ('nan_time', lambda: (_d().hit('a', 1.0, 0.0), _raises(lambda: _d().hit('a', 1.0, float('nan'))))[1]),
    ('perf_200k', lambda: _under(lambda: [(_d().hit('s%d' % (i % 20), 1.0, float(i) * 0.01), _d().dps(float(i) * 0.01)) for i in range(100000)], 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
