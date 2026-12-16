---
title: "B-Type"
subtitle: "TODO。这些笔记尚未写完；请看 2026 年春季课程的讲解"
---

(sec-b-type)=
## 学习目标

* 在 B-Type 汇编指令与机器指令之间互相翻译。
* 分辨哪些指令用 PC 相对寻址、哪些用绝对寻址。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/cH5MqwqX_Kg
:width: 100%
:title: "[CS61C FA20] 第 12.1 讲 - RISC-V 指令格式 II：B 格式"
:::

::::

:::{warning} 这些笔记尚未写完，但课程内容仍在考查范围内

请参考[2026 年春季课程的幻灯片](https://docs.google.com/presentation/d/18YSyN37XjHEjfkWigPHJWXNJB17AsSiAKW8f9XebE-8/edit?usp=sharing)。

更多内容很快就来！

:::

(sec-implicit-zero-b-type)=
### RISC-V 扩展：16 位指令

RV32、RV64、RV128 的 RISC-V 基础 ISA（Base ISA）全都是 32 位宽的指令。这套“基础” ISA 由各种指令**扩展（extension）**来**扩充**，而这些扩展做的事五花八门：通用乘法、支持不同的体系结构，等等。

其中一个扩展是 **16 位压缩扩展（16-bit compressed extension）**，它容纳长度是 16 位整数倍的_变长_指令。为了提前给这个扩展和其它扩展留好位置，RISC-V 基础 ISA 把**分支偏移按半字（half-word）编码**，哪怕基础指令集里根本没有 16 位指令，也照样这么做。

本课程只关注指令为 32 位的 RISC-V 处理器。这个“分支偏移按半字算”带来的后果是：

* 可能的分支目标里有一半是错的
* RISC-V 的条件分支最远只能跳到距 PC $\pm 2^{10}$ 条指令处。

:::{tip} 快速检查

**判断正误**：如果程序里只有 32 位指令，那么所有 B-Type 指令的第 8 位永远是 `0`。
:::

:::{note} 显示答案
**正确**。在 B-Type 指令里，分支偏移是按半字偏移编码的，也就是说 `imm[0]` 是 `0`。如果程序里只有 32 位指令，那么条件分支的跳转量永远是字的整数倍，比如 4 字节，我们每次只会跳两个半字。这种情况下，就约束 `imm[1]` 和 `imm[0]` 都为 `0`。
:::

(sec-imm-swirl)=
## B-Type 与 I-Type、S-Type：立即数格式

回忆一下，RISC-V 设计的一个核心点是：让各指令格式的字段尽量保持一致。我们已经看到源/目标寄存器字段 `rs1`、`rs2`、`rd` 在各格式里位置一致，这样就更容易看清哪些寄存器是**读**的、哪些是**写**的。

RISC-V 还尽量让立即数的位位置也保持一致。@fig-ISB-type-comparison 里立即数这些位的“**打乱**”，其实恰恰简化了硬件设计！


:::{figure} images/ISB-type-comparison.png
:label: fig-ISB-type-comparison
:width: 100%
:alt: "I-Type、S-Type 与 B-Type 指令格式的并排对比，展示同样的立即数各位是如何被打包进每种格式的，以及 B-Type 指令相对 I-Type 和 S-Type 如何重排第 11、12 位，同时让 rs1、rs2、funct3、opcode 各字段的位位置保持对齐。"

I-Type、S-Type 与 B-Type 指令格式的对比。
:::

几点观察：

* 在 I-Type、S-Type、B-Type 里，指令位 `inst[31]` 永远是 `imm` 的符号位。
* B-Type 的 13 位立即数满足 `imm[0] = 0`，所以 B-Type 尽量把 `imm[10:5]`、`imm[4:1]` 放在跟 I-Type 和 S-Type 相同的位置，也就是指令位 `inst[30:25]` 和 `inst[11:8]`。
* S-Type、B-Type 指令格式**只有两位的含义变了**：
  * 指令位 `inst[31]` 在 S-Type 里是立即数位 `imm[11]`，在 B-Type 里是 `imm[12]`。
  * 指令位 `inst[7]` 在 S-Type 里是立即数位 `imm[0]`，在 B-Type 里是 `imm[11]`。

<!--

:::{tip} 快速检查

RV32I：对于 32 位指令，imm[1] = imm[0] = 0。

:::

## 图示

:::{figure} images/branch-isa-register.png
:label: fig-branch-isa-register
:width: 100%
:alt: "B-Type 指令格式的布局：branchop rs1 rs2 Label 对应字段 imm[12|10:5]、rs2、rs1、funct3、imm[4:1|11] 和 opcode；方括号把 rs1 与 rs2 标成这条分支指令所比较的两个源寄存器。"

带寄存器的分支操作指令格式。
:::

:::{figure} images/branch-isa-offset.png
:label: fig-branch-isa-offset
:width: 100%
:alt: "B-Type 的编码，外加第二条横杠重新拼出 13 位有符号分支偏移：指令的各位对应偏移的第 12 至 1 位，最低位 0 处隐含一个 0，用于指令对齐。"

带标注偏移的分支操作指令格式。
:::

:::{figure} images/practice-beq.png
:label: fig-practice-beq
:width: 100%
:alt: "紧凑的 B-Type 字段表，填的是二进制值：imm[12|10:5] 为 0b0000000，rs2 为 0b01010，rs1 为 0b10011，funct3 为 0b000，imm[4:1|11] 为 0b10000，opcode 为 0b1100011，与指令 beq 一致。"

分支操作指令示例。
:::


:::{figure} images/branch-example.png
:label: fig-branch-example
:width: 100%
:alt: "beq x19 x10 End 的编码标注：方括号把 rs1 指向 x19、把 rs2 指向 x10，一个箭头把 beq 连到 funct3 000，opcode 字段标为 B-Type，分支偏移拆在 imm[12|10:5] 和 imm[4:1|11] 两处，imm[0] 处隐含一个 0 位。"

分支操作指令示例。
:::

:::{figure} images/branch-example-sol.png
:label: fig-branch-example-sol
:width: 100%
:alt: "与上面同一个 beq 机器字，配一张把立即数拼成 13 位有符号字节偏移 16（即四条指令）的图，与跳到 End 标签的向前分支相符。"

分支操作指令示例解答。
:::


|   |   |   | funct3 |   | opcode |   |
| :-- | -- | -- | -- | -- | -- | --: |
| `imm[12\|10:5]` | `rs2` | `rs1` | `000` | `imm[4:1\|11]` | `1100011` | `beq` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `001` | `imm[4:1\|11]` | `1100011` | `bne` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `100` | `imm[4:1\|11]` | `1100011` | `blt` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `110` | `imm[4:1\|11]` | `1100011` | `bltu` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `101` | `imm[4:1\|11]` | `1100011` | `bge` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `111` | `imm[4:1\|11]` | `1100011` | `bgeu` |

-->
