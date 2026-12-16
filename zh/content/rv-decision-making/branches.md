---
title: "条件分支"
---

(sec-branches)=
## 学习目标

* 用 RISC-V 写条件语句。
* 对基于相等性比较的 if 条件，使用 `bne` 指令。
* 区分条件分支指令与无条件跳转指令。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/OWxcAqFNkpo
:width: 100%
:title: "[CS61C FA20] 第 08.3 讲 - RISC-V lw、sw、决策 I：决策"
:::

到 8:50 为止
::::

过去几章里，我们学会了把 RISC-V 当计算器用。我们学了[算术运算](#sec-rv-arithmetic)、[位运算](#sec-rv-bitwise)，以及用于访存的[数据传输指令](#sec-data-transfer)。
但是，要支持现代编程语言，我们还得支持**决策**——也就是说，计算机应该能够根据其他指令的结果，_有条件地_执行某些指令。

## 复习：控制流

在 C 和更高级的语言里，我们用**控制流（control flow）**语法来表达决策。回顾一下，在 C 中我们通常按顺序执行语句。控制流语法会建立一些结构，“跳”到别的代码行：

* `if` 语句（以及 `if-else`、`if-else-elif` 等）
* `for` 循环和 `while` 循环
* 函数调用[^fn-call]

[^fn-call]: 后面再细说！

如果把处理器看作中心部件，那么要执行后面的语句，我们就得把控制权**转移**过去。控制流可以指定**有条件的**或**无条件的**转移，跳到非顺序的语句。来看 @fig-c-control-flow 中的 C 代码：

:::{figure} images/c-control-flow.png
:label: fig-c-control-flow
:width: 60%
:alt: "带行号的 C 代码片段，含 foo 与 main：从 if 出发的绿色和黑色箭头表示有条件地进入 then 分支体或绕过它，而蓝色箭头表示无条件调用 foo 并返回调用之后的下一行。"

无条件控制流转移与有条件控制流转移的图示。
:::

条件 `if` 语句只在 `n > 5` 时才有条件地执行第 4 行；否则它执行下一条语句，也就是第 6 行。相比之下，第 11 行对 `foo` 的调用无条件地把控制权转移给 `foo` 中第 2 行的第一条语句；然后，当 `foo` 在第 6 行返回时，控制权又无条件地转移回第 12 行。

(sec-branches-jumps)=
## 分支与跳转

RISC-V 通过改变代码的执行顺序来实现控制流。具体来说，这类指令通过更新[程序计数器](#sec-program-counter)来**转移控制权**：不是像默认那样指向下一条指令，而是指向_另一条_指令。RV32I 中这类指令有两类[^philosophy]：**无条件跳转（unconditional jump）**和**条件分支（conditional branch）**。

[^philosophy]: 既然跳转被定义为无条件的，那还有_有条件的_跳转吗？那_无条件_的分支呢？这两者大概都能用对方来定义，你在课堂上、日常讨论中和文献里都会看到这种术语重叠。[RISC-V ISA](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-6-control-transfer-instructions)很小心地把两者都称作“控制转移指令”，而且在几乎所有场合，都把“无条件”和“有条件”这两个形容词分别只与“跳转”和“分支”搭配。

**无条件跳转**。总是把 PC 设成另一条指令。这里我们介绍主要的跳转指令：

```bash
j Label
```

执行时，这条指令会无条件地跳转到标号为 `Label` 的那条指令（**J**ump）。

**条件分支**。以两个寄存器值的比较作为条件。若条件成立，就把 PC 设成另一条指令；否则条件不成立，就把 PC 设成下一条指令。分支指令的通用格式是 `bxx rs1 rs2 Label`，其中“`xx`”指明要做哪一种比较。

(sec-labels)=
:::{hint} 标签是什么？
标签是指向特定代码行（在 C 中）或特定汇编指令（在 RISC-V 中）的标识符。标签本身并不定义一行代码，但名字必须**唯一**。在汇编中，标签与特定的指令地址相关联，然后汇编器利用它们把分支和跳转指令翻译成对应的机器码。[^labels]
[^labels]: 后面再细说。
:::

### 分支示例

我们怎么使用分支指令？来看看 @tab-rv-beq-bne 中的 `beq` 和 `bne`：

:::{table} RV32I 的两条条件分支指令。
:label: tab-rv-beq-bne
:align: center
| 指令 | `beq rs1 rs2 Label` | `bne rs1 rs2 Label` |
| :--: | :--- | :--- |
| 助记符 | **B**ranch if **eq**ual（相等则分支） | **B**ranch if **n**ot **e**qual（不等则分支） |
| 比较条件 | 两个寄存器的值相等：<br/>`R[rs1] == R[rs2]` | 两个寄存器的值不相等：<br/>`R[rs1] != R[rs2]` |
| 条件成立 | `PC = <addr of Label>` |  `PC = <addr of Label>` |
| 条件不成立 | `PC = PC + 4` | `PC = PC + 4` |

:::

:::{hint} 
为了写出可读、高效的 RISC-V 程序，你可能需要**对分支条件取反**。
:::

看下面两个例子，它们假设 C 的整型变量与寄存器之间有如下对应关系：

```bash
x    y    z    i    j
x10  x11  x12  x13  x14
```

(sec-branch-ex1)=
:::{tip} 例 1

```{code} c
:linenos:
if (i == j) {
  x = y + z;
} else {
  x = y - z;
}
// …
```

这段代码到 RISC-V 汇编有两种合理的翻法，都在下面，且都用到两个指令标签：`If` 和 `End`。

```bash
# 写法 A
       beq x13 x14 If
       sub x10 x11 x12
       j End
If:    add x10 x11 x12
End:   # …
```

写法 A 用 `beq`。如果 `i` 和 `j` 相等，就跳到 `If` 标签，执行那条条件性的 `add` 指令。否则，处理器自然往下走到“else”这一边，也就是 `sub` 指令；之后它用 `j End` 无条件跳转，跳过标号为 `If` 的那条指令。

```bash
# 写法 B
       bne x13 x14 Else
       add x10 x11 x12
       j End
Else:  sub x10 x11 x12
End:   # …
```

写法 B 用 `bne` 把 C 代码第 1 行的相等条件_反过来_。如果 `i` 和 `j` 不相等，就_跳过_那条条件性的 `add` 指令，转到 `Else` 标签执行 `sub` 指令。如果分支_没有_被选中（`i` 和 `j` 相等），处理器就自然进入下一条指令——也就是 `add`，这正是我们想要的——之后再用 `j End` 无条件跳转，跳过标号为 `Else` 的那条指令。
:::

(sec-branch-ex2)=
:::{tip} 例 2

```{code} c
:linenos:
if (i == j)	{
	x = y + z;
}
// …
```

```bash
# 写法 A
       beq x13 x14 If
       j End
If:    add x10 x11 x12
End:   # …
```

```bash
# 写法 B
       bne x13 x14 End
       add x10 x11 x12
End:   # …
```

同样，两种写法都对。同样，写法 B 用 `bne`，也更贴近原来的 C 结构。写法 B 产生的指令也更少，长期看性能更好。
:::

## 分支指令小结

@tab-rv-branch 列出了 [RISC-V 绿卡 Control 表](#tab-rv32i-control)里的条件分支指令：

:::{table} RV32I 条件分支指令。
:label: tab-rv-branch
:align: center

| 指令 | 名称/说明 |
|:--- |:---|
| `beq rs1 rs2 Label` | 相等则分支 |
| `bne rs1 rs2 Label` | 不相等则分支 |
| `blt rs1 rs2 Label` | 小于则分支（有符号）（rs1 < rs2） |
| `bge rs1 rs2 Label` | 大于或等于则分支（有符号）（rs1 >= rs2） |
| `bltu rs1 rs2 Label` | 小于则分支（无符号） |
| `bgeu rs1 rs2 Label` | 大于或等于则分支（无符号） |
:::

这一组指令[^mnemonic]足以表达 C 里的各种比较：对有符号和无符号整数，`==`、`!=`、`>`、`<`、`>=`、`<=` 都能写出来。引自 [RV32I 规范](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-6-2-conditional-branches)：

[^mnemonic]: Bora Nikolic 教授有个小窍门，帮你记住哪些分支指令是受支持的：“世上存在 BLT 三明治（Bacon、Lettuce、Tomato，即培根、生菜、番茄），但我从没见过 BGT 三明治。”

> 注意，BGT、BGTU、BLE 和 BLEU 可以分别通过交换 BLT、BLTU、BGE 和 BGEU 的操作数来合成。

换句话说，`bgt`、`bgtu`、`ble`、`bleu` 都是伪指令（pseudo-instruction）！它们的翻译就留作练习 :-)

我们还在 @tab-rv-jump 中讨论过一条跳转**伪**指令。我们会在[后面的一节](#sec-jumps)里更详细地解释这条伪指令。

:::{table} RV32I 无条件跳转伪指令
:label: tab-rv-jump
:align: center

| 指令 | 名称/说明 |
|:--- |:---|
| `j Label` | 无条件跳转 |

:::


<!--
| Instruction | Name/Description |
|:--- |:---|
| <pre># Choice B<br/>bne x13 x14 End<br/>add x10 x11 x12<br/>End:   # …</pre> | asdf | -->
