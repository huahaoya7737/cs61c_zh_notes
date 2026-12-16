---
title: "R-Type 数据通路与 ALU"
---

(sec-datapath-r-type)=
## 学习目标

* 实现一个支持 R-Type 指令的数据通路（datapath）。
* 比较支持 `add` 与 `sub` 指令所需的数据通路元件与逻辑。
* 说明支持 RV32I 指令的 ALU 元件在高层设计上该怎么考虑。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/f1cZGi4mZqo
:width: 100%
:title: "[CS61C FA20] 第 18.3 讲 - 单周期 CPU 数据通路 I：R-Type 加法数据通路"
:::

看到 7:40 为止。7:40 之后关于 add 时序的内容在[后面的小节](#sec-instruction-timing)里讨论。
::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/fVjZzX46SU4
:width: 100%
:title: "[CS61C FA20] 第 18.4 讲 - 单周期 CPU 数据通路 I：减法数据通路"
:::

::::

## 构建一个能执行 `add` 的处理器

我们先来搭一个最简单的处理器：它只能处理一条指令，就是 `add`。程序就是一串 `add`：

```bash
add x18 x18 x10
add x18 x18 x18
add ...
```

:::{hint} 复习 `add` 指令

* [`add` 指令](#sec-rv-arithmetic)
* [R-Type 指令格式](#sec-r-type)
* [程序计数器](#sec-rv-pc)
:::

要在数据通路里支持 `add`，我们考察这条指令的操作会改变的两个状态元件：

* RegFile：我们**读**两个寄存器 `rs1` 和 `rs2`，写一个寄存器 `rd`。要写入的值是这两个被读寄存器值之**和**，即 `R[rs1] + R[rs2]`。
* PC：我们既**读** PC 寄存器，也**写** PC 寄存器。要写入的值是 `PC + 4`。

其他状态元件：

* IMEM：在 `IF`（Instruction Fetch，取指）阶段，处理器必须从只读的 IMEM 中**读**出这条 RV32I 指令。
* DMEM：处理器不会通过加载或存储额外访问内存。`add` 指令不参与[五步流程](#sec-five-steps)中的 `MEM` 阶段。

:::{warning} 目标：迭代地构建处理器
在本讲义里，我们会迭代地构建处理器，也就是处理器每多支持一条指令，我们就引入新的重要组合逻辑块。因此有些动画不会包含完整的数据通路。涉及完整数据通路的练习，见本章末尾。
:::

:::{figure} images/add-no-dmem.png
:label: fig-add-no-dmem
:alt: "只执行 add 时的数据通路变体：IMEM、PC、RegFile 和 ALU 工作，DMEM 断开且未被使用。"
眼下我们先把 DMEM 断开，因为 `add` 用不到它（@fig-add-no-dmem）。等我们讨论[加载与存储](#sec-datapath-load-store)时再把它接回来。
:::

(sec-datapath-add)=
## 走一遍 `add` 的数据通路

有了上面的分析，我们就可以在处理器各个关键元件之间连线了。

<!-- ::::{figure}
:label: anim-datapath-add
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-add.pptx
:width: 100%
:title: "追踪 `add` 数据通路的幻灯片。"
:::
`add` 数据通路。用菜单栏逐步播放动画，或下载 PDF/PPTX 文件的副本。
:::: -->

::::{figure}
:label: anim-datapath-add
:alt: "内嵌幻灯片逐步演示 R-type add 指令在单周期数据通路上的寄存器读取、ALU 加法与写回过程。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vTjoG1_5TXfFBOQnHyRBwkrcRobHXJH4WCXyt57uABZuIpE3eBShew6e1ma0qVJ3A/pubembed?start=false&loop=false
:width: 100%
:title: "追踪 `add` 数据通路的幻灯片。"
:::
`add` 数据通路。用菜单栏逐步播放动画，或者访问[原始的 Google 幻灯片](https://docs.google.com/presentation/d/1Md-1g2Cme3ScuGS4jPW23wFhUi8ysedu/edit?usp=sharing)。
::::

1. **取指（Instruction Fetch）**：
    * 在时钟上升沿，`pc` 这根线上的值更新为本周期要执行的指令。它送进 IMEM，经过一段延迟后，IMEM 更新 `inst` 输出信号。
    * 把 PC 自增到下一条指令。`pc` 这根线还接进一个小加法器，让它加 `4`。这个小加法器的输出接到 `PC` 寄存器的输入，准备好在下个上升沿更新。

1. **译码（Instruction Decode）**：我们只有一条指令，所以译码就是把特定位置的位取出来，确定是哪些寄存器。我们按绿色卡片上的 [R-Type 格式](#tab-rv32i-types)，在 `inst` 信号上加一个拆分器，按下面的方式“索引”到 RegFile 里：
    * 把 `inst[7:11]`（第 7 位到第 11 位，含两端）接到 RegFile 的 `rd` 输入。
    * 把 `inst[15:19]` 接到 RegFile 的 `rs1` 输入。
    * 把 `inst[20:24]` 接到 RegFile 的 `rs2` 输入。

    经过一段延迟，RegFile 把 `rdata1` 和 `rdata2` 两个信号更新为 `R[rs1]` 和 `R[rs2]` 的值，其中 `rs1` 和 `rs2` 由指令 `inst` 决定。

1. **执行（Execute）**：我们的 ALU（见[下文](#sec-datapath-alu)）应当执行*加法*运算。眼下我们就把这个块标成加法器（Adder）。把 RegFile 的两个输出信号送进“ALU”的 `A` 和 `B` 输入（@anim-datapath-add 里把它标成 Add 块）。经过一段延迟，这个块的输出信号更新为两个输入值之*和*。

1. **访存（Memory）**：（我们不访问内存，这一步跳过。）

1. **写回（Write Back）**：把 ALU 的输出信号接到 RegFile 的 `wdata` 输入信号。把 RegFile 的控制信号 `RegWEn` 置为 `1`，表示要在下个时钟上升沿把 `wdata` 写入 `R[rd]`。

    在接近下个时钟上升沿的时候，`wdata`、`RegWEn` 和 `rd` 应当在 RegFile 的建立时间和保持时间内保持稳定。


## 构建一个能执行 `add` 和 `sub` 的处理器

接下来我们把处理器改进一下，让它支持两条指令：`add` 和 `sub`。示例程序：

```bash
add x18 x18 x10
sub x18 x18 x18
sub ...
add ...
```

我们再来考察这些指令的操作会改变的状态元件：

* RegFile：我们仍然**读**两个寄存器 `rs1` 和 `rs2`，写一个寄存器 `rd`。但现在要写入的值是这两个被读寄存器值之**差**，即 `R[rs1] - R[rs2]`。
* PC：我们既**读** PC 寄存器，也**写** PC 寄存器。要写入的值是 `pc + 4`。

`sub` 和 `add` 几乎一样，只不过现在 ALU 做减法。要同时支持 `add` 和 `sub`，我们就让控制逻辑（Control Logic）这个“块”变得更复杂一些（@fig-sub-datapath）。

:::{figure} images/sub-datapath.png
:label: fig-sub-datapath
:alt: "add 与 sub 的数据通路：控制逻辑译码指令位并驱动 ALUSel，寄存器与 PC 的通路保持不变。"
要同时实现 `sub` 和 `add`，我们更新控制逻辑。
:::

:::{note} 展开讲解

* 控制逻辑以指令 `inst` 的全部 32 位作为输入。
* 输出 `RegWEn` 信号，接到 RegFile。置为 `1`，保证把 `wdata` 写入 `R[rd]`。
* 输出 `ALUSel` 控制信号，接到 ALU，由它选择 ALU 输出哪种运算结果。根据指令不同，输出“add”或“sub”。
:::

怎么判断是 `add` 还是 `sub`？回忆我们关于 [R-Type 设计取舍](#tab-r-type)的讨论：`add` 和 `sub` 的 `opcode` 字段与 `funct3` 字段相同，但 `funct7` 字段不同。关键的一点是，`inst[30]` 这一位在 `sub` 里是 `1`，在 `add` 里是 `0`。

## 构建一个 R-Type 处理器

把上面的推理推广开，就能构建出实现所有 [R-Type 指令](#tab-r-type)的处理器：

* 构建一个 ALU，对操作数 `R[rs1]` 和 `R[rs2]` 支持全部 R-Type 算术与逻辑运算。
* 构建一个控制逻辑块，用指令位 `inst` 选出合适的 ALU 运算，并据此设置 `ALUSel`。

(sec-datapath-alu)=
## 算术逻辑单元（ALU）

建议大家多看几个数据通路示例走查之后，再回来看这一节。

在[上一章](#sec-alu)我们实现了一个基本的四运算 ALU。如 @fig-element-alu 和 @tab-alu-signals 所示，RISC-V 的 ALU 输入与输出还是那几路，但控制信号 `ALUSel` 宽得多，以容纳完整 RISC-V 数据通路所需的功能。

:::{figure} images/element-alu.png
:label: fig-element-alu
:width: 40%
:alt: "ALU 块符号：输入 A、B 和 ALUSel，输出 ALUResult，代表各类指令用到的算术与逻辑运算。"
ALU 块。

:::

:::{table} ALU 块的信号
:label: tab-alu-signals
:align: center

| 名称 | 方向 | 位宽 | 说明 |
| :-- | :-- | :-- | :-- |
| `A` | 输入 | 32  | ALU 运算中作为输入 A 的数据 |
| `B` | 输入 | 32  | ALU 运算中作为输入 B 的数据 |
| `ALUSel` | 输入 | 4 | 选择 ALU 执行哪种运算（见 @tab-alu-operations） |
| `ALUResult` | 输出 | 32 | ALU 运算的结果 |

:::

在完整的 RISC-V 实现里，我们的 ALU（@fig-element-alu）要为许多信号做运算：

* R-Type 指令的寄存器—寄存器算术与逻辑运算
* [I-Type](#sec-datapath-i-type) 指令的寄存器—立即数算术与逻辑运算
* [加载与存储](#sec-datapath-load-store)的基址 + 立即数地址计算
* PC 相对地址计算（见[分支](#sec-datapath-b-type)与[跳转](#sec-datapath-jump)的数据通路）
* 高位立即数计算（见 [U-Type](#sec-datapath-u-type) 的数据通路）

### 课程项目细节

下面详细列出**课程项目**的数据通路必须实现的 ALU 运算。

:::{warning} 课程项目与 RISC-V ISA

注意，像 ALU 这类功能单元的实现方式在 ISA 里是**有意不作规定的**。一般来说，你不能也不应该指望所有 RISC-V 体系结构都遵循 @tab-alu-signals 里的任何规定，包括但不限于：

* 规定的 `ALUSel` 取值（例如认为 add 的 `ALUSel=0`）
* 对通用乘法的支持（基础 RV32I ISA 里没有）
* `bsel`，我们的数据通路要靠它支持 [U-Type](#sec-datapath-u-type)。
:::

:::{table} 课程项目中 ALU 块的运算
:label: tab-alu-operations

| `ALUSel` 取值 <br/>（项目用） | 运算 | ALU 功能 |
| :-- | :-- | :-- |
| 0  |  add   | `ALUResult = A + B` |
| 1  | sll    | `ALUResult = A << B[4:0]`|
| 2  | slt    | `ALUResult = (A < B (signed)) ? 1 : 0` |
| 3  | 未使用 | - |
| 4  | xor    | `ALUResult = A ^ B` |
| 5  | srl    | `ALUResult = (unsigned) A >> B[4:0]` |
| 6  | or     | `ALUResult = A \| B` |
| 7  | and    | `ALUResult = A & B` |
| 8  | mul    | `ALUResult = (signed) (A * B)[31:0]` |
| 9  | mulh   | `ALUResult = (signed) (A * B)[63:32]` |
| 10 | 未使用 | - |
| 11 | mulhu  | `ALUResult = (A * B)[63:32]` |
| 12 | sub    | `ALUResult = A - B` |
| 13 | sra    | `ALUResult = (signed) A >> B[4:0]` |
| 14 | 未使用 | - |
| 15 | bsel   | `ALUResult = B` |
::::

观察与提醒：

* 做移位时只需要 `B` 的低 5 位，因为最多只支持移 32 位。
* 比较器（comparator）元件在实现涉及比较输入的指令时可能有用。见本章后面[分支的实现](#sec-datapath-b-type)。
* 在决定输出哪一路运算结果时，多路选择器（MUX）可能很有用（回忆我们的[基本四运算 ALU](#sec-alu)）。可以考虑先把输入送进**所有**运算各算一遍，然后再输出你要的那一路。
* 通用乘法的说明见下文。

(sec-general-multiplication)=
### 通用乘法

实现了 `mul`、`mulh`、`mulhu` 三条指令的 ALU，就能支持 [RISC-V “M” 扩展](https://docs.riscv.org/reference/isa/unpriv/m-st-ext.html)的一部分。

| 指令 | 名称 | 说明 | 类型 | Opcode | Funct3 | Funct7 |
| :--- | :--- | :--- | :---: | :------ | :--- | :--- |
| `mul rd rs1 rs2` | 乘法 | `R[rd] = (R[rs1] * R[rs2])[31:0]` | R | `011 0011` | `000` | `000 0001` |
| `mulh rd rs1 rs2` | 乘法取高位 | `R[rd] = (R[rs1] * R[rs2])[63:32]`（有符号） | R | `011 0011` | `001` | `000 0001` |
| `mulhu rd rs1 rs2` | 乘法取高位（无符号） |  `R[rd] = (R[rs1] * R[rs2])[63:32]`（无符号）  | R | `011 0011` | `011` | `000 0001` |

两个 32 位数相乘，结果最多可以有 64 位信息，但我们的数据线只有 32 位，所以用 `mulh` 和 `mulhu` 取乘积的高 32 位。`Multiplier` 元件有一个 `Carry Out` 输出（说明写的是“乘积的高位”），在某些乘法运算里会特别好用。
