# lootpitylock

## 题面（可直接粘贴）

保底和冷却要一起算：刚出过稀有就压住，攒够保底也要等冷却结束。构造参数 pity_cap 与 rare_lock 为正整数，否则抛 ValueError。add(item, weight, rare) 返回是否成功；roll(u) 返回命中物品名；pity() 返回连续未出稀有次数；lock() 返回剩余冷却次数；items() 返回物品数。边界：item 为空串、重复 add、weight 非正、rare 非布尔、u 越界或 NaN、pity_cap 为 0，都要给出确定行为；其中前三类与 u 越界、rare 非布尔、参数为 0 抛 ValueError，重复 add 返回 False。硬性能：一万物品十万次 roll 总耗时不超过 300 毫秒；朴素做法每次线性累加全部权重，必然超时。结构性要求：必须维护「累积权重数组 + 稀有下标表 + 保底计数 + 冷却计数」四张结构，命中判定用二分。领域约束：稀有命中后必须进入 rare_lock 次冷却，冷却期内即使保底满足也不得返回稀有；冷却结束后保底条件仍成立则立即强制稀有。 工作目录为仓库内的 lootpitylock/。 验收：cd lootpitylock && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd lootpitylock && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
