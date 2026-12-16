---
title: "缓存优化"
---

(sec-cache-optimizations)=
## 学习目标

* 思考如何降低平均访存时间（AMAT，average memory access time）公式中的缺失率和缺失代价（miss penalty）这两项。
* 思考缓存优化中的各种权衡：块大小、缓存大小、相联度，以及多级缓存（multilevel cache）。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/DiH8xtQeCJA
:width: 100%
:title: "[CS61C FA20] 第 26.2 讲 - 缓存 III：写、块大小、缺失"
:::

::::

平均访存时间公式给了我们一个框架，用来介绍改善缓存（cache）性能的各种缓存优化：

:::{embed} #eq-amat
:::

我们可以按基本缓存优化对式中三项各自的影响来组织它们：

* 降低缺失率
* 降低缺失代价
* 降低命中时间（hit time）

本章的缓存优化技术会在上面某一类上改善性能，但往往以损害其他类别为代价。@tab-cache-optimizations 汇总了它们的复杂度和性能收益。

:::{table} 改编自《Computer Organization: A Quantitative Approach》图 B.18。基本缓存优化的汇总，展示它们对缓存性能和复杂度的影响。一般来说，一种技术只改善一个因素。(+) 表示该技术_改善_这个因素（_降低_缺失率、命中时间或缺失代价），(-) 表示它损害这个因素，空白表示没有影响。
:label: tab-cache-optimizations

| 技术 | 命中时间 | 缺失代价 | 缺失率 |
| :-- | :-- | :-- | :-- |
| 更大的块大小 | | – | + |
| 更大的缓存容量 | – | | + |
| 更高的相联度 | – | | + |
| 多级缓存 | | + | |
| 在缓存索引（index）时避免地址转换（translation）[^later] | + | | |
:::

[^later]: 阅读虚拟内存（virtual memory）的相关内容。即将推出。

我们首先要注意，在[缓存设计策略](#sec-cache-design-policy)中，[替换策略](#sec-cache-replacement-policy)和[写策略（write policy）](#sec-cache-write-policy)并不算常见的缓存优化。实际上，缓存在设计时几乎总是采用 LRU（或 FIFO）和写回（write-back）策略；其他替代方案被认为并不合理。因此本节我们集中讨论其他设计原则以及缓存的大小和容量。

## 更大的块大小

更大的块能利用空间局部性（spatial locality），因此会减少强制缺失。与此同时，更大的块可能带来代价，原因有几个，如 @fig-figurative-block-size 所示：

* **缺失代价**：块更大时，强制缺失要从内存读入的数据更多（替换时写回内存的数据也更多）。更大的块会增加缺失代价。
* **缺失率**：一开始，更大的块会降低缺失率，因为它改善了**空间局部性**。但更大的块减少了缓存中块的个数，所以如果缓存很小，更大的块可能增加冲突缺失，甚至增加容量缺失。换句话说，块数变少会损害**时间局部性（temporal locality）**，（在某个拐点之后）反而提高缺失率。
* **AMAT**：由于 AMAT 同时包含这两部分，把块大小增大到某个点之后，反而会_增大_ AMAT。

:::{figure} images/figurative-block-size.png
:label: fig-figurative-block-size
:alt: "三张概念趋势图，比较缺失代价、缺失率与 AMAT 随块大小的变化。缺失代价图随块大小上升，缺失率图先下降、块更大时又上升，AMAT 图先下降、随后回升。"

更大的块一开始能通过改善空间局部性降低缺失率，但同时也会减少缓存中的块数，可能损害时间局部性。过了某个点之后，平均访存时间会随块大小增大而上升。
:::

@fig-data-block-size 更详细地展示了缺失率上的权衡，数据是在 2000 年代早期的一个基准测试上测得的。

:::{figure} images/data-block-size.png
:label: fig-data-block-size
:alt: "多种缓存容量下实测的缺失率对块大小曲线。图中比较了 1KB、8KB、16KB、64KB 和 256KB 的缓存。每条趋势线在块大小从 16 字节（byte）增加到 64 字节时下降，但块大小从 64 字节继续增大到 256 字节时转而上升。"

四种不同缓存的缺失率对块大小曲线。注意，如果块大小相对于缓存容量过大，缺失率反而会上升。改编自《Computer Organization: A Quantitative Approach》图 B.10。
:::

## 更大的缓存容量

引自《Computer Organization: A Quantitative Approach》附录 B.3：

> 减少容量缺失最直接的办法[见 @fig-data-associativity]，就是增大缓存的容量。显而易见的缺点则是命中时间可能更长，成本和功耗也更高。这种技术在片外缓存（off-chip cache）中尤其流行。

在 @fig-data-associativity 中可以看到，随着缓存容量增大，各种相联度下的缺失率都下降。

举个现代的例子：M1 芯片的 L2 缓存有 12 MiB，比它 128 KiB 的 L1 缓存大得多。[^apple-m1]

(sec-higher-associativity)=
## 更高的相联度

如[前文](#sec-cache-misses)所讨论的，更高的相联度通过减少强制缺失来降低缺失率。

《Computer Organization: A Quantitative Approach》在不同容量、不同相联度的缓存上测量了缺失率，如 @fig-data-associativity 所示。直接映射缓存（1 路组相联，1-way set associative）在各种容量下的缺失率都是最高的。

:::{figure} images/data-associativity.png
:label: fig-data-associativity
:alt: "不同相联度下总缺失率对缓存容量的曲线。所有趋势线都随缓存容量（以 KB 计）增大而降低缺失率。"

各容量缓存的总缺失率，按相联度分列。注意，按定义，强制缺失与容量缺失（虚线）合起来就是全相联缓存的缺失率。改编自《Computer Organization: A Quantitative Approach》图 B.9。
:::

同样如前文所讨论的，[全相联缓存](#sec-fully-associative)会让硬件变复杂，因此可能增加命中时间。尽管如此，在现代处理器中，L1 缓存的相联度都比较适中，比如 4 路或 8 路。[^associativity] [^apple-m1]

[^associativity]: 这一条我没有确切的出处，不过这里有一些片段：《Computer Organization: A Quantitative Approach》说，“在最近许多处理器中，设计者选择的是更高的相联度，而不是更大的缓存”（第 2.2 节）。该节还提到 ARM Cortex-A8（2005）使用的是四路组相联缓存。

[^apple-m1]: Yu 等人（SEC 2023）表 1 报告，Apple M1 芯片的性能核（P-core）有一个 8 路、128 KiB（64B 块，256 组）的 L1 数据缓存，以及 12 路、12 MiB（128B 块，8192 组）的 16 路 L2 缓存。[演讲](https://www.usenix.org/conference/usenixsecurity23/presentation/yu-jiyong)，[论文](https://www.usenix.org/system/files/usenixsecurity23-yu-jiyong.pdf)。

## 多级缓存

:::{note} 复习我们的 [AMAT 一节](#sec-amat)

在那一节里，我们分析了增加一个 L2 缓存如何通过降低平均缺失代价来改善 AMAT。
:::

要注意，实现多级缓存要占用硬件空间（参见[前面某一节](#sec-multi-level-caches)关于 [Apple A14 Bionic Chip](#fig-apple-a14) 上缓存空间的讨论）。在介绍[缓存的关键术语](#sec-cache-terminology)时，我们也在脚注里提到，Apple M1 芯片的 L1 缓存和 L2 缓存块大小不同。这同样让硬件更复杂。尽管如此，多级缓存被广泛用于现代处理器中，而这些处理器要应付各种各样的应用。

## 其他技术

其他技术当然也有，但超出本课程范围——至少超出我们目前对这个主题的覆盖范围。另外两种技术在《Computer Organization: A Quantitative Approach》B.3 中有所讨论：

1. **在索引缓存时避免地址转换。** 我们稍后在介绍虚拟内存时会讨论这一点[^later]。这种做法能降低命中时间，应用非常广泛。
2. （超出课程范围）让读缺失优先于写。如果一次读缺失同时还会引起一次内存写（也就是某个脏块（dirty block）必须写回缓存），就实现一个写缓冲（write buffer）。这样处理：读缺失时先把脏块复制到写缓冲，然后读内存，_然后_再从写缓冲写内存。
