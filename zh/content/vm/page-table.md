---
title: "页表设计"
---

(sec-page-table)=
## 学习目标

* 描述虚拟内存系统的设计：放置策略、替换策略与写策略。
* 描述虚拟内存如何实现保护机制。
* 描述页表项（page table entry）所跟踪的状态位（status bit）。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/Rc73MpGzZuM
:width: 100%
:title: "[CS61C FA20] 第 29.5 讲 - 虚拟内存 I：缺页"
:::

::::

## 虚拟内存系统设计

回想一下，我们在[此前的某一节](#sec-cache-terminology)介绍缓存（cache）时，曾经大篇幅讨论过设计上的取舍。物理内存（physical memory）不过是存储层次（memory hierarchy）中的又一层——只不过现在，内存扮演的是磁盘的"缓存"。因此我们下面重新审视这些设计问题，只不过这次针对的是我们的虚拟内存（virtual memory）系统：

(sec-vm-design-policy)=
:::{note} 虚拟内存的设计策略

下面我们用虚拟内存的术语，重新表述[缓存的设计问题](#sec-cache-design-policy)。

1. **放置策略（Placement policy）**：一个{del}`block` _页_ 可以放在{del}`the cache` _内存_ 里的什么位置？这个{del}`block` _页_ 能与哪个{del}`cache entry` _物理页号_ 相关联？
1. **识别（Identification）**：如果一个{del}`block` _页_ 确实在{del}`the cache` _内存_ 里，怎么找到它？{del}`Identification is closely tied with placement policy.`
1. **替换策略（Replacement policy）**：发生{del}`miss` _缺页_ 时，应该替换掉哪一个{del}`block` _页_？
1. **写策略（Write policy）**：发生写操作时该怎么办？
:::

:::{warning} 尽量减少缺页

我们也可以为虚拟内存算出一个"缺失率"：每访问一次内存发生缺页的频率。缺页最昂贵的代价是时间：一次磁盘访问的时间。

虚拟内存设计的首要目标，就是把缺页降到最少。

:::

:::{tip} 动手试试

复习一下缓存的设计取舍：

* [相联度](#sec-cache-associativity)（放置策略）
* [替换策略](#tab-cache-replacement)
* [写策略](#tab-cache-write)

然后展开下面的讲解。

:::

:::{note} 页的放置策略
:class: dropdown
绝大多数虚拟内存系统都选择把这个代价压到最小，因此允许页被放在主存中的_任意_位置。

用[缓存的相联度](#sec-cache-associativity)这套术语来说，这种页的放置策略就是全相联（fully associative）。与缺页的代价相比，这种策略的成本可以忽略，原因有两点：(1) 时间上的惩罚主要由磁盘访问决定；(2) 放置算法由软件决定，而不是由硬件实现（参见["内存管理器"](#sec-memory-manager)）。

:::

:::{note} 页的识别
:class: dropdown

一个页的位置，是通过访问页表（page table）取得物理页号来确定的。参见本节讨论的两种情形。
:::

:::{note} 页的替换策略
:class: dropdown
几乎所有虚拟内存系统都尽力替换**最近最少使用（least recently used，LRU）**[^lru]的页，以获得最好的时间局部性。前面说过，压倒一切的准则是把缺页降到最少。相对于缺页的代价，为了维护"最近最少使用"信息而付出的软硬件成本是很小的。

[^lru]: 确切地说，_Computer Architecture_ 附录 B 中写道："很多处理器提供了一个_使用位_（use bit）或_引用位_（reference bit），只要某个页被访问，这一位在逻辑上就被置位。……操作系统会周期性地清除这些使用位，之后再记录下来，从而能够判断某一段时间内哪些页被访问过。通过这种记录方式，操作系统可以挑出一个属于最近最少被引用的页。"
:::

:::{note} 写策略
:class: dropdown

虚拟内存系统的写策略永远是**写回（write-back）**。说到这里，我们大概已经像一张跳了针的{del}`disk` 唱片了，但为了保险起见再说一遍：磁盘访问_非常昂贵_。写直达（write-through）策略每次写都要访问磁盘，因此不可行。

:::

## 页表详解

在这一节里，我们把[此前某一节](#sec-vm-address-translation)关于地址转换的页表简述展开来讲：

:::{note} 页表简介
:label: block-page-table-brief

页表记录着给定进程的 VPN 到 PPN 的映射关系。每个进程有一张页表。

* 页表中的每个表项，对应该进程的一个虚拟页号（VPN）。
* 如果某个页在内存中，对应的表项就是有效的，并且存有相应的物理页号。否则，表项里可能是一堆垃圾数据，访问这个表项应该触发一次缺页。

在本课程中，一个进程的页表项数，等于该进程虚拟页的总数。[^hierarchical-pt]

[^hierarchical-pt]: 本课程假定页表只有单级。实际系统中会使用多级（层次式）页表来减小页表的大小。更多内容见[扩展章节](#sec-hierarchical-page-table)。
:::

请看 @fig-page-table 中的页表布局。页表实际上就是"一个巨大的数组"，**每个虚拟页号对应一个表项**。**有效**的表项表示该页在内存中，而每个有效表项都带有一个物理页号，访存时可以用它拼出物理地址。每个表项还带有状态位，我们在下面讨论。

:::{figure} images/page-table.png
:label: fig-page-table
:width: 65%
每个进程都有一张页表。
:::

:::{warning} 页表的大小

在本课程中，一个进程的页表项数等于该进程虚拟页的总数。

:::

:::{hint} 快速自测

**判断对错？** 页表是一种缓存。

:::

:::{note} 显示答案
:class: dropdown

**错**。页表是一张查找表，**不是**缓存。

回想[此前的某一节](#sec-memory-hierarchy)：缓存中存放的是存储层次中较低层数据的**一部分副本**。页表不满足这个定义，理由有好几条。

* 页表的一个表项里存放的是**地址**转换关系；它**不**存放（程序的）数据。
* 每一个虚拟页号在页表里都有一个表项。页表本身就是所有可能的转换关系的集合；它不是谁的严格子集。

:::

:::{hint} 快速自测

假设一个进程有 32 位的地址空间。如果页的大小是 16 KiB，页表项是 4 B（用来存放物理页号和状态位）：

1. 页表的总大小是多少？
1. 如果 L1 缓存是 128 KiB，页表能放进缓存吗？

:::

:::{note} 显示答案
:class: dropdown

1. 如果页的大小是 16 KiB = $2^{4}2^{10}$ B，那么虚拟页号和页偏移（page offset）分别占据虚拟地址的高 18 位和低 14 位。

    本课程的假设是每一个虚拟页号都对应一个页表项。于是页表的总大小是 $2^{18} \cdot 4 B$ = $2^{20}$ B = 1 MiB。

1. 页表太大了，放不进缓存。页表必须存放在内存里！
:::

:::{warning} 实际中的页表大小

页表的大小可能相当可观。在刚才的例子里，一张 1 MiB 的页表要占掉 64 个 16 KiB 的页——即便这个进程才刚启动、一个数据页都还没载入！

在实际系统中，会用**多级（层次式）页表**来减小页表的大小。更多内容见[扩展章节](#sec-hierarchical-page-table)。
:::

## 用虚拟内存实现保护

每个正在运行的进程都有一张专属的页表。在 @fig-page-table-process-share 中，有三个进程正在运行（要么正在处理器上运行，要么在等待被运行和完成）。每个进程各有一张独立的页表，每个有效的页表项，都把该进程的一个虚拟页映射到内存中的一个物理页。

:::{figure} images/page-table-process-share.png
:label: fig-page-table-process-share
:width: 100%

三个进程各有一张页表，页表中有效的表项映射到物理内存中不同的页。进程之间可以通过[写保护](#sec-vm-write-protection)机制共享物理页。
:::

记住，虚拟内存的一个关键动机，就是让多个进程能够**安全地**共享同一个主存。下面我们突出强调内存保护的几个关键机制：[^wiki]

1. 虚拟内存系统灵活的放置策略意味着，分配给某个进程的物理页不必在内存中按顺序排列。这种映射是由"内存管理器"（也就是[操作系统](#sec-memory-manager)）刻意决定的：它安排好页表，使得所有_不该_在进程之间共享的虚拟页，都映射到互不相交的物理页。
1. 我们在 @fig-page-table-process-share 中也能看到，有些进程可以共享物理页。页表项中的[写保护位](#sec-vm-write-protection)（write protection bit，又称写访问位）可以让两个进程之间进行有限的数据共享。
1. 物理内存的某些部分可以被标记为_受保护_的地址空间，只有[操作系统](#sec-memory-manager)的超级用户态（supervisor mode）才能访问。页表就放在这块受保护的地址空间里，以保证用户进程无法修改任何页表（包括它自己的页表）。

[^wiki]: 关于内存保护，可以阅读[维基百科](https://en.wikipedia.org/wiki/Memory_protection)上的条目。

:::{warning} 每个进程一张页表
:label: block-ptbr

内存里（受保护的地址空间里）可以存放多张页表，但在任意给定时刻，一个核上只能运行一个进程。为了确定当前用的是哪张页表，CPU 有一个特殊寄存器，叫做**页表基址寄存器（page table base register）**[^rv-sptbr-satp]，里面存放着当前进程页表的起始物理地址。

[^rv-sptbr-satp]: 在较早的 RISC-V 版本中，页表基址寄存器叫做 SPTBR（其中 "S" 表示 "Supervisor"）。V1.10 把名字改成了 SATP（Supervisor Address Translation and Protection）。参见 [Volume II: RISC-V Privileged ISA Specification](https://docs.riscv.org/reference/isa/priv/priv-preface.html)。

:::

## 状态位

页表状态位有两个作用：(1) 落实虚拟内存设计中的各种选择；(2) 提供进程隔离。

### 有效位

页表项用一个**有效位（valid bit）**来标明该页是在内存（DRAM）里，还是只在磁盘上。每次访存时，先检查页表项是否有效。

* 如果有效位**已置位**（on），说明该页在内存中。这时可以读出表项里的物理页号，用于地址转换。
* 如果有效位**未置位**（off），说明该页在磁盘上。这时会触发一次[缺页异常](#sec-memory-manager)。过一段时间，这个页会从磁盘复制到内存。由于这个页现在已经在物理内存里了，它对应的页表项（以该页的虚拟页号为索引）就会被更新：填入物理页号，并把有效位置位。

### 脏位

虚拟内存系统采用写回策略，绝大多数系统是靠在页表项里跟踪一个脏位（dirty bit）来实现的。当某个页被替换出去时，检查它页表项里的脏位。

* 如果脏位**已置位**，就把要换出的页写回磁盘。
* 如果脏位**未置位**，就不做磁盘写。

在[按需调页](#sec-demand-paging)（demand paging）系统中，新建的页表所有有效位都是未置位的（off）。

(sec-vm-write-protection)=
### 写保护位

地址转换这一特性让多个程序可以方便地共享内存，例如它们用的是同一份 `<stdlib.h>` 库代码。要做到这一点，只需在两张页表里各把对应的表项指向同一个物理页。

@fig-page-table-process-share 给出了一个例子。橙色页表的第一个表项与绿色页表的最后一个表项共享同一份表项内容。这样一来，两个进程就可以用不同的虚拟页号，访问内存中的同一个物理页。

**写保护位（write protection bit）**，也叫**写访问位（write access bit）**，可以保护一个页不被写入。这使进程之间能够以有限的方式共享信息。P&H 第 5.7 节写道："为了让另一个进程（比如说 P1）读取进程 P2 拥有的某个页，P2 会请求操作系统在 P1 的地址空间里为一个虚拟页建立一个页表项，指向 P2 想要共享的那个物理页。如果这是 P2 的意愿，操作系统可以用写保护位来阻止 P1 写这份数据。"常见的写保护应用有库代码、系统数据等。

如果某个进程违反写保护策略，试图写入一个受保护的页，就会触发一次操作系统异常。想进一步了解"内存管理器"，见[这一节](#sec-memory-manager)。

(sec-hierarchical-page-table)=
## 层次式页表

:::{warning} 本部分内容不考

请看下面的课程视频。更多细节参见 CS 152 和 CS 162，或者这份 [Cornell CS4410 2017 暑期课程讲义](https://www.cs.cornell.edu/courses/cs4410/2017su/)：

* [层次式页表](https://www.cs.cornell.edu/courses/cs4410/2017su/lectures/lec11-pagetable.html)，也就是把页表本身也分页
* [反置页表](https://www.cs.cornell.edu/courses/cs4410/2017su/lectures/lec12-ipt.html)。这个名字有点名不副实，不过它的每个表项对应一个物理页的位置（因此反置页表的大小等于内存中物理页的总数）。把虚拟页号和进程 ID 一起做哈希，就能确定可能对应的物理页集合。
:::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/GProRp1gjj0
:width: 100%
:title: "[CS61C FA20] 第 30.1 讲 - 虚拟内存 II：层次式页表"
:::

::::
