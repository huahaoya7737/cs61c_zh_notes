---
title: "转译后备缓冲器"
short_title: "TLB"
---

(sec-tlb)=
## 学习目标

* 指出虚拟内存系统中对存储层次的两次访问：地址转换与数据访问。
* 描述 TLB 及其用途，列出 TLB 的合理参数。
* 定义页表遍历（page table walk）。
* 比较使用 TLB 时的地址转换性能。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/FAonDF1VgUQ
:width: 100%
:title: "[CS61C FA20] 第 30.2 讲 - 虚拟内存 II：转译后备缓冲器（TLB）"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/eVIsejli9hU
:width: 100%
:title: "[CS61C FA20] 第 30.3 讲 - 虚拟内存 II：数据通路中的 TLB"
:::

::::


回想一下[地址转换](#block-address-translation)，我们在此前[某一节](#sec-vm-address-translation)讨论过它。如果我们有一张 1 MiB 的页表和一个 128 KiB 的 L1 缓存，那么页表只能存放在内存里，而放不进缓存。

:::{warning} 访问存储层次
:class: block-vm-two-mem-access

有了虚拟内存，一条加载（load）或存储（store）指令需要对存储层次进行**两次访问**：

1. **地址转换**。查得对应的物理页号，把虚拟地址转换成物理地址。

1. **数据访问**：读（或写）主存中的那个物理页。

**面向性能的设计**：一个好的虚拟内存系统设计应当既快（约 1 个时钟周期）又省空间。每一次取指令、每一次访数据，都需要地址转换。

:::

## 页表遍历

就目前来说，我们必须做一次**页表遍历（page table walk）**，也就是必须访问页表，才能拿到用于地址转换的物理页号。[^page-table-walk] 记住，当前进程的页表是放在主存里的。既然页表在内存里（@fig-page-table-process-access），那我们就得访问主存**两次**。这要花上好几百个时钟周期！

[^page-table-walk]: "遍历"这个说法用在层次式页表上才更贴切：在层次式页表下，每次地址转换都要访问多级页表。层次式页表超出本课程范围。

:::{figure} images/page-table-process-access.png
:label: fig-page-table-process-access
:width: 80%

在地址转换过程中，每一条加载或存储指令都可能产生两次内存访问。
:::

为了把性能损失压到最小，我们有两条借助**缓存**来提速的路子：

1. **地址转换**：为经常使用或最近用过的页表项做一个缓存。
1. **数据访问**：把块从主存复制到缓存里。

后一条，见我们讲[缓存](#sec-cache-terminology)的那一单元以及我们的[下一节](#sec-pipt)；前一条，就是本节要介绍的**转译后备缓冲器**。

## 转译后备缓冲器

**转译后备缓冲器（translation lookaside buffer，TLB）**，也叫**转换缓冲器（translation buffer）**，它缓存的是地址转换关系，也就是 VPN-PPN 映射。它通常是独立于内存缓存的另一套硬件，并且（和内存缓存一样）放在靠近 CPU 的地方。

如 @fig-tlb-page-table 所示，TLB 存放的是当前进程页表中地址转换关系的一个子集。TLB 利用局部性，把最近访问过的转换关系存起来。

:::{figure} images/tlb-page-table.png
:label: fig-tlb-page-table
:width: 100%
转译后备缓冲器（TLB）存放地址转换关系的一个子集。
:::

:::{hint} 快速自测

**判断对错？** TLB 是一种缓存。

:::

:::{note} 显示解释
:class: dropdown

**对**。TLB（在概念上）是一种缓存，因为它存放的是位于存储层次较低层的信息的**一个子集**。具体到 TLB，它存的子集是页表中的 VPN-PPN 转换关系（这一点与内存缓存不同，内存缓存存的是主存中数据的一个子集）。

:::

**TLB 覆盖范围（TLB reach）**指的是 TLB 能立刻完成转换的虚拟地址的个数。换句话说，它是由 TLB 中现有的表项所能确定的（互不相交的）虚拟地址空间的最大规模：

```{math}
\text{TLB reach} = \text{\# TLB entries} \times \text{Page size}
```

如果 TLB "命中"，就不必做页表遍历，也就是说地址转换这一步省掉了一次访存。常见的 TLB 设计是：

* 32-128 个表项
* [全相联](#sec-fully-associative-policy)，[^tlb-tio] 这样可以通过尽量减少冲突表项来增大 TLB 覆盖范围。
* FIFO 或随机替换策略

[^tlb-tio]: 本课程假定 TLB 是全相联的。不过实际中有些 TLB 采用组相联。这种情况下，虚拟页号会被拆成 TLB 标签和 TLB 索引：后者用来确定组的编号；前者用来在组内确定哪一路匹配。这种低相联度的 TLB 设计可以支持地址转换中的其他优化；细节参见 P&H _Computer Architecture_ 以及后续课程。

:::{warning} 每个核一个 TLB
:label: block-tlb-flush

每个核只有一个 TLB（就是"那个"TLB），但每个进程有一张页表。回想一下，多个进程可以通过操作系统的[上下文切换](#sec-context-switch)并发运行。那么不同进程怎样才能高效地共用这个 TLB 呢？

**简单做法**：当操作系统进行上下文切换、去运行另一个进程时，把所有 TLB 表项都置为无效，从而清空整个 TLB。这种做法让 TLB 硬件保持简单。不过上下文切换之后，当前运行的进程需要重新填充 TLB，因此会因为地址转换而不断发生缺失。

**复杂一些的做法**：TLB 也可以记录每个 TLB 表项对应的进程 ID（PID）。做地址转换时，进程 ID 和虚拟页号都要与 TLB 表项中的相应值比对。这让硬件变复杂。不过进程上下文切换时发生的 TLB 缺失会少一些，因为 TLB 不必再被清空。
:::

## 借助 TLB 的地址转换



到现在，我们已经在虚拟内存系统里引入了一种"缓存"：TLB。这份效率提升针对的正是地址转换，也就是对存储层次两次访问中的第一次。

我们来关注地址转换的性能，先看 @fig-tlb-case0-setup 中的简化场景。注意这里**没有内存缓存**，也就是说所有数据访问都必须去内存。

:::{figure} images/tlb-case0-setup.png
:label: fig-tlb-case0-setup

该场景的存储层次布局。两个进程（firefox 和 intellij）的页表以及各自的一部分页存放在内存中，其余的页在磁盘上。有一个 TLB。没有内存缓存。
:::

当前活跃的进程 firefox 请求位于地址 `0x00004ABC` 处的数据：

* 这个虚拟地址对应的虚拟页号（VPN）是 `4`。
* 物理页号（PPN）是 `0x8C121D`。
* 数据所在的物理地址是 `0x8C121DABC`，位于基地址为 `0x8C121D000` 的页上。
* 这份数据是橙色的（假设橙色数据能装进一个内存字，比如说一个）。

我们把所请求的虚拟地址的转换分成三种情形来比较。[^tlb-case0] 请切换下面的标签页。

[^tlb-case0]: 我们这个场景里的 TLB 会记录每个表项对应的 PID。在 @fig-tlb-case1-tlb-hit 以及相关各图中，灰掉的那个表项的 PID 是 intellij；其余表项的 PID 都是 firefox（当前正在运行的进程）。

:::::{tab-set}

::::{tab-item} 情形 1：TLB 命中
:sync: tlb-case1

1. 请求的 VPN 就在 TLB 里（例如它最近被访问过），于是我们从 TLB 表项中取出 PPN，拼出相应的物理地址。

这时地址转换只访问 TLB，几乎是瞬间完成的，耗时在[一个时钟周期的量级](#fig-3-locality)上。

:::{figure} images/tlb-case1-tlb-hit.png
:label: fig-tlb-case1-tlb-hit

情形 1 是最好的情况：TLB 命中。因为对应的物理页信息就在 TLB 里，地址转换不需要任何访存。
:::

::::

::::{tab-item} 情形 2：TLB 缺失，页在内存中
:sync: tlb-case2

1. 请求的 VPN 不在 TLB 里，于是我们做一次**页表遍历**，去访问当前进程的页表。
1. 取出 VPN 4 对应的页表项；它是有效的，于是我们从页表项中取出 PPN，拼出相应的物理地址。
1. 在进入数据访问这一步之前，先更新 TLB。把 VPN 4 的页表项插入 TLB（替换掉一个较旧的表项），并标上当前进程的 PID。

这时地址转换既访问 TLB 又访问内存，因此耗时在[一百个时钟周期的量级](#fig-3-locality)上。

:::{figure} images/tlb-case2-tlb-miss.png
:label: fig-tlb-case2-tlb-miss

情形 2 稍差一些：TLB 缺失。不过物理页就在内存里，页表项是有效的。地址转换需要访问一次主存。

:::

:::{figure} images/tlb-case2-pt-walk.png
:label: fig-tlb-case2-pt-walk

情形 2：在进入数据访问这一步之前，用最新的这次转换关系更新 TLB。
:::

::::

::::{tab-item} 情形 3：缺页
:sync: tlb-case3

1. 请求的 VPN 不在 TLB 里，于是我们做一次**页表遍历**，去访问当前进程的页表。
1. 取出 VPN 4 对应的页表项；它**无效**。触发一次**缺页异常**。
1. 操作系统介入，向磁盘请求该页。在等待期间，它还切换到另一个进程去运行。
1. 该页从磁盘载入内存中的一个物理页。VPN 4 的页表项被更新：填入这个新载入的物理页的 PPN，并把该表项标为有效。
1. 再次取出 VPN 4 对应的页表项；它已经有效，于是我们从页表项中取出 PPN，拼出相应的物理地址。
1. 在进入数据访问这一步之前，先更新 TLB。把 VPN 4 的页表项插入 TLB（替换掉一个较旧的表项），并标上当前进程的 PID。[^detail]

[^detail]: 想象一下，在上下文切换期间，另一个进程没有在 TLB 里更新任何页。这不太可能发生，不过我们这个简化场景就是为了图省事而特意构造的。


这时地址转换要访问 TLB、内存和磁盘，因此耗时在[一千个时钟周期的量级](#fig-3-locality)上。


:::{figure} images/tlb-case3-page-fault.png
:label: fig-tlb-case3-page-fault

情形 3 是最坏的情况：缺页。物理页不在内存里，页表遍历也拿不到有效的页表项，地址转换必须访问磁盘。
:::

:::{figure} images/tlb-case3-update.png
:label: fig-tlb-case3-update

情形 3：当这一页从磁盘复制进内存后，对应的页表项会被更新为新的转换关系。在进入数据访问这一步之前，用最新的这次转换关系更新 TLB。
:::
::::

:::::

:::{table} 三种地址转换情形。
:label: tab-address-translation-vm

| 情形 | 性能 | TLB | 页表（在内存中） | 磁盘 |
| :-- | :--- | :--- | :--- | :--- |
| 1 | 最好（约 1 个周期，TLB） | 命中 ✅ | 未访问 | 未访问 |
| 2 | 较差（约 100 个周期，内存） | 缺失 ❌ | 命中（页表项有效）✅ | 未访问 |
| 3 | 最差（约 1000 个周期，磁盘） | 缺失 ❌ | 缺失（缺页）❌ | 访问 ✅ |

:::

:::{hint} 快速自测

**判断对错**：TLB "命中"时，数据一定在主存里。

:::

:::{note} 显示答案
:class: dropdown

**对**。记住：TLB 缓存的是最近的页表项。如果某个表项在 TLB 里是有效的，那么它在页表里**也一定**是有效的，因此数据一定在内存里。

:::

最后，我们把内存缓存也加进来加速数据访问，做一个总的梳理。开始吧！
