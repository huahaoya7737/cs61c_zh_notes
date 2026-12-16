---
title: "结构冒险"
---

(sec-structural-hazards)=
## 学习目标

* 解释为什么 RISC-V 流水线的硬件要求不会造成结构冒险。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/71Mb1OjKwbs
:width: 100%
:title: "[CS61C FA20] 第 22.2 讲 - 流水线 II：流水线冒险"
:::

::::

前面讲过：

:::{embed} #block-def-hazard-structural
:::

摘自 P&H 4.6：

> 如果在洗衣房里我们用一台洗烘一体的机器，而不是用分开的洗衣机和烘干机，就会出现结构冒险（structural hazard）。我们精心排好的流水线计划就被打乱了。
> 
> RISC-V 指令集在设计时就考虑到了流水线，因此设计者在设计流水线时要避开结构冒险相当容易。

换句话说，在我们当前这个五级流水线处理器里，**结构冒险不成问题**，除非对流水线做改动。那些_可能_存在的结构冒险，已经被 RV32I 的硬件要求挡住了。

假设有下面五条指令同时在我们的五级流水线里执行，如 @fig-structural-pipeline 所示。

:::{figure} images/structural-pipeline.png
:label: fig-structural-pipeline
:width: 70%
:alt: "流水线占用示意图，五个流水级各用一个符号表示。各级下方的标签显示，有五条不同的指令同时分别处于 IF、ID、EX、MEM 和 WB 级：指令 1 处于写回级，与此同时指令 2 处于 MEM 级，指令 3 处于 EX 级，指令 4 处于 ID 级，指令 5 处于 IF 级。"

五条指令 `inst1`、`inst2`、`inst3`、`inst4`、`inst5` 按顺序执行，在同一个时钟周期里占满了我们流水线的全部五个流水级（stage）。
:::

如果我们改动流水线的主要硬件部件，这些改动可能会怎样导致结构冒险？

### 寄存器堆（RegFile）

我们处理器里用的[寄存器堆](#sec-element-regfile)支持两条不同的指令同时对它做读和写。

::::::{grid} 2

:::::{grid-item}

:::{figure} images/regfile-no-structural-hazard.png
:label: fig-regfile-no-hazard
:width: 70%
:alt: "寄存器堆的矩形符号，输入为 wdata、rd、rs1 和 rs2，控制信号为 RegWEn，输出为 rdata1 和 rdata2。图中展示的是读写访问分开的模式，以避免结构冲突。"

RISC-V 的 RegFile 设计
:::
:::::

:::::{grid-item}

:::{figure} images/regfile-structural-hazard.png
:label: fig-regfile-hazard
:width: 70%
:alt: "另一种寄存器堆模块的符号，只有 wdata 和 rs 两个输入、同样的 RegWEn 控制信号，以及一个 rdata 输出。如果想在同一周期内对这个寄存器堆读写，这种组织方式就会造成读写资源冲突。"

另一种 RegFile 设计
:::
:::::
::::::
<!-- grid -->

在 @fig-structural-pipeline 里，寄存器堆被两处同时访问：处于 `ID` 级的 `inst4`（要读两个寄存器），以及处于 `WB` 级的 `inst1`（要写一个寄存器）。@fig-regfile-no-hazard 中这种 RV32I 的 RegFile 设计意味着，`inst1` 和 `inst4` 可以分别同时对寄存器堆做写和读，而不会引发结构冒险。

相比之下，@fig-regfile-hazard 里另一种 RegFile 设计就会引发结构冒险。`RegWEn` 指明这个周期里寄存器堆是用于读还是用于写，端口 `rs` 指明读或写时所使用的那个 5 位宽的寄存器值。然而这种 RegFile 设计不支持同时读写，因此想在同一周期里执行 `inst1` 和 `inst4` 就会引发结构冒险。

### 内存

我们处理器里用的[指令内存](#sec-element-imem)（IMEM）和[数据内存](#sec-element-dmem)（DMEM）是两个彼此独立的硬件元件。

:::{figure} images/separate-mem.png
:label: fig-separate-mem
:width: 60%
:alt: "左边是 IMEM 的矩形符号，输入为地址，输出为指令。右边是独立的 DMEM 矩形符号，输入为地址和 wdata，控制信号为 MemRW，输出为 rdata。这种内存分开的设计避免了指令内存与数据内存之间的冒险。"

RV32I 的 IMEM 和 DMEM 是两个独立的硬件单元。
:::

在 @fig-structural-pipeline 里，内存被两处同时访问：处于 `IF` 级的 `inst5`（要从 IMEM 读出一条指令），以及处于 `MEM` 级的 `inst2`（要从 DMEM 读出数据）。@fig-separate-mem 中把 IMEM 和 DMEM 分开，不会引发结构冒险，因为 `inst5` 和 `inst2` 可以同时访问内存。

相比之下，如果我们只用一个内存块（比如说干脆就把它叫做“MEM”），一次只能支持一次读或写（不管访问的是内存的哪一部分——指令还是数据），那么 `inst5` 和 `inst2` 想在同一周期访问内存，就会引发结构冒险。

这一点我们以后再讨论：在底层，IMEM 和 DMEM 其实是主存的缓存（cache），如 @fig-separate-onchip-mem 所示。这样的设计让它们能离处理器近得多，从而保持访存速度够快。

:::{figure} images/separate-onchip-mem.png
:label: fig-separate-onchip-mem
:width: 80%
:alt: "处理器与内存示意图，片上独立的指令内存和数据内存分别连到处理器数据通路。"

处理器与内存示意图：内存中分开的 IMEM 与 DMEM。
:::
