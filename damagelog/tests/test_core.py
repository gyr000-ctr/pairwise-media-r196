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

# 每个有状态场景必须在同一个 DamageLog 实例上先 hit 再查询；
# 原先的 lambda 多次调用 _d()，hit 落在被丢弃的实例上，断言查到的是
# 另一个全新空日志（与 empty_dps 自相矛盾），这里改为单实例场景函数。

def _case_hit_bool():
    return isinstance(_d().hit('a', 5.0, 0.0), bool)


def _case_dps_one():
    log = _d()
    log.hit('a', 5.0, 0.0)
    return abs(log.dps(0.0) - 0.5) < 1e-9


def _case_dps_two():
    log = _d()
    log.hit('a', 5.0, 0.0)
    log.hit('b', 5.0, 0.0)
    return abs(log.dps(0.0) - 1.0) < 1e-9


def _case_expired_excluded():
    log = _d()
    log.hit('a', 5.0, 0.0)
    return abs(log.dps(20.0)) < 1e-9


def _case_window_edge():
    log = _d()
    log.hit('a', 5.0, 0.0)
    return abs(log.dps(10.0) - 0.5) < 1e-9


def _case_total_accumulates():
    log = _d()
    log.hit('a', 5.0, 0.0)
    log.hit('a', 3.0, 1.0)
    return log.total('a') == 8.0


def _case_total_unknown():
    return _d().total('zz') == 0.0


def _case_prune_counts():
    log = _d()
    log.hit('a', 1.0, 0.0)
    return log.prune(100.0) >= 1


def _case_entries_grow():
    log = _d()
    log.hit('a', 1.0, 0.0)
    return log.entries() == 1


def _case_empty_dps():
    return _d().dps(0.0) == 0.0


def _case_empty_source():
    return (_d().hit('a', 1.0, 0.0), _raises(lambda: _d().hit('', 1.0, 0.0)))[1]


def _case_negative_amount():
    return (_d().hit('a', 1.0, 0.0), _raises(lambda: _d().hit('a', -1.0, 0.0)))[1]


def _case_negative_time():
    return (_d().hit('a', 1.0, 0.0), _raises(lambda: _d().hit('a', 1.0, -1.0)))[1]


def _case_nan_time():
    return (_d().hit('a', 1.0, 0.0), _raises(lambda: _d().hit('a', 1.0, float('nan'))))[1]


def _case_perf_200k():
    return _under(lambda: [(_d().hit('s%d' % (i % 20), 1.0, float(i) * 0.01), _d().dps(float(i) * 0.01)) for i in range(200000)], 0.3)


CASES = [
    ('hit_bool', _case_hit_bool),
    ('dps_one', _case_dps_one),
    ('dps_two', _case_dps_two),
    ('expired_excluded', _case_expired_excluded),
    ('window_edge', _case_window_edge),
    ('total_accumulates', _case_total_accumulates),
    ('total_unknown', _case_total_unknown),
    ('prune_counts', _case_prune_counts),
    ('entries_grow', _case_entries_grow),
    ('empty_dps', _case_empty_dps),
    ('empty_source', _case_empty_source),
    ('negative_amount', _case_negative_amount),
    ('negative_time', _case_negative_time),
    ('nan_time', _case_nan_time),
    ('perf_200k', _case_perf_200k),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
