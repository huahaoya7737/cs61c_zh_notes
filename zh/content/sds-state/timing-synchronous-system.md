---
title: "同步系统的时序"
subtitle: 作者：John Wawrzynek，Lisa Yan 修订
---

## 学习目标

* 解释为什么寄存器（register）有助于让同步系统保持稳定。
* 计算一个电路关键路径（critical path）的延迟。
* 确定给定电路的最高时钟频率（clock frequency）。
* 解释保持时间违例（hold time violation）以及如何避免它。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/NJp8PSGsV9U
:width: 100%
:title: "[CS61C FA20] 第 15.1 讲 - 状态、状态机：累加器"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/Q8jlosmglo0
:width: 100%
:title: "[CS61C FA20] 第 15.3 讲 - 状态、状态机：重新审视累加器"
:::
::::

组合逻辑电路（combination logic circuit）完全根据输入信号产生输出。它们被用于各种各样的功能。而状态元件（state element）则只有少数几种非常专门的用途。这类电路会记住自己的输入信号值。

:::{tip} 寄存器可以用来控制组合逻辑电路之间信号的流动。

本节中的累加器（accumulator）例子应当能让你相信：在某些地方，状态元件对于电路的正确功能是必需的。

不过，引入状态元件会影响在一个给定时钟周期（clock period）内能完成多少事情。我们在下面讨论这一点。

:::

:::{tip} 寄存器可以用来提高可达到的时钟频率。

借助流水线寄存器（pipeline register）的概念，我们可以在电路中加入寄存器，从而真正提升性能。我们在[下一节](#sec-pipelining-circuits)讨论这个想法。
:::

## 累加器示例

我们来考虑这样一个电路的设计：它的任务是把一串整数 $X_0, X_1, X_2, \dots, X_{n-1}$ 求和。假设有另一个电路把这些数逐个送进来——每个时钟周期送一个。下图是求和电路抽象之后的图形化表示——我们把这个模块称为“sum”。$X$ 的值每个周期送入一个，经过 $n$ 个周期之后，和就出现在输出 S 上。

:::{figure} images/accumulator-block.png
:label: fig-acc-block
:width: 45%
:alt: "累加器的抽象方框符号，输入 x_i 逐个送入并在 sum 输出 S 上累加，经过 n 个时钟周期后可用。"

累加器的框图。
:::

为了得到想要的功能，sum 模块里该放什么？显然这个电路需要一个加法器（adder）。另外，每一步我们都需要把当前的和取出来、送回加法器的输入，好让它再加上另一个 X 值。

### 反例：不稳定的电路

@fig-accumulator-circuit-unstable 是我们的第一次尝试：

:::{figure} images/accumulator-circuit-unstable.png
:label: fig-accumulator-circuit-unstable
:width: 55%
:alt: "反例加法器，其 sum 输出直接接回加法器输入，缺少寄存器，于是和会在一个周期内自己反复累加、重复计数。"

累加器的电路图。
:::

我们仔细考察这个电路的工作过程，看看它能不能胜任。假设 $S$ 从 $0$ 开始。然后我们送入 $X_0$。经过一小段延迟（加法器的传播延迟，$\tau_{add}$）之后，$S$ 变成 $X_0$。再过 $\tau_{add}$ 的延迟，S 变成 $X_0 + X_0$；再过 $\tau_{add}$ 的延迟，S 变成 $X_0 + X_0 + X_0$，如此下去。由于 $\tau_{add}$ 通常小于时钟周期，**所有这些对 $X_0$ 的加法都会在 $X_1$ 被送入之前发生。**

这显然不是“sum”应有的行为。这个电路失控了！我们需要某种办法来控制计算，**一次只走一步**。

(sec-use-register)=
### 使用寄存器

控制计算的办法，是在**反馈路径（feedback path）**（从加法器输出接回其输入的那条连线）上放一个寄存器，如 @fig-accumulator-circuit-register 所示。

:::{figure} images/accumulator-circuit-register.png
:label: fig-accumulator-circuit-register
:width: 55%
:alt: "加法器电路，反馈路径经过一个带复位的时钟寄存器，从而在 X 更新之间保持部分和稳定。"

带复位的累加器电路图。
:::

在下一个 $S$ 正在形成的过程中，寄存器一直保持着当前值。等到我们对下一个 $S$ 满意了，就把它载入寄存器，同时送入新的 $X$ 值，然后等待加法器的输出端出现新的 $S$。对全部 $n$ 个 $X$ 值，这个过程重复进行。

**复位信号（reset signal）**是寄存器电路的一个常见特性。在[电路图](#fig-accumulator-circuit-register)中，这就是送到寄存器的“reset”输入信号。这个信号可以把寄存器的值清零，于是给了我们一种初始化电路的手段。

:::{note} 关于复位信号的更多说明
:class: dropdown

寄存器的“reset”输入是一个特殊输入，它把寄存器清零，使其中保存全 0。

最常见的一种复位输入叫做**同步复位（synchronous reset）**：如果在时钟信号的_上升沿（rising edge）_上复位输入信号为 1，那么寄存器就被清零，而不管输入 D 是什么值。换句话说，复位信号优先于数据输入，强制寄存器变成全 0。
:::

### 波形图

@fig-accumulator-timing 给出了[累加器电路](#fig-accumulator-circuit-register)**大致**工作情况的波形图，迭代了若干次。结果一次一个、干净地产生出来。在这个例子里，寄存器的作用是“拖住”数据在电路中从一处传到另一处的过程。

电路的输出记作 $S_i$，寄存器的输出记作 $S_{i-1}$，以此提醒我们：寄存器把信号延迟了 1 个周期。所以，如果电路的输出正保存着第 i{sup}`th` 次迭代的结果，那么寄存器保存的就是第 (i − 1){sup}`th` 次迭代的结果。

:::{figure} images/accumulator-timing.png
:label: fig-accumulator-timing
:width: 100%
:alt: "时序图，时钟、输入 X、加法器输出 S_i 与延迟一个周期的寄存器输出 S_i-1 的波形对齐，显示该电路每个周期完成一次累加。"

累加器的大致时序图，现在加上了寄存器输出 $S_{i-1}$ 的波形。
:::

:::{note} 展开对 @fig-accumulator-timing 的说明
:class: dropdown

先看寄存器输出 $S_{i−1}$ 上的变化时刻。它跟随时钟的上升沿，只晚了实现该寄存器所用触发器（flip-flop）的 clk-to-q 时间那么一点。我们假设输入 $X$ 恰好在同一时刻送入。这两个值一起穿过加法器，经过一小段延迟（加法器的传播延迟 $\tau_{add}$）之后，加法器的输出端出现新的结果 $S_i$。然后就一切安静，直到时钟的下一个上升沿。在那个时刻，输出值被送入寄存器，整个过程重复一遍。
:::

### 不同的信号到达时刻

实际中 $X_i$ 未必与反馈值 $S_{i−1}$ 同时到达。@fig-accumulator-timing-realistic 中的波形显示：$X$ 比 $S_{i−1}$ **稍晚一点**到达。

:::{figure} images/accumulator-timing-realistic.png
:label: fig-accumulator-timing-realistic
:width: 100%
:alt: "与理想情况类似的累加器时序图，但 X 比 S_i-1 稍晚翻转，于是加法器输出在输入不稳定期间短暂变成不确定值，随后在下一个采样沿之前稳定下来。"

尽管 $X_i$ 与 $S_{i-1}$ 到达累加器的时刻不同，但时钟周期足够长，$S_i$ 在时钟的下一个上升沿之前已经稳定。
:::

:::{note} 展开对 @fig-accumulator-timing-realistic 的说明
:class: dropdown
当寄存器刚捕获 $X_0$ 时，在一小段时间里 $X$ 输入上还是 $X_0$，于是加法器开始计算 $X_0 + X_0$！不过，等 $X$ 输入变成 $X_1$ 时，这个错误的计算很快就被中止了。不幸的是，这个被中止的计算很可能还是走完了加法器，在输出上造成一种不稳定。不过，$S_i$ 上的不稳定对 $S_{i−1}$ 没有影响，因为它在 $S_i$ 变坏之前就已经把值捕获下来了。
:::

如上所见，每个周期里都有一小段时间加法器的输入不一致。这种到达时刻不匹配以及由此产生的输出不稳定，在许多电路中都很常见。在设计正确的电路里，这种不稳定绝不会发生在时钟上升沿附近，因此被寄存器和下游电路忽略掉。

## 计算最高时钟频率

注意，最高时钟频率（即最短时钟周期）受加法/移位操作传播延迟的限制。如果我们把时钟周期弄得太短，加法/移位逻辑就没有足够的时间产生输出，输出寄存器就会捕获一个错误的值。

与此同时，我们还想造出高带宽（bandwidth）的电路，也就是每秒产生很多输出。我们希望在高的时钟频率与稳定的输出之间找到理想的平衡。

(sec-critical-path)=
:::{hint} 最短时钟周期就是关键路径上的延迟。

**电路的关键路径（critical path）**：在输入与输出之间，造成最坏情况（最大）延迟的那条路径。通常，这是通过找出从任一寄存器（触发器）输出到任一寄存器（触发器）输入的最长延迟来确定的。
:::

(sec-max-clock-frequency)=
:::{hint} 最高时钟频率是最短时钟周期的倒数。

$T$ 是时钟周期（单位秒，或纳秒），$f$ 是时钟频率（单位周期/秒，即 s{sup}`-1`，或 Hz，或 GHz）。

关系：$f = 1/T$。
:::

@fig-critical-path 展示了一个典型电路。

:::{figure} images/critical-path.png
:label: fig-critical-path
:width: 55%
:alt: "寄存器到寄存器的模板路径：clk-to-q（蓝色箭头）、组合逻辑延迟（粉色箭头）与建立时间（绿色箭头）三部分预算，说明路径上哪些因素决定最短时钟周期。"

要确定最短时钟周期，就计算关键路径上的延迟。
:::

在这个电路里，关键路径是：

$$\text{critical path} = \text{clk-to-q delay} + \text{CL delay} + \text{setup time}$$

其中 clk-to-q 延迟和建立时间（setup time）是寄存器的属性（例如内部触发器），而 CL 延迟是信号穿过组合逻辑块的延迟。

::::{tip} 快速检验

@fig-critical-path-practice 所示电路的最高时钟频率是多少？

* **A.** 5 GHz
* **B.** 200 MHz
* **C.** 500 MHz
* **D.** 1/7 GHz
* **E.** 1/6 GHz
* **F.** 其他值

假设所有寄存器的 clk-to-q 延迟、建立时间、保持时间（hold time）都是 1 ns；与门（AND gate）的传播延迟是 1 ns；所有未连接的输入都来自寄存器。

:::{figure} images/critical-path-practice.png
:label: fig-critical-path-practice
:width: 55%
:alt: "用于练习的组合逻辑图，包含若干两输入与门和一个触发器。关键路径的延迟此时尚未标注，留作练习。"

示例电路。
:::
::::

::::{note} 展开答案
:class: dropdown

* **B.** 200 MHz

关键路径在 @fig-critical-path-answer 中用高亮标出。

:::{figure} images/critical-path-answer.png
:label: fig-critical-path-answer
:width: 55%
:alt: "同一个与门链电路，最长的寄存器到寄存器关键路径用黄色高亮标出。这条关键路径经过四个与门中的三个。"

示例电路，关键路径已高亮标出。
:::

$$
\begin{align}
\text{critical path}
  &= \text{clk-to-q delay} + \text{delay of 3 AND gates} + \text{setup time} \\
  &= 1 \text{ns} + 3 \text{ns} + 1 \text{ns} \\
  &= 5 \text{ns}
\end{align}
$$

最短时钟周期是 5 ns，即每周期 $10^{-9}$ 秒。因此最高频率是 $1/(5 \times 10^{-9} \text{s}) = (0.2 \times 10^9) \text{s}^{-1} = (200 \times 10^6) \text{Hz}$，即 200 MHz。

::::

## 保持时间违例

上面我们说到，关键路径决定了我们为保证寄存器元件得到稳定输入所能使用的最高时钟频率。接下来我们提出另一个问题：**保持时间违例（hold time violation）**。

回想[前面](#sec-registers)讲过，**保持时间（hold time）**是指在时钟上升沿_之后_，寄存器的输入 d 必须保持稳定的那段时间。有些情况下数据在电路中传播得太快，以至于寄存器的输入在保持时间窗口内就变得不稳定了。

这种情况虽然少见[^hold-time-violation]，但只要时钟元件之间的_最好情况_延迟比保持时间_更短_，就可能发生。要缓解它，我们可以给电路的组合逻辑人为加上延迟，从而增大最好情况下的延迟。

[^hold-time-violation]: 参见[前面某一节](#sec-registers)中的相关脚注。
