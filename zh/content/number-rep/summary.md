---
title: "1.4 小结"
---

## 总结一下$\dots$

* 在计算机里，我们把“东西”表示成特定的位模式：
  * 用 $N$ 位，最多只能表示 $2^N$ 个东西。
* 今天我们讨论了五种不同的整数编码：
  * 无符号整数
  * 有符号整数：
    * 原码
    * 反码
    * 补码
  * 偏置编码
* 计算机体系结构设计师做设计决策，都是为了让硬件变简单
  * 无符号数和补码是 C 标准。一定要学会它们！！
* 整数溢出：算术运算的结果超出了整数可表示的范围。
  * 数有无穷多位，而计算机只有有限精度。这会带来算术错误。后面再细说！

更高一层的收获：我们做设计决策，是为了让**硬件简单**。我们把**原码**和**反码**扔掉了，因为硬件会很难做。但这里有个秘密：**无符号数和补码数**上的算术用的是同一套硬件。唯一的区别在于你怎么判断溢出。

<!--For you to consider:
How could we represent -12.75?-->

## 教材阅读

P&H: 2.4

## 补充参考

[Dan Garcia 的二进制幻灯片，2021 年春](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/garcia_binary_slides.pdf)

Ketrina（Yim）Thompson 绘制的精彩插图：[CS Illustrated](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2009/EECS-2009-79.html) 数制表示讲义

* [比较各种二进制整数表示](https://csillustrated.berkeley.edu/PDFs/handouts/integer-representations-1-handout.pdf)
* [取负与零](https://csillustrated.berkeley.edu/PDFs/handouts/integer-representations-2-comparing-handout.pdf)
* [递增与单调性](https://csillustrated.berkeley.edu/PDFs/handouts/integer-representations-3-comparing-handout.pdf)
* [扣人心弦的结论！](https://csillustrated.berkeley.edu/PDFs/handouts/integer-representations-4-comparing-handout.pdf)

## 练习
检验一下你掌握得怎么样！

### 概念复习

:::{exercise}
:label: num-01
1. 什么是位（bit）？一个字节（byte）里有多少位？半字节（nibble）呢？
:::

:::{solution} num-01
:label: num-01-sol
:class: dropdown

位是数字信息的最小单位，取值只能是 0 或 1。一个半字节有 4 位，一个字节有 8 位。

<!--See: [Lecture 2 Slide 13](https://docs.google.com/presentation/d/1dmCk2fZz-P8VedzAXnVmJiYPKszVka5NKmTuLJ6hqZc/edit?slide=id.g2af3b38b3e2_1_154#slide=id.g2af3b38b3e2_1_154)-->
:::

:::{exercise}
:label: num-02
2. 什么是溢出（overflow）？
:::

:::{solution} num-02
:label: num-02-sol
:class: dropdown

当算术运算的结果超出了给定数目的位所能表示的范围时，就是溢出。

<!--See: [Lecture 2 Slide 26](https://docs.google.com/presentation/d/1dmCk2fZz-P8VedzAXnVmJiYPKszVka5NKmTuLJ6hqZc/edit?slide=id.g2af3b38b3e2_1_186#slide=id.g2af3b38b3e2_1_186)-->
:::

:::{exercise}
:label: num-03
3. $n$ 位的无符号、原码、反码、补码和偏置表示，各自能表示的数范围是什么？
:::

:::{solution} num-03
:label: num-03-sol
:class: dropdown

* **无符号**：$[0, 2^n-1]$
* **原码**：$[-(2^{n-1} - 1), 2^{n-1} - 1]$
* **反码**：$[-(2^{n-1} - 1), 2^{n-1} - 1]$
* **补码**：$[-2^{n-1}, 2^{n-1} - 1]$
* **偏置**：$[0-$bias$, 2^n-1-$bias$]$

<!--See:  [Lecture 2](https://docs.google.com/presentation/d/1dmCk2fZz-P8VedzAXnVmJiYPKszVka5NKmTuLJ6hqZc/edit?slide=id.g32e4dda2ba9_0_123#slide=id.g32e4dda2ba9_0_123)-->
:::

:::{exercise}
:label: num-04
4. 这些表示各有几种方式来表示零：$n$ 位的无符号、原码、反码、补码和偏置表示？
:::

:::{solution} num-04
:label: num-04-sol
:class: dropdown
* **无符号**：1 种
* **原码**：2 种
* **反码**：2 种
* **补码**：1 种
* **偏置**：1 种或 0 种（取决于偏置值）

<!--See: [Lecture 2](https://docs.google.com/presentation/d/1dmCk2fZz-P8VedzAXnVmJiYPKszVka5NKmTuLJ6hqZc/edit?slide=id.g32e4dda2ba9_0_123#slide=id.g32e4dda2ba9_0_123)-->
:::

### 短练习

:::{exercise}
:label: num-05
1. **判断对错**：同一串位在不同上下文中可能表示不同的东西。
:::

:::{solution} num-05
:label: num-05-sol
:class: dropdown
**对。** 一模一样的位，可以有许多种不同的解释！这些位可以表示无符号数、有符号数，甚至（我们后面会讲到）一个程序。这完全取决于大家约定好的解释方式。
:::

:::{exercise}
:label: num-06
2. **判断对错**：如果把一个 $N$ 位补码数当成无符号数来解释，负数会比正数小。
:::

:::{solution} num-06
:label: num-06-sol
:class: dropdown
**错。** 在补码里，负数的最高有效位（MSB）总是 1。这意味着补码里的**每一个**负数，一旦转成无符号数，都会比正数大。
:::

:::{exercise}
:label: num-07
3. **判断对错**：用我们前面讲的这些数制表示（无符号、偏置和补码），可以表示分数和小数。
:::

:::{solution} num-07
:label: num-07-sol
:class: dropdown
**错。** 我们目前的这些表示形式有一个重大局限：只能表示整数，也只能对整数做算术。要想成功表示分数，以及超出我们当前边界的极大数，我们需要另一种表示形式。
:::

:::{exercise}
:label: num-08
4. 一个无符号的、$n$ 位的四进制数，能表示多少个数？

    **A.** 1

    **B.** $2^n - 1$

    **C.** $4^n$

    **D.** $4^{n-1}$

    **E.** $4^n - 1$
:::

:::{solution} num-08
:label: num-08-sol
:class: dropdown
**C.**
:::

:::{exercise}
:label: num-09
5. 要把十进制数 116 用二进制表示，需要多少位？
:::

:::{solution} num-09
:label: num-09-sol
:class: dropdown
**7 位**。$(116)_{10} =$ `0b111 0100`，或者用 $log{_2}{116} \approx 6.85$，向上取整到 7 位。
:::
