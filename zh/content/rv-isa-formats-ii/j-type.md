---
title: "J-Type"
subtitle: "TODO。这些笔记尚未写完；请看 2026 年春季课程的讲解"
---

(sec-j-type)=
## 学习目标

* 在 J-Type 汇编指令与机器指令之间互相翻译。
* 分辨各种无条件跳转指令与伪指令（`j`、`jr`、`jal`、`jalr`、`ret`）各自适用的场景。
* 会用 J-Type 指令实现条件分支。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/hkVUmw460Kw
:width: 100%
:title: "[CS61C FA20] 第 12.3 讲 - RISC-V 指令格式 II：J 格式"
:::

::::

## 跳转指令

:::{warning} 这部分笔记还没写，但内容仍在考查范围内。

这一小节请参考[2026 年春季课程的幻灯片](https://docs.google.com/presentation/d/18YSyN37XjHEjfkWigPHJWXNJB17AsSiAKW8f9XebE-8/edit?usp=sharing)里“跳转指令”那一节。

另外，请参看 [I-Type](#sec-jalr-itype) 里讲的 `jalr`。
:::

本页剩下的部分讲的是在考查范围内、但课上没有讲的内容。

## 条件分支跳到远处

条件分支通常用来实现 if-else 语句、for/while 循环。一般来说，这些控制结构都_相当小_（不到 50 行 C 代码），所以用 **B-Type 指令**就够了。但前面也看到，B-Type 指令的范围有限：只能跳到距当前指令（PC）$\pm 2^{10}$ 条指令之内。

要跳得更远，我们可以把 **J-Type 无条件跳转**和 B-Type 指令搭配起来用。

:::{note} `beq x10 x10 far`

要跳到很远的地方，比如 `beq x10 x10 far`，我们可以等价地多写一条指令来表示：

```{code} bash
    bne  x10 x0 next
    j far
next:
    # 下一条指令
```
:::

当然，J-Type 指令的范围也是有限的：只能跳到距当前指令（PC）$\pm 2^{18}$ 条指令之内。

如果想跳到**任意**地址，RISC-V 选择用[绝对寻址](#sec-absolute-addressing)加 `jalr` 来跳。正如[前面一节](#sec-jalr-itype)所讲的，`jalr` 是一条 I-Type 指令，它把 PC 设成 `PC = R[rs1] + imm`，其中 `imm` 指定一个 12 位的立即数 `imm`。

* 用绝对寻址来调用函数时，不写 `jal ra Label`[^simultaneous]，而是写成：

    ```{code} bash
    lui  ra <hi20bits*>
    jalr ra ra <lo12bits>
    ```

[^simultaneous]: `jalr` 指令会在同一个时钟周期里把跳转地址写进 PC，同时把当前的 `PC + 4` 存进 `ra`（效果上就是“同时”）

* 用绝对寻址跳出循环时，不写 `j Label`（例如 `jal x0 Label`），而是写成：

    ```{code} bash
    auipc ra <hi20bits*>
    jalr  x0 ra <lo12bits>
    ```

参见 [U-Type 指令](#sec-u-type) `lui` 与 `auipc` 的讨论。跟展开 [`li` 伪指令](#sec-li-lui)时一样，`jalr` 会对立即数做符号扩展。所以如果 `lo12bits` 的符号位是 1，就把 `hi20bits` 加 1。

<!--

## 图示



:::{figure} images/jal-isa.png
:label: fig-jal-isa
:width: 100%
:alt: "J-Type 的 jal 指令格式：语法是 jal rd Label，第 31 至 12 位存放被打乱的 20 位立即数，第 11 至 7 位的 rd 存放目标寄存器，第 6 至 0 位的 opcode 为 0b1101111；文字说明这是 21 位有符号 PC 相对字节偏移、最低位隐含为 0，并且目标寄存器 rd 会被写入 PC 加四。"

jal 指令格式。
:::

|   |   | opcode |   |
| :-- | -- | -- | --: |
| `imm[20\|10:1\|11\|19:12]` | `rd` | `1101111` | `jal` |

---
title: "关于机器程序的一点说明"
subtitle: TODO
---

## 学习目标

* TODO
* TODO


TODO：无条件分支的“定义”——等我们讲指令格式时再补上

你也许会想，能不能干脆用条件分支来做无条件分支，比如 beq x0, x0, label。那样当然总会跳转，但有个问题：分支的范围更短。因为 RISC-V 用 32 位指令，我们得把指令类型、被比较的寄存器，以及标签（一个立即数值）都塞进这 32 位里。专门的跳转指令不需要指定要比较的寄存器，所以它的立即数值可以更大，能跳到程序中更远的地方。

-->
