---
title: "小结"
---

## 总而言之$\dots$

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/1WTP44UAtp4
:width: 100%
:title: "[CS61C FA20] 第 19.7 讲 - 单周期 CPU 数据通路 II：小结"
:::

::::


::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/qgGy_Ra9hr0
:width: 100%
:title: "[CS61C FA20] 第 20.5 讲 - 单周期 CPU 控制：小结"
:::

::::


我们的**单周期数据通路（single-cycle datapath）** 是一个同步数字系统，它有能力**每个周期执行一条** RISC-V 指令。它被划分成多个执行阶段，每个阶段负责完成某一项任务。

1. **IF** 取指（Instruction Fetch）：
    * 把地址送到指令存储器（IMEM），并从 IMEM 的该地址处读出内容。
    * 硬件单元：PC 寄存器、+4 加法器、PCSel 多路选择器、IMEM
1. **ID** 译码（Instruction Decode）：
    * 根据指令位生成控制信号、生成立即数，并从 RegFile 读出寄存器。
    * 硬件单元：RegFile、ImmGen
1. **EX** 执行（Execute）：
    * 执行 ALU 运算，并做分支比较。
    * 硬件单元：ASel 多路选择器、BSel 多路选择器、分支比较器、ALU
1. **MEM** 访存（Memory）
    * 从数据存储器（DMEM）读出，或向它写入。
    * 硬件单元：DMEM
1. **WB** 写回（Writeback）
    * 把 PC + 4、ALU 运算的结果、或者来自存储器的数据写回 RegFile。
    * 硬件单元：WBSel 多路选择器、RegFile

**关键路径（critical path）** 随指令不同而变化。并不是所有指令都会用到所有硬件单元，因此也并不是所有指令在全部五个执行阶段都活跃（“流水级（stage）”这个术语，是我们针对流水线处理器才使用的）。

**控制器（controller）**（也就是控制逻辑子电路）规定了指令该怎么执行，它被实现成 ROM（只读存储器）或者逻辑门。

## 教材阅读

P&H 4.1, 4.3, 4.4, 4.5

## 练习

:::{exercise}
:label: dp-01
1. **判断正误**：如果从 IMEM 读取的逻辑延迟减小了，那么任何使用单周期数据通路的（非空）程序都会加速。
:::

:::{solution} dp-01
:label: dp-01-sol
:class: dropdown
**正确**。因为每条指令在取指阶段都必须从 IMEM 读取，让 IMEM 变快就会让每一条指令都变快。
:::

:::{exercise}
:label: dp-02
2. **判断正误**：有可能在同一条指令里，把立即数生成器的输出和 rs2 中的值同时送进 ALU。
:::

:::{solution} dp-02
:label: dp-02-sol
:class: dropdown
**错误**。你只能使用立即数生成器的输出或者寄存器 rs2 中的值，二者取其一。注意我们的数据通路里有一个由信号（BSel）控制的 MUX，它决定我们用立即数生成器的输出还是 rs2 中的值。
:::

:::{exercise}
:label: dp-03
3. **判断正误**：对每条指令，单周期数据通路都会用到所有硬件单元的输出。
:::

:::{solution} dp-03
:label: dp-03-sol
:class: dropdown
**错误**。所有单元在每个周期都在工作，但它们的输出可能被控制信号忽略掉（被门控 gated）。
::: 

:::{exercise}
:label: dp-04
4. **判断正误**：可以让单周期数据通路的各个阶段并行执行，从而加速单条指令的执行。
:::

:::{solution} dp-04
:label: dp-04-sol
:class: dropdown
**错误**。每个阶段都依赖于它前一个阶段产生的值（比如指令译码依赖于取到的指令）。
:::

```{exercise}
:label: dp-05
5. **判断正误**：存储（store）和加载（load）是仅有的需要 DMEM 输入/输出的指令。
```

:::{solution} dp-05
:label: dp-05-sol
:class: dropdown
**正确**。对其它所有指令，我们都不需要读取从 DMEM 读出来的数据，因此也不必等 MEM 阶段的输出。
:::
