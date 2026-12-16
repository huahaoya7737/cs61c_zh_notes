---
title: "数据多路选择器"
subtitle: 作者：John Wawrzynek，Lisa Yan 修订
---

(sec-mux)=
## 学习目标

* 画出 n 位宽、k 选 1 的多路选择器电路。
* 解释多路选择器如何用它的控制信号，从一组数据输入中选出输出。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/iaJVhHQN0ys
:width: 100%
:title: "[CS61C FA20] 第 17.1 讲 - 组合逻辑块：数据多路选择器"
:::

::::

上一节我们看了如何表示和设计**组合逻辑块（combinational logic block）**。这一节我们来研究几个特殊的逻辑块：数据多路选择器、加法/减法器电路，以及算术逻辑单元。

## 多路选择器（MUX）

**多路选择器（multiplexor）**，通常简称 **MUX** 或**选择器（selector）**，是一种从一组输入值中挑出一个作为输出的电路。下面给出两个多路选择器电路。

:::::{grid} 2

::::{grid-item}
:::{figure} images/mux-2.png
:label: fig-mux-2
:width: 50%
:alt: "1 位 2 选 1 多路选择器的电路符号，数据输入为 a 和 b，选择输入为 s，输出为 y。"

1 位宽、2 选 1 的 MUX。
:::
::::
::::{grid-item}
:::{figure} images/mux-n.png
:label: fig-mux-n
:width: 57%
:alt: "n 位 2 选 1 多路选择器的电路符号，n 位输入为 A 和 B，1 位选择输入为 s，n 位输出为 Y。"

n 位宽、2 选 1 的 MUX。
:::
:::::
<!-- end grid -->

这两个多路选择器都有两个**数据（data）**输入和一个输出。此外，每个多路选择器都有一个标为 s 的特殊**控制信号（control signal）**，s 就是**选择（select）**的意思。s 信号同样是输入，但它用来控制两个输入值中哪一个被送到输出。

@fig-mux-2 画的是一个 **1 位宽**、**2 选 1** 的多路选择器电路：

* 之所以是 2 选 1，是因为它取两个数据输入 `a` 和 `b`，输出其中之一。
* 之所以是 1 位宽，是因为所有数据信号（`a` 和 `b`）的宽度都是 1 位。
* 不过要注意，`s` 信号只有 1 位宽。这是因为它要在 2 个输入之间做选择。

@fig-mux-n 画的是一个 **n 位宽**、**2 选 1** 的多路选择器电路：

* 之所以是 2 选 1，是因为它取两个数据输入 `A` 和 `B`，输出其中之一。
* 之所以是 n 位宽，是因为所有数据信号（`A` 和 `B`）的宽度都是 n 位。
* `s` 信号仍然只有 1 位宽，因为它要在 2 个输入之间做选择。

比如说，[1 位宽 2 选 1 的多路选择器](#fig-mux-2)的功能可以用两条规则来描述：

```{math}
\texttt{y} = 
\begin{cases}
\texttt{a} & \text{when } \texttt{s} = 0 \\
\texttt{b} & \text{when } \texttt{s} = 1 \\
\end{cases}
```

为了提醒我们 s 的哪个取值对应哪个输入，在多路选择器的符号里，我们通常给每个输入标上它对应的 s 值。

:::{hint} 用多路选择器来选数据！
只要电路需要从多个来源中选择数据，就会用到多路选择器。

一个 n 位宽、N 选 1 的 MUX 有 N 个数据输入、1 个控制输入和 1 个输出。控制输入 S 在这 N 个输入之间做选择。

:::

:::{tip} 随堂小测：填空

> 一个 32 位宽、4 选 1 的 MUX，在 `__(1)__` 个输入信号之间做选择，每个输入信号都是 `__(2)__` 位宽。这个多路选择器电路有 `__(3)__` 个选择位。

:::

::::{note} 显示答案
:class: dropdown

:::{figure} images/mux-4.png
:label: fig-mux-4
:width: 30%
:alt: "32 位 4 选 1 多路选择器方块，四个 32 位数据输入为 A、B、C、D，2 位选择输入为 S，一个 n 位输出为 Y。"

32 位 4 选 1 多路选择器电路。
:::

1. 4 个输入信号
2. 32 位宽
3. 2 个选择位

::::

多路选择器在微处理器的设计里用得很普遍，比如那些实现 RISC-V 的微处理器。

## MUX 的实现

在大多数应用里，你手边就有现成的多路选择器可用，不需要从零开始自己搭。不过还是值得记住：和所有组合逻辑块一样，多路选择器的功能可以用真值表描述，从而用逻辑门电路实现。

### 1 位宽、2 选 1 的 MUX

上面讨论的 @fig-mux-2 里的多路选择器，怎么实现呢？

这个电路可以用布尔代数写成：

$$ y = \overline{s} a + s b $$

展开下面的下拉项，就能看到门级电路，并推导出上面的表达式。

::::{note} 显示门级电路图
:class: dropdown

@fig-mux-2-circuit 画出了 1 位宽、2 选 1 多路选择器的门级电路图，输入为 `a` 和 `b`，输出为 `c`。也就是说，$c = \overline{s} a + s b$。

:::{figure} images/mux-2-circuit.png
:label: fig-mux-2-circuit
:width: 100%
:alt: "门级的 1 位 2 选 1 多路选择器，实现 c 等于（非 s 与 a）或（s 与 b）。"

1 位宽、2 选 1 多路选择器的门级电路图。
:::
::::
<!-- ::::: -->

::::{note} 显示真值表
:class: dropdown

:::{table} @fig-mux-2 中 1 位 2 选 1 多路选择器的真值表。注意，因为有三个 1 位输入（`a`、`b` 和控制信号 `s`），真值表有 $2^3 = 8$ 行。
:label: tab-mux-2

| s | ab | y |
| :--: | :--: | :--: |
| 0 | 00 | 0 |
| 0 | 01 | 0 |
| 0 | 10 | 1 |
| 0 | 11 | 1 |
| 1 | 00 | 0 |
| 1 | 01 | 1 |
| 1 | 10 | 0 |
| 1 | 11 | 1 |

:::

::::

::::{note} 显示布尔代数推导
:class: dropdown

要写出逻辑方程和对应的门级电路图，我们可以用[上一章](#sec-boolean-algebra)学过的办法：先写出积之和（SOP）的标准形式（canonical form），再通过代数变换化简：

```{math}
\begin{aligned}
     c 
     &= \overline{s} a \overline{b} + \overline{s} a b + s \overline{a} b + sab && \text{Sum of Products} \\
     &= \overline{s} (a \overline{b} + ab) + s (\overline{a} b + ab) && \text{Distributive Property} \\
     &= \overline{s} (a (\overline{b} + b)) + s ((\overline{a} + a) b) && \text{Distributive Property} \\
     &= \overline{s} (a \cdot 1) + s (1 \cdot b) && \text{Inverse (OR)} \\
     &= \overline{s} a + sb && \text{Identity (AND)} \\
\end{aligned}
```

从直觉上看这个结果是合理的：当控制输入 `s` 为 `0` 时，表达式等号右边化简为 `a`；当它为 `1` 时，表达式化简为 `b`。
::::

### 1 位宽 4 选 1 的 MUX

我们经常会需要增加多路选择器的数据输入个数。比如看 @fig-mux-4-bits 里的 4 选 1 多路选择器：

:::{figure} images/mux-4-bits.png
:label: fig-mux-4-bits
:width: 55%
:alt: "1 位 4 选 1 多路选择器的符号，输入为 a 到 d，选择位为 s1 s0，1 位输出为 e。"

1 位宽 4 选 1 的 MUX。
:::

@fig-mux-4-block 展示了如何把几个更小的 MUX 连起来，拼成这个更大的多路选择器。

:::{figure} images/mux-4-block.png
:label: fig-mux-4-block
:width: 60%
:alt: "由三个 2 选 1 的 MUX 构成的 4 选 1 多路选择器。先由选择位 s0 控制两个 2 选 1 的 MUX，它们的输出再送入第三个 2 选 1 的 MUX，由选择位 s1 选出最终的结果输出 e。"

4 选 1 多路选择器（MUX）电路图。
:::

这个电路设计利用了多路选择的层次性。第一层多路选择器用 $s_0$ 输入把四个输入缩小到两个，然后第二层用 $s_1$ 选出最终输出。

::::{note} 显示布尔代数解法
:class: dropdown

```{math}
\texttt{e} = 
\begin{cases}
\texttt{a} & \text{when } \texttt{S} = 00 \\
\texttt{b} & \text{when } \texttt{S} = 01 \\
\texttt{c} & \text{when } \texttt{S} = 10 \\
\texttt{d} & \text{when } \texttt{S} = 11 \\
\end{cases}
```

另一种做法可以先枚举真值表——在这个例子里，该函数有 4 个单比特数据输入和 1 个 2 位宽的控制输入，合计 6 个单比特输入。真值表会有 $2^6 = 64$ 行。这当然也是可行的做法。如果这么做，最后会得到下面这个逻辑方程：

$$e = \overline{s_1 s_0} a
     + \overline{s_1} s_0 b
     + s_1 \overline{s_0} c
     + s_1 s_0 d$$

::::
