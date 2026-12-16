---
title: "RISC-V 五级流水线"
---

(sec-five-stage-pipeline)=
## 学习目标

* 解释流水线（pipeline）寄存器是如何在五级流水线的各级之间传递数据的。
* 对比 RISC-V 指令的五个步骤在五级流水线处理器和单周期处理器中分别是如何实现的。
* 讨论流水线控制的几种做法。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/n5czmvbyX1w
:width: 100%
:title: "[CS61C FA20] 第 22.3 讲 - 流水线 II：流水线数据通路"
:::

::::

:::{warning} 复习流水线化的电路

我们强烈建议先读一读**流水线电路中的寄存器**，这部分内容在「同步数字系统」单元的[这一节](#sec-pipelining-circuits)里有讲解。

:::

本节我们把单周期处理器改造成 RISC-V 的**五级流水线处理器**。
流水线处理器把 [RISC-V 指令的五个步骤](#sec-five-steps)「拆开」成若干个**流水级（stage）**：指令按流水级依次执行，而不同指令的不同流水级可以在同一个时钟周期内**并行**执行。

(sec-pipeline-datapath)=
## 流水线数据通路

在下面两个可视化视图之间切换，观察五级流水线数据通路。每到一个时钟上升沿，**流水线寄存器**就把数据和控制信号送到下一个流水级。控制部分的讨论见[下文](#sec-pipeline-control)。

:::::{tab-set}
::::{tab-item} 五级流水线数据通路
:::{figure} images/five-stage-pipeline.png
:label: fig-five-stage-pipeline
:width: 100%
:alt: "五级流水线数据通路，IF、ID、EX、MEM 与 WB 之间由流水线寄存器隔开。"

RISC-V 五级数据通路图。流水级之间插入了流水线寄存器，把信号保持到下一个时钟周期。
:::
::::
::::{tab-item} 单周期数据通路
:::{figure} images/five-stage-single-cycle.png
:label: fig-five-stage-single-cycle
:width: 100%
:alt: "单周期数据通路，为便于对比而划分成指令执行的五个逻辑步骤。"

单周期 RISC-V 数据通路，按[五个步骤](#sec-five-steps)划分。
:::
::::
:::::

:::{note} 流水线寄存器

每个流水级要处理的是不同指令的数据。为此，五级流水线在每一级之间插入**流水线寄存器**。

**流水线寄存器**就是插在流水级之间的寄存器：它把某条指令在上一级算出的结果保存下来，供下一级使用。有了这些寄存器，处理器中的同一部分硬件就可以被多条指令共享。

:::

和[单周期数据通路](#sec-single-cycle)一样，在五级流水线里，数据与控制信号总体仍然是自左向右流动的，也仍然有两个回路。我们把之前引用过的 P&H 4.7 那段话扩充如下：

> 指令和数据在完成执行的过程中，总体上是自左向右穿过这五个流水级的。回到洗衣房的类比：衣服在流水线上往前走，越洗越干净、越烘越干、越叠越整齐，而且从不倒着走。
>
> 不过，这种指令自左向右的流动有两个例外：
>
> * 写回（write-back）级：它把结果写回到数据通路中间的寄存器堆（register file）
> * 选择 PC 的下一个值：在「PC 增量」和来自 MEM 级的分支地址之间二选一
>
> 自右向左流动的数据不影响当前指令；这些反向的数据移动只会影响流水线中更晚的指令。注意，第一处自右向左的数据流动会导致数据冒险（data hazard），第二处会导致控制冒险（control hazard）。[^hazards]

[^hazards]: 我们会在本章后面的一节里讨论[冒险](#sec-pipeline-hazards)。

我们按流水线寄存器所隔开的两个流水级来给它命名，例如 `IF/ID` 流水线寄存器指的是 `IF` 级与 `ID` 级之间的寄存器。P&H 4.7 中写道：

> 回到洗衣房的类比：我们可以在每两级之间放一个篮子，盛放下一步要处理的衣服。

## RISC-V 流水线处理器的五个流水级

现在我们结合 @fig-five-stage-pipeline 中新的五级流水线数据通路，重新审视 [RISC-V 指令的五个步骤](#sec-five-steps)。这五个步骤是：

```{embed} #sec-five-steps
```

下面则是 RISC-V 五级流水线处理器的各个流水级：一步对应一级。

(sec-five-stages)=
:::{note} RISC-V 指令的五个_流水级_

1. **取指（`IF`）**：从 IMEM 取出当前指令，并计算 `PC + 4`。

    此时正在更靠后的流水级（`MEM`）里并发执行的一条指令会设置控制信号 `PCSel`，以决定接下来要执行哪条指令。
1. **译码（`ID`）**：根据指令的各个位译出要做的操作，从 RegFile 读出寄存器，并生成 32 位的立即数（immediate）。

    `IF/ID` 流水线寄存器提供指令的各个位。
1. **执行（`EX`）**：用 ALU 做寄存器-寄存器运算（R-Type）、寄存器-立即数运算（I-Type、S-Type）、PC-立即数运算（加载类、B-Type、`jal`、`auipc`），或者直接取出立即数（`lui`）。

    `ID/EX` 流水线寄存器提供 ALU 的操作数，以及决定 ALU 做哪种运算的指令位。

    此外，还要用分支比较器（Branch Comparator）比较两个源寄存器的值，并把结果送进控制单元（control unit）。
1. **访存（`MEM`）**：从 DMEM 加载数据（或向 DMEM 存储数据）。

    `EX/MEM` 流水线寄存器提供访存地址以及要写入的数据。

    此外，分支比较器的结果到这个时候也已经知道了。由控制单元来确定 `PCSel` 控制信号。在[后面的一节](#sec-control-hazards)里，我们会讨论这种设计为什么会带来**控制冒险**，也就是指令可能乱序执行。
1. **写回（`WB`）**：写回 RegFile。

    `MEM/WB` 流水线寄存器提供要写入的数据，以及决定「写什么」的指令位（供 `WBSel` 多路选择器使用）。

    回忆一下，我们在讨论[指令时序](#sec-instruction-timing)时提到过：单周期数据通路的 `WB` 阶段只包含一个 MUX 和寄存器建立时间，因为当时假定 RegFile 单元是在时钟上升沿触发写入的。在[后面的一节](#sec-data-hazards)里，我们会讨论一种改过的 RegFile 单元，它可以在时钟的*下降沿*写入。
:::

(sec-pipeline-registers)=
## 五级数据通路中的流水线寄存器

下面我们按「每组流水线寄存器接收了什么」这个角度来讲解 @fig-five-stage-pipeline-registers。例如，讲 `IF/ID` 寄存器时，我们描述的是当前正在 `IF` 级里执行的那条指令。

::::{figure}
:label: fig-five-stage-pipeline-registers
:alt: "嵌入的幻灯片，用动画演示五级 RISC-V 数据通路中每组流水线寄存器在 IF、ID、EX、MEM、WB 之间分别捕获了什么内容。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vSMgaBei-28IrooFMzb-ygC5ZURZV2WCwkfozWm8e6q74JxnLWYUySPoWurEwVVUgAL7rDPgbnxmULt/pubembed?start=false&loop=false
:width: 100%
:title: "用动画逐步走完五级数据通路中各级流水线寄存器，包括本节讨论的每组寄存器接收了什么内容。访问 [原始 Google Slides](https://docs.google.com/presentation/d/1U2q6p5iPYqNPFLD4cDYgE2T4o7FA0dfSVsiAt0qBCsA/edit?usp=sharing)"
:::
这段动画逐步走完本节中逐条列出的文字内容。访问[原始 Google Slides](https://docs.google.com/presentation/d/1U2q6p5iPYqNPFLD4cDYgE2T4o7FA0dfSVsiAt0qBCsA/edit?usp=sharing)。更完整的图见 @fig-five-stage-summary。
::::

:::{note} `IF/ID`：展开说明
:class: dropdown

一条当前正处于 `IF` 级的指令，会把下面这些内容送进 `IF/ID` 流水线寄存器：

* `PC`：PC（也就是这条指令的地址）会被保存下来，以防后面的时钟周期还要用，例如在 `EX` 级里，条件分支/无条件跳转指令要用 ALU 计算 PC 相对地址。
* `inst`：在这一级从 IMEM 读出的指令数据，会被保存下来供指令的下一个流水级 `ID` 立即使用，比如用来确定源寄存器。回忆一下，在 `IF` 级，计算机无从知道可能正在取的是哪一类指令，所以它必须为任何指令做好准备，把可能用得到的信息沿着流水线往下传（P&H 4.7）。
:::

:::{note} `ID/EX`：展开说明
:class: dropdown

一条当前正处于 `ID` 级的指令，会把下面这些内容送进 `ID/EX` 流水线寄存器：

* `PC`：值不变，但这条指令在后面的级里可能还要用（见 `IF/ID` 的讨论）。我们让这份数据在 `IF/ID` 和 `ID/EX` 流水线寄存器之间直接传递。
* `RegReadData1`：这条指令在 `ID` 级读出的 RegFile 的 `rdata1` 输出信号。
* `RegReadData2`：这条指令在 `ID` 级读出的 RegFile 的 `rdata2` 输出信号。
* `imm`：立即数生成器的输出，在这条指令的 `ID` 级产生。
* `inst`：同样，我们把指令连同它的数据一起送到它的下一个级 `EX`。

:::

:::{note} `EX/MEM`：展开说明
:class: dropdown

一条当前正处于 `EX` 级的指令，会把下面这些内容送进 `EX/MEM` 流水线寄存器：

* `PC`：在这条指令的 `EX` 级里值不变，但在这条指令后面的周期里可能要用，例如 `auipc`。
* `ALUOut`：ALU 的结果，在这一级算出。
* `RegRead2`：寄存器 `rs2` 中的数据；如果这条指令是存储（S-Type），它在自己的 `MEM` 级就需要这份数据。
* `inst`：同样，我们把指令连同它的数据一起送到它的下一个级 `MEM`。
:::

:::{note} `MEM/WB`：展开说明
:class: dropdown

一条当前正处于 `MEM` 级的指令，会把下面这些内容送进 `MEM/WB` 寄存器。

* `ALU`：在这条指令的 `MEM` 级里值不变，但这条指令的下一个级 `WB` 要把它作为写回 RegFile 的候选之一。
* `PC+4`：为了避免把 `PC` 和 `PC + 4` 都沿着流水线往下送，我们额外加一个子电路，在这条指令的下一个级 `WB` 里重新算出 `PC + 4`，作为写回的候选之一。
* `Mem`：在这一级读 DMEM 得到的结果。
* `inst`：这里我们又重复了一遍。:-)
:::

(sec-pipeline-control)=
## 流水线控制

把数据通路流水线化之后，各条控制线的含义并没有改变，所以我们可以沿用同样的控制取值，只是现在按流水级把控制信号分组，如 @tab-controller-signals-pipeline 和 @fig-five-stage-control 所示。

:::{table} 控制逻辑所用的信号，按流水级分组。
:label: tab-controller-signals-pipeline

| 名称 | 流水级 |
| :-- | :-- |
| `ImmSel` | `ID` |
| `BrUn` | `EX` |
| `ASel` | `EX` |
| `BSel` | `EX` |
| `ALUSel` | `EX` |
| `MemRW` | `MEM` |
| `PCSel` | `MEM` |
| `WBSel` | `WB` |
| `RegWEn` | `WB` |

:::

要注意，`IF` 级没有什么特别需要控制的东西，因为读指令存储器和写 PC 这两条控制信号总是隐含地置为有效。

:::{tip} 快速自测
:label: block-pcsel-mem

假设我们在五级流水线数据通路上执行一条 B-Type 指令。在这条指令的哪个流水级，我们才知道条件分支是否跳转（taken）？

:::

:::{note} 展开答案
:class: dropdown

这个问题是故意用口语问的：CPU「知道条件分支是否跳转」到底是什么意思？

这通常属于*控制*的范围，而不是数据的范围。按这个定义，我们不妨把「跳转/不跳转」定义为：已经知道该往 PC 里写哪个值，也就是知道 `PCSel` 的取值。如 @fig-five-stage-control 所示，`PCSel` 信号是在**`MEM` 级**确定的。

控制逻辑在 `MEM` 级算出 `PCSel` 的结果，可分支比较器的输出在 `EX` 级就已经有了。
 所以*数据*比对应的*控制*信号早一个流水级就准备好了！想了解利用这一点的另一种设计，可以去看 CS 152。

:::

:::{figure} images/five-stage-with-control.png
:label: fig-five-stage-control
:width: 100%
:alt: "带控制信号标注的五级流水线图，标出各控制信号在哪些级被携带、又在哪些更晚的级被使用。"

带控制信号的 RISC-V 五级处理器图。
:::

### 实现流水线控制

实现控制，就是在每个流水级里、针对每条指令，把这些控制线设成正确的值。

上面的 @fig-five-stage-control 给出的是**一种**做法。现在每个流水级都有各自的控制单元，它根据当前正在该级执行的那条指令来决定控制信号。图中各控制信号组的输入正好说明了这一点：`inst (ID)`、`inst (EX)`、`inst (M)` 和 `inst (WB)`。

::::{note} 点击展开第二种做法。
:class: dropdown

另一种做法是在指令译码（`ID`）阶段尽可能多地把控制信号算出来，因为除了 `PCSel` 之外，所有控制信号都能从指令本身推出来。如 @fig-pipelined-control 所示，这种做法把流水线寄存器扩展成也携带控制信息，从而在各级之间流水「控制字」。它复用了单周期处理器里的大部分控制电路，但打破了 @tab-controller-signals-pipeline 中的分组方式。

:::{figure} images/pipelined-control.png
:label: fig-pipelined-control
:width: 80%
:alt: "在流水线寄存器中增加用于控制位的字段，让它们与数据通路中的值一起在各级之间流动。"

为控制信号额外增加的流水线寄存器示意图。
:::

::::

## 小结

完整的五级流水线处理器如 @fig-five-stage-summary 所示；课程参考卡片上也有这张图。

:::{figure} images/five-stage-summary.png
:label: fig-five-stage-summary
:width: 100%
:alt: "五级数据通路及相关流水线控制路径的合并汇总图。"

RISC-V 五级处理器图：数据通路与控制。
:::

我们学过的这种五级流水线在很多设备里都很常见：汽车、家电，等等。
