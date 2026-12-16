---
title: "I-Type"
---

(sec-i-type)=
## 学习目标

* 在 I-Type 汇编指令与机器指令之间互相翻译。
* 说清楚为什么 load 和 `jalr` 是 I-Type 指令。
* 把 `jr` 和 `ret` 伪指令翻译成机器指令。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/EtLGVuSFwkU
:width: 100%
:title: "[CS61C FA20] 第 11.3 讲 - RISC-V 指令格式 I：I-Format 布局"
:::

::::

我们接着看下一种指令格式：I-Type。虽然 "I" 代表立即数（immediate），但 I-Type 指令格式被用在好几种指令上：

* **寄存器-立即数**算术指令
* 加载（load）指令
* `jalr` 指令
* （不在课程范围内）环境调用与断点

I-Type 指令格式是[指令格式表](#tab-rv32i-types)的第二行和第三行。

## I-Type：字段

我们先讨论形如 `opname rd rs1 imm` 的算术指令，比如 `addi`、`xori` 等等。这种格式如 @fig-i-type 所示：

:::{figure} images/i-type.png
:label: fig-i-type
:width: 100%
:alt: "RISC-V I-Type 布局：汇编 opname rd rs1 imm 位于一条 32 位横条上方，横条字段为 imm[11:0]（第 31–20 位）、rs1（第 19–15 位）、funct3（第 14–12 位）、rd（第 11–7 位）、opcode（第 6–0 位），并标出 12 位立即数字段、源寄存器与目的寄存器。"

I-Type 指令格式。
:::

I-Type 的字段：

* **寄存器操作数**：注意寄存器字段 `rs1` 和 `rd` 在 I-Type 与 [R-Type](#fig-r-type) 中位置相同；这是有意的设计，能降低硬件复杂度。
* **常数操作数**：**立即数字段**（immediate）[^imm-reminder] `imm` 指定一个 12 位宽的数值常量。I-Type 没有第二个源寄存器 `rs2`，所以 `imm` 复用了那些比特位置，第 15 位到第 31 位可以编码一个更大的数值常量。

    这 12 位立即数是一个补码整数，范围从 $-2^{11} = -2048$ 到 $2^{11} - 1 = 2047$。在把这个 12 位宽的值用于运算之前，硬件会先把它**符号扩展**成 32 位宽的值。
* **操作字段**：`opcode`、`funct3`

[^imm-reminder]: 再说一次，立即数之所以叫这个名字，是因为它们的位模式被直接编码进机器指令里。

## 汇编指令 $\rightarrow$ 机器指令

看 @fig-itype-addi-example，它把 `addi x15 x1 -50` 翻译成一条机器指令。

:::{figure} images/itype-addi-example.png
:label: fig-itype-addi-example
:width: 100%
:alt: "addi x15 x1 -50 的编码：imm[11:0] 是表示 -50 的补码 0b111111001110，rs1 为 0b00001 对应 x1，funct3 为 0b000 对应 add，rd 为 0b01111 对应 x15，opcode 为 0b0010011 表示 I-Type 算术指令。"

I-Type 指令 `addi x15 x1 -50`。
:::

我们沿用前面[把汇编翻译成机器码的步骤](#sec-assembly-to-machine)：

1. **确定指令格式类型**。`addi` 是 I-Type，因为它在一个寄存器操作数和一个常数操作数之间做算术。我们用 RISC-V 绿卡上的[算术指令表](#tab-rv32i-arithmetic)。

1. **确定操作字段的编码**。

    * `opcode`：所有寄存器-立即数算术指令都是 `0010011`
    * `funct3`：`add` 的是 `000`

1. **翻译寄存器、立即数等等**。

    * `rs1`：寄存器 `x1`。把 $1$ 翻成 5 位无符号整数表示 `00001`。
    * `rd`：寄存器 `x15`。把 $15$ 翻成 5 位无符号整数表示 `01111`。
    * `imm`：把 $-50$ 写成 12 位补码：
        * $+50$ 是 `0000 0011 0010`。
        * 各位取反：`1111 1100 1101`。
        * 加一得到 $-50$：`1111 1100 1110`。

1. （如果需要）转换成十六进制。

    * 这一步我们留给你当练习！

## I-Type 与 R-Type 的对比

@fig-comparison-itype-rtype 比较了我们目前见过的两种指令格式：

:::{figure} images/comparison-itype-rtype.png
:label: fig-comparison-itype-rtype
:width: 100%
:alt: "R-Type 与 I-Type 指令格式的并排对比：两种格式在 opcode、rd、funct3、rs1 上共享比特位置；R-Type 用第 31–20 位放 funct7 加 rs2，而 I-Type 把那块区域换成 12 位的立即数 imm[11:0]。"

I-Type 指令集与 R-Type 指令集的比较。
:::

再说一次，好的设计需要好的妥协。如果我们只有 R-Type 这一种格式，把 `imm` 指定为替换 `rs2` 的 5 位字段，那我们就只能表示 32 个立即数值。因此 I-Type 让 `imm` 字段跨过 R-Type 的 `rs2` 和 `funct7`，至少保证我们能表示 $2^{12}$ 这个量级的立即数范围。

I-Type 设计与 R-Type 保持一致，简化了硬件处理这两种指令格式的方式。常量往往很短，能塞进 12 位的 `imm` 字段。对于更大的常量，我们就得用别的指令，比如 `lui`（load upper-immediate），这个后面再讲。

注意，3 位的 `funct3` 字段不足以区分那 9 条寄存器-立即数算术指令，更不用说还有一堆加载指令了。所以 I-Type 还有些细节要交代。继续往下看！

## 算术移位（"I*-Type"）

虽然没有官方的 "I*-Type" 指令，但 [RV32I 非特权手册（RV32I Unprivileged Manual）](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-5-1-integer-register-immediate-instructions)是这么说的：

> 按常量进行的移位，被编码为 I-Type 格式的一个特化版本。

本课程里我们把它们叫作 "I*-Type"（星号的意思是"大体上是 I-Type，但有些细节例外"）。看 @tab-istar-type，以及手册里下面这段摘录：

> 被移位的操作数在 rs1 中，移位量编码在 I-immediate 字段的低 5 位里。右移的类型编码在第 30 位。

:::{table} 按立即数移位的指令。
:label: tab-istar-type
:align: center

| 指令 | imm[11:5] | imm[4:0] | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `slli` | `0000000` | `imm[4:0]` | `rs1` | `001` | `rd` | `0010011` |
| `srli` | `0000000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |
| `srai` | `0100000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |
:::

观察：

* 算术位移操作只需要一个 5 位的**无符号**立即数，放在 `imm[4:0]` 里。最大移位量是 31；再大就会把数据全都移出寄存器，而寄存器只有 32 位宽。

* 高 7 位[^itype-funct7] **不属于**立即数，它们的用法与 R-Type 指令 `sll`、`srl`、`sra` 的 `funct7` 字段非常相似。

    * 和 R-Type 一样，第 30 位是一个标志位，用来说明是否要做符号扩展。
    * 如果第 30 位是开的，就在前面插入 `1`（对 `srai` 来说需要）。
    * 如果第 30 位是关的，对 `srli` 就只做零扩展（对 `slli` 也一样，左移从来都只有逻辑移位）。

[^itype-funct7]: 课程的 [RISC-V 绿卡](#sec-green-card)把这高 7 位标成 "funct7"——这是个误称，因为 I-Type 并没有 `funct7` 字段。按照 [RISC-V 非特权手册](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-5-1-integer-register-immediate-instructions)，这高 7 位其实应该重新标为 `imm[11:5]`——它是 `imm[11:0]` 字段的一部分，但不算作那个数值常量的一部分。

(sec-rv-load)=
## 加载指令

记住，指令格式就只是格式而已。真正决定硬件做什么的是操作。不过，保持相同的指令格式能让我们简化和复用某些硬件。

**加载指令**就是这样一个例子。
回顾[前面某一节](#sec-load-word)：

> **加载字（load word）**指令：
> 
> * **计算一个存储地址** `R[rs1]+imm`
> * **加载一个字**，把这个内存地址处的字 `M[R[rs1] + imm][31:0]` 放进**目的寄存器** `rd`。

因此加载可以用 I-Type 指令格式（@fig-load-operation-isa）：

* `imm`、`rs1`、`rd` 字段
* `opcode`（和所有指令一样）。加载用的 opcode 是 `000 0011`。
* `funct3` 指明部分加载以及有符号/无符号加载。

:::{figure} images/load-operation-isa.png
:label: fig-load-operation-isa
:width: 100%
:alt: "加载指令的 I-Type 布局：语法为 loadop rd imm(rs1)，立即数 imm[11:0] 是加到基址 rs1 上的字节偏移，funct3，rd 是所加载值的目的寄存器，以及加载的 opcode 字段；配色区分立即数、源寄存器与目的寄存器。"

加载指令使用 I-Type 指令格式。
:::

观察：

* 加载要做一次访存，这一点跟它怎么被指定没有关系。指令的比特只是给硬件提供足够的信息，让它译码并执行正确的指令。
* 加载_确实_与别的 I-Type 指令有相似之处。特别是，加载也做**寄存器-立即数加法**，用 `R[rs1] + imm` 算出存储地址。因此加载可以复用寄存器-立即数算术指令所需的任何硬件。

我们建议你复习[前面那一章](#sec-data-transfer)，看 @tab-i-type-loads 里每条加载指令的说明。

:::{table} 加载指令（记住没有 `lwu`）。
:label: tab-i-type-loads
:align: center

| 指令 | imm[11:0] | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `lb` | `imm[11:0]` | `rs1` | `000` | `rd` | `0000011` |
| `lbu` | `imm[11:0]` | `rs1` | `100` | `rd` | `0000011` |
| `lh` | `imm[11:0]` | `rs1` | `001` | `rd` | `0000011` |
| `lhu` | `imm[11:0]` | `rs1` | `101` | `rd` | `0000011` |
| `lw` | `imm[11:0]` | `rs1` | `010` | `rd` | `0000011` |
:::

### 加载示例

:::{tip} 快速检查

把 `lw x14 8(x2)` 翻译成一条机器指令。

:::

::::{note} 显示解释
:class: dropdown

:::{figure} images/practice-lw.png
:label: fig-practice-lw
:width: 100%
:alt: "lw x14 8(x2) 的编码：imm[11:0] 为 0b000000001000 表示偏移 8，rs1 为 0b00010 对应寄存器 x2，funct3 为 0b010，rd 为 0b01110 对应 x14，opcode 为 0b0000011 表示加载。"

I-Type 指令 `lw x14 8(x2)`。
:::

我们沿用前面[把汇编翻译成机器码的步骤](#sec-assembly-to-machine)：

1. **确定指令格式类型**。`lw` 是 I-Type。我们用 RISC-V 绿卡上的[访存表](#tab-rv32i-memory)。

1. **确定操作字段的编码**。

    * `opcode`：加载指令是 `0000011`
    * `funct3`：加载**字**是 `010`

1. **翻译寄存器、立即数等等**。

    * `rs1`：基址寄存器 `x2`。把 $2$ 翻成 5 位无符号整数表示 `00010`。
    * `rd`：寄存器 `x14`。把 $14$ 翻成 5 位无符号整数表示 `01110`。
    * `imm`：地址偏移 $+8$ 的 12 位补码：`0000 0000 1000`。
::::

(sec-jalr-itype)=
## `jalr`：I-Type

继续之前，我们建议你先复习[跳转指令](#sec-jumps)：

> **J**ump **a**nd **L**ink **R**egister（`jalr rd rs1 imm`）。把"返回地址"（`PC + 4`）链接到寄存器 `rd` 上。然后做一次无条件跳转，把 `PC` 设为 `R[rs1] + imm`。

`jalr` 指令也能用 I-Type 格式支持（@fig-jalr-isa）：

* `imm`、`rs1`、`rd` 字段
* `opcode`（和所有指令一样）。`jalr` 用的 opcode 是 `110 0111`。
* `funct3` 其实并不太需要，因为 `jalr` 只有一条。但 I-Type 格式要求它，所以 `jalr` 用 `000`。

:::{figure} images/jalr-isa.png
:label: fig-jalr-isa
:width: 100%
:alt: "I-Type jalr 布局：立即数字段 imm[11:0] 作为偏移加到源寄存器 rs1 上形成跳转目标，funct3，rd 接收链接值 PC 加四，以及 opcode；标注区分偏移、基址寄存器与链接目的寄存器。"

jalr 指令格式。程序计数器被更新为基址寄存器加上一个数值常量，例如 `PC = R[rs1] + imm`。
:::

观察：

* 和加载一样，`jalr` 会访问 PC，这一点跟它怎么被指定没有关系。
* 和加载一样，`jalr` 也做**寄存器-立即数加法**，因此 `jalr` 可以复用寄存器-立即数算术硬件，算出跳转地址 `R[rs1] + imm`。

:::{warning} 那 `jr` 和 `ret` 呢？

伪指令不会被分配额外的 `opcode`，也不会有 `funct3` 的规格，因为它们并不是真正的 RISC-V 指令。

伪指令 `jr rs1` 和 `ret` 分别就是 `jalr x0 rs1 0` 和 `jalr x0 ra 0`。
:::

## I-Type 的设计取舍

这一节是想让你用本节学到的东西，培养对 I-Type 指令的直觉。

看 @tab-i-type 里的这些 I-Type 指令[^ebreak-ecall]，这张表是 RISC-V 绿卡上相关表格最右几列的重排。

[^ebreak-ecall]: `ecall`、`ebreak` 不在我们的讨论范围内，但可以在 [RISC-V 绿卡](#sec-green-card)和 [RISC-V 非特权手册](https://docs.riscv.org/reference/isa/unpriv/rv32.html#ecall-ebreak)里看到更多细节。

:::{table} RV32I 指令：（a）I-Type；（b）"I*-Type"，即 @tab-istar-type 的重印。
:label: tab-i-type
:align: center

| 指令 | imm[11:0] | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `addi` | `imm[11:0]` | `rs1` | `000` | `rd` | `0010011` |
| `andi` | `imm[11:0]` | `rs1` | `111` | `rd` | `0010011` |
| `ori` | `imm[11:0]` | `rs1` | `110` | `rd` | `0010011` |
| `xori` | `imm[11:0]` | `rs1` | `100` | `rd` | `0010011` |
| `slti` | `imm[11:0]` | `rs1` | `010` | `rd` | `0010011` |
| `sltiu` | `imm[11:0]` | `rs1` | `011` | `rd` | `0010011` |
| `lb` | `imm[11:0]` | `rs1` | `000` | `rd` | `0000011` |
| `lbu` | `imm[11:0]` | `rs1` | `100` | `rd` | `0000011` |
| `lh` | `imm[11:0]` | `rs1` | `001` | `rd` | `0000011` |
| `lhu` | `imm[11:0]` | `rs1` | `101` | `rd` | `0000011` |
| `lw` | `imm[11:0]` | `rs1` | `010` | `rd` | `0000011` |
| `jalr` | `imm[11:0]` | `rs1` | `000` | `rd` | `1100111` |
| `ecall` | `000000000000` | `00000` | `000` | `00000` | `1110011` |
| `ebreak` | `000000000001` | `00000` | `000` | `00000` | `1110011` |

| 指令 | imm[11:5] | imm[4:0] | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `slli` | `0000000` | `imm[4:0]` | `rs1` | `001` | `rd` | `0010011` |
| `srli` | `0000000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |
| `srai` | `0100000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |
:::

:::{tip} 讨论题 1
I-Type：一共有多少个不同的 `opcode`？
:::

:::{note} 显示解释
:class: dropdown
1. 算术：`0010011`
1. 加载：`0000011`
1. jalr：`1100111`
1. 其他（`ecall`、`ebreak`）：`1110011`
:::

:::{tip} 讨论题 2
把 I-Type 的 `funct3` 字段和 R-Type 的 `funct3` 字段比一比（R-Type 的[表](#tab-r-type)在上一节）。
:::

:::{note} 显示解释
:class: dropdown

与 R-format 对应运算相同的八个 `funct3` 字段（记住，没有 `subi`）

| funct3 | R-Type  | I-Type |
| :--: | :--: | :--: |
| `000` | `add` | `addi` |
| `000` | `sub` | |
| `111` | `and` | `andi` |
| `110` | `or` | `ori` |
| `100` | `xor` | `xori` |
| `001` | `sll` | `slli` |
| `101` | `srl` | `srli` |
| `101` | `sra` | `srai` |
| `010` | `slt` | `slti` |
| `011` | `sltu` | `sltiu` |

:::

:::{tip} 讨论题 3
在 [@tab-i-type(b)](#tab-istar-type) 里，"I*-Type" 指令是什么，也就是指定了哪一类算术运算？为什么 `imm` 只需要 5 位？高 7 位是干什么用的？跟 R-Type 有什么相似之处？
:::

看[上面]的解释。

:::{tip} 讨论题 4
为什么加载也用 I-Type 指令格式？
那 `jalr` 呢？
:::

第一个问题：看[上面]的解释。第二个问题：见后面某一节。
