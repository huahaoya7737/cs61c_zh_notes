---
title: "3.6 小结"
---

## 最后总结$\dots$


IEEE 754 标准用三个字段来定义浮点数的二进制表示。

:::{figure} #fig-float
:alt: "32 位 IEEE 754 单精度布局的重印：符号位、阶码字段和小数位，按从最高有效位到最低有效位的顺序排列，与浮点数表示一节中的一致。"
单精度（32 位）浮点数表示（@fig-float 的重印，来自[本小节](#sec-fp)）。最左边的位是最高有效位，最右边的位是最低有效位。
:::

* *符号位（sign）*决定数的正负（正数为 $0 $，负数为 $1 $）。
* *阶码（exponent）*用带偏置的记法。对单精度浮点数，偏置值是 $127$，它来自 $(2^{(8−1)} −1)$。对双精度浮点数，偏置值是 $1023$。
  * 阶码为 `00000000` 时，如果尾数为零则代表*零*，如果尾数非零则代表*非规格化数*。
  * 阶码为 `11111111` 时，如果尾数非零则代表 *NaN*，如果尾数为零则代表*无穷大*。
* *尾数（significand）*用来存放**小数**而不是整数，指的是规格化时前导“`1`”右边的那几位。例如某个数的尾数（mantissa）是 `1.010011`，那么它的尾数（significand）就是 `010011`。


* 对[规格化浮点数](#sec-normalized)：

$$\text{Value} = (−1)^{\text{Sign}} × 2^{\text{Exp}-\text{Bias}} × 1.\text{Significand}_2$$

* 对[非规格化浮点数](#sec-denorms)，包括[零](#sec-zero)：

$$\text{Value} = (−1)^{\text{Sign}} × 2^{\text{Exp}-\text{Bias}+1} × 0.\text{Significand}_2$$

在二进制浮点数与十进制浮点数之间转换时，我们必须记住阶码是带偏置的。

:::{figure} #tab-float-exp-fields
:alt: "重印的那张表，汇总了 IEEE 754 单精度中规格化、非规格化、无穷大与 NaN 各情形的阶码编码，来自浮点特殊数值一节。"
IEEE 754 单精度的阶码字段取值从 $0$ 到 $255$（重印自[本小节](#sec-special-floats)的 @tab-float-exp-fields）。
:::

## 教材阅读

P&H 3.5, 3.9

## 补充参考资料

* [IEEE 754 转换器](../../tools/ieee754-converter.md)

## 练习题
检验一下你掌握得怎么样！

### 概念复习

:::{exercise}
:label: fp-01
**判断题**：浮点数的核心思想，就是利用“小数点（radix point）可以随便挪”这一能力，尽可能精确地表示很大范围内的实数。
:::

:::{solution} fp-01
:label: fp-01-sol
:class: dropdown

**对。**浮点数：

* 支持很宽范围的数值（既能很小，也能很大）
* 帮助程序员应对实数运算中的误差，因为浮点数可以表示 $+\infty$、$-\infty$、$\text{NaN}$（Not a Number）
* 保持高精度。回忆一下，精度是计算机字中用来表示一个值的位数。
IEEE 754 把大部分位分配给尾数，使得可以用若干个 2 的负幂次组合起来表示小数。

<!--参见：[第 2 讲 幻灯片 13](https://docs.google.com/presentation/d/1dmCk2fZz-P8VedzAXnVmJiYPKszVka5NKmTuLJ6hqZc/edit?slide=id.g2af3b38b3e2_1_154#slide=id.g2af3b38b3e2_1_154)-->
:::

:::{exercise}
:label: fp-02
**判断题**：在位数相同的情况下，浮点数与补码（two's complement）能表示的总数量相同（无论实数、整数还是别的）。
:::

:::{solution} fp-02
:label: fp-02-sol
:class: dropdown

**错。**浮点数还要表示无穷大和 NaN，所以它能表示的数总量比补码少——
补码里每一种位组合都唯一映射到一个整数值。
:::


:::{exercise}
:label: fp-03
**判断题**：随着数的绝对值增大，浮点数之间的距离也会增大。
:::

:::{solution} fp-03
:label: fp-03-sol
:class: dropdown

**对。**这种不均匀的间距来自浮点数的阶码表示。尾数的位数是固定的。在 IEEE 的 $32$-bit 存储中，尾数占 $23 $ 位，这意味着最低有效位（LSB）代表 $2^{−23}$ 再乘上 2 的阶码次方。例如，如果阶码为零（考虑过偏移之后），相邻两个浮点数之差就是 $2^{−23}$。如果阶码为 $8 $，相邻两个浮点数之差就是 $2^{−15}$，因为尾数被乘上了 $2 ^{8}$。有限的精度使二进制浮点数不连续；它们之间是存在空隙的。

:::

:::{exercise}
:label: fp-04
**判断题**：浮点加法满足结合律。
:::

:::{solution} fp-04
:label: fp-04-sol
:class: dropdown
**错。**因为存在舍入误差，你能找到这样的大数和小数：`(Small + Big) + Big != Small + (Big + Big)`

浮点数只能给出近似结果，因为它的尾数只有 23 位。
:::

:::{exercise}
:label: fp-05
为什么在二进制下，规格化的科学记数法总是以 1 开头？
:::

:::{solution} fp-05
:label: fp-05-sol
:class: dropdown
科学记数法要求小数点之前有一位非零数字；而在二进制里唯一的非零数字就是 1，
所以规格化后的值总是以 1 开头。
:::
