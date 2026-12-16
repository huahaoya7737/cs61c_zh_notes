---
title: "小结"
---

## 总而言之$\dots$

我们这一讲的目标是搭建组合逻辑块。这个思路可以用下面这张图概括：

:::{figure} #fig-cl-block-representation
:width: 60%
:alt: "由三个圆泡组成的图，描述组合逻辑的三种表示：真值表、布尔表达式和门电路图。三者之间用曲线箭头相连，表示它们之间可以互相转换。"

@fig-cl-block-representation，见[上一节](#sec-cl-practice)。
:::

我们讨论了如何在这三种表示之间转换，也就是图中那些弧线所代表的内容。下面做个总结：

* **真值表到布尔表达式。** 写出规范形式（积之和），如果愿意，再接着做代数化简。
* **布尔表达式到真值表。** 对所有输入组合求出表达式的值，记录输出值。
* **布尔表达式到门电路。** AND 运算符用 AND 门，OR 运算符用 OR 门，NOT 运算符用反相器（inverter）。按表达式的结构把门连起来。
* **门电路到布尔表达式。** 把上面的过程反过来。
* **门电路到真值表。** 遍历所有输入组合，求出输出。
* **真值表到门电路。** 先映射到布尔表达式，再映射到门电路。


在数字电子学里，经常需要根据输入得到特定的输出，而这件事由真值表来规定。真值表直接映射到布尔表达式，布尔表达式又直接映射到逻辑门。不过，为了尽量减少实现一个电路所需的逻辑门数量，把冗长的布尔表达式化简往往很有用。

我们可以用布尔代数的九条关键定律来化简表达式：
:::{figure} #tab-boolean-laws
:alt: "布尔代数九条基本定律表的转载：同一律、零律、幂等律、反演律、交换律、结合律、分配律、吸收律以及德摩根定律的表达式。"

布尔代数的定律（转载自[这一节](#sec-boolean-algebra)的 @tab-boolean-laws）。
:::

此外，我们还有很多布尔函数，它们以布尔信号（0 或 1）为输入，输出一个布尔结果（0 或 1）。在设计数字系统时，布尔函数用逻辑门来表示。常见的逻辑门见[这一节](#sec-common-logic-gates)

电路有两种基本类型：**组合逻辑（combinational logic）**电路和状态元件（state element）。
组合逻辑电路就是随输入而改变，只不过在改变之前要经过它自身固有的那段传播延迟（propagation delay）。例如，如果一个 AND 门（见下图）的传播延迟是 2ps，那么它的输出会随输入变化如下：

:::{figure} images/SDS_Precheck_Disc8.png
:width: 60%
:alt: "左图是一个两输入 AND 门，输入为 INPUT_A 和 INPUT_B，输出为低电平；右图是与之对应的 a、b 和输出的时序波形，体现出 AND 的行为，并且可以看到输入跳变之后存在的传播延迟。"
:::

你应该会注意到，这个 AND 门的输出总是在输入变化之后 2ps 才变化。
**状态元件**则不同，它们甚至在输入变化之后还能记住自己的输入。状态元件根据时钟信号（clock signal）改变取值。例如，一个上升沿触发的寄存器（rising edge-triggered register）在时钟的上升沿（也就是时钟信号从 0 变到 1 的时候）对输入采样。

## 教材阅读

P&H A.3-A.6

## 其他参考

没有 John Wawrzynek 教授的 CS 61C 讲义，这份笔记就不可能完成：

* [布尔讲义](../resources/boolean.pdf)

## 练习
检验一下你的理解！

### 概念复习

:::{exercise}
:label: sdscl-01
1. **判断正误**：化简布尔逻辑表达式不会影响硬件实现的性能。
:::

:::{solution} sdscl-01
:label: sdscl-01-sol
:class: dropdown
**错误**。实现同一逻辑的不同门电路排布可以有不同的传播延迟，而传播延迟会影响允许的时钟频率。
:::

:::{exercise}
:label: sdscl-02
2. **判断正误**：逻辑门越少，电路越快（假设每个门的传播延迟相同）。
:::

:::{solution} sdscl-02
:label: sdscl-02-sol
:class: dropdown
**错误**。一个门数更多、但门是并行摆放的宽电路，延迟可能比只有少数几个门串联的情况更小。
:::

:::{exercise}
:label: sdscl-03
3. **判断正误**：clock-to-q 加上寄存器建立时间，可能大于一个时钟周期。
:::

:::{solution} sdscl-03
:label: sdscl-03-sol
:class: dropdown
**错误**。如果寄存器互相连接，这会导致不稳定，因为寄存器的输出可能在下一个上升沿到来之前还没有正确传播到位。
:::

:::{exercise}
:label: sdscl-04
4. **判断正误**：每一个可能的组合逻辑电路都可以用 NOR 门的某种组合表示出来。
:::

:::{solution} sdscl-04
:label: sdscl-04-sol
:class: dropdown
**正确**。NOR 可以用来表示 AND、OR 和 NOT 门。因此 NOR 是功能完备的，能表示任何可能的布尔表达式，从而也能表示任何组合逻辑电路。
:::

:::{exercise}
:label: sdscl-05
5. **判断正误**：两个状态元件之间最短的组合逻辑路径，可以用来确定电路频率和最短时钟周期。
:::

:::{solution} sdscl-05
:label: sdscl-05-sol
:class: dropdown
**错误**。最短时钟周期必须给每一段组合逻辑延迟留出足够的时间让输出稳定下来，所以频率取决于状态元件之间可能出现的最长组合逻辑延迟。
:::

### 短练习

::::{exercise}
:label: sdscl-06
1. 给下面每个逻辑门标出它对应的布尔函数，并画出表示它们输出的真值表：

:::{figure} images/exercises-1-gates.png
:label: exercises-1-gates
:width: 100%
:alt: "一排七个标准门符号：NOT、AND、OR、XOR、NAND、NOR 和 XNOR。"
:::
::::

::::{solution} sdscl-06
:label: sdscl-06-sol
:class: dropdown
**NOT、AND、OR、XOR、NAND、NOR、XNOR**

下面把每个布尔函数的输出合并到一张真值表里。左边列出了输入 ${x}$ 和 ${y}$ 的所有可能组合，右边是当前输入下该布尔函数的输出
| Input(s) | NOT | AND | OR | XOR | NAND | NOR | XNOR |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| ${x}$ ${y}$ | $\bar{x}$ | ${x}\cdot{y}$ | ${x}+{y}$ | ${x}\oplus{y}$| $\overline{{x}\cdot{y}}$ | $\overline{{x}+{y}}$ | $\overline{{x}\oplus{y}}$ |
| 0  0 | 1 | 0 | 0 | 0 | 1 | 1 | 1 |
| 0  1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 |
| 1  0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| 1  1 | 0 | 1 | 1 | 0 | 0 | 0 | 1 |
::::
