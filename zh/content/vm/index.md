---
title: "虚拟内存与页"
---

(sec-virtual-memory)=
## 学习目标

* 解释虚拟内存的两个动机。
* 定义虚拟内存的术语：虚拟地址空间、物理地址空间、虚拟页号、物理页号、页偏移。
* 描述虚拟内存的两个关键特性：地址转换与分页内存。
* 解释为什么进程之间需要保护，才能让多个进程安全地共享内存。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/GxVWKgQsNBU
:width: 100%
:title: "[CS61C FA20] 第29.1讲 - 虚拟内存 I：虚拟内存的概念"
:::

::::


::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/0VQu0e8A8e4
:width: 100%
:title: "[CS61C FA20] 第29.4讲 - 虚拟内存 I：分页内存"
:::

::::

:::{warning} 回顾存储层次

到目前为止，我们已经分两节定义了存储层次（memory hierarchy）：

* [寄存器与内存](#sec-memory-hierarchy-early)：假设 CPU（连同寄存器）直接访问内存（主存）。
* [再说存储层次](#sec-memory-hierarchy)：把缓存插进层次中，位于 CPU 与内存之间。

:::

在前面的章节中我们已经看到，缓存（cache）为程序最近使用过的那部分代码和数据提供了快速访问。主存同样可以充当二级存储的"缓存"，也就是充当存储层次中更下面的一层，比如磁盘（如今是 SSD）。这个概念就是**虚拟内存（virtual memory）**：一种让每个进程[^process]都产生_幻觉_的手段——仿佛它访问的是完整的内存地址空间，而且这个空间完全归它自己所有。

[^process]: 进程（process）是指正在运行的程序。

虚拟内存有两个核心组成部分，本单元都会讨论。相关的术语我们边讲边定义。

* **虚拟地址（virtual address）**与**物理地址（physical address）**之间的**地址转换（translation）**。
* **页（page）**，作为虚拟地址空间和物理地址空间中的内存单位。

## 动机

虚拟内存有两个主要动机，这个概念是 1950 年代提出的（[Wikipedia](https://en.wikipedia.org/wiki/Virtual_memory)）。从历史上看，下面的动机 1 更重要。后来内存变得相对便宜，今天更有现实意义的是动机 2。在下面的标签页之间切换着看。

:::::{tab-set}

::::{tab-item} 动机 1：内存有限
:sync: vm-motivation-1

虚拟内存消除了"主存小而有限"带来的编程负担。没有虚拟内存，我们就会陷入 @fig-physical-mem-too-small 这样的情况。

:::{figure} images/physical-mem-too-small.png
:label: fig-physical-mem-too-small
:width: 100%
如果物理内存太小会怎样？
:::

在 @fig-physical-mem-too-small 中，主存是 1 GiB = $2^{30}$ 字节，比 RV32I 的程序地址空间还小（32 位体系结构，意味着 $2^{32}$ 字节 = 4 GiB 可寻址内存）。我们考虑这样一个场景：把地址空间低端的每个 $2^{30}$ 字节依次映射到物理 RAM 中可用的 $2^{30}$ 字节上。可是，访问地址空间更高处的地址（高于 `0x0FFFFFFF` 的地址）就会崩溃，因为那些位置根本不存在。
::::

::::{tab-item} 动机 2：共享内存
:sync: vm-motivation-2

虚拟内存让多个程序之间可以高效、安全地共享内存。没有虚拟内存，我们就会陷入 @fig-two-programs-same-mem 这样的情况。

:::{figure} images/two-programs-same-mem.png
:label: fig-two-programs-same-mem
:width: 100%
:alt: "示意图：两个相互独立的程序 Program 1 与 Program 2，各自对同一块共享物理内存中的同一地址 0x400 发起一次访存，说明在没有虚拟内存保护时，一个程序的数据可能覆盖另一个程序的数据。"
两个程序怎么共享同一块内存？

<!-- TODO 把这些图做得更好一些。配色有点浅 -->
:::

如果程序 1 把你的银行账户余额存放在地址 `0x400`，程序 2 把你的电子游戏得分存放在地址 `0x400`，我们也许可以乐观地希望：拿到 10000 的高分时会突然把你的账户余额覆盖掉。虚拟内存提供了进程之间的**保护与隔离**，让两个程序都能读写重叠的地址而互不影响。虽然一夜暴富听起来很爽，但如果所有进程都能访问共享地址上的数据，它们就可能破坏别的进程、导致崩溃。
::::

:::::

## 地址转换：虚拟地址与物理地址

本节定义虚拟内存中几个重要的术语。

::::{warning} 暂时假设没有缓存

如果假设存储层次中没有缓存，虚拟内存会好理解得多。这意味着存储层次中最多只有两份数据：一份在**主存**（一级存储）中，一份在**磁盘**（二级存储）上。我们会在[后面的小节](#sec-tlb)重新把缓存引进来。

:::{figure} images/ignore-caches-in-hierarchy.png
:label: fig-ignore-caches-in-hierarchy
:width: 70%
:alt: "简化的存储层次示意图：CPU 直接连接到主存和磁盘，中间没有画出缓存层，以便简化虚拟内存的初步讨论。"
目前先假设 CPU 与内存之间没有缓存。
:::

::::

在[前面的一节](#sec-address-space)中，我们把**地址空间（address space）**定义为某台机器上可寻址内存位置的假想范围。现在，我们更新这个定义，以区分**虚拟地址**和**物理地址**。

* **虚拟地址空间（virtual address space）**是程序执行访存指令（加载、存储以及取指令）时使用的地址空间。它是用户程序所知道的那组地址。
* **物理地址空间（physical address space）**是映射到主存中实际物理位置的那组地址。
* 我们把主存称为**物理内存（physical memory）**，以便与虚拟内存区分开。

虚拟内存意味着，运行时所有 32 位程序都会使用同一个 4 GiB 地址空间（地址 `0x00000000` 到 `0xFFFFFFFF`），如 @fig-illusion-of-virtual-address-space 所示。这意味着不同进程使用的虚拟地址可能冲突、重叠（也就是说，三个不同的进程可能都试图写虚拟地址 `0x50000000`）。

:::{figure} images/illusion-of-virtual-address-space.png
:label: fig-illusion-of-virtual-address-space
:width: 70%
:alt: "示意图：若干个相互独立的 32 位进程，每个进程都画有自己那份一模一样的 0x00000000 到 0xFFFFFFFF 虚拟地址空间，说明不同进程使用重叠的虚拟地址只是一种幻觉，由地址转换来消解。"
每个 32 位进程都用**虚拟地址**来寻址一个 32 位的**虚拟地址空间**。
:::

**地址转换**为进程之间的保护提供支持（动机 2）。当一个进程给出虚拟地址时，"内存管理器"[^memory-manager]把它转换成**物理地址**，然后就可以用这个物理地址去访问主存中某个物理位置上的数据。这样一来，三个不同进程的虚拟地址 `0x50000000` 会分别映射到物理内存中的三个不同位置。

[^memory-manager]: @fig-translate-to-physical-address 里那朵"内存管理器"云，是由硬件（内存控制器）和软件（操作系统）共同实现的。我们在[下一节](#sec-memory-manager)进一步讨论。

地址转换是把不同进程的虚拟地址空间映射到物理内存所提供的唯一物理地址空间的关键，如 @fig-translate-to-physical-address 所示。

:::{figure} images/translate-to-physical-address.png
:label: fig-translate-to-physical-address
:width: 70%
**物理地址**用于内存上可用的**物理地址空间**。处理器要访问内存中的某个位置，得由内存管理器[^memory-manager]把虚拟地址转换成物理地址。
:::

(sec-paged-memory)=
## 分页内存

要运行比主存更大的程序（动机 1），程序所需的大部分数据就必须存放在主存以外的地方。于是，运行一个程序所需的地址空间会分布在存储层次的两层上：**主存**和**磁盘**。

回想 Jim Gray 关于[局部性](#fig-3-locality)的时空类比。访问磁盘比访问内存慢四个数量级（1 ms 对 100 ns）。任何合理的虚拟内存实现，都应该用主存来存放时间上或空间上局部的数据，然后尽可能频繁地从磁盘取数据。此外，当确实需要访问磁盘时，会一次性传输相当大的一块数据，以减少反复付出昂贵的磁盘访问代价。

**分页内存（paged memory）**的概念占据主导地位。一次磁盘访问会把整页装入内存。页的_大小_应当大到足以摊薄高昂的访问时间（也就是说，远大于约 128 B 的缓存块和 4-8 B 的字）。典型的页大小在 4-16 KiB 之间。

每个系统只有一种页大小；虚拟内存和物理内存都是用这个页大小来切分成页的。

:::{figure} images/paged-memory.png
:label: fig-paged-memory
:width: 70%
虚拟地址空间被切分成页。每个虚拟页有一个**虚拟**页号，从低到高编号。
:::

课程用的 hive 机器页大小为 4 KiB，虚拟地址空间 48 位，[^why-48-bit]物理地址空间 39 位。[^why-39-bit]

```{code} bash
:label: code-hive-memory

$ cat /proc/cpuinfo
processor	: 0
...
address sizes	: 39 bits physical, 48 bits virtual

$ getconf PAGESIZE
4096
```

在 Apple M4 芯片上：

```{code} bash
:label: code-m4-memory
$ sysctl -a | grep virtual    
machdep.virtual_address_size: 47

$ getconf PAGESIZE
16384
```

[^why-39-bit]: 为什么物理地址是 39 位？根据 [Intel 的规格说明](https://www.intel.com/content/www/us/en/products/sku/129948/intel-core-i78700t-processor-12m-cache-up-to-4-00-ghz/specifications.html)，课程用的 hive 机器有 128 GiB 内存，按理说物理地址应该有 34 位宽。实际上，由于内存控制器的存在，物理地址空间并不总是精确对应物理内存的容量。可以在 [Super User](https://superuser.com/questions/944080/why-does-my-cpu-only-support-32gb-ram-when-it-has-39-address-bits) 上进一步了解。

[^why-48-bit]: 为什么虚拟地址是 48 位？课程用的 hive 机器是 Intel x86-64，按理说虚拟地址应该有 64 位宽。简单来说，64 位太大了，48 位就够用（256 TiB 的地址空间）。使用 64 位指针时，CPU 只读取低 48 位。可以在 [StackOverflow](https://stackoverflow.com/questions/6716946/why-do-x86-64-systems-have-only-a-48-bit-virtual-address-space) 上进一步了解。

地址转换把虚拟页号（VPN）映射到物理页号（PPN）。@fig-vpn-to-ppn 展示了把 32 位虚拟地址转换为 48 位物理地址的过程，其中页大小为 4 KiB（$= 2^{12}$ B）。

:::{figure} images/vpn-to-ppn.png
:label: fig-vpn-to-ppn
:width: 80%
每个 VPN 映射到一个 PPN。虚拟页和物理页大小相同，所以页偏移也相同。
:::

* 虚拟地址被分解为**虚拟页号（virtual page number, VPN）**和**页偏移（page offset）**。对于页大小为 4 KiB 的 32 位虚拟地址，VPN 是高 20 位，页偏移是低 12 位。
* 物理地址被分解为**物理页号（physical page number, PPN）**和**页偏移**。对于页大小为 4 KiB 的 48 位物理地址，PPN 是高 28 位，页偏移是低 12 位。
* 如 @fig-vpn-to-ppn 所示，无论物理内存比虚拟地址空间容量更小_还是_更大，虚拟内存的地址转换机制都同样适用。

:::{hint} 快速检查

假设一台 32 位机器，RAM 为 8 GiB，页大小为 16 KiB。
以下各项各占多少位？

1. 页偏移
1. 虚拟页号（VPN）
1. 物理页号（PPN）

:::

:::{note} 显示答案
:class: dropdown

1. 页偏移：= $\log_2$(16 KiB) = $\log_2(2^4 \times 2^{10})$ = 14 位

1. VPN = 32 - 14 = 18 位

1. PPN = $\log_2$(8 GiB) - 14 = $\log_2(2^3 \times 2^{30}) - 14$ = 33 - 14 = 19 位

:::

:::{hint} 快速检查

假设有一个 32 位虚拟地址空间，DRAM 为 16 GiB，页大小为 4 KiB。判断正误？

1. 共有 $2^{32}$ / $2^{12}$ = $2^{20}$ 个虚拟页号。
2. 共有 $2^{4} \times 2^{30} / 2^{12} = 2^{22}$ 个物理页号。
3. 虚拟地址是 32 位，其中低 12 位用来表示页偏移。
4. 虚拟页大小和物理页大小都是 4 KiB。
:::

:::{note} 显示答案
:class: dropdown

1. 正确
1. 正确
1. 正确
1. 正确
:::

:::{warning} 页是虚拟内存的内存单位

在给定机器上，虚拟页和物理页的**大小相同**。对于某个给定的虚拟—物理地址映射，虚拟页号和物理页号可能不同，但虚拟页偏移和物理页偏移**完全相同**。

:::

这种虚拟地址到物理地址的转换，我们在[下一节](#sec-vm-address-translation)讨论。
