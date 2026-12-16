---
title: "U-Type"
subtitle: "lui 与 auipc"
---

(sec-u-type)=
## 学习目标

* 解释为什么拼宽立即数需要 U-Type。
* 把伪指令 `li`（Load Immediate，加载立即数）翻译成机器码。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/e6WlS-QsNZc
:width: 100%
:title: "[CS61C FA20] 第 12.2 讲 - RISC-V 指令格式 II：高位立即数"
:::

::::

回忆一下，[I-Type](#sec-i-type) 算术指令把 12 位立即数编码成补码（two's complement）整数（也就是有符号数）；做运算（比如给寄存器加一个数）之前，这个立即数会先符号扩展（sign extension）成 32 位。常量往往很短、塞得进 I-Type 的 12 位字段，但总有需要编码**宽立即数（wide immediate）**的时候，要拼出比 I-Type 那 12 位 `imm` 更大的数值常量。

RISC-V 是这样实现宽立即数的：

* 用**两条指令**来指定 32 位常量：一条 I-Type 算术指令负责 12 位的**低位立即数（lower immediate）**，也就是第 0 到 11 位；另一条不同的指令负责 20 位的**高位立即数（upper immediate）**，也就是第 12 到 31 位。（再说一遍，**精简**指令集！）
* 定义一种指令格式，即 **U-Type**（“U”取自 Upper immediate，高位立即数），专门给那些要指定高位立即数的指令用。

U-Type 指令有两条：`lui` 和 `auipc`。它们放在 [RISC-V 绿卡（green card）](#tab-rv32i-other)的“其它（Other）”一栏里。

## 加载高位立即数（`lui`）

P&H 教材（第 2.10 节）里说，其中一条指令 `lui` 就是 **L**oad **U**pper **I**mmediate（加载高位立即数）：

> ……把一个 20 位常量加载到寄存器的第 12 到 31 位，最右边的 12 位填 0。

在 @tab-lui 里，我们把这个高位立即数叫 `immu`，把那个 32 位的立即数叫 `imm`。

:::{table} `lui` 指令。
:label: tab-lui
:align: center

| 指令 | 名称 | 说明 |
| :--- | :--- | :--- |
| `lui rd immu` | 加载高位立即数 | `imm = immu << 12`<br/>`R[rd] = imm` |
:::

如 @fig-u-type-immu 所示，`imm = immu << 12`；这个 32 位的数值常量 `imm` 随后被写进寄存器 `rd`。

:::{figure} images/u-type-immu.png
:label: fig-u-type-immu
:width: 50%
:alt: "32 位的 U-Type 指令格式：20 位字段 immu 位于第 31 至 12 位，第 11 至 0 位全为 0，完整的立即数 imm 由 immu 与最低的十二个 0 位拼接而成。"

对 U-Type 指令，`immu` 是 32 位宽的数值常量 `imm` `imm` 的高 20 位。
:::

(sec-li-lui)=
### 加载立即数伪指令

有了这条新指令，我们就可以回头翻译 `li` 伪指令了，它叫 Load Immediate（加载立即数）。当初我们[引入](#sec-pseudoinstructions)加载立即数的时候，你可能注意到 @tab-mv-li 里有个脚注：

> 考虑到 `addi` 里 `imm` 的取值范围，这个描述并不完整。加载立即数的完整翻译，见[绿卡](@tab-rv32i-pseudoinstructions)和[后面一节](#sec-li-lui)。

换句话说，当 `li` 要用一个比 I-Type 的 `addi` 那 12 位 `imm` 字段更宽的数值常量时，它会被翻译成**两条**指令：`lui` 和 `addi`。

| 伪指令 | 名称 | 说明 | 翻译 |
| :--- | :--- | :--- | :--- |
| `li rd imm` | 加载立即数 | `R[rd] = imm` | `lui`（如果需要）、`addi` |

换句话说，立即数在 -2048 到 2047 之间时，`li` 就翻译成 `addi`。再大一些，`li` 就翻译成**两条**指令：`lui` 和 `addi`。

一般来说，编译器（compiler）或汇编器（assembler）会按需要把大常量拆到 `lui` 和 `addi` 两条指令上。毕竟这个过程有几个重要的**坑（caveat）**。继续往下之前，先把鼠标悬停在下面两个脚注上看一看。

* 用 `lui` 设置高 20 位[^lui-caveat]
* 用 `addi` “设置”低 12 位[^addi-caveat]

[^lui-caveat]: 同时把低 12 位清零
[^addi-caveat]: 这里的“设置”，指的是加上一个**符号扩展**过的 12 位立即数

:::{warning} 把 `li` 翻译成真实指令

`addi` 会对自己那 12 位立即数做符号扩展。看下面的例 2。小心！
:::

:::{tip} 例 1
把 `li x10 0x87654321` 翻译成真实指令。

解答：

```bash
lui  x10 0x87654
addi x10 x10 0x321
```

:::

:::{note} 显示解释
:class: dropdown

1. `lui` 把 `x10` 设成 `0x87654000`。注意 `0x87654` 是 20 位。
2. `addi` 把 `x10` 设成 `0x87654321 = 0x87654000 + 0x00000321`，其中后一个操作数是 12 位立即数 `0x321` 符号扩展之后的样子。

:::

:::{tip} 例 2：边界情况
把 `li x10 0xB0BACAFE` 翻译成真实指令。

这样不行：

```bash
lui  x10 0xB0BAC
addi x10 x10 0xAFE
```

解答：

```bash
lui  x10 0xB0BAD
addi x10 x10 0xAFE
```
:::

::::{note} 显示解释
:class: dropdown

我们先看这个“稻草人”方案（strawman）[^strawman]，它**行不通**：

[^strawman]: 维基百科：[稻草人（Straw Man）](https://en.wikipedia.org/wiki/Straw_man)

```bash
lui  x10 0xB0BAC
addi x10 x10 0xAFE
```

记住，`addi` 指令会**符号扩展**这个 12 位立即数 `imm`。如果 `imm` 的符号位是 1，那 `imm` 就是负数，于是会从前一条 `lui` 指令设好的高 20 位里**减去 1**。

1. `lui` 把 `x10` 设成 `0xB0BAC000`。
2. `addi` 把 `x10` 设成 `0xB0BAC000 + 0xFFFFFAFE`，因为 12 位立即数 `0xAFE` 是一个补码负数。于是 `x10` 被设成 `0xB0BABAFE`。

@fig-li-lui-strawman 用十六进制算术和代数性质“可爱地”[^pain]画出了这个“减一”过程。

[^pain]: 按某种“可爱”的定义；这里指的是“酷炫的数学”

:::{figure} images/li-lui-strawman.png
:label: fig-li-lui-strawman
:width: 40%
:alt: "算术示例：把十六进制值 0xB0BAC000 与 0xFFFFFAFE 相加，得到结果 0xB0BABAFE。这个加法被拆成两部分：最低的三个半字节与三个 0 相加，最高的五个半字节与 -1（用五个十六进制 F 表示）相加。"

当 `addi` 的立即数 `imm` 是有符号数时，天真地照搬一个 `lui` 的立即数 `immu`，就会得到错误的数值常量。
:::

要解决这个问题，得知道：展开 `li` 伪指令时，`addi` 总是跟在 `lui` 后面，而 `addi` 总是对它的立即数 `imm` 做符号扩展。所以如果 `addi` 那 12 位 `imm` 字段是负的，就**主动**给 `lui` 的 20 位 `immu` 字段**加 1**：

```bash
lui  x10 0xB0BAD
addi x10 x10 0xAFE
```

1. `lui` 把 `x10` 设成 `0xB0BAD000`。
2. `addi` 把 `x10` 设成 `0xB0BAD000 + 0xFFFFFAFE`，因为 12 位立即数 `0xAFE` 是一个补码负数。于是 `x10` 被设成 `0xB0BACAFE`。

::::

## 高位立即数加到 PC 上

即将上线。用于 [J-Type 指令](#sec-j-type)。

:::{table} `auipc` 指令。
:label: tab-auipc
:align: center

| 指令 | 名称 | 说明 |
| :--- | :--- | :--- |
| `auipc rd immu` | 高位立即数加到 PC | `imm = immu << 12`<br/>`R[rd] = PC + imm` |
:::

## U-Type：字段

要把 `lui` 和 `auipc` 翻译成机器码，我们需要一种支持 20 位立即数的指令格式。
U-Type 指令格式只被 `lui` 和 `auipc` 使用，它是 [RISC-V 绿卡](#sec-green-card)的[指令格式表](#tab-rv32i-types)里最后几行中的一行。

:::{figure} images/u-type.png
:label: fig-u-type
:width: 100%
:alt: "U-Type 指令格式的布局：语法为 opname rd immu，字段有 imm[31:12]（第 31 至 12 位）、rd（第 11 至 7 位）和 opcode（第 6 至 0 位）；另有说明指出 immu 是该字段左移 12 位后得到的 32 位立即数的高 20 位。"

U-Type 指令格式。
:::

U-Type 只有三个字段（@fig-u-type）：

* **寄存器操作数**：U-Type 的 `rd` 字段是放立即数的目标寄存器。

* **操作码（opcode）**：U-Type 的 `opcode` 字段指定操作：`auipc` 还是 `lui`（@tab-u-type）。

* **常量操作数**：**高位立即数字段**（我们叫它 `immu`）指定一个 20 位的立即数值。`immu` 会被**左移** 12 位，构成 32 位数值常量 `imm` 的高 20 位（@fig-u-type-immu）。

:::{table} RV32I 指令：U-Type
:label: tab-u-type
:align: center

| 指令 | imm[31:12]（“immu”） | rd | opcode |
| :-- | :-- | :-- | :-- |
| `auipc` | `imm[31:12]` | `rd` | `0010111` |
| `lui` | `imm[31:12]` | `rd` | `0110111` |
:::
