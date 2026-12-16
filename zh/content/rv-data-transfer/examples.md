---
title: "小例子"
---

## 学习目标

* 练习加载与存储。
* 把 C 代码中的数组访问翻译成汇编指令（见长例子）。

本页没有视频。建议你把 [RISC-V 绿卡](#sec-green-card)的[内存部分](#tab-rv32i-memory)调出来对照。

## 例 1

考虑下面这段汇编代码：

(code-data-ex1)=
```
li x11 0x93F5 
sw x11 0(x5)
lb x12 1(x5)
```

假设内存布局的初始状态如 @fig-rv-example-x12 所示。执行完这几条指令后，`x12` 里是什么？

:::{figure} images/examplex12.png
:label: fig-rv-example-x12
:width: 100%
:alt: "初始状态：寄存器 x5、x11、x12 分别存着 0x100、0xABCDEFAB、0xCDEFABCD，旁边是一张从 0x100 到 0x10C 的小端内存表，列出了各地址的字节值。"

[例 1](#code-data-ex1) 的初始内存布局。
:::

_提示_：参见讲 [伪指令](#sec-pseudoinstructions)（比如 `li`）的那一节。

:::{note} 显示答案
:class: dropdown

`R[x12]` 是 `0xFFFF FF93`。

:::

::::{note} 解释 `li x11 0x93F5`
:class: dropdown

加载立即数（`li rd imm`）就是 `addi rd x0 0x93F5`。所以这条伪指令映射到 `addi x11 x0 0x93F5`，也就是把 `R[x11]`（寄存器 `x11` 的值）设为这些位：`0x000093F5`。

:::{figure} images/examplex12-sol1.png
:label: fig-rv-example-x12-sol1
:width: 100%
:alt: "加载立即数之后：x11 更新为 0x000093F5，x5 和 x12 未变，内存仍显示原来的字节表。"

[例 1](#code-data-ex1) 的解答（1/3）。
:::

::::

::::{note} 解释 `sw x11 0(x5)`
:class: dropdown

把内存地址算成基址寄存器加偏移量，即 `R[x5] + 0` = `0x100 + 0` = `0x100`。把 `R[x11]`（`x11` 的值）存储到内存地址 `0x100` 处。在这个（假定的）小端架构上，`0xF5` 被存到最低的那个字节 `0x100`。

:::{figure} images/examplex12-sol2.png
:label: fig-rv-example-x12-sol2
:width: 100%
:alt: "存储字之后：地址 0x100 处的字按小端为 0x000093F5，用绿色高亮，与更新后的 x11 值一致，内存其他地址未变。"

[例 1](#code-data-ex1) 的解答（2/3）。
:::

::::

::::{note} 解释 `lb x12 1(x5)`
:class: dropdown

把内存地址算成基址寄存器加偏移量，即 `R[x5] + 1` = `0x100 + 1` = `0x101`。从内存地址 `0x101` 处加载字节 `0x93`，放进寄存器 `x12` 的最低字节。

`lb` 意味着我们必须做符号扩展。0x93 的最高位是 1，所以高 24 位填 `1`：

```
0x93 = 0b1001 0011
--> 0b1…1 1001 0011
--> 0xFFFF FF93
```

:::{figure} images/examplex12-sol3.png
:label: fig-rv-example-x12-sol3
:width: 100%
:alt: "加载字节之后：从 0x100 偏移加一处的字节 0x93 被高亮，x12 里是符号扩展后的新值 0xFFFFFF93，x5 和 x11 保持原值。"

[例 1](#code-data-ex1) 的解答（3/3）。
:::

**解答**：`R[x11]`（`x11` 里的值）是 `0xFFFFFF93`。
::::

### 例 2

假设 `x` 和 `y` 是两个 `int *` 指针，它们的值分别在寄存器 `x3` 和 `x5` 里。

语句 `*x = *y;` 该怎么翻译成汇编？

考虑下面这些指令：

1. add x3 x5 zero
2. add x5 x3 zero
3. lw x3 0(x5)
4. lw x5 0(x3)
5. lw x8 0(x5)
6. sw x8 0(x3)
7. lw x5 0(x8)
8. sw x3 0(x8)

再考虑下面这些选项：

* A. 1
* B. 2
* C. 3
* D. 4
* E. 5 → 6
* F. 6 -> 5
* G. 7 → 8
* H. 其他

:::{note} 答案（这里先空着）

这个解答我们暂时留给你自己！
:::