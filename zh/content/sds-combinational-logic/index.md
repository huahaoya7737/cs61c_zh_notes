---
title: "逻辑门"
---

(sec-logic-gates)=
## 学习目标

* 使用真值表（truth table）列举基本逻辑门（logic gate）和组合逻辑（combinational logic）电路的输入输出关系。
* 描述 N 输入逻辑门的功能（尤其是 3 输入 XOR 门）。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/KOXgVikIYi4
:width: 100%
:title: "[CS61C FA20] 第 16.1 讲 - 组合逻辑：真值表"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/vX8BhDk3qhc
:width: 100%
:title: "[CS61C FA20] 第 16.2 讲 - 组合逻辑：逻辑门"
:::

::::

要设计出能对二进制信号执行复杂运算的电路，我们必须先定义一类称为**逻辑门（logic gate）**的基本算子。逻辑门是很简单的电路（每一个只用到少量晶体管（transistor）），把它们连在一起，就能实现任意的组合逻辑函数。在 CS 61C 里，我们把逻辑门看作基本元件，它们是我们电路的基本积木。


最简单的逻辑门是**二元**或**一元**运算符：它们以一个/两个二进制变量为输入，输出一个二进制值。

::::::{note} AND 逻辑门

:::::{grid} 4

::::{grid-item}
:::{figure}
:alt: "代码清单：把布尔 AND 定义为 y 等于 a 与 b 的 AND，第二行用 C 的按位 AND 运算符对 a 和 b 表达同一个运算。"
```{code} bash
y = AND(a,b)
  = a & b
```
1. 函数定义
:::
::::

::::{grid-item}
:::{figure} #tab-and
:width: 70%
:alt: "两输入 AND 的真值表，列出输入 a 与 b 的所有组合以及输出 y，转载自组合逻辑参考卡片。"
2. 真值表
:::
::::

::::{grid-item}
:::{figure} images/and-gate-mnemonic.png
:width: 70%
:alt: "画成 AND 里字母 D 形状的 AND 门卡通符号，用作把门的外形与 AND 这个词联系起来的记忆法。"
3. 图形表示[^mnemonic]

[^mnemonic]: 记忆法：AND 门的形状像 AN**D** 里的字母“D”。
:::
::::

::::{grid-item}
:::{figure} images/and-transistor.png
:width: 70%
:alt: "两输入 AND 门的 CMOS 晶体管级电路图，画出实现 AND 真值函数的互补上拉网络与下拉网络。"
4. 晶体管电路
:::
::::

:::::

四种不同的表示：

1. 函数定义 `y = AND(a, b)`。第二行用的是 C 的按位运算 `&`。
1. `y = AND(a, b)` 的真值表。每一行列举一种输入组合以及对应的输出值。
1. AND 的逻辑门符号，在数字电路图里用作图形表示。
1. AND 逻辑门的 CMOS 晶体管电路。[^and-cmos]

[^and-cmos]: 本课程不要求掌握，感兴趣的同学可以[进一步阅读](https://electronics.stackexchange.com/a/226028)关于 AND 的内容。

::::::

(sec-common-logic-gates)=
## 常见逻辑门

下面是一些常见的逻辑门，其中不少你已经作为 [C 按位运算](#sec-c-bitwise-ops)见过了。对每一个门，我们给出它的名字、图形表示，以及定义它功能的真值表。

<!-- begin grid -->
:::::::{grid} 3

::::::{card}
:header: AND
:::::{tab-set}
::::{tab-item} 门符号
:::{figure} images/and-gate.png
:label: fig-and-gate
:width: 100%
:alt: "两输入 AND 门符号：左边是竖直的输入边，接输入 a 和 b，右边圆弧形输出边接输出 y。"
:::
::::
::::{tab-item} 真值表
:::{figure} #tab-and
:alt: "两输入 AND 的真值表，对 a 与 b 的每种二进制组合给出一行以及相应的输出 y。"
:::
::::
:::::
::::::

::::::{card}
:header: OR
:::::{tab-set}
::::{tab-item} 门符号
:::{figure} images/or-gate.png
:label: fig-or-gate
:width: 100%
:alt: "两输入 OR 门符号：输入端是弧形边，接输入 a 和 b，输出端是尖形边，接输出 y。"
:::
::::
::::{tab-item} 真值表
:::{figure} #tab-or
:alt: "两输入 OR 的真值表，对 a 与 b 的每种二进制组合给出一行以及相应的输出 y。"
:::
::::
:::::
::::::

::::::{card}
:header: NOT
:::::{tab-set}
::::{tab-item} 门符号
:::{figure} images/not-gate.png
:label: fig-not-gate
:width: 100%
:alt: "NOT 门符号：一个指向右的三角形，尖端带取反气泡，输入为 a，输出为 y。"
:::
::::
::::{tab-item} 真值表
:::{figure} #tab-not
:alt: "一元 NOT 的真值表，给出输入 a 以及两个逻辑电平下取反后的输出 y。"
:::
::::
:::::
::::::

::::::{card}
:header: NAND
:::::{tab-set}
::::{tab-item} 门符号
:::{figure} images/nand-gate.png
:label: fig-nand-gate
:width: 100%
:alt: "两输入 NAND 门符号：AND 的形状，输出侧带取反气泡，输入为 a 和 b，输出为 y。"
:::
::::
::::{tab-item} 真值表
:::{table}
:label: tab-nand
:align: center

| a | b | y |
| :--: | :--- | :--- |
| 0 | 0 | 1 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

:::
::::
:::::
::::::

::::::{card}
:header: NOR
:::::{tab-set}
::::{tab-item} 门符号
:::{figure} images/nor-gate.png
:label: fig-nor-gate
:width: 100%
:alt: "两输入 NOR 门符号：OR 的形状，输出侧带取反气泡，输入为 a 和 b，输出为 y。"
:::
::::
::::{tab-item} 真值表
:::{table}
:label: tab-nor
:align: center

| a | b | y |
| :--: | :--- | :--- |
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 0 |

:::
::::
:::::
::::::

::::::{card}
:header: XOR
:::::{tab-set}
::::{tab-item} 门符号
:::{figure} images/xor-gate.png
:label: fig-xor-gate
:width: 100%
:alt: "两输入 XOR 门符号：OR 的外框，输入端多一条弧线，输入为 a 和 b，输出为 y。"
:::
::::
::::{tab-item} 真值表
:::{figure} #tab-xor
:alt: "两输入 XOR 的真值表，对 a 与 b 的每种二进制组合给出一行以及相应的输出 y。"
:::
::::
:::::
::::::

:::::::
<!-- end grid -->

:::{warning} 检查真值表

点击上面的标签页，查看每个门的图形表示和它的**真值表**。

对每一种由 1 和 0 组成的输入组合，都存在唯一一个输出组合。真值表枚举的就是这种输入/输出关系。下面这些 2 输入逻辑门，每个都有四行。
:::

说明：

* [AND](#fig-and-gate)、[OR](#fig-or-gate)、[NOT](#fig-not-gate) 和 [XOR](#fig-xor-gate) 与你先前学过的 C 按位运算是一致的。
  * NOT 门通常称为**反相器（inverter）**。注意那个“气泡”（小圆圈）。
* [NAND](#fig-nand-gate) 是“NOT”AND。注意它输出端的气泡。
* [NOR](#fig-nor-gate) 是“NOT”OR。同样，注意那个气泡。

(sec-subset-gates)=
:::{hint} 把逻辑门组合起来搭建电路

一般来说，上面展示的整套逻辑门并不是必需的。
其中某些子集就足够了，不过为了简便，实际通常采用更大的子集。

任何组合逻辑函数都可以用下面这些来实现：

* 只用 AND 和 NOT
* 只用 OR 和 NOT
* 只用 NAND 门（NAND 被称为**通用门（universal gate）**）
* 只用 NOR 门（同样，它也是通用门）
* **AND、OR 和 NOT** 特别有用；等我们在[后面的小节](#sec-boolean-algebra)里讨论布尔代数（boolean algebra）时，就会看到为什么。
:::

## N 输入逻辑门

除了 NOT（一元运算符）之外，上面展示的都是这些常见门的 2 输入版本。这些门也存在输入多于两个的版本。出于性能考虑，逻辑门的输入数目通常被限制在最多四个左右。

:::{figure} images/and-gate-n.png
:label: fig-and-gate-n
:width: 30%
:alt: "四输入 AND 门符号：左侧自上而下叠放输入 a、b、c、d，右侧弧形边上引出单个输出 y。"

4 输入 AND 门。当且仅当 `a`、`b`、`c`、`d` 全为 `1` 时，输出 `y` 才为 `1`。
:::

这些输入多于两个的门，功能通常一目了然，可以通过反复组合等价的 2 输入门来确定。例如 `AND(a, b, c, d) = AND(a, AND(b, AND(c, d))) = AND(AND(a, b), AND(c, d))`，等等。也有一些例外，比如异或门；我们来做几个快速检查，试试你的推理。

```{tip} N 输入 [NAND](#fig-nand-gate) 是什么？
:class: dropdown

N 输入 NAND 就是对（N 输入 AND）取 NOT。
```

```{tip} N 输入 [NOR](#fig-nor-gate) 是什么？
:class: dropdown

N 输入 NOR 就是对（N 输入 OR）取 NOT。
```

(sec-n-xor)=
```{hint} [重要] N 输入 [XOR](#fig-xor-gate) 是什么？

当所有输入中 1 的个数为**奇数**时，N 输入 XOR 的输出为 1。

考虑 3 输入 XOR 门，其中 `y = XOR(a, b, c) = XOR(a, XOR(b, c))`，等等。用真值表来验证：

:::{table} 3 输入 XOR 门。
:label: tab-xor-three

| a | b | c | y |
| :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 1 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 0 |
| 1 | 1 | 1 | 1 |
:::
```

## 设计组合逻辑电路

简单的逻辑门可以连接起来，搭建出有用的电路。事实上，任何组合逻辑块都可以只用 AND、OR 和 NOT 逻辑门实现。

不过，要弄明白一个电路究竟在做什么，光有它的电路图还不够：我们还需要对它的操作有一段简明的描述。
