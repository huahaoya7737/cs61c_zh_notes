---
title: "RISC-V 算术指令 II：按位运算"
short_title: "按位运算"
---

(sec-rv-bitwise)=
## 学习目标

* 会写汇编来做按位运算。
* 理解为什么 RISC-V 只有三种位移运算（bitshift）：`sll`、`srl`、`sra`（以及它们对应的立即数版本 `slli`、`srli`、`srai`）。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/WQQlcC3btmM
:width: 100%
:title: "[CS61C FA20] 第 09.1 讲 - RISC-V 判断 II：逻辑指令"
:::

::::

继续往下读之前，建议先复习 [C 的按位运算](#sec-c-bitwise-ops)。

我们[之前讨论过](#sec-hll-vs-assembly)：在 RISC-V 里，运算决定“类型”，也就是寄存器内容被如何看待（见[这张表](#tab-hll-vs-assembly)）。接下来我们看看这个概念如何套用到 RISC-V 的按位运算指令集上。

## 按位运算

和[之前](#sec-bitwise-ops-defined)一样，**按位运算**（bitwise operation）是对 n 位操作数**逐位**进行的。

RV32I ISA 为常见的按位运算提供了指令。[^green-card] @tab-bitwise 说明，大多数按位运算都对应两条指令：

* **RISC-V：寄存器版**。对两个寄存器操作数 `rs1` 和 `rs2` 做按位运算，把结果存进目标寄存器 `rd`。
* **RISC-V：立即数版**。对一个寄存器操作数 `rs1` 和一个立即数 `imm` 做按位运算，把结果存进目标寄存器 `rd`。

[^green-card]: 算术指令的完整集合见 [RISC-V 绿卡](#sec-green-card)。

在下面的 @tab-rv-bitwise 里，把鼠标悬停在每个脚注上，就能跳到本页对应的章节。

:::{table} RISC-V 按位算术指令。
:label: tab-rv-bitwise
:align: center

| 按位运算 | RISC-V：寄存器版 | RISC-V：立即数版 |
| :--- | :--- | :--- |
| **AND** | `and rd rs1 rs2` | `andi rd rs1 imm` |
| **OR** | `or rd rs1 rs2` | `ori rd rs1 imm` |
| **XOR** | `xor rd rs1 rs2` | `xori rd rs1 imm` |
| **NOT**[^not] | `not rd rs1` (pseudo) | |
| **左移**（shift left）[^sll] | `sll rd rs1 rs2` | `slli rd rs1 imm` |
| **右移**（shift right）[^srl-sra] | `srl rd rs1 rs2` <br> `sra rd rs1 rs2` | `srli rd rs1 imm` <br> `srai rd rs1 imm` |

[^not]: 见 [`not` 伪指令](#sec-rv32i-not)。

[^sll]: 见[左移](#sec-rv32i-sll)。

[^srl-sra]: 见[右移](#sec-rv32i-srl-sra)。

:::

(sec-rv32i-not)=
### `not` 伪指令

在 RISC-V 里，按位取反（bitwise NOT）是一条[伪指令](#sec-pseudoinstructions)，它对应与立即数 `-1` 做按位异或：

:::{table} NOT 就是与 -1 做 XOR。
:align: center

| 伪指令 | 名称 | 描述 | 翻译 |
| :--- | :--- | :--- | :--- |
| `not rd rs1` | bitwise NOT | `R[rd] = ~(R[rs1])` | `xori rd rs1 -1` |
:::

几点说明：

* 对值 `R[rs1]` 做按位取反，定义为把寄存器 `rs1` 的全部 32 位逐位翻转。
* 回想我们讨论 [XOR 性质](#tab-bitwise-props)时说的：对单个位 `x`，表达式 `x XOR 1`（`x ^ 1`）会**翻转** `x`。
* 立即数 `-1` 的 32 位补码有符号整数表示是 `0b 1111 1111 1111 1111 1111 1111 1111 1111`。

这三点合起来，就解释了下面的 @fig-rv32i-not。

:::{figure} images/rv32i-not.png
:label: fig-rv32i-not
:width: 50%
:alt: "三行对齐的 32 位模式，分别标注为 rs1、负一和 rd，展示与全 1 立即数做 XOR 如何把 rs1 的每一位都翻转，使原本以 0111 结尾的值在目标寄存器 rd 中变成以 1000 结尾的结果。"

按位取反等价于与全 1 的立即数做 XOR。
:::

:::{note} 显示解释
:class: dropdown

* 源寄存器 `rs1` 的值是 `0b 1111 1111 1111 1111 1111 1111 1111 0111`。
* 目标寄存器 `rd` 的值是 `0b 0000 0000 0000 0000 0000 0000 0000 1000`。
* 按定义，这个运算既是 NOT（逐位取反），也是与 `-1` 的 32 位补码表示做 XOR。

:::

:::{warning} 为什么没有 `noti` 指令？

假设真有一条 `noti` 指令，它的作用是把某个立即数的各位取反，再存进寄存器。这等价于一开始就直接写出取反后的那个立即数，所以 RISC-V 不会为这种操作“浪费”一条指令。

:::

(sec-rv32i-sll)=
### 左移

像所有 RISC-V 算术指令一样，左移（shift left）运算 `sll` 必须写满目标寄存器的全部 32 位。回想我们讨论[左移运算](#sec-left-shift)时说的：表达式 `x << n` 把 `x` 的各位向左移 `n` 位，低 `n` 位补零。所以 `sll` 就是用 `0` 填这些新出现的位。

:::{warning} 为什么没有 `sla` 指令？

`sll` 是 **S**hift **L**eft **L**ogical（逻辑左移）的缩写。为什么逻辑左移和算术左移是等价的，见[这条说明](#sec-why-shift-left)。

:::

(sec-rv32i-srl-sra)=
### 右移

回想我们讨论[右移运算](#sec-right-shift)时说的：表达式 `x >> n` 把 `x` 的各位向右移 `n` 位，空出的位用零或一来填。在 C 里，填什么由 `x` 的**类型**决定。在 RISC-V 里，填什么由**指令**决定。

* `srl`，即 **S**hift **R**ight **L**ogical（逻辑右移，立即数版本是 `srli`）。做“零扩展”，把高位填 `0`。这条指令实际上是把寄存器 `rs1` 的内容当成无符号整数来解释。更多内容见[前面的某一节](#sec-right-shift-logical)。
* `sra`，即 **S**hift **R**ight **A**rithmetic（算术右移，立即数版本是 `srai`）。把高位填成寄存器 `rs1` 的符号位。这条指令实际上是把寄存器 `rs1` 的内容当成有符号整数来解释。更多内容见[前面的某一节](#sec-right-shift-arithmetic)。

## 其他 RISC-V 算术指令

通用乘法并不在 RISC-V 的基础 ISA 里，而是作为常见 RISC-V 扩展的一部分来规定。见 [RISC-V 绿卡](#tab-rv32i-extension)上的 `mul` 指令。

通用乘法所需的电路，比上面讨论的按位左移、右移运算复杂得多。出于类似的原因，我们也不讨论除法、取模和浮点（floating point）运算。[^curious]

[^curious]: 我们鼓励你去读 RISC-V 非特权 ISA 里 [M 扩展](https://docs.riscv.org/reference/isa/unpriv/m-st-ext.html)和 [F 扩展](https://docs.riscv.org/reference/isa/unpriv/f-st-ext.html)的部分。

## 练习

:::{tip} 练习
下面这些指令执行完之后，寄存器 `x12` 里是什么？

```{code} bash
:linenos:
li    x10 0x34FF
slli  x12 x10 0x10
srli  x12 x12 0x08
and   x12 x12 x10
```

* **A.** `0x0`
* **B.** `0x3400`
* **C.** `0x4F0`
* **D.** `0xFF00`
* **E.** `0x34FF`
* **F.** 其他答案

:::

:::{note} 显示答案
:class: dropdown

**B.** `0x3400`。

这几条指令，就是我们在讨论 C 的按位运算时那个 [C 练习例](#sec-c-bitwise-practice)的 RISC-V 翻译。建议先复习一下那个例子。

逐行解释：

1. 把值 `0x000034FF` 写进寄存器 `x10`。

2. `R[x10] << 0x10` 得 `0x34FF0000`。把这个值写进寄存器 `x12`。

3. `R[x12] >> 0x8` 得 `0x0034FF00`，因为 `R[x12]` 的符号位一开始是 `0`。

4. `R[x12] & R[x10]` 即 `0x000034FF & 0x0034FF00`，得 `0x00003400`。见 [C 练习例](#sec-c-bitwise-practice)里的 @fig-bit-shift。

:::
