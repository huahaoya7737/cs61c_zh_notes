---
title: "控制逻辑设计"
---

(sec-datapath-control)=
## 学习目标

* 给定一条指令，找出它的控制信号。
* 解释如何用 ROM 做控制逻辑，把指令位（“地址输入”）翻译成控制信号（“字输出”）。
* 用 ROM 和组合逻辑块实现控制逻辑。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/VZHbfvhIEq8
:width: 100%
:title: "[CS61C FA20] 第 20.4 讲：单周期 CPU 控制——控制逻辑设计"
:::

::::

本节我们讨论如何实现**控制器（controller）**，也就是控制逻辑块。下面这张 @fig-five-step-single-cycle-control 来自[本章引言](#sec-single-cycle)，帮你回忆一下。

:::{embed} #fig-five-step-single-cycle-control
:::

## 回顾控制信号

在继续之前，先看下面这段视频，它练习了如何为两条不同的指令——`sw` 和 `beq`——找出并设置决定数据通路（datapath）操作的控制信号（control signal）。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/wM85LGWD54U
:width: 100%
:title: "[CS61C FA20] 第 20.2 讲：单周期 CPU 控制——数据通路控制"
:::
::::

然后，核对 @tab-control-truth-table 中列出的那部分指令的控制信号。

:::{table} RV32I 控制逻辑的部分填写真值表（truth table），以输入指令 `inst` 为输入。星号（*）表示“无关项（don't care）”。完整的表请你在 Project 3 中推导出来！
:label: tab-control-truth-table

| 指令 | PCSel | ImmSel | BrUn | ASel | BSel | ALUSel | MemRW | RegWEn | WBSel |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `add` | +4 | * | * | Reg | Reg | Add | Read | 1 | ALU |
| `sub` | +4 | * | * | Reg | Reg | Sub | Read | 1 | ALU |
| `addi` | +4 | I | * | Reg | Imm | Add | Read | 1 | ALU |
| `lw` | +4 | I | * | Reg | Imm | Add | Read | 1 | Mem |
| `sw` | +4 | S | * | Reg | Imm | Add | Write | 0 | * |
| `beq` | (@tab-branch-truth-table) | B | * | PC | Imm | Add | Read | 0 | * |
| `bne` | (@tab-branch-truth-table) | B | * | PC | Imm | Add | Read | 0 | * |
| `blt` | (@tab-branch-truth-table) | B | 0 | PC | Imm | Add | Read | 0 | * |
| `bltu` | (@tab-branch-truth-table) | B | 1 | PC | Imm | Add | Read | 0 | * |
| `jalr` | ALU | I | * | Reg | Imm | Add | Read | 1 | PC+4 |
| `jal` | ALU | J | * | PC | Imm | Add | Read | 1 | PC+4 |
| `auipc` | +4 | U | * | PC | Imm | Add | Read | 1 | ALU |

:::

记住，分支（branch）是根据[分支比较器块](#sec-datapath-branch-comparator)的输出来有条件地更新 PC 的。该块输出的信号 `BrEq` 和 `BrLT` 送进控制逻辑，控制逻辑再据此设置 `PCSel` 选择信号，接到 `PCSel` 多路选择器（MUX）上。见下面的部分真值表（@tab-branch-truth-table）。

:::{table} 决定分支指令 PCSel 的部分填写真值表。
:label: tab-branch-truth-table

| 指令 | 是否分支 | BrEq | BrLT | PCSel |
| :--- | :--: | :--: | :--: | :--: |
| `beq` | 不跳转 | 0 | * | +4 |
| `beq` | 跳转 | 1 | * | ALU |
| `bne` | 不跳转 | 1 | * | +4 |
| `bne` | 跳转 | 0 | * | ALU |
| `blt` | 跳转 | * | 1 | ALU |
| `bltu` | 跳转 | * | 1 | ALU |
:::

## 控制逻辑 / 控制器

**控制逻辑子电路**（也就是**控制器**）接收指令位（以及 `BrEq`、`BrLT`），并输出执行该指令所需的全部控制信号。这些控制信号列在 @tab-controller-signals 中。

:::{table} 控制逻辑的信号。若课程项目里信号名不同，则在括号中给出。
:label: tab-controller-signals

| 名称 | 位宽 | 用途 |
| :--- | :--- | :--- |
| `PCSel` | 1 | 对所有分支成立（taken，依据分支比较器的输出）的 B 型指令以及所有跳转（jump）指令，选 ALU 输入；对其余所有指令，选 PC+4 输入。 |
| `ImmSel` | 3 | 选择指令格式，好让立即数生成器正确取出立即数（immediate）。见[立即数生成器一节](#sec-datapath-immgen)中的 @tab-immgen-operations |
| `RegWEn` | 1 | 若该指令写寄存器则为 1，否则为 0。 |
| `BrUn` | 1 | 若分支指令是无符号比较则为 1，有符号比较则为 0。对其他指令是无关项。 |
| `ASel` | 1 | 选择把 `rdata1`（`RegReadData1`）中的数据还是 PC 送给 ALU。 |
| `BSel` | 1 | 选择把 `rdata2`（`RegReadData2`）中的数据还是立即数送给 ALU。 |
| `ALUSel` | 4 | 选择 ALU 要做的运算。见 [ALU 一节](#sec-datapath-alu)中的 @tab-alu-operations。 |
| `MemRW` | 1 | 若该指令写内存则为 1，否则为 0。 |
| `WBSel` | 2 | 选择把从 DMEM 读出的数据、ALU 输出还是 PC+4 写回 `rd`。 |

:::

一般而言，实现控制逻辑有两种做法：

1. **只读存储器（ROM）**：ROM 在给定输入地址处读出字（word）。由于 ROM 是只读的，它在设计时就被填好所需的 1 和 0。

    ROM 规整的结构意味着它很容易设计，也很容易重新编程，以便修正错误（例如在原型验证阶段）或增加指令（比如压缩指令的扩展）。在本课程这样手工设计控制逻辑的场合，ROM 也很常用。

1. **组合逻辑（combinational logic）**，用 AND、OR、NOT 门搭出来。在真实芯片设计中，控制通常用逻辑门实现，因为比 ROM 方案更紧凑、快得多。今天的芯片设计者用逻辑综合工具把真值表转换成门网络。这种做法见[下文](#sec-control-cl)。

## ROM 方案

本课程中，我们按 @fig-control-design 实现控制器设计，它包含两个子电路：

1. **只读存储器（ROM）**：ROM 接收由指令位拼成的 9 位地址，然后输出一个 14 位的“字”，该字可以译码成所需的控制信号。

2. **是否分支（Take branch?）**组合逻辑块接收分支比较器的输出，并输出 `PCSel` 控制信号。

:::{figure} images/control-design.png
:label: fig-control-design
:alt: "控制器设计：ROM 块与译码器符号从指令位生成大部分控制信号，另一个 take-branch 逻辑块从 BrEq 和 BrLT 生成 PCSel。"

建议的控制设计分为两部分。

:::

:::{tip} 指令位

为什么我们只需要 9 个指令位 `inst[30, 14:12, 6:2]`？

:::

:::{note} 显示答案
:class: dropdown

缩小地址输入，就能减小 ROM 的尺寸。

在 RV32I 中，指令类型由 `opcode`、`funct3` 和 `funct7` 这几个字段定义，其中后两个字段是否存在取决于指令格式类型。这样算下来，ROM 的地址需要 17 位宽。

不过仔细看一下就会发现，其中好几位字段是冗余的，于是 RV32I 实际上是一个“9 位的 ISA”：

* `inst[6:2]`：7 位宽 `opcode` 字段中真正有区分度的 5 位。在 RV32I 中，只有 `opcode` 的高 5 位是唯一的；低两位 `inst[1:0]` 在 RV32I 中是固定的，因为它们留给扩展用（例如压缩指令）。
* `inst[14:12]`：`funct3` 字段中真正有区分度的 3 位。
* `inst[30]`：7 位宽 `funct7` 字段中唯一有区分度的那一位。正是这一位把 `add` 和 `sub`、`sll` 和 `srl` 区分开（细节见[这一节](#sec-funct7-explanation)）。

换句话说，在 RV32I 中，指令类型只用 **9 位**就编码完了。
:::

:::{tip} 译码器

译码器做什么？

:::

:::{note} 显示答案
:class: dropdown

译码器把 ROM 输出的 14 位字拆成 @tab-controller-signals 中的那些控制信号，*唯独*不包括 `PCSel`。
:::

:::{tip} `PCSel` 控制信号

为什么还需要“第 2 部分”？为什么 `PCSel` 不直接编码在 ROM 里？
:::

:::{note} 显示答案
:class: dropdown

`PCSel` 控制信号没法编码在 ROM 里，因为对 B 型/分支指令来说它取决于 `BrEq` 和 `BrLT`。这两个信号由（数据通路里的）分支比较器算出，而分支比较器又依赖数据通路中各单元的输出，那些单元是由 ROM 单元给出的控制信号驱动的。
要补全控制逻辑，就把“是否分支（Take branch?）”块用组合逻辑实现出来，用它来驱动 `PCSel` 输出。
:::

:::{tip} 波形稳定

怎样才能保证 `PCSel` 是稳定的？
:::

:::{note} 显示答案
:class: dropdown

控制逻辑的这两个“部分”用的数据信号不同，它们要到时钟周期的不同时刻才稳定，所以在周期早期、还没用[分支比较器](#fig-branch-branch-comparator)的稳定输入 `R[rs1]` 和 `R[rs2]` 算出 `BrEq`、`BrLT` 之前，`PCSel` 有可能保持一个错误的值。接近周期末尾时，`BrEq` 和 `BrLT` 就稳定了，`PCSel` 也就被设成正确的值。

时钟周期必须（至少）长到能容纳：

* `ID`：读取寄存器值 `R[rs1]` 和 `R[rs2]`
* `EX`：用 ALU 计算 `PC + imm`
* 控制：建立起 `BrUn`（以及其他所有基于 `inst` 的信号）
* `EX`：用分支比较器做比较
* 控制：根据 `BrEq` 和 `BrLT` 建立起 `PCSel`

:::

(sec-control-cl)=
## 组合逻辑方案

由于 ROM 实质上是在一张巨大的[真值表](#tab-control-truth-table)上做查表，我们也可以完全用 AND、OR、NOT 门来实现控制逻辑子电路。可以沿用我们熟悉的[积之和（SOP）](#sec-sum-product)方法写出规范形式，再用布尔代数定律化简表达式。

**例 1**：假设我们要实现一个信号，当指令是 R 型指令时它为高。所有 R 型指令的 opcode 都是 `0110011`（指令位 `inst[7:0]`），于是对应的布尔表达式是：

```{math}
\text{R-Type} = (\overline{\texttt{inst}[6]} \cdot \texttt{inst}[5] \cdot \texttt{inst}[4] \cdot \overline{\texttt{inst}[3]} \cdot \overline{\texttt{inst}[2]})
```

**例 2**：假设我们要实现 `BrUn` 信号。当指令是 B 型指令**并且**该指令的 `funct3` 表示无符号比较时，`BrUn` 为高。

:::{table} 从 [RISC-V green card](#tab-rv32i-control)推出的 B 型 `opcode` 与 `funct3` 字段。
:label: tab-b-type-opcode-funct3

| `Instruction` | Opcode <br/>(`inst[6:0]`) | Funct3<br/>(`inst[14:12]`) |
| :--- | :--- | :--- |
| `beq rs1 rs2 label` | `110 0011` | `000` |
| `bne rs1 rs2 label` | `110 0011` | `001` |
| `blt rs1 rs2 label` | `110 0011` | `100` |
| `bltu rs1 rs2 label` | `110 0011` | `110` |
| `bge rs1 rs2 label` | `110 0011` | `101` |
| `bgeu rs1 rs2 label` | `110 0011` | `111` |

:::

结合上面相关指令的各个字段，我们可以写出 `BrUn` 的表达式：

```{math}
\begin{aligned}
\texttt{BrUn} &= (\text{B-Type}) \cdot (\text{Unsigned Compare}) \\
&= (\texttt{inst}[6] \cdot \texttt{inst}[5] \cdot \overline{\texttt{inst}[4]} \cdot \overline{\texttt{inst}[3]} \cdot \overline{\texttt{inst}[2]}) \cdot (\texttt{inst}[13])
\end{aligned}
```