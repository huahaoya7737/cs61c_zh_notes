---
title: "算术逻辑单元"
subtitle: 作者：John Wawrzynek，Lisa Yan 修订
---

(sec-alu)=
## 学习目标

* 设计一个基础的算术逻辑单元（ALU）。
* 在 ALU 里使用多路选择器电路。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/oVc3yo3cZj8
:width: 100%
:title: "[CS61C FA20] 第 17.2 讲 - 组合逻辑块：ALU"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/QFPvVUKTCFk
:width: 100%
:title: "[CS61C FA20] 第 17.4 讲 - 组合逻辑块：减法器设计"
:::

::::

大多数处理器实现里都包含一个特殊的组合逻辑块，叫做算术逻辑单元（arithmetic logic unit，ALU）。在 RISC-V 里，ALU 用来算出 R 型指令的结果，比如 `add`、`sub`、`and`，或者 `addi`、`ori` 等等。

## ALU 模块

我们来考虑一个比 RISC-V 处理器里那个 ALU 更简单的版本。我们这个版本只包含四个基本功能：

* ADD
* SUB
* （按位）AND
* （按位）OR

这个 ALU 在 @fig-alu 里被实现成一个组合逻辑块：

* 两个 32 位宽的数据输入，`A` 和 `B`；
* 一个 32 位宽的数据输出，`R`；以及
* 一个 2 位宽的控制输入，`S`

:::{figure} images/alu.png
:label: fig-alu
:width: 55%
:alt: "基础 ALU 模块的符号，输入为 32 位的 A 和 B，2 位的控制输入 S，32 位结果 R。这个黑盒 ALU 符号内部可以包含 add、subtract、and、or 等运算。"

基础 ALU：ADD、SUB、AND 和 OR
:::

:::{hint} ALU 的输入 S 是什么？

S 是一个选择器，用来指示 ALU 要执行四种可能运算中的哪一种（见前面[讲多路选择器的一节](#sec-mux)）。通常，S 输入由处理器根据当前正在执行的指令的运算来控制（对 RISC-V 的 R 型指令来说，就是 `func7` 和 `func3` 字段）。

:::

在我们的基础 ALU 里，S 用来把 R 选成四种运算之一：

```{math}
:label: eq-alu
:enumerated: true

\texttt{R} = 
\begin{cases}
\texttt{A + B} & \text{when } \texttt{S} = 00 \\
\texttt{A - B} & \text{when } \texttt{S} = 01 \\
\texttt{A \& B} & \text{when } \texttt{S} = 10 \\
\texttt{A | B} & \text{when } \texttt{S} = 11 \\
\end{cases}
```

## ALU 电路

我们这个简单 ALU 的内部设计如 @fig-alu-circuit 所示：

:::{figure} images/simple-alu.png
:label: fig-alu-circuit
:width: 100%
:alt: "ALU 内部数据通路，AND、OR 和加/减法模块并行排列。一个 4 选 1 的 MUX 从这些并行逻辑模块的输出里选出最终的 32 位结果。"

基础 ALU 电路，包含三个模块（AND、OR、加/减法）和一个 4 选 1 的 MUX。
:::

我们这个简单的 ALU 需要一个加/减法模块、一个 AND 模块和一个 OR 模块。这些模块每个都取两个 32 位输入，产生一个 32 位输出。想了解更多关于如何实现这些模块，见[下文](#sec-alu-internal)。

:::{note} 进一步解释
:class: dropdown

`S` 的高位（$s_1$）和低位（$s_0$）用来实现方程 @eq-alu：

* $s_1=0$：加/减法模块
  * $s_0=0$：指定加法；注意因此 $s_0$ 同时被 MUX 和加/减法模块使用。
  * $s_0=1$：指定减法
* $s_1=1$：AND 或 OR 模块之一
  * $s_0=0$：指定 AND
  * $s_0=1$：指定 OR
:::

:::{warning} 在 ALU 里，所有结果都会算出来，但只有一个被选中。

实现 ALU 的一种常见做法，是为每一种可能的 ALU 功能各提供一个组合逻辑块的实例。输入 A 和 B 被分发给所有模块，再用一个 MUX 把正确的那个模块的输出选出来。

在这种结构下，ALU 的每一个功能在每个周期都会在 ALU 内部算一遍，但只有其中一个结果被送到输出。

:::

(sec-alu-internal)=
### 实现内部各模块

RISC-V 的 ISA 所定义的逻辑运算都是按位运算。

* AND：对输出 `R`、`A`、`B` 各自的第 $i$ 位来说，$r_i$ 就是 $a_i$ `&` $b_i$。把这个按位运算做成 32 个 AND 门的集合，每个 AND 门负责 32 个结果位中的一位。
* OR：类似地，OR 模块就是 32 个 OR 门的集合。
* 加/减法模块比 AND 或 OR 模块复杂得多；它的设计是[下一节](#sec-adder-subtractor)的主题。这里我们只需注意：减法器电路和加法器非常相似，所以我们只提供一个能完成这两种运算的电路。
