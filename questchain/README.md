# questchain

## 题面（可直接粘贴）

任务有三态：前置没完成就是锁定，锁定时推进必须被拒。构造参数 无；add_quest(qid, goals, prereq) 返回是否成功，goals 是目标名序列（可重复），prereq 是前置任务名序列。advance(goal, n) 返回本次完成的任务名列表；state(qid) 返回 locked/active/done；available() 返回可接任务名升序；progress(qid) 返回已达成目标数。边界：qid 为空串、重复 add、前置未登记、前置成环、goal 不属于任何任务、n 非正，都要给出确定行为；其中空串与 n 非正、成环抛 ValueError，前置未登记抛 KeyError，goal 不存在抛 KeyError。硬性能：五千任务、二十万次推进总耗时不超过 300 毫秒；朴素做法每次全量重算，必然超时。结构性要求：必须维护「目标→受影响任务」倒排索引 + 「任务→前置计数」表，推进只更新相关任务。领域约束：locked 任务推进必须不影响其进度，前置全部 done 后必须自动转 active，目标全达成必须转 done。 工作目录为仓库内的 questchain/。 验收：cd questchain && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd questchain && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
