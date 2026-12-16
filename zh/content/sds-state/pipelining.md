---
title: "用流水线提升性能"
subtitle: "作者：John Wawrzynek，Lisa Yan 修订"
---

:::{warning} 本内容不在期中考试范围内。

这部分内容会在我们讨论[五级 RISC-V 数据通路](#sec-five-stage-pipeline)里的流水线（pipeline）时讲到。
:::

(sec-pipelining-circuits)=
## 学习目标

* 解释如何用寄存器来提升电路的**吞吐量（throughput）**性能。
* 比较输入数据在*流水线*电路和*非流水线*电路里是如何被送进去的。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/fxjbBygDzBo
:width: 100%
:title: "[CS61C FA20] 第 15.4 讲 - 状态、状态机：用流水线提升性能"
:::

::::

在[上一节](#sec-use-register)里，我们看到过一个例子，说明为了保证电路行为正确，为什么需要寄存器。现在我们来看，寄存器如何还能用来提高可达到的时钟频率，从而通过流水线提升电路的性能 [^state-handout]。

[^state-handout]: 本讲义改编自 John Wawrzynek 教授的讲义：[状态讲义](../resources/state.pdf)。

## 非流水线电路

假设我们需要把两个组合逻辑（combinational logic）电路级联起来：一个加法器（adder）和一个移位器（shifter）。这个电路的思路是：输入值到达之后，先把它们相加，再移位若干位。我们可以想象，这个电路组合是处理器的一部分。@fig-non-pipelined-adder 的左侧画出了这个示例电路，右侧是时序图（timing diagram）。

:::{figure} images/non-pipelined-adder.png
:label: fig-non-pipelined-adder
:width: 100%
:alt: "左侧是一个非流水线加法器，由寄存器、加法器逻辑、移位器和第二个寄存器组成。右侧是时序图，画出公共时钟，以及输入值与移位器输出值如何变化，使得每个时钟周期完成一次完整的先加后移操作。"

*非流水线*加法/移位电路的示意图以及相应的时序图。
:::

我们假定输入值来自一个寄存器（在 @fig-non-pipelined-adder 里画成一个合并的寄存器块），输出则进入一个寄存器。每个时钟周期，我们同时把一对新的输入值捕获进输入寄存器，并把上一次的结果捕获进输出寄存器。这个电路工作时的波形画在 @fig-non-pipelined-adder 的右侧。从输入（输入寄存器的输出）到输出（输出寄存器 $R_{i-1}$ 的输出）有一个时钟周期的延迟。

## 流水线电路

最大时钟频率（最小时钟周期）受限于加法/移位操作的传播延迟。如果我们把时钟周期设得太短，那么加法/移位逻辑就没有足够的时间产生输出。结果，输出寄存器会捕获到一个错误的值。

如果我们觉得这个能正常工作的电路的时钟周期太长了，可以选择把加法/移位操作拆成两个周期：第一个周期执行*加法*，第二个周期执行*移位*。我们可以在两个模块之间插入一个新寄存器来实现这个想法，如 @fig-pipelined-adder 左侧所示。

:::{figure} images/pipelined-adder.png
:label: fig-pipelined-adder
:width: 100%
:alt: "左侧是一个流水线加法器，由寄存器、加法器逻辑、额外的流水级寄存器、移位器和第三个寄存器组成。右侧是时序图，画出公共时钟，以及输入与所有中间输出值如何变化，从而形成两级重叠，使每一级都在更短的周期里每个周期都工作。"

*流水线*加法/移位电路的示意图以及相应的时序图。
:::

每个时钟周期，数据从 `reg1` 的输出出发、经过加法器移动到 `reg2` 的输入，或者从 `reg2` 的输出出发、经过移位器移动到 `reg3` 的输入。由于数据不再需要在一个时钟周期里穿过两个模块，时钟频率就可以提高了。这个流水线加法/移位操作的波形画在 @fig-pipelined-adder 的右侧。

:::{note} 这个电路每个时钟周期都能接收新的输入值吗？

**能！** 关于这个新的流水线电路，有一个很有意思的观察：数据穿过加法器并被捕获到 `reg2` 之后，在下一个时钟周期，数据移入移位器的同时，新数据可以同时移入加法器——因为加法器这时已经空出来了。因此，每个时钟周期都可以把新的输入数据送入电路。
:::

## 增加寄存器以提升性能

正如下面的公式所示，从把一组数据送入电路，到它出现在输出端，现在会有**两个**时钟周期的延迟。不过新的时钟周期更短，所以按绝对时间算，从数据输入到输出之间的延迟——也就是**延迟（latency）**——并没有明显变差。更重要的是，由于这一变换和新的更高时钟频率，结果的产生速率更高了（每秒更多输出，即**吞吐量**）。

::::{card}
:header: 非流水线电路 (@fig-non-pipelined-adder)

```{math}
\begin{aligned}
\text{Critical path delay} &= t_{\texttt{clk-to-q}} + t_{\texttt{add}} + t_{\texttt{shift}} + t_{\texttt{setup}} \\
\text{latency} &= t_{\texttt{clk-to-q}} + t_{\texttt{add}} + t_{\texttt{shift}} + t_{\texttt{setup}} \\
\end{aligned}
```
::::


::::{card}
:header: 流水线电路 (@fig-pipelined-adder)

```{math}
\begin{aligned}
\text{Critical path delay} &= \max \{ t_{\texttt{clk-to-q}} + t_{\texttt{add}} + t_{\texttt{setup}}, t_{\texttt{clk-to-q}} + t_{\texttt{shift}} + t_{\texttt{setup}} \} \\
\\
\text{Latency} &= t_{\texttt{clk-to-q}} + t_{\texttt{add}} + t_{\texttt{setup}} + t_{\texttt{clk-to-q}} + t_{\texttt{shift}} + t_{\texttt{setup}}
\end{aligned}
```
::::

如果你评价的标准是结果/时间，也就是**吞吐量**，那么流水线是一个不错的变换。如果你更关心任何一组输入值上的**延迟**（或者说延时），那么这个变换就不太理想。

<!-- ## 图示

:::{figure} #fig-general-model-sds
:width: 100%
:alt: "同步系统草图：组合逻辑模块与寄存器交错排列，可有反馈，时钟分布网络只连接到寄存器的时钟引脚。"

SDS 的通用模型。@fig-general-model-sds 见[上一节](#sec-signal-waveform-clock)。
:::

:::{figure} images/general-model-sds-pipeline.png
:label: fig-general-model-pipeline
:width: 100%
:alt: "同样的 SDS 结构，但额外的流水级寄存器把长的组合逻辑路径切开，从而抬高时钟频率。"

流水线版 SDS 通用模型的示例图。
::: -->
