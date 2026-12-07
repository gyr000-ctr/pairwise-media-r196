"""滚动时间窗伤害统计。

两张核心结构：

1. ``_queue``：按时间戳非递减排列的环形记录队列（``collections.deque``，
   CPython 内部即为分块环形缓冲），每条记录为 ``(t, source, amount)``。
   窗口淘汰只从队头推进（``popleft``），每条记录至多入队/出队一次，
   因此所有淘汰操作的总代价是 O(n)，单次 ``dps``/``prune`` 摊还 O(1)。
2. ``_totals``：每来源累计伤害表（``source -> 累计 amount``），只增不减，
   不受窗口淘汰影响，``total(source)`` 返回全历史累计。

另有 ``_live`` 维护当前队列中全部记录的伤害和：队头淘汰时同步扣减，
故 ``dps(t)`` 只需 ``_live / window``，绝不重扫全部记录。

窗口为闭区间 ``[t - window, t]``：时间戳严格小于 ``t - window`` 的记录
才被淘汰，恰好落在下界的记录保留。
"""

import math
from collections import deque


class DamageLog:
    """按滚动时间窗统计伤害的日志。

    参数
    ----
    window:
        窗口长度（秒），必须是正的有限数（``int``/``float``），否则抛
        ``ValueError``。

    所有 ``hit`` 的入参都会校验：``source`` 必须是非空字符串；
    ``amount`` 与 ``t`` 必须是有限/非负数值（``NaN`` 视为非法）。
    非法输入一律抛 ``ValueError``；合法记录入队并返回 ``True``。
    """

    __slots__ = ("_window", "_queue", "_totals", "_live")

    def __init__(self, window):
        if not isinstance(window, (int, float)):
            raise ValueError("window 必须是正的有限数（秒）")
        try:
            w = float(window)
        except OverflowError:
            raise ValueError("window 必须是正的有限数（秒）") from None
        if not math.isfinite(w) or w <= 0.0:
            raise ValueError("window 必须是正的有限数（秒）")
        self._window = w
        # 按时间戳排序的环形记录队列：元素为 (t, source, amount)。
        self._queue = deque()
        # 每来源全历史累计表：source -> 累计伤害。
        self._totals = {}
        # 当前队列内记录的伤害总和（随队头淘汰同步维护）。
        self._live = 0.0

    # ------------------------------------------------------------------
    # 校验
    # ------------------------------------------------------------------
    @staticmethod
    def _nonneg(x, name):
        """校验 ``x`` 为可表示的非负数值，返回其 float 形式；否则 ValueError。"""
        if not isinstance(x, (int, float)):
            raise ValueError(f"{name} 必须是非负数值")
        try:
            xf = float(x)
        except OverflowError:
            raise ValueError(f"{name} 超出浮点可表示范围") from None
        if math.isnan(xf) or xf < 0.0:
            raise ValueError(f"{name} 必须是非负数值")
        return xf

    # ------------------------------------------------------------------
    # 写入
    # ------------------------------------------------------------------
    def hit(self, source, amount, t):
        """记录一次伤害；校验通过并写入返回 ``True``。"""
        if not isinstance(source, str) or source == "":
            raise ValueError("source 必须是非空字符串")
        amount_f = self._nonneg(amount, "amount")
        t_f = self._nonneg(t, "t")
        self._queue.append((t_f, source, amount_f))
        self._totals[source] = self._totals.get(source, 0.0) + amount_f
        self._live += amount_f
        return True

    # ------------------------------------------------------------------
    # 窗口淘汰：只推进队头
    # ------------------------------------------------------------------
    def _advance_head(self, t):
        """淘汰所有时间戳严格早于 ``t - window`` 的队头记录。

        返回本次剔除的条数；同步扣减 ``_live``。队列按时间戳有序，
        故一旦队头未过期，其后所有记录都不会过期。
        """
        q = self._queue
        cutoff = t - self._window
        removed = 0
        live = self._live
        while q and q[0][0] < cutoff:
            _t, _source, amount = q.popleft()
            live -= amount
            removed += 1
        self._live = live
        return removed

    # ------------------------------------------------------------------
    # 查询
    # ------------------------------------------------------------------
    def dps(self, t):
        """返回时刻 ``t`` 的窗口内每秒伤害。

        只累计落在闭区间 ``[t - window, t]`` 的条目并除以 ``window``。
        调用会顺带推进队头完成过期淘汰（摊还 O(1)）。空日志返回 ``0.0``。
        """
        q = self._queue
        if not q:
            return 0.0
        self._advance_head(t)
        return self._live / self._window

    def total(self, source):
        """返回某来源的全历史累计伤害（不受窗口淘汰影响）；未知来源为 ``0.0``。"""
        return self._totals.get(source, 0.0)

    def prune(self, t):
        """按时刻 ``t`` 剔除窗口外（早于 ``t - window``）的队头条目，返回剔除条数。"""
        return self._advance_head(t)

    def entries(self):
        """返回当前环形队列中保留的条目数（即尚未被窗口淘汰的条数）。"""
        return len(self._queue)
