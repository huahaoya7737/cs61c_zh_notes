---
title: "小结"
---

## 结语$\dots$

### 缓存缺失
为了评估缓存性能与命中率，尤其是在判断我们当前的缓存配置到底有多有效时，分析实际发生的缺失并据此作出调整是很有用的。下面我们把缓存缺失（cache miss）分成两类：
1. 强制性缺失（Compulsory）：当你第一次把某个块（block）取进来时必然发生的那种缺失，所以叫“强制性”。强制性缺失是指无论缓存怎么设计都不可能命中的那些访存。
2. 非强制性缺失（Noncompulsory）：数据已经被取进缓存、之后又被逐出（evict），在这之后发生的缺失。如果这个缺失本来可以通过增大缓存容量或提高相联度（associativity）来缓解，那么它就被认为是非强制性的。

### 缓存的相联度
直接映射（Direct-Mapped）缓存把每一块内存都映射到缓存中一个特定的槽位（slot），它适合快速查找、硬件简单、替换也快，但对空间局部性（spatial locality）不太友好！这正是我们要把相联度引进来讨论的地方。相联度指的是一块内存可以映射到缓存中的槽位个数。因此，全相联（Fully-Associative）缓存的相联度最大，意味着一块内存可以映射到任意一个缓存块。而我们的直接映射缓存相联度最小（只有 1 路组相联），因为一块内存只能映射到唯一一个缓存块。

对于 N 路组相联（N-way set associative）缓存，下面的关系成立：
* 块数 = 𝑁 × 组数
* 索引位数 = log2(组数)

:::{note} 一个有 4 位索引的 2 路组相联缓存里有多少组、多少块？
:class: dropdown

对于一个有 4 位索引的 2 路组相联缓存，会有 $2^4 = 16$ 个组，缓存中共有 $2 \times 16 = 32$ 个块。一个地址会映射到 16 个组中的某一个，并被放进该组两个块中的一个。
:::

## 其他参考

* [缓存流程图](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/caches.pdf)

Ketrina (Yim) Thompson 绘制的精彩插图：[CS Illustrated](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2009/EECS-2009-79.html) 缓存讲义

* [缓存基础](https://csillustrated.berkeley.edu/PDFs/posters/cache-1-basics-poster.pdf)
* [缓存的相联度](https://csillustrated.berkeley.edu/PDFs/posters/cache-3-associativity-poster.pdf)
* [缓存缺失](https://csillustrated.berkeley.edu/PDFs/posters/cache-2-misses-poster.pdf)

### 基准测试的参考来源

本节的数据来自 Patterson & Hennessy 的 _Computer Organization: A General Approach_ 第五版。

* 按缓存容量与相联度给出的缺失率是图 B.8，汇总自 Cantin 和 Hill 在 Alpha 体系结构上测得的 SPEC2000 基准数据。[^cantin-hill] 所有缓存的块大小都是 64 字节（byte）。
* 按缓存容量与块大小给出的缺失率是图 B.11，出自 Gee 等人（et al.）在 DECstation 5000 上测得的 SPEC92 基准数据。[^gee-et-al]

[^cantin-hill]: J.F. Cantin and M.D. Hill [2001]. "Cache PErformance for Selected SPEC CPU2000 Benchmarks." https://doi.org/10.1145/563519.563522 [website](https://research.cs.wisc.edu/multifacet/misc/spec2000cache-data/) 版本 2.0。

[^gee-et-al]: J.D. Gee, M.D. Hill, D.N. Pnevmatikatos, and A.J. Smith [1993]. "Cache performance of the SPEC92 benchmark suite." _IEEE Micro_ 13:4 (August), 17-27.https://doi.org/10.1109/40.229711

### 小练习

:::{exercise}
:label: caches-05
1. **判断对错**：减小块大小以增加缓存能容纳的块数，会提升所有程序的运行速度。
:::

:::{solution} caches-05
:label: caches-05-sol
:class: dropdown
**错。** 和上一题类似，影响取决于具体的程序。如果一个程序顺序遍历连续的内存（比如数组），那么块更大、块数更少可能反而有利，因为每个块里包含更多连续的数据。举个例子，假设缓存 A 有 10 个块、块大小为 8 字节，缓存 B 有 20 个块、块大小为 4 字节，而我们遍历一个有 80 个字符（char）的数组：缓存 A 会发生 10 次缓存缺失、70 次命中，缓存 B 则会有 20 次缺失、60 次命中。
:::

:::{exercise}
:label: caches-06
1. **判断对错**：程序一执行，缓存就立刻带来访存时间的改善。
:::

:::{solution} caches-06
:label: caches-06-sol
:class: dropdown
**错。** 缓存一开始是“冷的”，最初必须直接从内存把数据成块地装进来，这就造成了强制性缺失。使用硬件预取器（prefetcher）可以在一定程度上缓解这个问题：它利用当前的缺失模式来预测并预取之后可能被访问的数据。预取器不在本课程范围内。
:::

:::{exercise}
:label: caches-07
2. **判断对错**：通过增加块数来扩大缓存容量，总能提高所有程序的命中率。
:::

:::{solution} caches-07
:label: caches-07-sol
:class: dropdown
**错。** 这样做对某个给定程序是否能提高命中率，取决于该程序的特征。举例来说，一个只遍历数组一遍的程序，相邻两次访问之间可能相隔一个以上的块（例如块大小是 8B，但我们每隔第四个元素访问一次整数数组，那么相邻访问就相隔 16B）。这样产生的都是强制性缺失，仅仅给缓存增加更多块是无法减少它们的。
:::
