---
title: "RISC-V 算术指令 I：算术运算"
short_title: "算术、立即数、伪指令"
---

(sec-rv-arithmetic)=
## 学习目标

* 会写汇编来做算术运算。
* 会写带立即数的算术指令。
* 理解伪指令（pseudo-instruction）和零寄存器如何让精简后的指令集依然保有运算的灵活性。

::::{note} 🎥 课程视频：`add`/`sub`
:class: dropdown

:::{iframe} https://www.youtube.com/embed/-Vv4UaG9o9k
:width: 100%
:title: "[CS61C FA20] 第 07.3 讲 - RISC-V 入门：RISC-V add/sub 指令"
:::

::::

::::{note} 🎥 课程视频：立即数
:class: dropdown

:::{iframe} https://www.youtube.com/embed/vGIEgP2ZZP8
:width: 100%
:title: "[CS61C FA20] 第 07.4 讲 - RISC-V 入门：RISC-V 立即数"
:::

::::

(sec-rv-add)=
## `add` 与 `sub` 指令

一般来说，汇编指令的格式非常固定。考虑加法（`add`）、按位与（bitwise AND，指令写作 `and`）这类**算术与逻辑指令**：它们对两个寄存器做运算，把结果存进第三个寄存器。这些指令始终遵循 @fig-r-type-arithmetic 所示的同一套固定语法：

:::{figure} images/r-type-arithmetic.png
:label: fig-r-type-arithmetic
:width: 50%
:alt: "R-type 指令的语法模板：opname rd rs1 rs2，并用花括号标注操作、目标寄存器、第一个源寄存器和第二个源寄存器。"

R-type 指令（涉及两个源寄存器的算术与逻辑指令）。
:::

各字段之间用空格分隔[^commas]，顺序如下：

* `opname`：操作名
* `rd`：目标寄存器（destination register），即我们存放运算结果的那个操作数。
* `rs1`：“source1”寄存器，即该运算的第一个源操作数。
* `rs2`：“source2”寄存器，即该运算的第二个操作数。

:::{note} 为什么要固定的语法？

汇编指令这种死板的语法是刻意设计的。每条 RV32I 汇编指令都直接对应一条 32 位机器指令（machine instruction），而机器指令的字段顺序与汇编指令一一对应。这能让硬件**译码**（decode）指令变得很快：无论哪条指令，硬件都能在同样的位字段里可靠地找到源寄存器和目标寄存器。后面还会细讲！
:::

[^commas]: 从书写风格上说，汇编指令里可以带逗号。在 RISC-V 里逗号并非必需。本课程统一采用只用空格的写法。

遵循 @fig-r-type 格式的完整指令集合见 [RISC-V 绿卡](#sec-green-card-arithmetic)。现在我们只看 @tab-add-sub 里的两条指令：

:::{table} `add` 与 `sub` 指令。
:label: tab-add-sub
:align: center

| 指令 | 名称 | 描述[^verilog] |
| :-- | :-- | :-- |
| `add  rd rs1 rs2` | ADD | `R[rd] = R[rs1] + R[rs2]` |
| `sub rd rs1 rs2` | SUBtract | `R[rd] = R[rs1] - R[rs2]` |

[^verilog]: 本课程不要求你会 Verilog，但这种写法很有用。`R[rs1]` 表示寄存器 `rs1` 里的数据。

:::

汇编里的加法命令就是 `add`，很好记。RV32I 指令

```
add x1, x2, x3
```

等价于针对 32 位整数[^signed-unsigned] `a`、`b`、`c` 的 C 语句 `a = b + c;`，其中每个变量都对应寄存器里存的一个值。在 @fig-rv32i-add 中，变量 `a` 在寄存器 `x1` 里，变量 `b` 在寄存器 `x2` 里，变量 `c` 在 `x3` 里。

[^signed-unsigned]: 你之后会看到，有符号和无符号的加法、减法都是用同一套硬件电路实现的。

:::{figure} images/rv32i-add.png
:label: fig-rv32i-add
:width: 50%
:alt: "加法示例：把 RISC-V 的 add x1 x2 x3 与 C 的 a = b + c 对应起来，箭头从 x1 指向 a、从 x2 指向 b、从 x3 指向 c。"

RISC-V 与 C 中的加法指令 `add`。
:::

减法_几乎_一样，只是换成 sub 运算。如果你想用 `x5` 的值减去 `x6` 的值、把结果存进 `x4`，就写成下面这样，它等价于 C 的整数算术语句 `d = e - f;`（@fig-rv32i-sub）。

```
sub x4 x5 x6
```

:::{figure} images/rv32i-sub.png
:label: fig-rv32i-sub
:width: 50%
:alt: "减法示例：把 RISC-V 的 sub x4 x5 x6 与 C 的 d = e - f 对应起来，箭头把目标寄存器与源寄存器连到对应变量，并注明操作数顺序有讲究。"

RISC-V 与 C 中的减法指令 `sub`。
:::

:::{hint} 操作数顺序有讲究

一个要记住的关键区别是：加法满足交换律，所以 `add` 的源操作数怎么排都无所谓。但减法不满足交换律，顺序就有影响了。`sub` 指令永远是用第一个源操作数的值减去第二个源操作数的值。

:::

(sec-arithmetic-examples)=
### RISC 算术：示例

正如[前面](#tab-hll-vs-assembly)提到的，一行 C 代码可能翻译成好几行 RISC-V。考虑这条 C 整数算术语句：

```c
a = b + c + d - e;
```

假设变量 `a`、`b`、`c`、`d`、`e` 分别映射到寄存器 `x10`、`x1`、`x2`、`x3`、`x4`。我们可以把 `x10` 当作累加和，用三条指令算出 `a` 的正确值：

```
add x10  x1 x2   # a_temp = b + c
add x10 x10 x3   # a_temp = a_temp + d
sub x10 x10 x4   # a = a_temp - e
```

::::{tip} 快速检查

轮到你了！对下面这条 C 整数算术语句，假设 C 变量到 RISC-V 寄存器的映射如 @fig-example-2 所示：

```c
f = (g + h) - (i + j);
```

:::{figure} images/example-2.png
:label: fig-example-2
:width: 50%
:alt: "C 语句 f = (g + h) - (i + j)，每个变量下方标出寄存器名：f 对应 x19，g 到 j 分别对应 x20 到 x23。"

C 变量到 RISC-V 寄存器的映射。
:::

下面哪些翻译是正确的？为什么？

```
# 方案 A
add  x5 x20 x21
add  x6 x22 x23
sub x19  x5  x6
```

```
# 方案 B
add x19 x20 x21
sub x19 x19 x22
sub x19 x19 x23
```

::::

:::{note} 显示答案
:class: dropdown

两种方案都成立。各自的取舍是：

* 方案 A 用了**临时寄存器**（temporary register）`x5` 和 `x6`，更直接地照着 C 的运算顺序来写。但是寄存器 `x5`、`x6` 里原有的数据会被覆盖掉。

* 方案 B 借助**代数变换**，完全避开了临时寄存器。碰上更复杂的代数（比如把乘法分配开），可能就需要更聪明的编译器了。

:::

## 立即数

**立即数**（immediate）是 RISC-V 里的数值常量。它之所以叫这个名字，是因为它的位模式被直接编码进机器指令——因此计算机能“立刻”拿到它的值。

立即数在代码里出现得非常频繁，所以它们有单独的指令（@fig-i-type-arithmetic）。

:::{figure} images/i-type-arithmetic.png
:label: fig-i-type-arithmetic
:width: 50%
:alt: "I-type 算术或逻辑指令的语法模板：opname rd rs1 imm，并用花括号标注操作、目标寄存器、第一个源寄存器和一个立即数操作数。"

涉及一个源寄存器和一个立即数的算术与逻辑 I-type 指令。
:::

和[之前](#fig-r-type)一样，字段之间用空格分隔[^commas]，顺序如下：

* `opname`：操作名
* `rd`：目标寄存器，即我们存放运算结果的那个操作数。
* `rs1`：“source1”寄存器，即该运算的第一个源操作数。
* `imm`：立即数（数值常量）。

遵循 @fig-i-type-arithmetic 格式的完整指令集合见 [RISC-V 绿卡](#sec-green-card-arithmetic)。

### `addi` 指令

我们来讨论 **Add Immediate**（加立即数）指令（@tab-addi）。

:::{table} `addi` 指令。
:label: tab-addi
:align: center

| 指令 | 名称 | 描述[^verilog] |
| :-- | :-- | :-- |
| `addi rd rs1 imm` | ADD Immediate | `R[rd] = R[rs1] + imm` |

:::

RV32I 指令

```
addi x3, x4, 10
```

等价于 C 语句 `f = g + 10;`，其中 `f` 和 `g` 是 32 位整数（@fig-rv32i-addi）。

:::{figure} images/rv32i-addi.png
:label: fig-rv32i-addi
:width: 50%
:alt: "加立即数示例：把 RISC-V 的 addi x3 x4 10 与 C 的 f = g + 10 对应起来，箭头从 x3 指向 f、从 x4 指向 g，并同样强调常量 10。"

RISC-V 与 C 中的加立即数指令。
:::

:::{note} 相似的格式

`addi` 与 `add` 的格式非常相似，只在最后一个操作数上不同（寄存器还是立即数）。
[^signed-unsigned] 这种相似是刻意安排的：在实现这两条指令时，我们希望尽可能多地复用硬件。

:::


::::{warning} 没有 `subi` 指令！

回想一下，RISC 里的 “R” 是 **Reduced**（精简）。如果一个操作能被分解成等价或更简单的操作，就不要把它放进 ISA。

RISC-V 的立即数是**有符号的**。因此**不存在“减立即数”指令**——只有 `addi`。指令

```
addi x3 x4 -10
```

等价于 C 语句 `f = g - 10;`，其中 `f` 和 `g` 是 32 位整数（@fig-rv32i-subi）。

:::{figure} images/rv32i-subi.png
:label: fig-rv32i-subi
:width: 50%
:alt: "用加立即数做减法的示例：把 RISC-V 的 addi x3 x4 -10 与 C 的 f = g - 10 对应起来，展示负的立即数就是被减掉的那个常量。"

RISC-V 与 C 中带负值的加立即数指令。
:::

::::

## 用 `x0` 精简指令集

我们[之前讨论过](#sec-x0)零寄存器 `x0`。把寄存器 `x0` 硬连线（hardwire）到数值零，对于复用 `add` 和 `addi` 来实现非常常见的 C 操作极其有用。
@fig-rv32i-x0-mv 和 @fig-rv32i-x0-li 是两个小例子：

:::{figure} images/rv32i-x0-mv.png
:label: fig-rv32i-x0-mv
:width: 50%
:alt: "寄存器搬运的惯用法：RISC-V 的 add x3 x4 x0 等价于 C 的 f = g，其中 x0 被标注为零，箭头从 x3、x4 分别指向 f、g。"

要把 C 整数变量 `f` 赋成另一个整数变量 `g` 的值，我们_可以_用一条以 `x0` 为源操作数的 `add`（不过实践中并不这么做[^mv]）。
:::


:::{figure} images/rv32i-x0-li.png
:label: fig-rv32i-x0-li
:width: 50%
:alt: "加载立即数的惯用法：RISC-V 的 addi x3 x0 0xff 等价于 C 的 f = 0xff，箭头从目标寄存器 x3 指向变量 f，源寄存器 x0 的值为零。"

要把变量 `f` 赋成某个数值常量，就用 `addi`，把 `x0` 作为源寄存器操作数。
:::

(sec-pseudoinstructions)=
## 伪指令

我们刚刚看到了好几种情况：常见的 C 语句在精简后的指令集体系结构里要翻译成别的指令。这对设计体系结构来说完全没问题，但编译器（以及你，作为手写汇编的人）会发现用**伪指令**（pseudo-instruction）更方便。

**伪指令**是 RISC-V 里提供便利的指令。伪指令帮编译器把高级语言代码更直接地翻译成汇编指令（真的！），但它们本身并不是真正的指令。

看下面两个例子（完整集合见 [RISC-V 绿卡](#tab-rv32i-pseudoinstructions)）。

:::{table} 伪指令的一个子集。
:label: tab-mv-li
:align: center

| 伪指令 | 名称 | 描述 | 翻译 |
| :--- | :--- | :--- | :--- |
| `mv rd rs1` | MoVe | `R[rd] = R[rs1]` | `addi rd rs1 0`[^mv] |
| `li rd imm` | Load Immediate | `R[rd] = imm` | `addi rd x0 imm`[^lui] |
| `nop` | No OPeration | 什么也不做[^nop] | `addi x0 x0 0` |

[^mv]: 为什么用立即数为 `0` 的 `addi`，而不用带 `x0` 的 `add`（就像 @fig-rv32i-x0-mv 那样）？参见 [GitHub 上的 ASM 手册](https://github.com/riscv-non-isa/riscv-asm-manual/blob/main/src/asm-manual.adoc#pseudoinstructions)。
[^lui]: 考虑到 `addi` 里 `imm` 的取值范围，这个描述并不完整。加载立即数的完整翻译见[绿卡](@tab-rv32i-pseudoinstructions)和[后面的一节](#sec-li-lui)。
[^nop]: 我们之后会看到，“no-op”指令如何提升硬件性能（真的）。
:::

汇编器（assembler）在汇编成机器指令时，会用对应的真实指令替换掉伪指令。
