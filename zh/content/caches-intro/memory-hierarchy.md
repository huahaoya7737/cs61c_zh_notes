---
title: "重温存储层次"
---

(sec-memory-hierarchy)=
## 学习目标

* 说明存储层次（memory hierarchy）的关键组成部分：处理器、缓存、内存、磁盘。

::::{note} 🎥 课程视频：存储层次
:class: dropdown

:::{iframe} https://www.youtube.com/embed/7Lk5UacJeYA
:width: 100%
:title: "[CS61C FA20] 第 24.3 讲 - 缓存 I：存储层次"
:::

::::


<!-- :::{figure} images/principle-of-locality-memory-hierarchy-pyramid.png
:label: fig-principle-of-locality-memory-hierarchy-pyramid-2
:width: 50%
:alt: "从靠近 CPU 的最小最快层，到最大最慢的存储层的金字塔式存储层次图，展示了寄存器、缓存、DRAM 与磁盘之间的时间局部性和空间局部性。"
存储层次。
::: -->

:::{warning} 复习存储层次

复习一下我们目前对[内存](#sec-memory-hierarchy-early)的假设：假定有处理器、寄存器和内存。

:::

> 理想情况下，人们会希望拥有一个无限大的内存容量，使得任何特定的……字都能立刻可用。……我们……不得不承认有可能构造一个存储层次，其中每一层的容量都比前一层更大，但访问速度不如前一层。
> 
> -- Preliminary Discussion of the Logical Design of an Electronic Computing Instrument (1946)

## 内存墙

尽管硬件性能一直在提升，处理器硬件的改进速度与内存/器件互连的改进速度之间却存在一个持续扩大的差距（**Processor-DRAM 差距**，或简称**内存差距**）。[^att] “**内存墙（memory wall）**”[^wulf-mckee]严重限制了当今许多工作负载的性能，在 AI 领域尤其明显。[^arxiv]

[^wulf-mckee]: Wm A. Wulf, Sally A. McKee. "Hitting the Memory Wall: Implications of the Obvious." ACM SIGARCH 1994. DOI: [10.1145/216585.216588](https://dl.acm.org/doi/10.1145/216585.216588)
[^att]:  Maurice Wilkes. "The memory gap and the future of high performance memories." ACM SIGARCH 2001. DOI: [10.1145/373574.373576](https://dl.acm.org/doi/abs/10.1145/373574.373576)
[^arxiv]: Amir Gholami et al. "AI and Memory Wall." IEEE Micro Journal 2024. Extended version on arXiV. DOI: [10.1109/MM.2024.3373763](https://doi.org/10.1109/MM.2024.3373763), [arXiV:2403.14123](https://arxiv.org/abs/2403.14123)

:::{figure} images/graph-processor-dram-gap.png
:label: fig-graph-processor-dram-gap
:width: 100%
:alt: "时间序列折线图，展示了从 1980 到 2010 的 30 年间，处理器速度与 DRAM 访问速度之间不断拉大的性能差距。"
DRAM 与 CPU 之间的性能差距。
:::

通过设计**存储层次**，我们就能利用少量高速硬件，既不必让体系结构的成本暴涨，也不必牺牲数据与存储容量。

(sec-memory-hierarchy-revisited)=
## 重温存储层次

前面我们假设存储层次只有**两**层：寄存器（在 CPU 上）和内存（DRAM 离得近，但在另一块芯片上）。现在我们来继续[前面关于存储层次的讨论](#sec-memory-hierarchy-early)。

:::{embed} #fig-3-memory-hierarchy
:::

处理器与内存速度之间的不匹配（[前面](#sec-memory-hierarchy)讲的那支“小心翼翼的探戈”）促使我们增加一个新层次：**内存缓存（memory cache）**，简称缓存。缓存通常和 CPU 在同一块芯片上，它这样接入存储层次：

* **大小**：比内存小，但肯定比我们 RISC-V 处理器上的 32 个寄存器大。
* **速度**：用比 DRAM（用于主存）快得多的硬件，但比寄存器慢。
* **成本**：用比 DRAM 更贵的硬件。

在主存之下还有更多层次：**磁盘（disk）**就是一个巨大的层次（字面意义上的巨大）。

(sec-memory-hierarchy-copy)=
:::{hint} 存储层次中每一层都含有下层数据的副本
正如缓存中含有主存中一部分数据的**副本**，主存中也含有磁盘上数据的**副本**。不同层次用不同方法让这些副本“同步”。
:::

+++ {"label": "block-hierarchy-management"}
数据在存储层次的不同层之间移动的方式各不相同：

* **寄存器与内存**：由编译器管理。加载（load）和存储（store）把数据搬进搬出。
* **缓存与内存**：由缓存控制器硬件管理。我们只描述高层的行为，具体实现留到后续课程。
* **内存与磁盘**：由操作系统和特殊硬件通过[虚拟内存](#sec-virtual-memory)管理，这个概念我们后面讨论。此外还由程序员/用户通过文件和文件流来管理。
+++

总结一下，我们的目标是造出“一个又大又快的内存”的错觉：

* 我们通过使用层次结构让内存变**快**：越高的层用的硬件越快、越小、越贵，而且物理上离处理器越近。
* 我们通过利用**局部性**原理，把“对的”数据“缓存”到更高的层里，把更多数据交给更低的层去存，从而让内存变**大**。最低的一层包含所有可用的数据（不过如今我们并不走到磁盘，到 SSD 就停了）。

如果有用的话，我们重温一下 [Jim Gray 的类比](#sec-memory-hierarchy)：访问寄存器、访问缓存、访问主存、访问磁盘各自的数据访问时间。

:::{embed} #fig-3-locality
:::

(sec-multi-level-caches)=
## 多级缓存

你可能注意到了，[存储层次图](#fig-3-memory-hierarchy)里有好几个缓存，标着 Level 1、Level 2、Level 3。一台计算机可以有多个缓存，每个缓存都是存储层次中更低层数据的**副本**。

考虑我们[前面](#sec-intro-sds)介绍过的苹果 A14 仿生芯片：

:::{embed} #fig-apple-a14
:::

L2 缓存位于集成电路上，通常紧挨着 CPU。图中标注的 System Level Cache（系统级缓存）很可能是一个 3 级缓存，由多个 CPU 核共享。[^system-level-cache]

[^system-level-cache]: 本课程不太讨论 L3 缓存。可以看 [Wikipedia](https://en.wikipedia.org/wiki/CPU_cache)。

:::{hint} IMEM 和 DMEM 就是缓存！

L1 缓存通常被分成两部分嵌入：**L1i**（指令内存）和 **L1d**（数据内存）。它们**恰恰**就是我们 [RISC-V 数据通路](#sec-state-elements)上的 IMEM 和 DMEM 块！
:::

1. **L1 缓存**（L1$[^cash-money]）：通常直接嵌入在 CPU 上，所以上图中没有标出。  
    * 大小：几十到几百 [KiB](#sec-iec-prefixes)。
    * 命中时间（见[缓存术语](#sec-cache-terminology)）：一个时钟周期或更短就能完成。
    * 缺失率（见[缓存术语](#sec-cache-terminology)）：1-5%
2. **L2 缓存**（L2$）：位于集成电路上，通常紧挨着 CPU。
    * 大小：几十到几百 MiB。
    * 命中时间：几个时钟周期
    * 缺失率：10-20%

[^cash-money]: 用 `$` 表示缓存是伯克利的发明。不是我 :-)

### 演示

要查出一台 Linux 机器上存储层次各组成部分的尺寸，可以用 `df` 和 `sysctl`。下面这些命令是在一台 Mac OS X 机器上运行的。

要确定**磁盘容量**，用 `df`。默认以块（block）为单位显示（例如行数）；加 `-h` 选项用 IEC 前缀（二进制），加 `-H` 选项用十进制前缀。

```bash
$ df -h
Filesystem        Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk3s1s1   460Gi    17Gi    38Gi    31%    427k  395M    0%   /
devfs            215Ki   215Ki     0Bi   100%     744     0  100%   /dev
...
$ df -H 
Filesystem        Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk3s1s1    494G     18G     40G    31%    427k  395M    0%   /
devfs             220k    220k      0B   100%     744     0  100%   /dev
...
```

要确定**缓存容量**和**内存容量**，用 `sysctl`。因为这个命令会列出系统内核的所有属性，所以我们把输出通过管道交给 `grep` 来取我们想要的东西。内存和缓存的默认单位是字节。

```bash
$ sysctl -a | grep hw.memsize
hw.memsize: 25769803776
hw.memsize_usable: 25143640064
$ sysctl -a | grep "hw.l.*size"
hw.l1icachesize: 131072
hw.l1dcachesize: 65536
hw.l2cachesize: 4194304
```

:::{exercise} 复习[二进制与十进制前缀](#sec-iec-prefixes)
:label: ex-cache-size

在上面的演示中，L2 缓存的大小是多少字节？
* **A.** 2 MB
* **B.** 2 MiB
* **C.** 4 MB
* **D.** 4 MiB
* **E.** 4 GB
* **F.** 4 GiB
* **G.** 其他
:::

:::{solution} ex-cache-size
:label: ex-cache-size-sol
:class: dropdown

**D**。

```{math}
\begin{aligned}
4194304 \text{ B} &= 2^{(\log_2{4194304})} \text{ B} = 2^{22} \text{ B} \\
&= 4 \cdot 2^{20} \text{ B} = 4 \text{ MiB}
\end{aligned}
```
:::

(sec-storage)=
## 存储

:::{warning} 本节内容不考，但是……

理解这一节对理解你自己的计算机是有帮助的。
:::

::::{note} 🎥 课程视频：存储
:class: dropdown

:::{iframe} https://www.youtube.com/embed/wyIVDnsG8g0
:width: 100%
:title: "[CS61C FA20] 第 28.1 讲 - 操作系统与虚拟内存导论：导论"
:::

::::

::::{note} 🎥 课程视频：真实的 CPU
:class: dropdown

:::{iframe} https://www.youtube.com/embed/isEHXkkPtE4
:width: 100%
:title: "[CS61C FA20] 第 27.4 讲 - 缓存 IV：真实的 CPU"
:::

::::
::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/MJwBmN8L2Lo
:width: 100%
:title: "[CS61C FA20] 第 29.2 讲 - 虚拟内存 I：物理内存与存储"
:::

::::

:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vR4TRAAB71WlQqQUetxcAhTBdq7QfT0xqjMlLU-qT0OH5GTiGZEUPqLNrroMw6Dg2ERrOyPfnJHIu2y/pubembed?start=false&loop=false
:width: 100%
:title: "幻灯片：走一遍存储与存储层次。访问[原始 Google Slides](https://docs.google.com/presentation/d/1dzVr8fWAnCVh8wSvONkBmx_bPnelngBnay_Mark2vT0/edit?usp=sharing)"
:::

文字版本很快就会写出来，但也没那么快。眼下，你需要知道下面这几种技术：

* 缓存使用 SRAM（静态随机访问存储器）。
* 一级存储是内存。所用的技术是 DRAM（动态随机访问存储器），通常就叫 RAM。
* 二级存储是磁盘。所用的技术是 SSD（固态硬盘），不过过去机械磁盘（硬盘）也很常见。
