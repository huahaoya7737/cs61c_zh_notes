---
title: "平均访存时间（AMAT）"
short_title: "平均访存时间"
---

## 学习目标

* 定义命中率（hit rate）、命中时间（hit time）、缺失率（miss rate）与缺失代价（miss penalty）。
* 用平均访存时间（AMAT）公式比较多级缓存设计。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/pCZUG0TzwjE
:width: 100%
:title: "[CS61C FA20] 第 27.3 讲 - 缓存 IV：平均访存时间（AMAT）"
:::

::::

性能是设置存储层次（memory hierarchy）的主要理由，所以测量命中与缺失各自的服务时间就很重要。为此，我们在 @tab-cache-terminology 中定义下面这些术语：

:::{table} 关键的缓存术语
:label: tab-cache-terminology

| 请求结果 | 比率 | 时间 |
| :-- | :-- | :-- |
| **缓存命中（Cache Hit）** | **命中率（hit rate）**：访问中命中缓存的那部分比例。 | **命中时间（hit time）**：访问缓存内存所需的时间（延迟），其中包含判断这次访问是命中还是缺失所需的时间。 |
| **缓存缺失（Cache miss）** | **缺失率（miss rate）**：1 - 命中率。 | **缺失代价（miss penalty）**：用存储层次更低层中对应的行替换某一行的所需时间。|
:::

由于缓存更小，而且是用更快的存储部件造出来的，命中时间会比缺失代价小得多，因为缺失代价里还包含访问层次中下一层所需的时间。

(sec-amat)=
## 平均访存时间

命中与缺失两种情况下的数据访问时间都会影响性能。设计者有时用**平均访存时间（AMAT）**来比较不同的缓存设计。摘自 P&H 5.4：

> 平均访存时间，是在同时考虑命中与缺失、以及各类访问出现频率的前提下，访问内存所需的平均时间。

```{math}
:label: eq-amat
:enumerated: true

\text{AMAT} = \text{Hit Time} + \text{Miss Rate} \times \text{Miss Penalty}
```

本课程中我们将采用下面这些假设：

* 发生**缓存缺失**时，取回数据的总时间是命中时间**加上**缺失代价。
* 较低层缓存（例如 L2）的缺失率，是指较高层缓存（例如 L1）的缺失中，在这个较低层缓存里_也_缺失的那部分所占比例。

::::{exercise} 只有 L1 缓存
:label: ex-amat-l1-only

考虑 @fig-amat-l1-only 中的一种存储层次设计：

:::{figure} images/amat-l1-only.png
:label: fig-amat-l1-only
:width: 80%
:alt: "一个表示 CPU 的矩形，内含 L1 缓存和处理器。蓝色箭头表示处理器访问 L1 缓存，以及命中时从 L1 缓存返回。右侧另一个矩形表示 DRAM，当 L1 缓存缺失时，用一条绿色访问箭头与 CPU 内部的 L1 缓存相连，返回箭头则要付出访问 CPU 之外所导致的缺失代价。"

只有一级 L1 缓存的存储层次。
:::

缓存的性能参数：

* L1 命中时间 = 1 个时钟周期
* L1 缺失率 = 5%
* L1 缺失代价 = 200 个时钟周期

平均访存时间是多少个时钟周期？
::::

::::{solution} ex-amat-l1-only
:label: ex-amat-l1-only-sol

用公式 @eq-amat：

:::{math}
\begin{aligned}
\text{AMAT} &= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \text{L1 Miss Penalty} \\
&= 1 + 0.05 \cdot 200 \\
&= 11 \text{ cycles} \\
\end{aligned}
:::

在付出缺失代价时，我们_仍然要付往返的命中时间_。@fig-amat-l1-only-tree 展示了这两种情况。

:::{figure} images/amat-l1-only-tree.png
:label: fig-amat-l1-only-tree
:width: 40%
:alt: "只含一级缓存的概率树，分别给出命中和缺失两条分支的 AMAT 计算及其周期代价。"

单层缓存的性能分析。95% 的情况下，我们付出 1 个时钟周期的延迟来访问 L1 缓存。5% 的情况下，我们付出 201 个时钟周期的延迟（访问 L1 缓存并访问内存）。
:::

::::

::::{exercise} L1 和 L2 缓存
:label: ex-amat-l1-l2

现在考虑往层次里插入一个 L2 缓存，如 @fig-amat-l1-l2 所示：

:::{figure} images/amat-l1-l2.png
:label: fig-amat-l1-l2
:width: 100%
:alt: "两级存储层次示意图，用矩形分别表示带内部 L1 缓存的 CPU、L2 缓存和主存（DRAM）。访问箭头显示：处理器与 L1 缓存之间按 L1 命中时间访问 L1 缓存，L1 与 L2 缓存之间按 L2 命中时间访问 L2 缓存，DRAM 与 L2 缓存之间按缺失代价访问 DRAM。"
带一个 L1 缓存和一个 L2 缓存的存储层次。
:::

缓存的性能参数：

* L1 命中时间 = 1 个时钟周期
* L1 缺失率 = 5%
* L2 命中时间 = 5 个时钟周期
* L2 缺失率 = 15%
* L2 缺失代价 = 200 个时钟周期

平均访存时间是多少个时钟周期？

::::

::::{solution} ex-amat-l1-l2
:label: ex-amat-l1-l2-sol

根据 [AMAT 的假设](#sec-amat)，L2 缓存的缺失率，是指从 L1 缓存出来的缺失中在 L2 缓存里_也_缺失的那部分所占比例。

我们可以递归地使用公式 @eq-amat：

```{math}
\begin{aligned}
\text{AMAT} &= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \text{L1 Average Miss Penalty} \\
&= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \bigl(\text{L2 Hit Time} + \text{L2 Miss Rate} \times \text{L2 Miss Penalty}\bigr) \\
&= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \bigl(5 + 0.15 \cdot 200\bigr) \\
&= 1 + 0.05 \cdot 35 \\
&= 2.75 \text{ cycles} \\
\end{aligned}
```

现在，L1 缺失代价既包含 L2 命中的情况，也包含 L2 缺失的情况，如 @fig-amat-l1-l2-tree 所示。

:::{figure} images/amat-l1-l2-tree.png
:label: fig-amat-l1-l2-tree
:width: 65%
:alt: "两级 AMAT 概率树：先按 L1 命中/缺失分支（命中率 95%），再按 L2 命中/缺失结果分支（命中率 85%）。这棵树还计算了访问各级缓存所带来的延迟时间。"

两层缓存的性能分析。95% 的情况下，我们付出 1 个时钟周期的延迟来访问 L1 缓存。5% 的情况下，我们在 L1 缓存上缺失。在这 5% 的 L1 缺失情形里，有 85% 的情况我们付出 6 个时钟周期的延迟（同时访问 L1 和 L2 缓存），有 15% 的情况我们付出 206 个时钟周期的延迟（访问 L1 缓存、L2 缓存和内存）。
:::
::::

L1+L2 缓存设计比只有 L1 缓存的设计快 **4 倍**！

:::{tip} 为什么 L2\$ 的缺失率（通常）比 L1\$ 的缺失率高？

L2 缓存往往只接到那些“难”的访存（也就是在 L1 缓存里缺失的那些）。[^mem-access-patterns] 换个说法，对于时间上局部的数据，L1 缓存已经处理了其中大部分的访存模式。L2 缓存则提供更好的空间局部性，从而降低缺失率。不过，由于 L1 缓存的数据是 L2 缓存数据的子集，一旦访存模式在很多不同的地址之间跳来跳去，L2 缓存仍然会缺失。

[^mem-access-patterns]: Hashemi et al. "Learning Memory Access Patterns." 2018 [arXiV:1803.02329](https://arxiv.org/abs/1803.02329)

:::

## 预览：缓存优化

我们说过，AMAT 用来比较不同的缓存设计。对 AMAT 影响最大的性能因素是**缺失率**。这个量可以在多个程序基准测试上测量，每个基准的内存访问模式都不一样。

在这一节里，我们看到了一种优化缓存性能的办法：引入**多级缓存（multilevel caches）**来降低缺失代价。

本章我们将会介绍缓存设计的关键原理。然后，带着这些设计原理，我们再回来讨论提升缓存性能的基本优化技术。

<!--

要优化缓存性能：

1. 引入多级缓存以降低缺失代价。我们刚刚看到了。
1. 把缓存做得更大。这受成本与物理技术能力的限制。而且，更大的缓存更慢。我们当然希望更高的层（比如 L1 缓存）的命中时间小于时钟周期时间。
1. 按某种方式放置缓存中的行，以便按普通程序的需要最大化时间局部性和空间局部性。
    1. 更大的缓存行以降低缺失率，但可能增大缺失代价。
    1. 更高的相联度以降低缺失率，但可能增大命中时间。¡ 

最后一组技术正是**缓存设计**与放置策略的核心。下一节接着讲！
-->
