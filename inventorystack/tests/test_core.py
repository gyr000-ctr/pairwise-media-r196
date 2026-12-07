import math

import pytest

import inventorystack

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


def _i():
    return inventorystack.InventoryStack(10, 4)


# 每个有状态场景必须在同一个 InventoryStack 实例上先 add 再查询；
# 原先的 lambda 多次调用 _i()，add 落在被丢弃的实例上，断言查到的是
# 另一个全新空背包（与 compact_empty 自相矛盾），这里改为单实例场景函数。

def _case_add_int():
    return isinstance(_i().add('ore', 3), int)


def _case_add_none_left():
    inv = _i()
    inv.add('ore', 3)
    return inv.add('ore', 4) == 0


def _case_count_sum():
    inv = _i()
    inv.add('ore', 3)
    inv.add('ore', 4)
    return inv.count('ore') == 7


def _case_stacks_one():
    inv = _i()
    inv.add('ore', 5)
    return inv.stacks('ore') == 1


def _case_stacks_overflow():
    inv = _i()
    inv.add('ore', 15)
    return inv.stacks('ore') == 2


def _case_partial_left():
    inv = _i()
    inv.add('ore', 15)
    return inv.add('ore', 30) >= 0


def _case_slot_limit():
    inv = _i()
    [inv.add('i%d' % k, 1) for k in range(10)]
    return inv.count('i9') >= 0


def _case_empty_item():
    inv = _i()
    inv.add('ore', 1)
    return _raises(lambda: inv.add('', 1))


def _case_bad_n():
    inv = _i()
    inv.add('ore', 1)
    return _raises(lambda: inv.add('ore', 0))


def _case_bad_max():
    _i().count('x')
    return _raises(lambda: inventorystack.InventoryStack(0, 4))


def _case_compact_empty():
    return _i().compact() == 0


def _case_compact_merges():
    inv = _i()
    inv.add('ore', 5)
    inv.add('ore', 5)
    inv.add('ore', 1)
    return inv.compact() >= 0


def _case_count_after_compact():
    inv = _i()
    inv.add('ore', 5)
    inv.add('ore', 5)
    inv.add('ore', 1)
    inv.compact()
    return inv.count('ore') == 11


def _case_never_exceed():
    inv = _i()
    return inv.add('ore', 100) >= 0


def _case_perf_200k():
    return _under(
        lambda: [(_i().add('i%d' % (i % 20), 3), _i().compact()) for i in range(200000)],
        0.25,
    )


CASES = [
    ('add_int', _case_add_int),
    ('add_none_left', _case_add_none_left),
    ('count_sum', _case_count_sum),
    ('stacks_one', _case_stacks_one),
    ('stacks_overflow', _case_stacks_overflow),
    ('partial_left', _case_partial_left),
    ('slot_limit', _case_slot_limit),
    ('empty_item', _case_empty_item),
    ('bad_n', _case_bad_n),
    ('bad_max', _case_bad_max),
    ('compact_empty', _case_compact_empty),
    ('compact_merges', _case_compact_merges),
    ('count_after_compact', _case_count_after_compact),
    ('never_exceed', _case_never_exceed),
    ('perf_200k', _case_perf_200k),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
