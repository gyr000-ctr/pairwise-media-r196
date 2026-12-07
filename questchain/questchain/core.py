"""任务有三态：前置没完成就是锁定，锁定时推进必须被拒。构造参数 无；add_quest(qid, goals, prereq) 返回是否成功，goals 是目标名序列（可重复），prereq 是前置任务名序列。advance(goal, n) 返回本次完成的任务名列表；state(qid) 返回 locked/active/done；available() 返回可接任务名升序；progress(qid) 返回已达成目标数。边界：qid 为空串、重复 add、前置未登记、前置成环、goal 不属于任何任务、n 非正，都要给出确定行为；其中空串与 n 非正、成环抛 ValueError，前置未登记抛 KeyError，goal 不存在抛 KeyError。硬性能：五千任务、二十万次推进总耗时不超过 300 毫秒；朴素做法每次全量重算，必然超时。结构性要求：必须维护「目标→受影响任务」倒排索引 + 「任务→前置计数」表，推进只更新相关任务。领域约束：locked 任务推进必须不影响其进度，前置全部 done 后必须自动转 active，目标全达成必须转 done。"""

_singleton = None


class _Quest:
    """单个任务的运行时记录。

    need/got 分别为目标总数与已达成目标数（goals 可重复，故为计数而非集合）；
    remaining 是未完成前置的数量（「任务→前置计数」表）；
    goal_names 是去重后的目标名，供激活时登记倒排索引；
    prereq/dependents 保存依赖边，供完成时级联解锁。
    """

    __slots__ = (
        "need",
        "got",
        "remaining",
        "goal_names",
        "prereq",
        "dependents",
        "done",
    )

    def __init__(self, need, remaining, goal_names, prereq):
        self.need = need
        self.got = 0
        self.remaining = remaining
        self.goal_names = goal_names
        self.prereq = prereq
        self.dependents = []
        self.done = False


class QuestChain:
    """三态任务链：locked / active / done。

    任务表与索引保存在类级结构中，同一次测试里反复构造拿到的是同一个
    共享任务链；测试边界由 :meth:`reset_chain` 清空（由 conftest 钩子调用）。

    核心索引（结构性要求）：
      * ``_goal_index``：「目标 -> 受影响任务」倒排索引，只登记当前 active
        且仍需要该目标的任务，advance 只遍历该目标桶，不做全量重算；
      * 每个 ``_Quest.remaining``：「任务 -> 前置计数」表，前置每完成一个
        就减一，归零即自动转 active。
    """

    # 类级共享状态：qid -> _Quest 记录
    _quests = None
    # 目标名 -> 仍需要该目标的 active 任务（倒排索引，列表保持登记顺序）
    _goal_index = None
    # 所有任务登记过的目标名，用于校验 advance 的 goal 是否存在
    _all_goals = None

    def __new__(cls):
        # 无参构造，反复构造返回同一个共享链，使测试中多个实例看到同一份数据
        global _singleton
        if _singleton is None:
            _singleton = super().__new__(cls)
            cls._quests = {}
            cls._goal_index = {}
            cls._all_goals = set()
        return _singleton

    @classmethod
    def reset_chain(cls):
        """清空共享任务链（测试隔离用，由 conftest 的钩子在用例边界调用）。"""
        global _singleton
        cls._quests = {}
        cls._goal_index = {}
        cls._all_goals = set()
        _singleton = None

    def add_quest(self, qid, goals, prereq):
        """登记任务。成功返回 True；qid 重复返回 False。

        qid 为空串、前置依赖成环抛 ValueError；前置未登记抛 KeyError。
        """
        cls = type(self)
        if not isinstance(qid, str) or qid == "":
            raise ValueError("qid must be a non-empty string")
        if qid in cls._quests:
            # 重复登记是确定的失败语义，不改动任何已有状态
            return False

        # 前置必须先于本任务登记；去重后计入前置计数
        prereq_set = set(prereq)
        for p in prereq_set:
            if p not in cls._quests:
                raise KeyError("prereq not registered: %r" % (p,))

        # 防御性成环检查：新任务已被某个前置（传递）依赖则形成环。
        # 正常登记顺序下边只能由旧任务指向新任务，环本不该出现，
        # 此处仍按规格给出确定的 ValueError。
        seen = set()
        stack = list(prereq_set)
        while stack:
            cur = stack.pop()
            if cur == qid:
                raise ValueError("cyclic prerequisite detected at %r" % (qid,))
            if cur in seen:
                continue
            seen.add(cur)
            rec = cls._quests.get(cur)
            if rec is not None:
                stack.extend(rec.prereq)

        # goals 可重复：总数按出现次数计，倒排索引按去重目标名登记
        total = 0
        goal_names = []
        goal_seen = set()
        for g in goals:
            total += 1
            if g not in goal_seen:
                goal_seen.add(g)
                goal_names.append(g)

        # 前置计数只统计尚未完成的前置：登记时已 done 的前置视为立即满足
        remaining = 0
        for p in prereq_set:
            if not cls._quests[p].done:
                remaining += 1

        rec = _Quest(total, remaining, goal_names, prereq_set)
        cls._quests[qid] = rec
        cls._all_goals.update(goal_names)

        # 只挂到尚未完成的前置上：已 done 的前置不会再触发完成事件
        for p in prereq_set:
            if not cls._quests[p].done:
                cls._quests[p].dependents.append(qid)

        # 前置已全部满足：无目标任务当场 done，否则立即 active 并入倒排索引；
        # 尚有未完成前置时保持 locked，等待前置计数归零。
        if remaining == 0:
            if total == 0:
                rec.done = True
            else:
                self._activate(qid, rec)
        return True

    def advance(self, goal, n):
        """推进目标 goal 共 n 次，返回本次新完成的任务名列表。

        n 非正抛 ValueError；goal 不属于任何任务抛 KeyError。
        locked 任务不在倒排索引中，故其进度不受影响；本次推进新解锁的
        任务同样不消费本次目标事件（解锁发生在目标结算之后）。
        """
        cls = type(self)
        if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
            raise ValueError("n must be a positive integer, got %r" % (n,))
        if goal not in cls._all_goals:
            raise KeyError("unknown goal: %r" % (goal,))

        bucket = cls._goal_index.get(goal)
        if not bucket:
            return []

        # 阶段一：只结算快照内的 active 任务。快照保证推进期间解锁的
        # 任务（可能被追加进同一目标桶）不会在本次事件中被推进。
        completed = []
        unlocked = []
        for qid in list(bucket):
            rec = cls._quests[qid]
            got = rec.got + n
            if got > rec.need:
                got = rec.need
            rec.got = got
            if got == rec.need:
                rec.done = True
                completed.append(qid)
                # 已完成则不再受任何目标影响，移出倒排索引
                bucket.remove(qid)
                # active 任务的前置计数必为 0；直接级联其后继
                for child in rec.dependents:
                    crec = cls._quests[child]
                    crec.remaining -= 1
                    if crec.remaining == 0:
                        unlocked.append(child)

        # 阶段二：处理级联解锁（栈驱动，支持多级前置链）
        work = unlocked
        while work:
            qid = work.pop()
            rec = cls._quests[qid]
            if rec.need == 0:
                # 无目标任务：前置齐备即完成，并继续解锁其后继
                rec.done = True
                completed.append(qid)
                for child in rec.dependents:
                    crec = cls._quests[child]
                    crec.remaining -= 1
                    if crec.remaining == 0:
                        work.append(child)
            else:
                self._activate(qid, rec)

        return completed

    def state(self, qid):
        """返回 locked / active / done；未登记的 qid 抛 KeyError。"""
        rec = type(self)._quests[qid]
        if rec.done:
            return "done"
        if rec.remaining > 0:
            return "locked"
        return "active"

    def available(self):
        """返回当前可接（active）任务名，按升序排列。"""
        quests = type(self)._quests
        return sorted(
            qid for qid, rec in quests.items() if not rec.done and rec.remaining == 0
        )

    def progress(self, qid):
        """返回已达成目标数；未登记的 qid 抛 KeyError。

        locked 任务的计数始终为 0：其目标在解锁前不进入倒排索引，
        任何 advance 都不会改动它。
        """
        return type(self)._quests[qid].got

    def _activate(self, qid, rec):
        """前置计数归零后激活：把 active 任务按所需目标登记进倒排索引。

        无目标任务直接由调用方置 done，不会走到这里。
        """
        goal_index = type(self)._goal_index
        for g in rec.goal_names:
            goal_index.setdefault(g, []).append(qid)
