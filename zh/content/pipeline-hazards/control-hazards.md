---
title: "控制冒险"
---

(sec-control-hazards)=
## 学习目标

* 给定指令序列和处理器体系结构，能指出潜在的控制冒险（control hazard）。
* 解释 RISC-V 五级流水线（five-stage pipeline）用来解决控制冒险的方法。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/CnDgqw-bsyQ
:width: 100%
:title: "[CS61C FA20] 第 23.2 讲 - 流水线 III：控制冒险"
:::

::::

回顾[前面](#sec-pipeline-hazards)给出的内容：

:::{embed} #block-def-hazard-control
:::

控制冒险出现在这样的情况：取到的指令可能并不是所需的指令。换句话说，一条指令*是否*执行，取决于前面某次执行的结果。摘自 P&H 4.6：

> 假设我们的洗衣小组接到了一项“美差”：清洗一支橄榄球队的队服。考虑到这些衣物有多脏，我们得先确定所选用的洗涤剂和水温设置是否足以把队服洗干净……在我们的洗衣流水线里，必须等到第二级才能检查烘干的队服，看看是否需要更换洗衣机的设置。

控制冒险出现在**跳转（jump）和分支（branch）指令**上。我们必须在下一个时钟周期就开始取跳转/分支之后的指令。然而流水线根本不可能知道下一条指令应该是什么——因为它*刚刚才*从内存中读出这条跳转/分支指令。

```{embed} #block-pcsel-mem
```

:::{note} 显示答案
:class: dropdown

这道快速检查在更早的一节里已经讲过：[流水线控制](#sec-pipeline-control)。此外，请复习[五级流水线那一节](#sec-five-stages)中关于 `MEM` 的内容。

:::

我们用 B 型指令在 @tab-waterfall-branch 中演示一个控制冒险。我们在 `MEM` 级才确定分支是否跳转，也就是在从 `EX` 级得到 `ALU` 与分支比较器的结果*之后*。反之，如果分支不跳转，我们就继续把下一条指令选为 `PC + 4`。


```{list-table} 分支指令上会出现控制冒险，因为有些指令在分支结果确定之前就已经执行了。
:label: tab-waterfall-branch
:header-rows: 1

* - 指令
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 7
  - 8
  - 9
* - `beq t0 t1 Label`
  - IF
  - ID
  - EX
  - M
  - WB
  -
  -
  -
  -
* - `sub t2 s0 t0`
  -
  - IF
  - ID
  - EX
  - M
  - WB
  -
  -
  -
* - `or  t6 a0 t0`
  -
  -
  - IF
  - ID
  - EX
  - M
  - WB
  -
  -
* - `xor t5 t1 s0`
  -
  -
  -
  - IF
  - ID
  - EX
  - M
  - WB
  -
* - `Label: sw  s0 8(t3)`
  -
  -
  -
  -
  - IF
  - ID
  - EX
  - M
  - WB
```

对于 `beq` 指令，我们必须等到第 4 个时间周期（`beq` 的 `MEM` 级）才能确定分支是否跳转。到那时，后面三条指令已经在分支结果未知的情况下开始执行了。

如果分支确实跳转了，为了避免控制冒险，我们需要保证 `sub`、`or`、`xor` 这三条指令不会执行到底。我们先讨论一种朴素的做法，再讨论一种更聪明的做法。

## 做法 1：遇到分支就停顿

一种可能是：只要我们检测到分支（或跳转）指令，就立刻让流水线停顿，直到知道正确的 PC 为止。这种实现需要额外的连线，使得一旦在 `ID` 级译码出分支指令，其他指令就被停顿住，直到在 `MEM` 级确定分支结果。

在 @tab-waterfall-branch-simple 中，**每条分支指令都会带来三条指令的停顿**，不管分支是否真的跳转。

```{list-table} 做法 1。遇到分支指令时，总是停顿到下一条指令被确定为止。短横线（–）表示流水线被冲刷，受影响的指令什么也“不做”。
:label: tab-waterfall-branch-simple
:header-rows: 1

* - 指令
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 7
  - 8
  - 9
* - `beq t0, t1, Label`
  - IF
  - ID
  - EX
  - M
  - WB
  - 
  - 
  - 
  - 
* - `sub → nop`
  - 
  - IF
  - –
  - –
  - –
  - –
  - 
  - 
  - 
* - `nop`
  - 
  - 
  - –
  - –
  - –
  - –
  - –
  - 
  - 
* - `nop`
  - 
  - 
  - 
  - –
  - –
  - –
  - –
  - –
  - 
* - `Label: sw s0, 8(t3)`
  - 
  - 
  - 
  - 
  - IF
  - ID
  - EX
  - M
  - WB
```

这种做法简单但很慢。如果我们的程序里分支很多，代价就相当大。毕竟，如果分支*不*跳转，我们本来就该接着执行 `sub` 指令。

## 做法 2：假定分支不跳转

另一种做法是*只在需要的时候才停顿*。换句话说，先按顺序继续执行指令，一旦确定分支应该跳转，就立刻**冲刷流水线**。比较下面两种情况。

如果分支跳转，我们停顿**三个周期**。在 @tab-waterfall-branch-taken 中，一旦在第 4 个周期确定分支跳转，就冲刷流水线。具体做法是把 `IF`、`ID`、`EX` 级里的指令都转成空操作。然后，在第 5 个周期，正确的指令（分支要跳到的 `sw` 指令）开始执行。

```{list-table} 做法 2。在第 4 个周期，我们确定分支跳转。短横线（–）表示流水线被冲刷，受影响的指令什么也“不做”。
:label: tab-waterfall-branch-taken
:header-rows: 1

* - 指令
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 7
  - 8
  - 9
* - `beq t0 t1 Label`
  - IF
  - ID
  - EX
  - M
  - WB
  - 
  - 
  - 
  - 
* - `sub → nop`
  - 
  - IF
  - ID
  - EX
  - –
  - –
  - 
  - 
  - 
* - `or  → nop`
  - 
  - 
  - IF
  - ID
  - –
  - –
  - –
  - 
  - 
* - `xor  → nop`
  - 
  - 
  - 
  - IF
  - –
  - –
  - –
  - –
  - 
* - `Label: sw  s0 8(t3)`
  - 
  - 
  - 
  - 
  - IF
  - ID
  - EX
  - M
  - WB
```

如果分支不跳转，我们停顿**零个周期**。在 @tab-waterfall-branch-not-taken 中，如果第 4 个周期确定分支*不*跳转，就什么额外的事都不做。因为 `sub`、`or`、`xor` 三条指令已经在流水线里，我们不会为停顿浪费任何周期。

```{list-table} 做法 2。如果分支不跳转，就照常继续。因此这张表看起来和 @tab-waterfall-branch 完全一样！
:label: tab-waterfall-branch-not-taken
:header-rows: 1

* - 指令
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 7
  - 8
  - 9
* - `beq t0 t1 Label`
  - IF
  - ID
  - EX
  - M
  - WB
  -
  -
  -
  -
* - `sub t2 s0 t0`
  -
  - IF
  - ID
  - EX
  - M
  - WB
  -
  -
  -
* - `or  t6 a0 t0`
  -
  -
  - IF
  - ID
  - EX
  - M
  - WB
  -
  -
* - `xor t5 t1 s0`
  -
  -
  -
  - IF
  - ID
  - EX
  - M
  - WB
  -
* - `Label: sw  s0 8(t3)`
  -
  -
  -
  -
  - IF
  - ID
  - EX
  - M
  - WB
```

:::{hint} 五级流水线通过假定分支不跳转来解决控制冒险。

摘自 P&H 4.6：

> 一种简单的做法是始终预测条件分支不会被跳转。预测正确时，流水线全速前进。只有当条件分支真的跳转时，流水线才停顿。

:::

就像我们到目前为止见过的大多数情况一样，我们可以在一个程序基准测试上评估这个设计——也就是“假定分支不跳转，若跳转则停顿”这个设计——的性能。如果我们有一个会跳转很多次的程序，这个设计表现会很差。如果我们有一个不怎么跳转的程序（即使里面有很多分支指令），这个设计就会表现很好！

## 做法 3：分支预测

上一小节介绍的、我们五级流水线所用的简单做法，就是**分支预测（branch prediction）**的一个例子。

如今的计算机使用更精细的分支预测。一种固定版本的预测可以在程序执行之前就预测出：某些条件分支会跳转，某些不会跳转。这种做法可能依赖典型行为或平均情况，甚至靠在每个周期“抛硬币”。

更复杂的分支预测版本是动态的、在硬件中发生的，它根据每一条条件分支的行为来做猜测。这些动态硬件预测器可能会在一个程序的整个生命周期里改变对某条条件分支的预测。

关于分支预测和控制冒险的更多做法，见 P&H 4.9。

<!--
## 图示
 
:::{figure} images/control-hazard.png
:label: fig-control-hazard
:width: 100%
:alt: "流水线瀑布图表格：第一列是五条指令，后面各列对应 9 个周期。每条指令依次经过 IF、ID、EX、M、WB，且相对前一条指令错开，展示出分支结果不确定会影响后续指令的控制冒险。"

条件分支的控制冒险瀑布图。
:::

:::{figure} images/branch-pipeline-diagram.png
:label: fig-branch-pipeline
:width: 100%
:alt: "分支流水线图，画出带级标签的完整五级数据通路。EX 级中的分支比较器被高亮标出，同时标出 PCSel 控制信号，展示分支判定信息在流水线中何时可用。"

流水线图：分支结果在 MEM 期间就绪。
:::

:::{figure} images/control-hazard-branch.png
:label: fig-control-hazard-branch
:width: 100%
:alt: "分支跳转情形的控制冒险瀑布图表格，展示被冲刷或被重定向的后续指令。"

条件分支跳转时的瀑布图。
:::

:::{figure} images/control-hazard-no-branch.png
:label: fig-control-hazard-no-branch
:width: 100%
:alt: "分支不跳转情形的控制冒险瀑布图表格，展示正常的顺序（fall-through）指令流。"

条件分支**不**跳转时的瀑布图。
:::
-->
