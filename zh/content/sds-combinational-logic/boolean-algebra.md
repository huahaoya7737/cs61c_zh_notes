---
title: "布尔代数"
subtitle: 作者：John Wawrzynek，Lisa Yan 修订
---

(sec-boolean-algebra)=
## 学习目标

* 在布尔代数中识别 AND、OR 和 NOT 运算。
* 使用布尔代数的定律化简布尔代数表达式。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/W_WJXNfXBJU
:width: 100%
:title: "[CS61C FA20] 第 16.3 讲 - 组合逻辑：布尔代数"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/8ORLlBY2E7Q
:width: 100%
:title: "[CS61C FA20] 第 16.4 讲 - 组合逻辑：布尔代数的定律"
:::

::::

在[上一节](#sec-logic-gates)里，我们讲了如何由给定电路生成真值表（只要对输入组合逐一求值即可）。关键问题在于：怎么_反过来_做？怎么由真值表推导出逻辑门电路？

:::{hint} 由 AND、OR、NOT 门组成的电路与布尔代数方程之间存在一一对应的关系。

**布尔代数（boolean algebra）**的基本运算（即基本函数）同样是 AND、OR 和 NOT——定义它们的正是我们在[逻辑门一节](#sec-common-logic-gates)里看到的那些真值表。布尔代数是一套带有定理与方程的数学系统（即一种代数）。正因为有布尔代数，我们才能用数学为硬件设计、化简以及其他相关工作提供理论。
:::

:::{note} 历史：George Boole 与 Claude Shannon
:class: dropdown

19 世纪，数学家 George Boole（1815-1864）发展出一套涉及逻辑的数学系统（代数），后来它被称为**布尔代数**。他的变量取值为 TRUE 和 FALSE。再后来，Claude Shannon（信息论之父，1916–2001）在他的硕士论文里讨论了如何把布尔代数映射到数字电路。
:::

## 布尔代数运算

:::{table} 布尔代数的基本运算：AND、OR 和 NOT。真值表见[逻辑门一节](#sec-common-logic-gates)。
:label: tab-boolean-operations

| 运算 | 布尔代数记法 | 说明 |
| :-- | :--: | :-- |
| AND(a, b) | $a \cdot b$, $ab$ | 基本运算。$\cdot$ 常被省略，如第二种记法。 |
| OR(a, b) | $a + b$ | 基本运算。 |
| NOT(a) | $\overline{a}$ | 基本运算。 |
:::

:::{warning} 布尔代数里既没有乘法也没有加法！

在布尔代数中，运算 $\cdot$ 和 $+$ **既不表示整数乘法，也不表示整数加法**！这两个运算符分别表示对**布尔**变量 $a$ 和 $b$ 做 AND 和 OR。
:::

我们也可以为 NAND、NOR 和 XOR 定义运算（不过它们不算基本运算）。

:::{table} 布尔代数的 NAND、NOR、XOR 运算。
:label: tab-boolean-operations-advanced

| 运算 | 布尔代数记法 | 说明 |
| :-- | :--: | :-- |
| NAND(a, b) | $\overline{a \cdot b}$ </br>$\overline{ab}$ | “NOT AND” |
| NOR(a, b) | $\overline{a + b}$ | “NOT OR” |
| XOR(a, b) | $a \oplus b$ | 不是基本运算，但足够常见，<br/>因而有自己的符号。[^xor-bool] |

[^xor-bool]: $a \oplus b = (a + b)\overline{ab} = a\overline{b}+\overline{a}b$
:::



## 为什么要用布尔代数

布尔代数对电路设计的价值，来自布尔表达式可以用数学手段来操作这一事实。一般来说，操作方程比直接操作电路要_容易得多_。


1. **化简电路。** 布尔代数表达式可以被化简。这种化简会直接带来电路的化简。用更少的门意味着用更少的晶体管——更便宜，也更省电！

2. **验证电路。** 布尔代数的另一个用途是电路验证。给定一个电路和一个布尔方程，我们可以问：“这两种不同的表示是否表示同一个函数？”第一步是根据电路推导出一个新的布尔表达式。然后通过代数变换，我们可以不断操作这些表达式，直到它们吻合，从而“证明”两者是等价的。

(sec-or-simplify-setup)=
### 示例

我们可以用布尔代数来验证下面这个化简。[第一个电路](#fig-equivalent-circuit)（$y = ab + a + c$）用了三个门，它与[第二个电路](#fig-equivalent-circuit-or)（$y = a + c$）**等价**，而后者只用了一个 OR 门。这一做法我们会在[本节末尾](#sec-or-simplify-proof)描述。

:::::{grid} 2

::::{grid-item}
:::{figure} images/equivalent-circuit.png
:label: fig-equivalent-circuit
:width: 100%
:alt: "先把 a 与 b 相 AND，再与 a 相 OR，然后再与 c 相 OR 得到输出 y 的级联电路；化简后等价于 y 等于 a 或 c。"

第一个电路：$y = ab + a + c$。
:::
::::

::::{grid-item}
:::{figure} images/equivalent-circuit-or.png
:label: fig-equivalent-circuit-or
:width: 100%
:alt: "等价的单个两输入 OR 门，输入为 a 和 c，输出为 y。"

第二个等价电路：$y = a + c$。
:::
::::

:::::

 我们后面还会回到这个例子。

## 布尔代数的定律

伴随布尔代数而来的，是一组适用于布尔表达式的定律。它们都是些简单的、已知成立的代数等式。我们可以借助这些定律的反复应用，来变换别的布尔表达式。

@tab-boolean-laws 列出了常见布尔定律中最重要的那些。

:::{table} 布尔代数的定律。
:label: tab-boolean-laws

| AND 形式 | OR 形式 | |
| :---: | :---: | :--- |
| $x \cdot y = y \cdot x$ | $x + y = y + x$ | 交换律 |
| $(xy)z = x(yz)$ | $(x + y) + z = x + (y + z)$ | 结合律 |
| $x \cdot 1 = x$ | $x + 0 = x$ | 同一律 |
| $x \cdot 0 = 0$ | $x + 1 = 1$ | 0 与 1 的定律 |
| $xy + x = x$ | $(x + y)x = x$ | 合并定理 |
| $x(y + z) = xy + xz$ | $x + yz = (x + y)(x + z)$ | 分配律 |
| $x \cdot x = x$ | $x + x = x$ | 幂等律 |
| $x \cdot \overline{x} = 0$ | $x + \overline{x} = 1$ | 反演律（求补） |
| $\overline{xy} = \overline{x} + \overline{y}$ | $\overline{x + y} = \overline{x} \cdot \overline{y}$ | 德摩根定律 |

:::

有些定律与普通（非布尔）代数相似，但很多是布尔代数特有的，它们依赖于变量只取恰好**两个**真值：1（真）和 0（假）。

由于布尔代数的对称性，所有这些定律都有两个版本（上面那两列），其中一个称为另一个的对偶（dual）版本。实际而言，这意味着你只需要记住定律的一个版本，另一个版本可以自然地推导出来。

:::{hint} 用好参考卡片

要会把这些公式用于化简和验证电路，但不必背诵。参见 CS 61C 参考卡片！

:::

### 证明

分析下面这些证明，它们分成两类：

* 穷举证明，也就是做真值表（同样，真值表枚举的是所有可能输入值下的输入/输出关系），然后找出代表等式左边和/或右边的那些列。
* 用其他定律做代数变换。

::::::{note} 0 的定律、1 的定律
:class: dropdown
:::::{grid} 2
::::{grid-item}
:::{card}
:header: $x \cdot 0 = 0$
| $x$ | $x \cdot 0$ |
| :---: | :---: |
| 0 | 0 |
| 1 | 0 |
:::
::::
::::{grid-item}
:::{card}
:header: $x + 1 = 1$
| $x$ | $x + 1$ |
| :---: | :---: |
| 0 | 1 |
| 1 | 1 |
:::
::::
::::::
<!-- note -->

::::::{note} 分配律
:class: dropdown

:::{card}
:header: $x(y + z) = xy + xz$
即将补充……
:::

:::{card}
:header: $x + yz = (x + y)(x + z)$
```{math}
\begin{aligned}
    (x + y)(x + z) &= x \cdot x + xz + xy + yz && \text{Distributivity} \\
    &= x + xy + xz + yz && \text{Idempotence (AND)} \\
    &= x + x(y + z) + yz && \text{Distributivity (Prop. 1)} \\
    &= x + yz && \text{Uniting Theorem (AND)}
\end{aligned}
```
:::
::::::
<!-- note -->

::::::{note} 幂等律
:class: dropdown
:::::{grid} 2
::::{grid-item}
:::{card}
:header: $x \cdot x = x$
| $x$ | $x \cdot x$ |
| :---: | :---: |
| 0 | 0 |
| 1 | 1 |
:::
::::
::::{grid-item}
:::{card}
:header: $x + x = x$
| $x$ | $x + x$ |
| :---: | :---: |
| 0 | 0 |
| 1 | 1 |
:::
::::
::::::
<!-- note -->

::::::{note} 德摩根定律
:class: dropdown

宏观地说：把取反（也就是对偶）“分配”到 x、y 和运算符上。

:::::{grid} 2
::::{grid-item}
:::{card}
:header: $\overline{xy} = \overline{x} + \overline{y}$
| $x$ | $y$ | $xy$ | $\overline{xy}$ | $\overline{x}$ | $\overline{y}$ | $\overline{x} + \overline{y}$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 | 0 | 1 | 1 |
| 1 | 1 | 1 | 0 | 0 | 0 | 0 |
:::
::::
::::{grid-item}
:::{card}
:header: $\overline{x + y} = \overline{x} \cdot \overline{y}$
| $x$ | $y$ | $x + y$ | $\overline{x + y}$ | $\overline{x}$ | $\overline{y}$ | $\overline{x} \cdot \overline{y}$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| 0 | 1 | 1 | 0 | 1 | 0 | 0 |
| 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| 1 | 1 | 1 | 0 | 0 | 0 | 0 |
:::
::::
::::::
<!-- note -->

(sec-or-simplify-proof)=
### 示例（续）

我们回到[上面](#sec-or-simplify-setup)描述过的例子，证明[第一个电路](#fig-equivalent-circuit)与[第二个电路](#fig-equivalent-circuit-or)等价。

```{math}
\begin{aligned}
    y &= ab + a + c  && \text{Equation derived from original circuit} \\
      &= a(b + 1) + c && \text{Distributivity} \\
      &= a(1) + c     && \text{Law of 1's} \\
      &= a + c        && \text{Identity (AND)}
\end{aligned}
```
