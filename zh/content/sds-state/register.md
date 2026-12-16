---
title: "寄存器"
subtitle: "改编自 John Wawrzynek"
---

(sec-registers)=
## 学习目标

* 识别存储电路的性质。
* 描述正边沿触发的 D 型触发器的行为。
* 在 FF（触发器）时序图中识别建立时间、保持时间和 clk-to-q 延迟。
* 解释建立时间和保持时间对采样输入的重要性。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/OPj9eUw5O_M
:width: 100%
:title: "[CS61C FA20] 第 15.2 讲 - 状态与状态机：寄存器细节——触发器"
:::

::::

正如我们在[前面一节](#sec-cl-practice)中看到的，组合逻辑（combinational logic）电路提供了执行指令所需的全部功能，包括所有算术与逻辑运算、让程序计数器（PC）的值自增、判断何时分支、计算新的 PC 目标值等等，但它们对以前的输入或输出没有任何记忆。**存储电路**（memory circuit）[^sds-handout] 是另一类用于构建处理器的电路示例，这类电路确实会记住它的输入。这种存储电路被用来实现通用寄存器（general purpose register），如 @fig-reg-circuit 所示。

[^sds-handout]: 本讲义改编自 John Wawrzynek 教授的讲义：[SDS Handout](../resources/sds.pdf)。

:::{figure} images/register-circuit.png
:label: fig-reg-circuit
:width: 70%
:alt: "寄存器符号，带有 n 位数据输入 D、存储的 n 位输出 Q，以及决定何时捕获新值的 LOAD 控制端。"

用存储电路实现的寄存器示意图。
:::

## 通用寄存器：一种存储电路

在一个称为 **LOAD** 的特殊输入的控制下，寄存器捕获输入信号的值，并无限期地保持它，直到装入另一个值为止。寄存器存储的值会出现在寄存器的输出端（在它被装入之后很短的时间内）。如果处理器在某个时刻往寄存器里装入了一个值，它之后可以回来把这个值读出来。即使在这期间寄存器输入端出现了别的值，寄存器的输出值也不会改变，除非通过 **LOAD** 输入发出信号指示它改变。所以，只要处理器能控制 **LOAD** 输入上的信号，它就能完全掌控存什么、什么时候存。

系统时钟信号 **CLK**（见[时钟](#sec-clock)）常常被用作寄存器上的 LOAD 信号，如 @fig-clk-reg 所示。这种接法意味着，对这个寄存器来说，每个时钟周期都会装入一个新值。这是一种很有用的配置，我们会在[后面一节](#sec-use-register)中探讨。

:::{figure} images/clocked-register.png
:label: fig-clk-reg
:width: 70%
:alt: "时钟驱动寄存器：它的捕获由 CLK 而不是显式的 LOAD 线决定，在每个有效时钟边沿把存储的 n 位输入更新为 n 位输出。"

用存储电路实现的时钟驱动寄存器示意图。
:::


(sec-flip-flops)=
## 寄存器里有什么？触发器

如 @fig-reg-comps 所示，一个 `n` 位宽的寄存器不过就是 `n` 个更简单电路的实例[^state-handout]。

[^state-handout]: 本讲义改编自 John Wawrzynek 教授的讲义：[State Handout](../resources/state.pdf)。

:::{figure} images/register-components.png
:label: fig-reg-comps
:width: 100%
:alt: "n 位寄存器画成 n 个并联的 D 触发器，它们共用一个时钟，并产生捆绑成束的 n 位 Q 输出。"

由 `n` 个称为**触发器**的更简单电路的实例搭建而成的寄存器示意图。
:::

我们把这种简单的电路称为**触发器（flip-flop）**，简称 FF。它是 1 位宽的寄存器，这个名字来自它工作时会在保持 `0` 和保持 `1` 之间来回翻转（flip 和 flop）。`CLK`（或 `LOAD`）信号被送到全部 `n` 个 FF 的 `CLK`（或 `LOAD`）输入端。每个 FF 负责存储寄存器所存 `n` 位数据中的一位。按寄存器的惯例，输入端标为 `D`，输出端标为 `Q`。就单个位而言，输入端标为 `d`，输出端标为 `q`。

### 边沿触发的 D 型触发器

最常见的 FF 类型称为**边沿触发的 D 型触发器**（edge-triggered d-type flip-flop）。在内部，每个 FF 大约由 10 个晶体管（transistor）构成。FF 的工作过程用 @fig-ff-waveform 中的波形图来说明。该图展示的是**正**边沿触发的 D 型触发器的工作过程，它是两类边沿触发 D 型触发器之一。另一类是*负*边沿触发的 D 型触发器——不过在 CS 61C 中，我们只关注正边沿触发器。

:::{figure} images/ff-waveform.png
:label: fig-ff-waveform
:width: 100%
:alt: "D 触发器的时钟、数据 d 与输出 q 波形，显示输出 q 只在时钟上升沿之后才被更新为与输入 d 相同。"

边沿触发 D 型 FF 工作过程的波形图。
:::

### 正边沿触发的 D 型触发器

对正边沿触发的 D 型 FF 来说，在每个正（上升）时钟边沿，`d` 输入被采样并传送到 `q` 输出。在其他所有时刻，`d` 输入都被忽略。

:::{tip} 我们怎样验证正边沿触发 D 型 FF 的行为？

我们把这个过程的验证留作练习交给你！先从观察正边沿触发 D 型 FF 的波形入手。你应该会看到，`q` 输出唯一会变化的时刻就是时钟上升沿之后的一瞬间。在一个时钟周期内，`d` 输入可以上下变化很多次，但只有它在时钟上升沿那一刻的值才是重要的。输入就是在这时被采样的。

你可能还会注意到有些时刻，FF 的输出并没有响应时钟上升沿而变化。这种情况只在 `d` 输入和 `q` 输出本来就已经是同一个值时才发生！
:::

::::{note} 点击查看一个仿真器波形图示例！
:class: dropdown

:::{figure} images/waveform-diagram.png
:label: fig-waveform-ff
:width: 100%
:alt: "用数字工具生成的一个示例波形图，画出 clk、d、q 的时序轨道，显示与 Verilog 或仿真器波形一致的边沿触发采样行为。"

正边沿 D 型 FF 的仿真器波形图。
:::
::::

### FF 时序图

正边沿触发 D 型 FF 的详细时序图见 @fig-ff-timing。和组合逻辑电路一样，FF 无法瞬间改变它的输出。此外，在内部传送输入也需要时间。因此，`d` 输入必须在时钟上升沿之前的一小段时间内保持稳定——这段时间称为**建立时间（setup time）**——并且在边沿之后的一小段时间内继续保持稳定，即**保持时间（hold time）**。建立时间和保持时间合在一起，构成了一个 `d` 输入不能变化的窗口。如果它在这个窗口内发生变化，FF 就不能可靠地捕获新的输入。还要注意，一旦 FF 响应时钟上升沿捕获了新输入，它还需要一小段时间才能把新值送到输出端（称为 **clk-to-q 延迟**）[^hold-time-clk-to-q]。

:::{figure} images/timing-diagram.png
:label: fig-ff-timing
:width: 55%
:alt: "以 CLK 上升时钟边沿为重点的带标注时序图。图中标出了边沿之前建立时间（A）、边沿之后保持时间（B）、以及边沿之后直到输出 q 稳定所需的 clk-to-q 延迟（C）这几个区间；d 必须在整个建立-保持窗口内保持稳定。"

正边沿触发 D 型 FF 的时序图。
:::

看上面的 @fig-ff-timing：

* `A` 表示**建立时间**。
* `B` 表示**保持时间**。
* `C` 表示 **clk-to-q 延迟**。
* 黄色竖向虚线表示输入 `d` 必须保持稳定的时间窗口（从建立时间开始到保持时间结束）。

[^hold-time-clk-to-q]: 保持时间与 clk-to-q 延迟之间没有固定的关系，因为前者描述的是输入，后者描述的是输出。不过在实践中，保持时间小于 clk-to-q 延迟。
