---
title: "支持分支"
---

(sec-datapath-b-type)=
## 学习目标

* 实现一个支持条件分支（B-Type）的数据通路。
* 解释分支比较器的输入/输出信号如何帮助判断（对所有 B-Type 指令而言）一条分支是否“成立”。
* 解释控制信号 PCSel 如何决定下一个时钟周期执行哪条指令。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/XTgyEsFRvWg
:width: 100%
:title: "[CS61C FA20] 第 19.3 讲 - 单周期 CPU 数据通路 II：实现分支"
:::

::::

要支持 `beq` 这样的[分支指令](#sec-b-type)，我们必须考虑**状态元件更新**、**算术运算**和**数据选择器**。

_状态元件更新_：

* RegFile：我们**读**两个寄存器 `rs1` 和 `rs2`，比较 `R[rs1]` 与 `R[rs2]` 这两个值。我们不写任何寄存器。
* PC：我们既**读** PC，也**写** PC。现在要写入的值**有条件地**取决于这两个寄存器比较的结果，而这个结果决定分支是否*成立*（taken）：
  * **成立（taken）**：`pc + imm`
  * **不成立（not taken）**：`pc + 4`
* DMEM：既不读也不写。

和之前一样，我们**复用** R-Type、I-Type 和 S-Type 数据通路里已有的东西。即便如此，我们仍然需要新增三个块以及一些额外的控制逻辑。

(sec-intro-branch-comparator)=
### 分支比较器

分支指令必须（主动）完成**三**个算术运算。

1. `pc + 4`。这部分硬件已经在我们的数据通路里了。
1. `pc + imm`。
1. 比较 `R[rs1]` 与 `R[rs2]`。

在单周期数据通路的 `EX` 阶段，我们只有一个通用的 [ALU](#fig-element-alu) 可用。我们就用这个 ALU 来计算 `pc + imm`。细节在[下面](#sec-datapath-asel)讨论。

由于这个 ALU 现在已经被占用，我们必须再引入一段组合逻辑（combinational logic），好在同一个时钟周期内算出 `R[rs1]` 与 `R[rs2]` 的比较结果。我们把这个新的组合逻辑块称为[**分支比较器**](#sec-datapath-branch-comparator)。

分支比较器的细节，我们在[本节末尾](#sec-datapath-branch-comparator)讨论。

### PC 输入的 MUX

为了有条件地更新 `PC` 元件的输入，我们引入一个新的**多路选择器（MUX）**，它从 `pc + imm` 和 `pc + 4` 中挑一个送入 `PC` 元件。因此我们还要引入一个新的**控制信号（control signal）** `PCSel`，送到这个 MUX 上。

这两个新块如 @fig-branch-new-blocks 所示。分支比较器执行逻辑运算，比较 `R[rs1]` 与 `R[rs2]`，并把两个 1 位宽的信号 `BrEq` 和 `BrLT` 送入控制逻辑。新的 MUX 则按分支结果、用 `PCSel` 来更新 `PC`。

:::{figure} images/branch-new-blocks.png
:label: fig-branch-new-blocks
:alt: "分支数据通路的新增部分：分支比较器的输出送入控制逻辑，以及一个由 PCSel 控制的多路选择器在 PC 加 4 与分支目标之间选择。"

分支比较器块和 `PCSel` 多路选择器，以及 `PCSel` 控制信号。
:::

(sec-datapath-asel)=
### ALU 输入的 MUX

我们还需要**再加一个 MUX**，才能用现有的 ALU 算出 `PC + imm`。@fig-branch-new-blocks-asel 中的新 MUX 根据新的控制信号 `ASel` 来选择 ALU 的输入 `A`。

* 把 `ASel` 置为 `1`，传入程序计数器（PC）的值 `pc`。
* 把 `ASel` 置为 `0`，传入寄存器值 `R[rs1]`。

:::{figure} images/branch-new-blocks-asel.png
:label: fig-branch-new-blocks-asel
:alt: "数据通路图：ALU 之前新增的 ASel 多路选择器，它选择寄存器数据或 PC，使分支能计算 PC 加立即数。"

分支需要两个 MUX 和两个控制信号：`PCSel` 与 `ASel`。后者决定我们 ALU 的其中一个输入。
:::

### 立即数生成器块

我们还必须更新立即数生成器块 `ImmGen`。B-Type 的立即数[与 I-Type、S-Type 不同](#sec-imm-swirl)，并且带有一个[隐含的末尾零](#sec-implicit-zero-b-type)。更多内容见[立即数生成器一节](#sec-immgen-b-type)。

## 走一遍分支的数据通路

我们来走一遍更新后的分支指令（B-Type）数据通路：

<!-- <iframe src='https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-branch.pptx' width='100%' height='600px' frameborder='0'> -->

<iframe src="https://docs.google.com/presentation/d/e/2PACX-1vTmG8BNrBej6JPZP0ojYqkOD7YGviC9zxdYq340Lr6970db52IUXk4_5-v8tt4Cpw/pubembed?start=false&loop=false" frameborder="0" width="100%" height="600px" title="分支指令数据通路的幻灯片走查。"></iframe>

1. **取指（Instruction Fetch）**：时钟周期开始时，读 PC，从 IMEM 取出当前指令。

    在下个时钟上升沿之前，把 `PCSel` 设好，并确保 PC 的输入稳定。若 `PCSel=taken`，就把 PC 更新为 ALU 的输出；否则更新为下一条指令，即 `pc + 4`。

1. **译码（Instruction Decode）**：从 RegFile 读出 `R[rs1]` 和 `R[rs2]`，为 B-Type 指令构造立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行（Execute）**：用 ALU 计算 `pc + imm`。因为控制信号是 `ASel=1` 和 `BSel=1`，ALU 前面那两个 MUX 会分别选中 `pc` 和 `imm`。因为 `ALUSel=Add`，ALU 会把这两个值加起来。

    分支比较器比较 `R[rs1]` 与 `R[rs2]`（若 `BrUn=1`，则做无符号比较），并向控制逻辑输出两个信号 `BrEq` 和 `BrLT`。

    经过一段延迟，ALU 的输出在由 `PCSel` 控制的 MUX 处稳定下来。此外，控制逻辑用 `BrEq` 和 `BrLT` 这两个信号判断是否成立分支（细节见[下文](#sec-control-pcsel)），判断完 `PCSel` 也就稳定了。

1. **访存（Memory）**：（我们不访问 DMEM，这一步跳过。）

1. **写回（Write Back）**：（我们不写 RegFile，这一步跳过。）


:::{note} 分支指令的控制信号

* 把 `ImmSel` 配成 `UB` 型立即数。
* 把 `RegWEn` 置为 `0`。这意味着**不**写回 RegFile。
* 如果分支比较器要做无符号比较，就把 `BrUn` 置为 `1`；如果要做有符号比较，就置为 `0`。
* 把 `ASel` 置为 `1`。
* 把 `BSel` 置为 `1`。
* 把 `ALUSel` 置为 `Add`。
* 把 `MemRW` 置为 `Read`。这意味着**不**写 `DMEM`。
* 把 `WBSel` 置为_无关_ (*)[^dont-care]
* 如果 `BrEq` 和 `BrLT` 信号表明该分支应当成立，就把 `PCSel` 置为 `taken`；否则置为 `not taken`。见[下文](#sec-control-pcsel)。

[^dont-care]: 关于“无关”的解释，见[存储指令的控制信号](#sec-control-store)。

:::

(sec-datapath-branch-comparator)=
## 分支比较器块

@fig-element-branch-comparator 中的分支比较器块接收两个数据输入和一个控制输入，然后输出这两个输入比较的结果。

:::{figure} images/element-branch-comparator.png
:label: fig-element-branch-comparator
:width: 30%
:alt: "分支比较器块：输入 A 与 B，选择信号 BrUn，输出 BrEq 与 BrLT，用于有符号或无符号的分支判断。"

分支比较器块
:::

:::{table} 分支比较器的信号。课程项目里若信号名不同，写在括号里。
:label: tab-branch-comparator-signals
:align: center

| 名称 | 方向 | 位宽 | 说明 |
| :-- | :-- | :-- | :-- |
| `A` (`BrData1`) | 输入 | 32 | 参与比较的第一个值 |
| `B` (`BrData2`) | 输入 | 32 | 参与比较的第二个值 |
| `BrUn` | 输入 | 1 | 需要**无符号**比较时为 `1`，需要**有符号**比较时为 `0`。控制信号。 |
| `BrEq` | 输出 | 1 | 若 `A == B`，即两个值相等，则置为 `1`。 |
| `BrLT` (`BrLt`) | 输出 | 1 | 若 `A < B` 则置为 `1`。`BrUn=1` 时做无符号比较，否则做有符号比较。 |

:::

:::{note} 这个分支比较器怎么算出分支是否“成立”？

复习 [B-Type 指令](#tab-rv32i-control)：`beq`、`bne`、`blt`、`bltu`、`bge`、`bgeu`。记住，其他所有分支比较都是伪指令（pseudo-instruction）。
:::

这个分支块用来在数据通路上实现分支，其逻辑如 @fig-branch-branch-comparator 所示：

:::{figure} images/branch-branch-comparator.png
:label: fig-branch-branch-comparator
:width: 60%
:alt: "数据通路图：分支比较器从两个寄存器取值，用 BrUn 标志作为选择输入，把 BrEq 和 BrLT 信号输出给控制逻辑块。控制逻辑块同时决定表示分支是否成立的 PCSel，并接收 inst[31:0]。"
:::

控制逻辑设置两个控制信号：

1. 根据当前指令设置 `BrUn`，即：如果指令是 `bltu` 或 `bgeu`，就把 `BrUn=1`。
2. 根据分支标志 `BrLT` 和 `BrEq` 设置 `PCSel`。

换句话说，控制逻辑这个子电路既向分支比较器送入输入，_又_利用分支比较器的输出来计算额外的控制信号[^control-logic]。

(sec-control-pcsel)=
### 设置 `PCSel`

注意，两个输出信号 `BrLT` 和 `BrEq` 就足以确定所有分支比较的结果：

* `beq`、`bne`：检查 `BrEq`，据此设置 `PCSel`。
* `blt`（以及 `bltu`）：若 `BrLT=1`，则 `PCSel=taken`。
* `bge`（以及 `bgeu`）：若 `BrLT=0`，则 `PCSel=taken`。对整数 $A$ 和 $B$ 来说，判断 $A \geq B$ 等价于判断 $A \nless B$。

[^control-logic]: 更多细节见[后面某一节](#sec-datapath-control)。
