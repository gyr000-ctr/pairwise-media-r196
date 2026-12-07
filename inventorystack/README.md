# inventorystack

## 题面（可直接粘贴）

背包格子有限：堆到上限就得开新堆，放不下的必须原样退回。构造参数 max_stack 与 slots 为正整数，否则抛 ValueError。add(item, n) 返回未放入数量；count(item) 返回总量；stacks(item) 返回该物品堆数；compact() 返回合并出的空格数。边界：item 为空串、n 非正、堆满格满、max_stack 为 0、空背包 compact，都要给出确定行为；其中前三类中非法参数抛 ValueError，放不下部分原样退回，空背包 compact 返回 0。硬性能：二十万次 add 与 compact 交替执行总耗时不超过 250 毫秒；朴素做法每次遍历全部格子，必然超时。结构性要求：必须维护「物品→未满堆列表」+「空闲格栈」两张结构，装填只碰该物品的未满堆。领域约束：任一格堆不得超 max_stack，格数不得超 slots，compact 后不得存在可合并的两半堆。 工作目录为仓库内的 inventorystack/。 验收：cd inventorystack && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd inventorystack && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
