---
title: "规范形式、组合逻辑设计"
subtitle: 作者：John Wawrzynek，Lisa Yan 修订
---

(sec-cl-practice)=
## 学习目标

* 练习在组合逻辑块的三种表示之间互相转换：真值表、布尔表达式和门电路图。
* 练习使用布尔代数的定律。
* 练习模块化设计：用更小的电路拼出复杂的电路。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/aZ6o8dDwgmM
:width: 100%
:title: "[CS61C FA20] 第 16.5 讲 - 组合逻辑：规范形式"
:::

::::

我们这一讲的目标是搭建组合逻辑块。这个思路可以用下面这张图概括：

:::{figure} images/cl-block-representation.png
:label: fig-cl-block-representation
:width: 60%
:alt: "由三个圆泡组成的图，描述组合逻辑的三种表示：真值表、布尔表达式和门电路图。三者之间用曲线箭头相连，表示它们之间可以互相转换。"

组合逻辑块的三种表示：真值表、布尔表达式和门电路图。我们可以在不同表示之间互相转换。
:::

@fig-cl-block-representation 画出了一个组合逻辑块可能有的三种表示。

* **真值表（truth table）**形式是唯一的——对每一个组合逻辑块，真值表只有一张。正因为它是唯一的，真值表就成了清晰定义一个组合逻辑块功能的好办法。
* 任何一个组合逻辑块都可以写出多条**布尔表达式（Boolean expression）**。布尔表达式适合做代数变形，尤其是化简。
* 任何一个组合逻辑块也都可以有多种**门级（gate level）**表示。门电路图给了我们把电路落到实处、变成真正晶体管电路的方案；图中每个门都可以换成一个小的晶体管电路，从而实现它对应的门级功能。

:::{warning} 真值表是唯一的
对一个给定的组合逻辑块，真值表只有一张。相比之下，同一个组合逻辑块可以有多条布尔表达式，也可以有多张电路图。
:::

这一节讲的是如何在组合逻辑块的不同表示之间转换。本节最后会讲如何用小模块_组合_出电路。

(sec-majority-circuit)=
### 示例：多数电路

考虑下面这个方程。它描述的是一个**三输入多数电路（three-input majority circuit）**，因为输出 y 取的值与输入值中的多数一致。

```{math}
:label: eq-majority-circuit
:enumerated: true
y = ab + bc + ac
```

方程 @eq-majority-circuit 有对应的真值表

:::{table}
:label: tab-majority-circuit

| a | b | c | y |
| :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 0 |
| 1 | 0 | 1 | 1 |
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 1 |
:::

也有对应的门电路

:::{figure} images/majority-circuit.png
:label: fig-majority-circuit
:width: 60%
:alt: "三个两输入 AND 门分别作用在 a、b、c 的两两组合上，三路输出送进一个三输入 OR 门得到 y，实现多数函数；图上还标注了导线相交的连接点。"

对应 $y = ab + bc + ac$ 的电路。
:::

这个方程说的是：输出 y 是三个项的 OR（$+$），其中每一项又是两个输入变量的 AND（$\cdot$ 或直接拼接）。@eq-majority-circuit 与 @fig-majority-circuit 中电路之间的对应关系应该已经很清楚了。三个乘积项用 AND 门实现，最后的求和用三输入 OR 门实现。



(sec-sum-product)=
## 规范形式

我们回到真值表，把它当作所需函数的定义。从真值表出发，靠观察就能写出与它行为相符的布尔表达式。我们要写的这类布尔表达式叫做**“积之和（sum-of-products）”规范形式（canonical form）**。

这个规范形式的名字来自它的构成方式：它取一组项的和（OR），而其中每一项又是输入变量或其反变量的积（AND）。

* 输出中每一个出现 1 的位置（行），我们都在布尔表达式里用一个积（AND）项。
* 每个 AND 项都包含全部输入变量，或被取反，或不取反。
* 如果某个变量在真值表的这一行里是 0，它就以取反的形式出现；如果这一行里是 1，它就以原形式出现。

:::{warning} 积之和为什么可行？

在规范形式中，每个乘积项都是输入的一种不同的枚举组合。只要这些乘积项里至少有一个[^input]为 1，输出就是 1；如果没有任何乘积项为 1，输出就是 0。从逻辑上说，这正好就是真值表所定义的功能！

[^input]:  事实上是“恰好”一个，因为输入组合是唯一的。在积之和里我们选用 OR（而不是“XOR”），是为了方便用布尔代数的定律化简表达式。

除去各项的结合律与交换律带来的差别，积之和规范形式是唯一的。
:::

(sec-sum-product-example)=
## 示例：真值表 $\rightarrow$ 布尔表达式 $\rightarrow$ 门电路图

任何能实际用真值表指定出来的组合逻辑电路，都可以通过写出它的**规范形式**来表示成一条布尔表达式。接下来经过代数变形把它化简，再翻译成由逻辑门搭成的电路。

:::{tip} 示例
设计一个电路，实现下面这张真值表所描述的三输入函数。

| $a$ | $b$ | $c$ | $y$ |
| :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 1 |
| 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 0 |
:::

**1. 用真值表构建规范形式。** 这个规范形式方程有四个乘积项，对应输出 $y$ 里的每一个 1。

$$y = \overline{a} \overline{b} \overline{c} + \overline{a} \overline{b} c + a \overline{b} \overline{c} + a b \overline{c}$$

:::{note} 点击展开带标注的真值表
:class: dropdown

| $a$ | $b$ | $c$ | $y$ | Product |
| :---: | :---: | :---: | :---: | :--- |
| 0 | 0 | 0 | 1 | $\overline{a} \cdot \overline{b} \cdot \overline{c}$ |
| 0 | 0 | 1 | 1 | $\overline{a} \cdot \overline{b} \cdot c$ |
| 0 | 1 | 0 | 0 | |
| 0 | 1 | 1 | 0 | |
| 1 | 0 | 0 | 1 | $a \cdot \overline{b} \cdot \overline{c}$ |
| 1 | 0 | 1 | 0 | |
| 1 | 1 | 0 | 1 | $a \cdot b \cdot \overline{c}$ |
| 1 | 1 | 1 | 0 | |

:::

**2. 如有需要，用布尔代数的定律化简。**

```{math}
\begin{aligned}
    y &= \overline{a} \overline{b} \overline{c} + \overline{a} \overline{b} c + a \overline{b} \overline{c} + a b \overline{c} && \text{Sum of Products} \\
      &= \overline{a} \overline{b} (\overline{c} + c) + a \overline{c} (\overline{b} + b) && \text{Distributivity} \\
      &= \overline{a} \overline{b} (1) + a \overline{c} (1) && \text{Inverse (OR) } x + \overline{x} = 1 \\
      &= \overline{a} \overline{b} + a \overline{c} && \text{Identity (AND) } x \cdot 1 = x
\end{aligned}
```

**3. 画出门电路图。** 规范形式所指定的电路，只是实现原来那个三输入函数的众多电路之一。


:::{figure} images/sum-product-example.png
:label: fig-sum-product-example
:width: 50%
:alt: "积之和风格的电路：a、b、c 各接一个 NOT 门；一个 AND 门把 NOT a 与 NOT b 相与，另一个 AND 门把 a 与 NOT c 相与；两路输出都送进一个 OR 门得到 y。"

[示例](#sec-sum-product-example)中由规范形式指定的电路。
:::

:::{tip} 后续练习
试试只用 NOR 门来设计这个电路。
:::


## 示例：化简电路

化简电路的做法是：拿一张门电路图，写出它的布尔表达式，把它化简，再翻译回门电路图。

:::{tip} 参见[上一节](#sec-boolean-algebra)中的电路化简。

* [设定](#sec-or-simplify-setup)
* [证明](#sec-or-simplify-proof)
:::

## 示例：验证电路（再看多数电路）

在我们的[三输入多数电路](#sec-majority-circuit)里，可以用真值表构建规范形式：

$$y = \overline{a}bc + a\overline{b}c + ab\overline{c} + abc$$

::::{note} 点击展开带标注的真值表
:class: dropdown

:::{table}

| $a$ | $b$ | $c$ | $y$ | Product |
| :---: | :---: | :---: | :---: | :--- |
| 0 | 0 | 0 | 0 | |
| 0 | 0 | 1 | 0 | |
| 0 | 1 | 0 | 0 | |
| 0 | 1 | 1 | 1 | $\overline{a} \cdot b \cdot c$ |
| 1 | 0 | 0 | 0 | |
| 1 | 0 | 1 | 1 | $a \cdot \overline{b} \cdot c$ |
| 1 | 1 | 0 | 1 | $a \cdot b \cdot \overline{c}$ |
| 1 | 1 | 1 | 1 | $a \cdot b \cdot c$ |
:::

::::

然后我们就可以用布尔代数验证：这个规范形式与直观的[多数电路方程](#eq-majority-circuit)是等价的：

```{math}
\begin{aligned}
    y &= \overline{a}bc + a\overline{b}c + ab\overline{c} + abc \\
      &= (\overline{a}bc + abc) + a\overline{b}c + ab\overline{c} + abc && \text{Idempotence: } x = x + x \\
      &= (\overline{a} + a)bc + a\overline{b}c + ab\overline{c} + abc && \text{Distributivity} \\
      &= (1)bc + a\overline{b}c + ab\overline{c} + abc && \text{Inverse (OR)} \\
      &= bc + (a\overline{b}c + abc) + ab\overline{c} + abc && \text{Idempotence (again)} \\
      &= bc + a(\overline{b} + b)c + ab\overline{c} + abc && \text{Distributivity} \\
      &= bc + ac + ab(\overline{c} + c) && \text{Distributivity} \\
      &= bc + ac + ab(1) && \text{Inverse (OR)} \\
      &= bc + ac + ab && \text{Simplified Expression}
\end{aligned}
```

## 示例：门电路图 $\rightarrow$ 真值表

要从一个给定电路生成真值表，我们只要把输出在所有可能的输入组合下求一遍值就行了。

::::{tip} 下面这个电路的真值表是什么？

:::{figure} images/compare-2-circuit.png
:label: fig-compare-2-circuit
:width: 70%
:alt: "一位相等电路：一个把 a 与 b 相与的 AND 门，与一个把 NOT a 与 NOT b 相与的 AND 门并联，两路输出都送进 OR 门得到 y；当两位相同时 y 为高。"
2 位比较块对应的电路。
:::

::::

真值表：

| a | b | y |
| :--: | :--- | :--- |
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

:::{note} 显示解释
:class: dropdown

* 上面的 AND 门：只有当 `a` 和 `b` 都为 `1` 时，这个门的输出才是 `1`。
* 下面的 AND 门。因为输入端紧前面有两个 NOT 门，所以只有当 NOT `a` 和 NOT `b` 都为 `1`，也就是 `a` 和 `b` 都为 `0` 时，这个门的输出才是 `1`。[^not-nand]
* OR 门。只要两个 AND 门中有一个输出为 `1`，输出 `y` 就是 `1`。

[^not-nand]: 注意，这个电路并不是 NAND 门；证明留给你自己完成。我们建议用真值表把各种情况列出来。
:::

(sec-compare-2)=
### 2 位比较

想过之后你可能会发现，这个组合逻辑电路可以描述成一个**比较器（compare）**：取两个输入，如果它们相等就返回 `1`，否则返回 `0`。我们会在[后面的一个例子](#sec-compose-circuits)里用到这个功能。[^compare-xor]

[^compare-xor]: 我们注意到，两个 AND 门的输出永远不会_同时_为 `1`，所以其实可以把 OR 门换成 XOR 门。

(sec-compose-circuits)=
## 组合电路：32 位比较器

我们想要一个**比较两个 32 位值**的电路；这个 32 位比较电路可以用在我们的处理器里，实现 RV32I 指令 `beq rs1 rs2 Label` 所要求的相等比较。

:::{figure} images/compare-32-block.png
:label: fig-compare-32-block
:width: 30%
:alt: "块状符号：A 和 B 通过带斜杠标记的 32 位总线从上方进入该块。该块产生单个输出 Z；块内部写着带下标 32 的等号和问号，表示这个组合逻辑在检查是否相等。"

32 位比较电路。
:::

:::{hint} **模块化设计（modular design）**的威力

32 位比较器的真值表太大，光靠手写是写不完的（它有 $2^{64}$ 行，对应 `A` 和 `B` 各位的每一种组合）。这意味着写出它的规范形式就已经做不到了，更别提据此搭电路。

如果真值表大到没法构造，那就分解：先定义更小的电路，再用这些小电路块把大电路拼起来。这就是**模块化设计**的威力。
:::

因此我们想用[前面某个例子](#sec-compare-2)里做好的 2 位比较电路。我们把这个电路表示成一个**组合逻辑块（combinational logic block）**，如下所示。这个块有助于抽象：以后你在 @fig-compare-2-block 里看到这个块，就知道它是用 @fig-compare-2-circuit 里的电路实现的。

:::{figure} images/compare-2-block.png
:label: fig-compare-2-block
:width: 30%
:alt: "矩形块：上方是位宽 1 位的输入 a 和 b，下方是输出 y。块内部写着带下标 1 的等号和问号，表示一个检查相等的一位比较。"

按位比较电路；也就是 @fig-compare-2-circuit 里那个神秘电路的块表示。
:::

对比来看，对于这个 32 位比较电路（@fig-compare-32-block）：

* 值 `A` 是一个 32 位值，因为它走的是**线束（wire bundle）**（线上那道斜杠标记就表示这一点）。类似地，值 `B` 也是 32 位。
* 值 `z` 是一个 1 位值。

从功能上说，只有当 `A` 的所有位都等于 `B` 的所有位时，`z` 才为 `1`。换句话说，我们可以做 32 次按位比较，再把结果 AND 起来。因此这个比较块底层的电路如下：

:::{figure} images/compare-32-circuit.png
:label: fig-compare-32-circuit
:width: 80%
:alt: "32 个并行的 1 位相等块，输入分别是成对的 a31 b31 一直到 a0 b0，全部送进一个 32 输入 AND 门，输出为 z。当每一对位都相同的时候，输出 z 为高。"

32 位比较电路图，这里假设我们已经实现了按位比较电路。这个 32 输入 AND 门可以用 2 输入或 4 输入的 AND 门递归地搭出来。
:::
