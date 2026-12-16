---
title: "体系结构的组成要素：处理器、寄存器与存储器"
short_title: "处理器、寄存器与存储器"
---

(sec-architecture-elements)=
## 学习目标

* 理解寄存器（register）是位于处理器内部的、极小极快的存储。在计算机的概念布局中，处理器和存储器是分开摆放的。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/mIDxHr5_sxo
:width: 100%
:title: "[CS61C FA20] 第 07.2 讲 - RISC-V 入门：体系结构的组成要素：寄存器"
:::

::::


::::{note} 🎥 课程视频 - 存储层次（memory hierarchy）
:class: dropdown

:::{iframe} https://www.youtube.com/embed/Vo2WL9acC5M
:width: 100%
:title: "[CS61C FA20] 第 08.2 讲 - RISC-V 的 lw、sw、判定 I：数据传送指令"
:::

看到 5:00 为止

::::

## 计算机的概念布局

要学一个 ISA，我们得先弄懂 @fig-von-neumann，它画出了计算机的概念布局：

* 一个**处理器**（processor，例如**中央处理器**，Central Processing Unit，简称 CPU），负责计算。处理器内部有一个**控制单元**（control unit）和一条**数据通路**（datapath）。数据通路的主要部件是**寄存器**和执行单元，后者通常叫**算术逻辑单元**（ALU）。这些细节我们[很快就讲](#sec-single-cycle)。
* **主存**（main memory），负责长期存放数据。
* **I/O 设备**，也就是输入/输出设备，像键盘、显示器等等。

:::{figure} ../great-ideas/images/von-neumann.png
:label: fig-von-neumann
:width: 100%
:alt: "冯·诺依曼式机器的框图：一个处理器方框里装着控制与数据通路，其中有 PC、寄存器和 ALU；主存用来存放字节；标注了地址、读数据、写数据和读写控制等箭头的连线把处理器与存储器接起来，另有独立的输入通路和输出通路接到存储器。"

基本的计算机布局（参见：[冯·诺依曼体系结构](https://en.wikipedia.org/wiki/Von_Neumann_architecture)）。
:::

## 寄存器

要紧的是，处理器被设计得_很快_。举例来说，如果一个处理器主频是 4 GHz，那它每个时钟周期就能对某些数据执行一次指令，也就是每 0.25 ns（纳秒）一次。这些数据在物理上也必须就放在处理器旁边！

想想光速（大约 $3.0 \times 10^8$ m/s），它从物理上决定了从某个物理位置取数据的最快速度。换句话说，取 10 cm 外的东西就已经要花 0.3 ns 了（幸好我们大多数集成电路芯片比这个距离小得多）。尽管如此，在所有现代体系结构里，我们至少有两处存放数据的硬件：

* **寄存器**，就位于处理器内部。这些硬件对象空间有限[^register-rv32]，但快如闪电；处理器用算术逻辑单元对这些数据做运算。
* **存储器**（memory），容量大得多[^memory-laptop]，位于处理器之外。访存通常假定大约需要 100 ns（@fig-3-locality）。处理器通过发出地址来与存储器通信，读出或写入数据。「使能」（enable）信号则额外保证：当我们只想读的时候，不会不小心改掉存储器的值；这一点我们后面再详细讲。

[^register-rv32]: RV32 体系结构上有 32 x 4B = 128 B 的寄存器数据。

[^memory-laptop]: 现代笔记本电脑上有 2-64 GB 的存储器。

:::{figure} ../great-ideas/images/3-locality.png
:label: fig-3-locality
:width: 100%
:alt: "延迟类比图：把从寄存器经缓存、RAM、磁盘到磁带的各存储层次，对应到逐渐增大的纳秒延迟上，并配上人头与校园、萨克拉门托、冥王星、仙女座星系这样的人类尺度时间与距离比喻。"

伟大思想 3：局部性原理 / 存储层次
:::

(sec-memory-hierarchy-early)=
## 存储层次

每个 ISA 都规定了硬件寄存器的固定数量，也规定了每个寄存器应当怎样用于指令执行。RISC-V 定义了 32 个寄存器；更多内容见[下一节](#sec-rv32i-registers)。

回忆一下主要的存储层次那张图（@fig-3-memory-hierarchy）：

:::{figure} ../great-ideas/images/3-memory-hierarchy.png
:label: fig-3-memory-hierarchy
:width: 100%
:alt: "存储层次的金字塔：窄的顶端是 CPU 核、寄存器和 L1 到 L3 缓存，中间是 DRAM 主存，宽的底部朝向 SSD、闪存、磁盘和虚拟内存，每一层都标注了速度、成本与容量。"

伟大思想 3：局部性原理 / 存储层次
:::

最顶上，是带寄存器的处理器核。在单独一块芯片上，通常放着主存，它用 DRAM（Dynamic Random Access Memory，动态随机存取存储器）实现。你可能听过 DDR3、DDR4、DDR5 之类的说法，或者高带宽内存（High Bandwidth Memory，HBM）。DRAM 虽然快，但远没有寄存器那么快。在合理的价位上，花几十美元就能买到好几 GB，容量算中等。

物理规律决定了**越小越快**。寄存器和存储器之间的差距_究竟_有多大？一个处理器的寄存器总容量只有大约 128 字节，而一台笔记本可能有 2 到 64 GB 的 DRAM，一台服务器则可能有一 TB。另一方面，如果按延迟来算，寄存器比 DRAM 快大约 50 到 500 倍。

我们回到 @fig-3-locality 里 Jim Gray 的存储延迟类比[^great-ideas]。换个说法——如果从你脑袋里的寄存器取一份数据要花一分钟，那么从存储器取（慢 100 倍）就像**开车去萨克拉门托**拿一张你忘带的纸。如果差距是 500 倍，那就好比开车去洛杉矶再开回来。就为了取一条孤立的数据，这代价也太大了！

[^great-ideas]: 到某个时候，我们会回头把这些内容补写进「伟大思想」（也就是我们那节导论课）里去。 <!-- TODO -->

我们只有很少几个寄存器——它们极快，而且和处理器核抢同一块宝贵的芯片面积，所以极其昂贵。因此，设计一个 ISA（以及相应的体系结构），就涉及一场小心翼翼（？）的探戈（？）：尽量在寄存器里对数据做运算，同时把次数有限、但每次都很沉重的访存和访盘行程间隔开。这场小心翼翼的探戈，我们在[后面一节](#sec-memory-hierarchy-revisited)再回来讲。
