import math

import pytest

import questchain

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


def _q():
    return questchain.QuestChain()

CASES = [
    ('add_bool', lambda: isinstance(_q().add_quest('q1', ['kill'], []), bool)),
    ('state_active', lambda: (_q().add_quest('q1', ['kill'], []), _q().state('q1'))[1] == 'active'),
    ('advance_done', lambda: (_q().add_quest('q1', ['kill'], []), _q().advance('kill', 1))[1] == ['q1']),
    ('state_done', lambda: (_q().add_quest('q1', ['kill'], []), _q().advance('kill', 1), _q().state('q1'))[2] == 'done'),
    ('locked_state', lambda: (_q().add_quest('q1', ['kill'], []), _q().add_quest('q2', ['loot'], ['q1']), _q().state('q2'))[2] == 'locked'),
    ('locked_ignores', lambda: (_q().add_quest('q1', ['kill'], []), _q().add_quest('q2', ['loot'], ['q1']), _q().advance('loot', 1), _q().progress('q2'))[3] == 0),
    ('unlock_after', lambda: (_q().add_quest('q1', ['kill'], []), _q().add_quest('q2', ['loot'], ['q1']), _q().advance('kill', 1), _q().state('q2'))[3] == 'active'),
    ('available_list', lambda: (_q().add_quest('q1', ['kill'], []), _q().available())[1] == ['q1']),
    ('two_goals', lambda: (_q().add_quest('q1', ['a', 'b'], []), _q().advance('a', 1), _q().progress('q1'))[2] == 1),
    ('dup_qid', lambda: (_q().add_quest('q1', [], []), _q().add_quest('q1', [], []))[1] is False),
    ('empty_qid', lambda: (_q().add_quest('q1', [], []), _raises(lambda: _q().add_quest('', [], [])))[1]),
    ('unknown_prereq', lambda: (_q().add_quest('q1', [], []), _raises(lambda: _q().add_quest('q2', [], ['zz'])))[1]),
    ('available_after_unlock', lambda: (_q().add_quest('q1', ['kill'], []), _q().add_quest('q2', ['loot'], ['q1']), _q().advance('kill', 1), 'q2' in _q().available())[3]),
    ('bad_n', lambda: (_q().add_quest('q1', ['a'], []), _raises(lambda: _q().advance('a', 0)))[1]),
    ('perf_200k', lambda: _under(lambda: ([_q().add_quest('q%d' % i, ['g%d' % (i % 500)], [] if i < 500 else ['q%d' % (i - 500)]) for i in range(5000)] and [_q().advance('g%d' % (i % 500), 1) for i in range(100000)] and 1), 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
