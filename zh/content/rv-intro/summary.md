---
title: "小结"
---

## 总结一下$\dots$

### RISC-V 指令

RISC-V 是一门汇编语言，由一条条简单的指令组成，每条指令只做一件事，比如把两个数相加，或者把数据存进内存。下面是 RISC-V 代码与等价 C 代码的对照：

```
//x 在 s0，&y 在 s1

addi s0, x0, 5  // int x = 5;
sw s0, 0(s1)    // y[0] = x;
mul t0, s0, s0
sw t0, 4(s1)    // y[1] = x * x;
```

供你参考，下面的表格列出了一些基本的算术与按位指令，它们也能在 [61C 参考卡](https://cs61c.org/sp26/pdfs/resources/reference-card.pdf)上找到。

下面是表格里会用到的缩写：
* `rs1`：参数寄存器 1
* `rs2`：参数寄存器 2
* `rd`：目标寄存器
* `imm`：立即数值（整数字面常量）
* `R[register]`：寄存器里装的值
* `inst`：表中的某条指令

:::{figure} #tab-add-sub
:alt: "重印的 RV32I 基本算术 R-type 与 I-type 指令表，包含来自 RISC-V 算术一节的 add、sub 以及立即数版本。"
基本算术指令（转载自[本节](#sec-rv-arithmetic)的 @tab-add-sub）。
:::

:::{figure} #tab-rv-bitwise
:alt: "重印的 RV32I 按位逻辑与位移指令表，包含来自按位运算一节的寄存器版与立即数版。"
基本按位指令（转载自[本节](#sec-rv-bitwise)的 @tab-rv-bitwise）。
:::

RISC-V 的“立即数”就是任意数值常量。例如 `addi t0, t0, 20`、`sw a4, -8(sp)`、`lw a1, 0x44(t2)` 里的立即数分别是 `20`、`-8`、`0x44`。注意，任何一条指令里立即数的大小（位数）都是有限的（取决于指令类型，这个很快就讲！）。你可能还会看到某些指令末尾带一个“i”，比如 `addi`、`slli` 等。这表示 `rs2` 从一个寄存器变成了一个“立即数”，也就是一个整数。像 `sw` 和 `lw` 这类使用偏移量的指令里也有立即数。写 RISC-V 代码时，每条指令的细节务必去查 [61C 参考卡](https://cs61c.org/sp26/pdfs/resources/reference-card.pdf)（参考卡是你的好朋友）！

## 教材阅读

P&H 2.1-2.3

## 其他参考资料

参见我们 [RISC-V 绿卡页面](#sec-green-card)上的 RISC-V 手册链接。

## 练习
检验一下你的掌握程度！

### 概念复习

:::{exercise}
:label: rv-01
1. **判断正误**：在 C 里（通常）类型是与声明绑定的，而在 RISC-V 里类型是与指令（运算符）绑定的。
:::

:::{solution} rv-01
:label: rv-01-sol
:class: dropdown

正确。见 @tab-hll-vs-assembly。

:::

:::{exercise}
:label: rv-02
2. **判断正误**：因为只有 32 个寄存器，所以对于含有超过 32 个变量的 C 表达式，我们写不出对应的 RISC-V。
:::

:::{solution} rv-02
:label: rv-02-sol
:class: dropdown

错误。我们已经看过[几个例子](#sec-arithmetic-examples)，讲的正是如何把较长的算式拆成较小的算式。
:::

:::{exercise}
:label: rv-03
3. **判断正误**：如果 `p`（存放在 `x9` 里）是指向 `int` 数组的指针，那么 `p++;` 会被翻译成 `addi x9,x9, 1`。
:::

:::{solution} rv-03
:label: rv-03-sol
:class: dropdown

错误。别忘了在 RV32I 上 `int` 是 `4` 个字节宽，所以指令应该是 `addi x9, x9, 4`。
:::
