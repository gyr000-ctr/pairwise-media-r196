"""背包格子有限：堆到上限就得开新堆，放不下的必须原样退回。

核心结构（结构性要求）：
* ``_partial``：物品 -> 该物品所有「未满堆」所在槽位的列表；
* ``_free``：空闲槽位索引组成的栈。
装填时只触碰当前物品的未满堆，绝不遍历全部格子。
"""


class InventoryStack:
    """有限格子的堆叠背包。"""

    def __init__(self, max_stack, slots):
        if type(max_stack) is not int or max_stack <= 0:
            raise ValueError("max_stack must be a positive integer")
        if type(slots) is not int or slots <= 0:
            raise ValueError("slots must be a positive integer")
        self._max_stack = max_stack
        self._slots = slots
        # 每个格子：None 表示空闲，否则为 [item, quantity]
        self._cells = [None] * slots
        # 空闲格栈
        self._free = list(range(slots))
        # 物品 -> 未满堆槽位列表
        self._partial = {}
        # 物品 -> 总数量 / 堆数
        self._counts = {}
        self._stack_count = {}

    def add(self, item, n):
        """放入 n 个 item，返回未能放入的数量。"""
        if type(item) is not str or item == "":
            raise ValueError("item must be a non-empty string")
        if type(n) is not int or n <= 0:
            raise ValueError("n must be a positive integer")

        max_stack = self._max_stack
        cells = self._cells
        remaining = n

        # 1) 只碰该物品自己的未满堆
        partials = self._partial.get(item)
        if partials:
            while remaining and partials:
                idx = partials[-1]
                cell = cells[idx]
                space = max_stack - cell[1]
                if space >= remaining:
                    cell[1] += remaining
                    if cell[1] == max_stack:
                        partials.pop()
                    remaining = 0
                else:
                    cell[1] = max_stack
                    remaining -= space
                    partials.pop()
            if not partials:
                # 该物品的未满堆已全部填满，移除空表保持结构严格一致
                del self._partial[item]
                partials = None

        # 2) 还有剩余，则从空闲格栈开新堆
        free = self._free
        while remaining and free:
            idx = free.pop()
            amount = max_stack if remaining >= max_stack else remaining
            cells[idx] = [item, amount]
            remaining -= amount
            if amount < max_stack:
                if partials is None:
                    partials = []
                    self._partial[item] = partials
                partials.append(idx)
            self._stack_count[item] = self._stack_count.get(item, 0) + 1

        placed = n - remaining
        if placed:
            self._counts[item] = self._counts.get(item, 0) + placed
        return remaining

    def count(self, item):
        """返回某物品的总数量。"""
        return self._counts.get(item, 0)

    def stacks(self, item):
        """返回某物品当前占用的堆数。"""
        return self._stack_count.get(item, 0)

    def compact(self):
        """合并同物品的未满堆，返回因此空出的格子数。"""
        max_stack = self._max_stack
        cells = self._cells
        free = self._free
        freed = 0
        emptied = []

        for item, partials in self._partial.items():
            # 合并到只剩至多一个未满堆
            while len(partials) >= 2:
                a = partials.pop()
                b = partials.pop()
                ca = cells[a]
                cb = cells[b]
                total = ca[1] + cb[1]
                if total <= max_stack:
                    # 两堆并为一堆：释放一个格子，堆数减一
                    ca[1] = total
                    cells[b] = None
                    free.append(b)
                    freed += 1
                    self._stack_count[item] -= 1
                    if total < max_stack:
                        partials.append(a)
                    # total == max_stack：a 已变满堆，不再属于未满堆列表
                else:
                    # 总和超限：a 填满，余量留在 b；两堆仍在，堆数不变
                    ca[1] = max_stack
                    cb[1] = total - max_stack
                    partials.append(b)
            if not partials:
                emptied.append(item)

        for item in emptied:
            del self._partial[item]
        return freed
