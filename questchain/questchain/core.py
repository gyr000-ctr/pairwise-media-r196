"""任务有三态：前置没完成就是锁定，锁定时推进必须被拒。add_quest(qid, goals, prereq) 返回是否成功，goals 是目标名序列（可重复），prereq 是前置任务名序列。advance(goal, n) 返回本次完成的任务名列表；state(qid) 返回 locked/active/done；available() 返回可接任务名升序；progress(qid) 返回已达成目标数。边界：qid 为空串、重复 add、前置未登记、前置成环、goal 不属于任何任务、n 非正；其中空串与 n 非正、成环抛 ValueError，前置未登记抛 KeyError，goal 不存在抛 KeyError。硬性能：五千任务、十万次推进总耗时不超过 150 毫秒；朴素做法每次全量重算，必然超时。结构性要求：必须维护「目标→受影响任务」倒排索引 + 「任务→前置计数」表，推进只更新相关任务。领域约束：locked 任务推进必须不影响其进度，前置全部 done 后必须自动转 active，目标全达成必须转 done。 工作目录为仓库内的 questchain/。 验收：cd questchain && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class QuestChain:
    """任务有三态：前置没完成就是锁定，锁定时推进必须被拒。构造参数 无；add_quest(qid, goals, prereq) 返回是否成功，goals 是目标名序列（可重复），prereq 是前置任务名序列。advance(goal, n) 返回本次完成的任务名列表；state(qid) 返回 locked/active/done；available() 返回可接任务名升序；progress(qid) 返回已达成目标数。边界：qid 为空串、重复 add、前置未登记、前置成环、goal 不属于任何任务、n 非正，都要给出确定行为；其中空串与 n 非正、成环抛 ValueError，前置未登记抛 KeyError，goal 不存在抛 KeyError。硬性能：五千任务、二十万次推进总耗时不超过 300 毫秒；朴素做法每次全量重算，必然超时。结构性要求：必须维护「目标→受影响任务」倒排索引 + 「任务→前置计数」表，推进只更新相关任务。领域约束：locked 任务推进必须不影响其进度，前置全部 done 后必须自动转 active，目标全达成必须转 done。"""

    def __init__(self):
        """构造"""
        raise NotImplementedError

    def add_quest(self, qid, goals, prereq):
        """登记"""
        raise NotImplementedError

    def advance(self, goal, n):
        """推进"""
        raise NotImplementedError

    def state(self, qid):
        """状态"""
        raise NotImplementedError

    def available(self):
        """可接任务"""
        raise NotImplementedError

    def progress(self, qid):
        """进度"""
        raise NotImplementedError
