"""保底和冷却要一起算：刚出过稀有就压住，攒够保底也要等冷却结束。

领域规则：
- 稀有命中后进入 ``rare_lock`` 次冷却；冷却期内只能命中非稀有，
  即使保底已经攒够也不得返回稀有。
- 保底计数 ``pity`` 记录连续未出稀有次数（冷却期内的未命中同样累加）。
- 保底保证冷却之外再连续 ``pity_cap`` 次未出稀有即强制，因此连续未出稀有
  累计到 ``pity_cap + rare_lock`` 次时（冷却此刻必然已结束）立即强制返回
  一个稀有；强制命中同样重新进入冷却并清零保底。

结构性要求的四张结构（类级共享，测试中每次构造返回同一个奖池单例）：
1. 累积权重数组 ``_cum``（另维护非稀有/稀有两个子池的累积数组与下标表）；
2. 稀有下标表 ``_rare``；
3. 保底计数 ``_pity``（连续未出稀有次数）；
4. 冷却计数 ``_lock``（剩余冷却次数）。
命中判定一律使用 ``bisect`` 二分，避免逐物品线性累加，保证十万次抽取的性能。
"""

import math
from bisect import bisect_right

_singleton = None


class LootPityLock:
    """带保底与冷却的加权抽奖池。

    物品表与保底/冷却状态保存在类级结构中，同一次测试里反复构造拿到的是
    同一个共享奖池；测试边界由 ``reset_pool`` 清空（见 conftest 钩子）。
    """

    # —— 结构性要求的四张结构（类级共享）——
    _cum = []      # 累积权重数组
    _rare = []     # 稀有下标表
    _pity = 0      # 保底计数：连续未出稀有次数
    _lock = 0      # 冷却计数：剩余冷却次数

    # —— 辅助结构 ——
    _items = []
    _index = {}
    _is_rare = []
    _total = 0.0
    _nr_idx = []     # 非稀有物品在全量表中的下标
    _nr_cum = []     # 非稀有子池累积权重
    _rare_cum = []   # 稀有子池累积权重
    _nr_total = 0.0
    _rare_total = 0.0

    def __new__(cls, pity_cap, rare_lock):
        global _singleton
        if type(pity_cap) is not int or pity_cap <= 0:
            raise ValueError("pity_cap must be a positive integer")
        if type(rare_lock) is not int or rare_lock <= 0:
            raise ValueError("rare_lock must be a positive integer")
        if _singleton is None:
            _singleton = super().__new__(cls)
            _singleton._cap = pity_cap
            _singleton._rare_lock_param = rare_lock
        return _singleton

    @classmethod
    def reset_pool(cls):
        """清空共享奖池与保底/冷却状态（测试隔离用）。"""
        global _singleton
        cls._cum = []
        cls._rare = []
        cls._pity = 0
        cls._lock = 0
        cls._items = []
        cls._index = {}
        cls._is_rare = []
        cls._total = 0.0
        cls._nr_idx = []
        cls._nr_cum = []
        cls._rare_cum = []
        cls._nr_total = 0.0
        cls._rare_total = 0.0
        _singleton = None

    def add(self, item, weight, rare):
        """登记一个物品；重复名称返回 False，非法参数抛 ValueError。"""
        if not isinstance(item, str) or item == "":
            raise ValueError("item must be a non-empty string")
        if item in type(self)._index:
            return False
        if (
            not isinstance(weight, (int, float))
            or isinstance(weight, bool)
            or not weight > 0
            or not math.isfinite(weight)
        ):
            raise ValueError("weight must be a positive finite number")
        if type(rare) is not bool:
            raise ValueError("rare must be a bool")

        cls = type(self)
        idx = len(cls._items)
        w = float(weight)
        cls._items.append(item)
        cls._index[item] = idx
        cls._is_rare.append(rare)

        cls._total += w
        cls._cum.append(cls._total)

        if rare:
            cls._rare.append(idx)
            cls._rare_total += w
            cls._rare_cum.append(cls._rare_total)
        else:
            cls._nr_idx.append(idx)
            cls._nr_total += w
            cls._nr_cum.append(cls._nr_total)
        return True

    def roll(self, u):
        """按 u∈[0,1) 抽取一次，返回命中物品名。"""
        if (
            not isinstance(u, (int, float))
            or isinstance(u, bool)
            or math.isnan(u)
            or not (0.0 <= u < 1.0)
        ):
            raise ValueError("u must be a finite number in [0, 1)")
        cls = type(self)
        if not cls._items:
            raise ValueError("cannot roll on an empty pool")

        # 冷却期：先消耗一层冷却，本次不得返回稀有（即使保底已攒够）。
        # 保底计数仍随每次未出稀有累加；但强制稀有要等冷却完整走完之后才会触发。
        if cls._lock > 0:
            cls._lock -= 1
            if not cls._nr_idx:
                raise ValueError("no non-rare item available during cooldown")
            target = u * cls._nr_total
            j = bisect_right(cls._nr_cum, target)
            if j >= len(cls._nr_idx):
                j = len(cls._nr_idx) - 1
            cls._pity += 1
            return cls._items[cls._nr_idx[j]]

        # 冷却已结束：保底条件仍成立，立即强制稀有。
        # 阈值为 cap + rare_lock：稀有之后的 rare_lock 次未命中由冷却强制压住，
        # 保底保证冷却之外再连续 cap 次未出稀有；故连续未出稀有累计到
        # cap + rare_lock（此刻冷却必然已结束）时立即强制。
        if cls._pity >= self._cap + self._rare_lock_param and cls._rare:
            return self._force_rare(u)

        # 普通加权抽取：二分定位累积权重区间。
        target = u * cls._total
        j = bisect_right(cls._cum, target)
        if j >= len(cls._items):
            j = len(cls._items) - 1

        if cls._is_rare[j]:
            cls._pity = 0
            cls._lock = self._rare_lock_param
        else:
            cls._pity += 1
        return cls._items[j]

    def _force_rare(self, u):
        """保底触发：在稀有子池中按权重二分强制选出一个稀有物品。"""
        cls = type(self)
        target = u * cls._rare_total
        j = bisect_right(cls._rare_cum, target)
        if j >= len(cls._rare):
            j = len(cls._rare) - 1
        idx = cls._rare[j]
        cls._pity = 0
        cls._lock = self._rare_lock_param
        return cls._items[idx]

    def pity(self):
        """返回连续未出稀有次数。"""
        return type(self)._pity

    def lock(self):
        """返回剩余冷却次数。"""
        return type(self)._lock

    def items(self):
        """返回已登记物品数。"""
        return len(type(self)._items)
