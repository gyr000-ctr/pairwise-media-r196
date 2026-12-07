"""难度曲线还要有精英波：每隔若干波必须来一波，系数在基础曲线之上再乘一个倍数。构造参数 segments 是升序 (起始波次, 系数) 序列（首段起点为 0、系数单调不减），elite_every 为正整数，否则抛 ValueError。at(wave) 返回基础系数；elite(wave) 返回是否精英波；scale(wave, base) 返回实际战力（精英波再乘 1.5）；segments() 返回段数。边界：段为空、首段起点非 0、起点非递增、系数非正或下降、elite_every 为 0、wave 为负或 NaN，都要给出确定行为；全部抛 ValueError。硬性能：二十万次 scale 调用总耗时不超过 150 毫秒；朴素做法每次线性扫全部段，必然超时。结构性要求：必须维护「段起点数组 + 系数数组」并用二分定位，段内只做一次线性插值。领域约束：wave 为正且能被 elite_every 整除时必须是精英波，精英波的实际战力必须等于基础系数乘 1.5 乘 base。"""

from bisect import bisect_right
from math import isfinite

__all__ = ["SpawnRamp"]

_ELITE_MULT = 1.5


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and isfinite(x)


class SpawnRamp:
    """难度曲线还要有精英波：每隔若干波必须来一波，系数在基础曲线之上再乘一个倍数。构造参数 segments 是升序 (起始波次, 系数) 序列（首段起点为 0、系数单调不减），elite_every 为正整数，否则抛 ValueError。at(wave) 返回基础系数；elite(wave) 返回是否精英波；scale(wave, base) 返回实际战力（精英波再乘 1.5）；segments() 返回段数。边界：段为空、首段起点非 0、起点非递增、系数非正或下降、elite_every 为 0、wave 为负或 NaN，都要给出确定行为；全部抛 ValueError。硬性能：二十万次 scale 调用总耗时不超过 150 毫秒；朴素做法每次线性扫全部段，必然超时。结构性要求：必须维护「段起点数组 + 系数数组」并用二分定位，段内只做一次线性插值。领域约束：wave 为正且能被 elite_every 整除时必须是精英波，精英波的实际战力必须等于基础系数乘 1.5 乘 base。"""

    def __init__(self, segments, elite_every):
        """构造"""
        segs = list(segments)
        if not segs:
            raise ValueError("segments must not be empty")
        if isinstance(elite_every, bool) or not isinstance(elite_every, int) or elite_every <= 0:
            raise ValueError("elite_every must be a positive integer")

        starts = []
        coefs = []
        prev_start = None
        prev_coef = None
        for item in segs:
            start, coef = item
            if not _is_num(start):
                raise ValueError("segment start must be a finite number")
            if not _is_num(coef) or coef <= 0:
                raise ValueError("segment coefficient must be a positive finite number")
            if prev_start is None:
                if start != 0:
                    raise ValueError("first segment must start at wave 0")
            else:
                if start <= prev_start:
                    raise ValueError("segment starts must be strictly increasing")
                if coef < prev_coef:
                    raise ValueError("segment coefficients must be non-decreasing")
            starts.append(start)
            coefs.append(coef)
            prev_start = start
            prev_coef = coef

        self._starts = starts
        self._coefs = coefs
        self._n = len(starts)
        self._every = elite_every

    def at(self, wave):
        """基础系数"""
        if wave < 0 or wave != wave:
            raise ValueError("wave must be a non-negative number")
        starts = self._starts
        i = bisect_right(starts, wave) - 1
        if i + 1 >= self._n:
            return self._coefs[i]
        s0 = starts[i]
        c0 = self._coefs[i]
        return c0 + (self._coefs[i + 1] - c0) * (wave - s0) / (starts[i + 1] - s0)

    def elite(self, wave):
        """是否精英"""
        if wave < 0 or wave != wave:
            raise ValueError("wave must be a non-negative number")
        return bool(wave > 0 and wave % self._every == 0)

    def scale(self, wave, base):
        """实际战力"""
        if wave < 0 or wave != wave:
            raise ValueError("wave must be a non-negative number")
        starts = self._starts
        i = bisect_right(starts, wave) - 1
        coefs = self._coefs
        if wave > 0 and wave % self._every == 0:
            # 精英波：段基础系数再乘 1.5
            return coefs[i] * (_ELITE_MULT * base)
        if i + 1 >= self._n:
            return coefs[i] * base
        s0 = starts[i]
        c0 = coefs[i]
        return (c0 + (coefs[i + 1] - c0) * (wave - s0) / (starts[i + 1] - s0)) * base

    def segments(self):
        """段数"""
        return self._n
