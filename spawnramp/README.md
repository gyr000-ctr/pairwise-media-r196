# spawnramp

## 题面（可直接粘贴）

难度曲线还要有精英波：每隔若干波必须来一波，系数在基础曲线之上再乘一个倍数。构造参数 segments 是升序 (起始波次, 系数) 序列（首段起点为 0、系数单调不减），elite_every 为正整数，否则抛 ValueError。at(wave) 返回基础系数；elite(wave) 返回是否精英波；scale(wave, base) 返回实际战力（精英波再乘 1.5）；segments() 返回段数。边界：段为空、首段起点非 0、起点非递增、系数非正或下降、elite_every 为 0、wave 为负或 NaN，都要给出确定行为；全部抛 ValueError。硬性能：二十万次 scale 调用总耗时不超过 150 毫秒；朴素做法每次线性扫全部段，必然超时。结构性要求：必须维护「段起点数组 + 系数数组」并用二分定位，段内只做一次线性插值。领域约束：wave 为正且能被 elite_every 整除时必须是精英波，精英波的实际战力必须等于基础系数乘 1.5 乘 base。 工作目录为仓库内的 spawnramp/。 验收：cd spawnramp && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd spawnramp && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
