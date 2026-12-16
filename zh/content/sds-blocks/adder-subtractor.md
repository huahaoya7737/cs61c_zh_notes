---
title: "加法/减法器"
subtitle: 作者：John Wawrzynek，Lisa Yan 修订
---

(sec-adder-subtractor)=
## 学习目标

* 用 1 位加法器级联实现一个 n 位加法器。
* 记住 XOR 是一个条件取反器，可以和 SUB 一起把加法器模块扩展成加法/减法器模块。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/NkgFywLV65U
:width: 100%
:title: "[CS61C FA20] 第 17.3 讲 - 组合逻辑块：加法/减法器"
:::

:::{iframe} https://www.youtube.com/embed/QFPvVUKTCFk
:width: 100%
:title: "[CS61C FA20] 第 17.4 讲 - 组合逻辑块：减法器设计"
:::

::::

@fig-add-sub-block 画出了我们[基础 ALU](#sec-alu)里用到的加/减法模块：

:::{figure} images/adder-sub-block.png
:label: fig-add-sub-block
:width: 55%
:alt: "加法/减法器模块，32 位输入为 A 和 B，控制信号为 SUB，32 位输出为 Y，还有溢出标志。"

加法/减法器模块。
:::

就是这一个电路，既能做加法也能做减法：

* 两个 32 位宽的数据输入 `A` 和 `B`
* 一个 1 位宽的控制输入 `SUB`。
* 一个 32 位宽的数据输出 `Y`
* 一个 1 位宽的输出 `overflow`。

当 SUB=1 时，电路执行减法 `A - B`。当 SUB=0 时，电路执行加法 `A + B`。

那个标为 **overflow** 的“特殊”输出，用来指示[整数溢出](#sec-integer-overflow)。做一次加法或减法时，如果结果大到 32 位装不下，这个输出就会是 1。我们[后面](#sec-adder-overflow)还会回到这一点。

为了设计加法/减法器电路，我们先研究加法器电路的设计，然后再扩展它，让它也能做减法。

## 级联的直觉

要得到加法器详细的门级电路，一种“稻草人（strawman）”式的做法[^strawman]，就是照搬我们上一章学过的流程[^cl-practice]。可惜这套办法只对很窄的加法器有效（比如 1 位或 2 位宽），因为对更宽的加法器来说真值表太大了。

所以我们转向**模块化设计（modular design）**：想办法把设计拆成更小、更好对付的块。我们把这些小块逐个设计好，再把它们连起来，拼出整个宽加法器。

[^strawman]: 维基百科：[稻草人论证](https://en.wikipedia.org/wiki/Straw_man)
[^cl-practice]: 正如[上一章](#sec-cl-practice)所讨论的：先列真值表，写出标准布尔方程，然后化简。

:::{warning} 级联 1 位加法器
不要对真值表去求标准形式，而是把 n 位加法器拆解成 1 位加法器的**级联（cascade）**。

**竖式加法（long-hand addition）**给了我们拆分加法器的好向导。
:::

考虑把两个 4 位数 `A`= a{sub}`3`a{sub}`2`a{sub}`1`a{sub}`0` 和 `B`= b{sub}`3`b{sub}`2`b{sub}`1`b{sub}`0` 相加：

```{math}
:label: eq-add-4
:enumerated: true
\begin{array}{c c c c c}
    & \texttt{c}_{\texttt{3}} & \texttt{c}_{\texttt{2}} & \texttt{c}_{\texttt{1}} & \\
    & \texttt{a}_{\texttt{3}} & \texttt{a}_{\texttt{2}} & \texttt{a}_{\texttt{1}} & \texttt{a}_{\texttt{0}} \\
    + & \texttt{b}_{\texttt{3}} & \texttt{b}_{\texttt{2}} & \texttt{b}_{\texttt{1}} & \texttt{b}_{\texttt{0}} \\
    \hline
    & \texttt{y}_{\texttt{3}} & \texttt{y}_{\texttt{2}} & \texttt{y}_{\texttt{1}} & \texttt{y}_{\texttt{0}}
\end{array}
```

举个例子，设 `A` 为 `1011`、`B` 为 `0001`：

```{math}
\begin{array}{c c c c c}
    & \texttt{0} & \texttt{1} & \texttt{1} & \\
    & \texttt{1} & \texttt{0} & \texttt{1} & \texttt{1} \\
    + & \texttt{0} & \texttt{0} & \texttt{0} & \texttt{1} \\
    \hline
    & \texttt{1} & \texttt{1} & \texttt{0} & \texttt{0}
\end{array}
```

:::{note} 解释

我们手算加法时：

* 先把 A 和 B 各自的最低位（分别是 a{sub}`0` 和 b{sub}`0`）加起来（这一列称为第零位）。由这次相加，我们得到一个**结果位（result bit）** y{sub}`0`，还可能得到一个**进位输出（carry out）**位 c{sub}`1`。
* 然后移到左边更高一位的那一列（第一位），把上一级来的**进位输入（carry in）**位 c{sub}`1`，与 `A`、`B` 的下一对位 a{sub}`1`、b{sub}`1` 一起相加。
* 接着我们每次向左移一列，重复这个过程，直到 n 列全部算完。在方程 @eq-add-4 里，n 是 4。
:::

## 1 位加法器

在第 i{sup}`th` 位的那一列做加法，会产生两个输出：

* **结果位**，即 y{sub}`i`
* **进位位（carry bit）**（例如 c{sub}`i+1`，它会被送进第 (i+1){sup}`th` 列的加法。我们按一个进位位所输入的那一级来给它命名。）

### 第零位

我们通过考察第零位（最低有效的那一级）的加法器，来建立实现 1 位加法器的直觉。它计算最低位的结果位 $\texttt{y}_{\texttt{0}}$，以及最低这一级的**进位输出（carry-out）**位 $\texttt{c}_{\texttt{1}}$。

:::{figure} images/adder-1-zero.png
:label: fig-adder-1-zero
:width: 70%
:alt: "1 位加法器模块，演示 a0 与 b0 之间的一次单比特加法，产生输出 y0，以及要参与下一次单比特加法的进位位 c1。左侧画出了 4 位 a 与 4 位 b 之间完整的 4 位加法，得到 4 位的 y。在 a0 与 b0 的这第一次单比特加法中没有进位输入位。"

第零位的 1 位加法器，_没有_进位输入位。
:::

观察 @tab-adder-1-zero 里的真值表，我们就能直接写出这一级的逻辑方程[^xor-and]。

[^xor-and]: `^`：XOR，`&`：AND

:::::{grid} 2
::::{grid-item}
:::{table} 第零位 1 位加法器的真值表。
:label: tab-adder-1-zero

| $\texttt{a}_{\texttt{0}}$ | $\texttt{b}_{\texttt{0}}$ | $\texttt{y}_{\texttt{0}}$ | $\texttt{c}_{\texttt{1}}$ |
| :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

:::
::::
::::{grid-item}
```{math}
\begin{aligned}
\\ \\ \\
    \texttt{s}_{\texttt{0}} &= \texttt{a}_{\texttt{0}} \texttt{ \^ \ } \texttt{b}_{\texttt{0}} \\
    \texttt{c}_{\texttt{1}} &= \texttt{a}_{\texttt{0}} \texttt{ \& } \texttt{b}_{\texttt{0}}
\end{aligned}
```
::::
:::::
<!-- end grid -->

### 第一位

接下来，考虑下一个更高位的那一级（以及之后所有各级）的逻辑：

:::{figure} images/adder-1-one.png
:label: fig-adder-1-one
:width: 70%
:alt: "位 a1 与 b1 之间的单比特加法，带有上一次加法来的进位位 c1，产生和位 y1 以及第二个进位输出位 c2。"

第一位的 1 位加法器，_有_进位输入位。
:::

虽然真值表变大了，逻辑方程写起来依然很直接——至少，只要我们还记得前面几节学过的东西。

:::::{grid} 2
::::{grid-item}
:::{table} 第一位 1 位加法器的真值表。
:label: tab-adder-1-one

| $\texttt{a}_{\texttt{1}}$ | $\texttt{b}_{\texttt{1}}$ | $\texttt{c}_{\texttt{1}}$ | $\texttt{y}_{\texttt{1}}$ | $\texttt{c}_{\texttt{2}}$ |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 | 0 |
| 0 | 1 | 0 | 1 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 1 |

:::
::::
::::{grid-item}
```{math}
\begin{aligned}
\\ \\ \\ \\ \\ 
\begin{aligned}
    \texttt{y}_{\texttt{1}} &= \texttt{XOR}(\texttt{a}_{\texttt{1}}, \texttt{b}_{\texttt{1}}, \texttt{c}_{\texttt{1}}) \\
    \texttt{c}_{\texttt{2}} &= \texttt{MAJ}(\texttt{a}_{\texttt{1}}, \texttt{b}_{\texttt{1}}, \texttt{c}_{\texttt{1}}) \\
    &= \texttt{a}_{\texttt{1}}\texttt{b}_{\texttt{1}} + \texttt{a}_{\texttt{1}}\texttt{c}_{\texttt{1}} + \texttt{b}_{\texttt{1}}\texttt{c}_{\texttt{1}}
\end{aligned}
\end{aligned}
```
::::
:::::
<!-- end grid -->

:::{tip} 为什么真值表有 8 行？
:class: dropdown

真值表现在有 8 行，因为这一级有三个输入：

* A 和 B 各自的一位，再加上
* 当前这一级的**进位输入（carry-in）**位，它同时也是上一级的进位输出。
:::

:::{tip} 为什么结果位用 XOR、进位位用 MAJ（多数）？
:class: dropdown

仔细看真值表，你会发现：

* **结果位** $\texttt{y}_{\texttt{1}}$：和输出是**三个输入的 XOR**。回想一下，[N 位 XOR](#sec-n-xor) 在输入中 1 的个数为奇数时输出 1。
* **进位输出位** $\texttt{c}_{\texttt{2}}$：进位输出函数是**多数函数（majority function）**。回想一下，[三路多数电路](#sec-majority-circuit)在其输入中 1 的个数多于 0 的个数时输出 1。
:::

### 一般情形

最后我们来考虑第 i{sup}`th` 位的逻辑，其中 $i = 0, ..., n-1$，对应一次 $n$ 位宽的加法。我们把加法运算中的一级（也就是一列）的操作封装成一个小模块，如 @fig-adder-1-i 所示：

:::{figure} images/adder-1-i.png
:label: fig-adder-1-i
:width: 70%
:alt: "第 i 个全加器模块的一般画法，输入为 ai、bi 和进位位 ci，输出为 yi 和 c_i+1。这展示了 n 位加 n 位求和过程中的一个中间单比特加法步骤。"

第 i{sup}`th` 位的 1 位加法器，_有_进位输入位。
:::

你可以把这个模块理解成一个 **1 位加法器**。它的正式名称是全加器单元（full-adder cell），但大多数人会把它和 n 位加法器搞混，而它显然不是 n 位加法器。

这个 1 位加法器内部的门级电路图在 @fig-adder-1-i-circuit 里。逻辑方程可以照着我们前面的讨论套出来，就是方程 @eq-adder-1-i。

:::::{grid} 2
::::{grid-item}
:::{figure} images/adder-1-i-circuit.png
:label: fig-adder-1-i-circuit
:width: 100%
:alt: "门级的全加器实现，和位用 XOR，进位输出位用三个 AND 门加一个 OR 门的组合逻辑算出。"

1 位加法器电路。
:::
::::
::::{grid-item}
```{math}
:label: eq-adder-1-i
:enumerated: true

\begin{aligned}
\\ \\ \\
\begin{aligned}
    \texttt{y}_{\texttt{i}} &= \texttt{XOR}(\texttt{a}_{\texttt{i}}, \texttt{b}_{\texttt{i}}, \texttt{c}_{\texttt{i}}) \\
    \texttt{c}_{\texttt{i+1}} &= \texttt{MAJ}(\texttt{a}_{\texttt{i}}, \texttt{b}_{\texttt{i}}, \texttt{c}_{\texttt{i}}) \\
    &= \texttt{a}_{\texttt{i}}\texttt{b}_{\texttt{i}} + \texttt{a}_{\texttt{i}}\texttt{c}_{\texttt{i}} + \texttt{b}_{\texttt{i}}\texttt{c}_{\texttt{i}}
\end{aligned}
\\ \\ \\
\end{aligned}
```
::::
:::::

:::{warning} 那第零位怎么办？
我们不会专门为加法器的第一列造一个特殊模块，因为它能做的事 1 位加法器模块同样能做。我们只需要想清楚进位输入（也就是 $\texttt{c}_{\texttt{0}}$）接到哪里。这一点后面再说。
:::

## n 位加法器

加法器电路设计的下一步，是把一堆 1 位加法器连起来，构成一个 **n 位加法器**。我们只需要把每一级的进位输出接到下一级的进位输入，从最低位接到最高位，如 @fig-cascade-add 所示：

:::{figure} images/cascade-add.png
:label: fig-cascade-add
:width: 100%
:alt: "行波进位 n 位加法器，由第 0 位到第 n-1 位的 1 位加法器级联而成，初始进位输入位 c0 接低电平。"

（不完整）级联的 n 位加法器。进位输入位 c{sub}`0` 接到 GND，而进位输出位 c{sub}`n` 目前没有使用。
:::

输入在顶部加上，_经过一段延迟_之后，最终结果出现在底部——这段延迟来自信号穿过各模块逻辑门的延迟，以及进位从一级传到下一级的延迟。

**进位输入位 c{sub}`0` 怎么办？** 要让加法器给出正确结果，你可以自己说服自己：c{sub}`0` 必须接到逻辑 0 的来源（电路里的 GND）。但等我们下面讨论[减法器](#sec-subtractor)时，会发现 c{sub}`0` 还有更有意思的用法。

**进位输出位 c{sub}`n` 怎么办？** 最高一级的进位输出 c{sub}`n`，可以作为结果的第 (n+1){sup}`th` 位（记住，两个 n 位数相加，结果可能是 (n+1) 位）。不过在加法器的大多数用法里，我们必须只产生 n 位结果。比如 RV32I 的寄存器只能存 32 位，所以 add 指令的结果必须是 32 位数。这种情况下我们就必须给出**溢出（overflow）**信号，这是我们接下来要讨论的。

(sec-adder-overflow)=
### 溢出

正如我们一开始讨论[加法/减法器设计](#fig-add-sub-block)时所说，必须产生一个溢出输出，用来指示结果装不进 n 位。回想[更早的一节](#sec-integer-overflow)：两个负数相加、或者两个正数相加时，都可能发生溢出。

关于这个电路里的加法，我们可以作出下面这些观察。记住，最高一级就是与符号位相关的那一级，也就是第 n-1 级。

* 如果最高一级**有进位输入**、但这一级**没有进位输出**，那么 A 和 B 都是_正数_，相加的结果**溢出了**，错误地在符号位的位置上产生了 1。
* 如果最高一级**有进位输出**、但这一级**没有进位输入**，那么 A 和 B 都是_负数_，相加的结果**溢出了**。
* 其他所有情况下，最高一级的进位输入与进位输出相同，**没有溢出**。

我们在 @fig-2bit-add-overflow-table 里用一个 2 位加法器把这个直觉演示出来。

:::{figure} images/2bit-add-overflow-table.png
:label: fig-2bit-add-overflow-table
:width: 70%
:alt: "表格示意图，展示 2 位加法在不同进位位与有符号解释下的各种输出，并高亮了用来推理溢出的那些情形。"

2 位加法器溢出表示意图。高亮的三次相加发生了溢出，给出了错误结果。
:::

::::{note} 展开 @fig-2bit-add-overflow-table 的说明
:class: dropdown

@fig-2bit-add-overflow-overview 给出了 2 位数 `A` 与 `B` 相加的高层直观理解。做整数加法时，请留意左边那个整数转盘（integer wheel）。

:::{figure} images/2bit-add-overflow-overview.png
:label: fig-2bit-add-overflow-overview
:width: 100%
:alt: "左侧在取值转盘上展示 2 位有符号加法的结果，包括回绕（wraparound）行为。右侧是一个类似的 2 位有符号加法表，列出各种可能的输出及其十进制解释。"

2 位加法器溢出表的高层示意图。
:::

@fig-2bit-add-overflow-table 里有三个溢出结果被框了出来：

* $1 + 1 = -2$，而不是 $2$
* $-2 + (-2) = 0$，而不是 $-4$
* $-1 + (-2) = 1$，而不是 $-3$

原先的 @fig-2bit-add-overflow-table 展示了这三次加法（以及其他一些加法）的位模式，由此得到本节的三条观察。

注意，符号不同的两个操作数相加仍然是允许的。例如 $1 + (-2) = -1$ 和 $0 + 1 = 1$ 都不会产生溢出。

::::

根据这些观察，我们可以设计一个简单的电路来产生溢出输出信号：**比较**第 n-1 级的进位输入与进位输出。而用来指示两个信号取值不同的简单电路，就是 **XOR 门**。

$$ \texttt{overflow} = \texttt{c}_{\texttt{n}} XOR \texttt{c}_{\texttt{n-1}} $$

@fig-cascade-add-overflow 画出了我们完整的 n 位加法器：

:::{figure} images/cascade-add-overflow.png
:label: fig-cascade-add-overflow
:width: 100%
:alt: "完整的行波进位加法器，用依次排列的单比特加法器模块表示，从 a0 与 b0 一直到 a_n-1 与 b_n-1。溢出检测在 a_n-1 与 b_n-1 的加法逻辑之后算出，用一个 XOR 门，输入是最后一个加法器模块之前的 c_n 和 c_n-1。"

带溢出检测的级联 n 位加法器。
:::

(sec-subtractor)=
## 减法器

前面提到过，加法和减法关系密切，所以我们有理由期待它们各自的电路也很相似。于是我们可以基于加法电路把减法也集成进来，让一个电路同时干这两件事。

正如我们一开始讨论[加法/减法器设计](#fig-add-sub-block)时所说，控制位 SUB 指示加/减法模块是否要做减法。由于补码（two's complement）的性质，下面这些成立：

* 当 SUB=0 时，电路执行加法 `A + B`。
* 当 SUB=1 时，电路执行减法 `A - B`。下面这些说法是等价的：
  * 计算 `A + (-B)`，其中 `B` 取补码。
  * 计算 `A + ~B + 1`。这正是补码的定义：按位取反再加 1。

最后这条观察给了我们一个非常干净的办法，把加法器电路扩展成加法器与减法器合用的电路：

1. 给结果加 1。
1. 把 `B` 的各位取反。

:::{hint} 把 SUB 接到 c{sub}`0`

要完成这个 +1，我们其实不需要第二个加法器，因为我们有一个没用上的输入 c{sub}`0`（第零位的进位输入位）。

  * 当 SUB=0 时，把 c{sub}`0` 接到 0。
  * 当 SUB=1 时，把 c{sub}`0` 接到 1，让最低那一列多加一个 1，从而实现那个额外的 +1。 

换句话说，把 SUB 接到 c{sub}`0`。

:::

:::{hint} 让 SUB 与 B 的各位做 XOR
减法还需要的另一项扩展，是在把 B 的各位送进加法器顶部之前先把它们全部取反。当然，我们希望这个取反是**有条件的**，取决于我们想让电路做哪种运算：ADD 还是 SUB。

我们又一次请出老朋友 XOR 门。只要看的角度对，XOR 门就是一个条件取反器（conditional inverter）——复习一下你的[按位运算的性质](#sec-bitwise-props)！

* 如果 XOR 门的一个输入是 0，那么输出取另一个输入的值。
* 反过来，如果 XOR 门的一个输入是 1，那么另一个输入就**取反**后通过。

所以我们可以在 B 的各位通往加法器输入的路上，让每一位和一个 SUB 一起穿过 XOR 门，从而有条件地把 B 取反！
:::

扩展后的加法器设计如下所示。当输入 SUB 为 1 时，模块执行减法；当 SUB=0 时，模块执行加法。

:::{figure} images/nbit-add-sub.png
:label: fig-nbit-sub-design
:width: 100%
:alt: "同样带溢出检测的 n 位加法器电路，但现在加上了减法器设计：用 XOR 门根据控制输入 SUB 有条件地取反 B，而 SUB 同时决定最初的进位输入位 c0。"

n 位加法/减法器设计的电路图。
:::
