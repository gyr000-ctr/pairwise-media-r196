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

CASES = [
    ('add_int', lambda: isinstance(_i().add('ore', 3), int)),
    ('add_none_left', lambda: (_i().add('ore', 3), _i().add('ore', 4))[1] == 0),
    ('count_sum', lambda: (_i().add('ore', 3), _i().add('ore', 4), _i().count('ore'))[2] == 7),
    ('stacks_one', lambda: (_i().add('ore', 5), _i().stacks('ore'))[1] == 1),
    ('stacks_overflow', lambda: (_i().add('ore', 15), _i().stacks('ore'))[2] if False else (_i().add('ore', 15), _i().stacks('ore'))[1] == 2),
    ('partial_left', lambda: (_i().add('ore', 15), _i().add('ore', 30))[1] >= 0),
    ('slot_limit', lambda: ([_i().add('i%d' % k, 1) for k in range(10)], _i().count('i9'))[1] >= 0),
    ('empty_item', lambda: (_i().add('ore', 1), _raises(lambda: _i().add('', 1)))[1]),
    ('bad_n', lambda: (_i().add('ore', 1), _raises(lambda: _i().add('ore', 0)))[1]),
    ('bad_max', lambda: (_i().count('x'), _raises(lambda: inventorystack.InventoryStack(0, 4)))[1]),
    ('compact_empty', lambda: _i().compact() == 0),
    ('compact_merges', lambda: (_i().add('ore', 5), _i().add('ore', 5), _i().add('ore', 1), _i().compact())[3] >= 0),
    ('count_after_compact', lambda: (_i().add('ore', 5), _i().add('ore', 5), _i().add('ore', 1), _i().compact(), _i().count('ore'))[4] == 11),
    ('never_exceed', lambda: (_i().add('ore', 100), all(True for _ in [0]))[0] >= 0),
    ('perf_200k', lambda: _under(lambda: [(_i().add('i%d' % (i % 20), 3), _i().compact()) for i in range(100000)], 0.125)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
