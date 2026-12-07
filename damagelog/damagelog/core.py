"""伤害统计按时间窗滚动：过期条目必须剔除，否则 DPS 会被历史拉平。构造参数 window 为正有限数秒，非法抛 ValueError。hit(source, amount, t) 返回是否记录，amount 与 t 必须非负；dps(t) 返回窗口内每秒伤害；total(source) 返回该来源累计伤害；prune(t) 返回剔除条数；entries() 返回窗口内条数。边界：source 为空串、amount 为负、t 为负、t 为 NaN、空日志取 dps；其中前四类抛 ValueError，空日志返回 0.0。硬性能：十万次 hit 与 dps 交替执行总耗时不超过 150 毫秒；朴素做法每次重扫全部记录，必然超时。结构性要求：必须维护「按时间戳的环形记录队列 + 每来源累计表」两张结构，窗口淘汰只推进队头。领域约束：dps 必须只累计落在 [t 减 window, t] 的条目并除以 window，超出窗口的条目不得计入。 工作目录为仓库内的 damagelog/。 验收：cd damagelog && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class DamageLog:
    """伤害统计按时间窗滚动：过期条目必须剔除，否则 DPS 会被历史拉平。构造参数 window 为正有限数秒，否则抛 ValueError。hit(source, amount, t) 返回是否记录，amount 与 t 必须非负；dps(t) 返回窗口内每秒伤害；total(source) 返回该来源累计伤害；prune(t) 返回剔除条数；entries() 返回窗口内条数。边界：source 为空串、amount 为负、t 为负、t 为 NaN、空日志取 dps，都要给出确定行为；其中前四类抛 ValueError，空日志返回 0.0。硬性能：二十万次 hit 与 dps 交替执行总耗时不超过 300 毫秒；朴素做法每次重扫全部记录，必然超时。结构性要求：必须维护「按时间戳的环形记录队列 + 每来源累计表」两张结构，窗口淘汰只推进队头。领域约束：dps 必须只累计落在 [t 减 window, t] 的条目并除以 window，超出窗口的条目不得计入。"""

    def __init__(self, window):
        """构造"""
        raise NotImplementedError

    def hit(self, source, amount, t):
        """记录"""
        raise NotImplementedError

    def dps(self, t):
        """窗口 DPS"""
        raise NotImplementedError

    def total(self, source):
        """累计伤害"""
        raise NotImplementedError

    def prune(self, t):
        """剔除"""
        raise NotImplementedError

    def entries(self):
        """条数"""
        raise NotImplementedError
