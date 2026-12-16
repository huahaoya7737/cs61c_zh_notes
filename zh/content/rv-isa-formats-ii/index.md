---
title: "RISC-V 寻址模式"
subtitle: "PC 相对寻址与绝对寻址"
---

## 学习目标

* 对比 PC 相对寻址与绝对寻址。
* 给定带标签的汇编代码，能算出条件分支和无条件跳转的 PC 相对偏移。

继续往下之前，我们建议先复习 RISC-V 的控制流。

* [其中一节](#sec-rv-pc)讲的是：默认情况下，**程序计数器（PC）**每次加 4 字节，正好指向下一条顺序执行的指令。
* [另一节](#sec-branches-jumps)讲的是无条件跳转（jump，例如 `j Label`）与条件分支（branch，例如 `beq rs1 rs2 Label`）。


## 寻址模式

**寻址模式（addressing mode）**有多种——也就是说，使用指令中编码的操作数和/或地址的方式有多种。

我们在[加载（load）与存储（store）](#sec-data-transfer)里已经见过一种寻址模式了。这类指令用的是基址寻址或位移寻址：它把地址算成两部分之和，一部分是寄存器堆（register file）中某个寄存器（register）的值（`x0-31`），另一部分是指令中编码的一个立即数（immediate）常量。

RISC-V 用两种寻址模式来计算*指令*地址、从而更新 PC：

* **PC 相对寻址（PC-relative addressing）**：把 PC 加上一个有符号常量偏移来算地址，例如 `PC = PC + offset`
* **绝对寻址（absolute addressing）**：从寄存器算出地址，例如 `PC = R[rs1] + imm`。

### PC 相对寻址

几乎所有情况下，指令都用 **PC 相对寻址**来更新 PC。

* 算术指令、加载和存储：`offset` 是 $+4$
* 分支指令
* J-Type 指令（见[后面一节](#sec-j-type)）
* （实际上就是除 `jalr` 以外的所有指令）

为什么这么做？为了**位置无关代码（Position-Independent Code）**。整块代码被搬到别处，指令里的相对偏移也不会变！

:::{hint} 从标签到 PC 相对偏移

回忆一下，汇编里的无条件跳转和条件分支用的是标签（label），例如 `j Label` 和 `beq rs1 rs2 Label`。[标签](#sec-labels)不是指令，在机器码里**根本不算“存在”**。

所以，要生成机器指令，就得把标签翻译成可用于寻址的数值常量。所有用标签的分支和跳转指令，用的都是 **PC 相对寻址**。

要把分支和跳转指令翻译成机器码，我们必须算出 **PC 相对偏移（PC-relative offset）**，它就是一个数值常量。

:::

:::{note} 例子

```{code} bash
:linenos:
Loop:
    beq  x19 x10 End
    add  x18 x18 x10
    addi x19 x19  -1
    j    Loop
End:
    # 目标指令
```

看上面的汇编代码。在下面每种情形里，PC 相对偏移是多少？

1. `beq x19 x10 End`，若分支不跳转
1. `beq x19 x10 End`，若分支跳转
1. `j Loop`
:::

**1.** `beq x19 x10 End`，**若分支不跳转。**这时 PC 更新为下一条顺序指令。PC 相对偏移是 **$+4$**。

**2.** `beq x19 x10 End`，**若分支跳转。**这时 PC 更新为标着 `End` 标签的那条指令。看 @fig-offsets，它给上面那段汇编的每条指令都编了一个玩具式的地址。这里 `pc` 从 `beq`（地址 `0x0C`）更新到 `End` 那条指令（地址 `0x1C`）。差值是 `0x10`，也就是 **+16**。这相当于 `beq` _之后_的第 4 条指令。

:::{figure} images/offsets.png
:label: fig-offsets
:width: 80%
:align: center
:alt: "位于内存地址 0x0c 至 0x1c 的汇编代码：先是 Loop 标签处的 beq x19 x10 End，接着是 add 与 addi 指令、一条无条件的 j Loop 指令，以及目标指令前面的 End 标签；弧形箭头画出从 beq 到 End 的向前分支和从 j Loop 到 Loop 的向后跳转。"

用跳转操作示意的代码示例。
:::

**3.** `j Loop`。这时 PC 更新为标着 `Loop` 标签的那条指令（这里就是 `beq`）。仍然看 @fig-offsets，`pc` 从 `j`（地址 `0x18`）更新到 `Loop` 那条指令（地址 `0x0C`）。差值是 **$-12$**。这相当于 `j` _之前_的 3 条指令。

(sec-absolute-addressing)=
### 绝对寻址

相比之下，**绝对寻址**直接给 PC 一个新地址去覆盖它。这种寻址模式是**位置相关（position-dependent）**的，代码一挪动就容易出问题（我们后面会看到）。

只有 `jalr`（一条 [I-Type 指令](#sec-jalr-itype)）用绝对寻址，它把 PC 设成 `PC = R[rs1] + imm`。这么做往往得先拼出一个 32 位的立即数，而这可以用我们这一章要讲的 [U-Type](#sec-u-type) 指令格式来做到。
