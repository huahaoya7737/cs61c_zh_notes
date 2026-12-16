---
title: "小结"
---

## 总而言之$\dots$

**替换策略**：

* 对直接映射缓存（direct-mapped cache）来说，内存中的每一个块都映射到我们缓存中某一个特定的块。缓存缺失（cache miss）时，如果那个缓存块里已经有数据，我们就必须把这个块逐出（evict），给新数据腾地方。
* 对非直接映射的缓存来说，我们可以在多个缓存块中挑一个来放新数据。当缓存满了，我们就得决定逐出哪个块来给新数据腾空间。块替换策略（block replacement policy）决定应该替换哪个块。
    * 最近最少使用（LRU）
    * 先进先出（FIFO）
    * 随机（Random）

:::{embed} #tab-cache-replacement
:::

**写策略**：

:::{embed} #tab-cache-write
:::

<!--
## 总而言之$\dots$

我们用缓存来让数据访问变得更快。在跟主存（main memory，即 RAM）打交道时，面临的主要问题是主存的访问非常慢。事实上，现代处理器访问主存要花大约 100 个指令周期甚至更多，也就是说内存访问成了我们程序的瓶颈。缓存帮我们解决了这个问题——它把主存中我们之后可能还会用到的数据存一部分起来。在存储层次（memory hierarchy）中，缓存离处理器更近，因此访问缓存比访问主存快得多。

:::{embed} #fig-von-neumann-cache
:::

如上所示，访问缓存是 CPU 请求一个内存位（memory bit）与实际访问主存之间的中间步骤——只有在缓存里找不到数据时，才会去访问主存。这样一来，就避免了不必要的往返主存。有一个重要细节：缓存的尺寸比主存小得多，这就是为什么我们必须高效地利用缓存放东西。

在缓存里存数据时，我们要尽可能高效。为了做到这一点，我们利用了局部性（locality）。有两种不同的局部性要考虑。

* **时间局部性（Temporal Locality）**：如果我们最近访问过某条信息，那么有可能我们还会再访问它。所以，我们把这个数据留在缓存里。
* **空间局部性（Spatial Locality）**：如果我们最近访问过某个内存位置，那么我们很可能也会访问相邻的地址。所以，我们也把相邻地址留在缓存里。一个例子是数组访问——如果我们访问了数组的第 0 个元素，那么很可能也会访问第 1 个。

### 理解 T/I/O

注意，缓存以块为单位存放数据，块的大小等于缓存的块大小。跟缓存打交道时，我们必须能把自己手上的内存地址拆开，才能理解它们落在缓存的哪个位置。一共有三个字段：
* **标签（Tag）**：用来区分使用同一个索引的不同块。

标签位数 =（内存地址的位数）- 索引位数 - 偏移位数

* **索引（Index）**：这块内存将要被放进的那个组。
索引位数 = log2
（索引的个数）
* **偏移（Offset）**：字节在块内的位置。
偏移位数 = log2
（块大小）

有了这些定义，下面这个式子成立：
log2
（内存大小）= 内存地址位数 = 标签位数 + 索引位数 + 偏移位数
另一个值得记住的等式是：
缓存大小 = 块大小 ∗ num b

#TAG INDEX OFFSET 布局

如上所示，标签位在左边（最高位），索引位在中间，偏移位在右边（最低位）。
-->

## 教材阅读

P&H 5.1-5.4, 5.8, 5.9, 5.13

## 其他参考资料

* [缓存流程图](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/caches.pdf)

精美的插图由 Ketrina（Yim）Thompson 绘制：[CS Illustrated](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2009/EECS-2009-79.html) 的缓存讲义

* [缓存基础](https://csillustrated.berkeley.edu/PDFs/posters/cache-1-basics-poster.pdf)
* [缓存相联度](https://csillustrated.berkeley.edu/PDFs/posters/cache-3-associativity-poster.pdf)
* [缓存缺失](https://csillustrated.berkeley.edu/PDFs/posters/cache-2-misses-poster.pdf)

## 练习

检验一下你掌握得怎么样！

### 短练习

:::{exercise}
:label: caches-02
**判断对错**：在 32 位系统里不能用 1KB 的缓存，因为它太小了，装不下所有可能的地址。
:::

:::{solution} caches-02
:label: caches-02-sol
:class: dropdown
**错。**
:::

:::{exercise}
:label: caches-03
1. **判断对错**：在缓存大小和块大小都相同的情况下，4 路组相联缓存比直接映射缓存的索引位更少。
:::

:::{solution} caches-03
:label: caches-03-sol
:class: dropdown
**对。** 直接映射缓存要为缓存中的每一个块编索引，而 4 路组相联缓存只需为每 4 个块组成的每一个组编索引。4 路组相联缓存的索引位比直接映射缓存少 2 位。
:::

:::{exercise}
:label: caches-04
2. **判断对错**：减小块大小以增加缓存能容纳的块数，能提高所有程序的运行速度。
:::

:::{solution} caches-04
:label: caches-04-sol
:class: dropdown
**错。** 和上一题类似，影响取决于程序本身。如果一个程序要遍历连续的内存（比如数组），那么用较大的块、较少的块数反而可能更好，因为每个块包含更多连续数据。举例来说，如果缓存 A 有 10 个块、块大小 8 字节，缓存 B 有 20 个块、块大小 4 字节，而我们循环遍历一个 80 个字符的数组，那么缓存 A 会有 10 次缓存缺失和 70 次命中，缓存 B 会有 20 次缺失和 60 次命中。
:::
