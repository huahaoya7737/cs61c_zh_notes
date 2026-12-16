---
title: "数据通路上的状态元件"
---

(sec-state-elements)=
## 学习目标

* 描述单周期 RISC-V 数据通路上的主要状态元件。
* 说出 RISC-V 数据通路上同步状态元件在什么时候被写入数据。
* 比较并对照 RISC-V 各状态元件的读行为和写行为。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/8Dv725H2-Os
:width: 100%
:title: "[CS61C FA20] 第 18.2 讲 - 单周期 CPU 数据通路 I：搭一个 RISC-V 处理器"
:::

::::

正如上一节提到的，CPU 有两类元件，这体现了许多数字逻辑系统的设计方式。

* 含有状态的[状态元件](#sec-state-elements)：寄存器和内存
* 对数据值进行运算的组合逻辑块：[ALU](#sec-alu)、其他组合逻辑等

这一节我们讨论 RISC-V 处理器里需要的**状态元件**。组合逻辑块会在我们逐步搭出完整数据通路的过程中讨论和介绍。

(sec-element-pc)=
### 程序计数器

程序计数器（Program Counter，PC）是 @fig-element-pc 里的一个 32 位寄存器，它保存**当前指令**的值，也就是当前时钟周期要执行的那条指令。

:::{figure} images/element-pc.png
:label: fig-element-pc
:width: 50%
:alt: "程序计数器块：一个 N 位寄存器，带数据输入、写使能、时钟输入，以及 N 位数据输出。"

程序计数器 PC 是 CPU 里的一个 32 位寄存器。
:::

:::{note} PC 的信号
:class: dropdown

**输入**：

* _数据_：N 位数据输入总线
* _控制_：写使能位。1：有效/高电平，0：无效/低电平。
* 时钟信号。

**输出**：

* _数据_：N 位数据输出总线

:::

**行为**：

* _读_：在其余任何时刻，数据输出都不变，它输出当前的值。
* _写_：**上升沿触发**。在时钟上升沿，若写使能为 1，就把数据输出置为数据输入（有 clk-to-q 的延迟）。

(sec-element-regfile)=
### 寄存器堆（Regfile）

**寄存器堆（register file）**，也叫 RegFile，共有 32 个寄存器：寄存器编号 `x0` 到 `x31`。

:::{figure} images/element-regfile.png
:label: fig-element-regfile
:width: 50%
:alt: "寄存器堆块：接收 32 位的 wdata、5 位的 rd、5 位的 rs1 寄存器值和 5 位的 rs2 寄存器值作为输入。该寄存器块输出两个 32 位的 rdata1 和 rdata2，并受 RegWEn 和 clk 信号控制。"

寄存器堆在图上记作 RegFile，它由寄存器 `x0` 到 `x31` 组成。
:::

::::{table} RegFile 的信号。课程项目里的信号名若不同，写在括号内。
:label: tab-regfile-signals
:align: center

| 名称 | 方向 | 位宽 | 说明 |
| :-- | :-- | :-- | :-- |
| `rs1` (`ReadIndex1`) | 输入 | 5 | 决定哪个寄存器的值被送到 `rdata1` (`ReadData1`) 输出 |
| `rs2` (`ReadIndex2`) | 输入 | 5 | 决定哪个寄存器的值被送到 `rdata2` (`ReadData2`) 输出 |
| `rd` (`WriteIndex`) | 输入 | 5 | 在时钟的下一个上升沿要写入的那个寄存器（若 `RegWEn` 为 1） |
| `wdata` (`WriteData`) | 输入 | 32 | 在时钟的下一个上升沿要写入 `rd` 的数据（若 `RegWEn` 为 1） |
| `RegWEn` | 输入 | 1 | 决定在时钟的下一个上升沿是否把数据写入寄存器堆 |
| `clk` | 输入 | 1 | 时钟输入 |
| `rdata1` (`ReadData1`) | 输出 | 32 | 由 `rs1` (`ReadIndex1`) 标识的那个寄存器的值 |
| `rdata2` (`ReadData2`) | 输出 | 32 | 由 `rs2`(`ReadIndex2`) 标识的那个寄存器的值 |
::::

**行为**：

* 寄存器通过它们 5 位的寄存器编号来访问：
  * `R[rs1]`：`rs1` 选出要放到 `rdata1` 输出总线上的寄存器。
  * `R[rs2]`：`rs2` 选出要放到 `rdata2` 输出总线上的寄存器。
  * `R[rd]`：当 `RegWEn` 置 1 时，`rd` 选出要通过 `wdata` 写入的那个寄存器。
* _读_：只要 `rs1` 和 `rs2` 有效，经过一段访问时间（access time）后 `rdata1` 和 `rdata2` 就有效，_与 `RegWEn` 被置成什么值无关_。
* _写_：**上升沿触发写入**。在时钟上升沿，若 `RegWEn` 置 1，就把 `wdata` 写入 `R[rd]`。

:::{note} 时钟信号只在写的时候起作用！

对于_读_操作，寄存器堆的行为就像**一个组合逻辑块**。换个说法：读操作_并不_与时钟上升沿对齐，而是持续不断地发生，根据输入更新数据输出（经过一段访问时间延迟之后）。这是一个必要的假设，只有这样才能保证我们的单周期数据通路在一个周期内完成一条指令的所有阶段。
:::

(sec-element-dmem)=
### DMEM：数据内存

在这门课里，内存是“魔法”。假设有一个 32 位、按字节编址的内存空间，访存以 32 位的字（word）为单位。更细的内容我们在课程项目里讲。

在单周期数据通路里，我们必须**两次**访问内存：一次在 `IF`（取指）期间，从内存读出指令；另一次在 `MEM`（访存）期间，前提是我们需要从内存加载数据或向内存存储数据。因此我们需要两个内存块：分别用于指令内存和数据内存的 IMEM 和 DMEM。[^imem-dmem-cache]

[^imem-dmem-cache]: 在底层，IMEM 和 DMEM 是 L1 缓存（cache）的占位者：`L1i`、`L1d`。见[后面某一节](#sec-multi-level-caches)。

数据内存块 DMEM 的写入是边沿触发的，和 RegFile 一样。

:::{figure} images/element-dmem.png
:label: fig-dmem-block
:width: 50%
:alt: "数据内存块：32 位地址输入、32 位写数据输入、MemRW 和 clk 控制信号，以及 32 位 rdata 输出。"

数据内存块 DMEM。读操作的行为像组合逻辑，而写操作发生在时钟上升沿。
:::


::::{table} DMEM 的信号。课程项目里的信号名见[部分加载与存储](#sec-datapath-partial-load-store)一节。
:label: tab-dmem-signals
:align: center

| 名称 | 方向 | 位宽 | 说明 |
| :-- | :-- | :-- | :-- |
| `addr`  | 输入 | 32 | 要读或要写的内存地址 |
| `wdata` | 输入 | 32 | 要写入内存的数据 |
| `MemRW` | 输入 | 1 | 决定在时钟的下一个上升沿是否把数据写入内存 |
| `clk` | 输入 | 1 | 时钟输入 |
| `rdata` (`MemReadData`) | 输出 | 32 | 内存中 `addr` (`MemAddress`) 处的数据 |

::::

**行为**：DMEM 的读/写行为与寄存器堆类似，只不过现在我们提供的输入是内存地址，而不是寄存器编号。

* 读：地址 `addr` 选出要放到 `rdata` 总线上的字。若 `MemRW` 为 0 且 `addr` 有效，则经过访问时间后 `rdata` 有效。
* 写：**上升沿触发写入**。在时钟上升沿，若 `MemRW` 置 1，就把 `wdata` 写入地址 `addr`。

:::{warning} 部分加载与存储

项目里我们实现的是一个更复杂的 DMEM 块，见[部分加载与存储一节](#sec-datapath-partial-load-store)。
:::

(sec-element-imem)=
### IMEM：指令内存

指令内存块 IMEM 是一块**只读存储器**，用来取指令。[^imem-foot]

[^imem-foot]: 加载程序时我们其实需要写指令内存，为简单起见这里把这一点忽略掉。

:::{figure} images/element-imem.png
:label: fig-element-imem
:width: 50%
:alt: "指令内存块：32 位地址输入、32 位指令输出，建模为只读的组合取指逻辑。右侧是 IMEM 块的信号。"

在我们的 CPU 里，指令内存块 IMEM 是只读的，行为像组合逻辑。
:::

::::{table} IMEM 的信号。课程项目里的信号名若不同，写在括号内。
:label: tab-imem-signals
:align: center

| 名称 | 方向 | 位宽 | 说明 |
| :-- | :-- | :-- | :-- |
| `addr` (N/A) | 输入 | 32 | 要读的内存地址 |
| `inst` (`Instruction`) | 输出 | 32 | 内存地址 `addr`(`ProgramCounter`) 处的指令 |

::::

**行为**：

* 读：地址 `addr` 选出要放到 `inst` 总线上的字。若 `addr` 有效，则经过访问时间后 `inst` 有效。

:::{warning} IMEM 没有时钟！

在我们的 CPU 里，我们假设 IMEM 是一个只读状态元件，且**不接时钟**。因此它_始终_表现得像组合逻辑块。

:::
