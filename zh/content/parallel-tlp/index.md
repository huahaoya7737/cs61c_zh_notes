---
title: "MIMD 体系结构"
---

(sec-mimd)=
## 学习目标

* 能指出多核处理器（multicore processor）的关键组成部分：多个核心（core），各自独立地执行指令流，但共享内存。
* 知道在多核处理器中，各核心拥有独立的 L1/L2 缓存，但通常共享 L3 缓存。
* 能举出不同并行计算系统的例子，例如多核、数据中心（datacenter）、超级计算机（supercomputer）。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/iPRzpX4MKj8
:width: 100%
:title: "[CS61C FA20] 第 33.1 讲 - 线程级并行 I：并行计算机体系结构"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/Fern5BEcdlg
:width: 100%
:title: "[CS61C FA20] 第 33.2 讲 - 线程级并行 I：多核"
:::

::::

本课程的目标之一，是教你如何写出足够好的程序来提升性能。我们建议复习[处理器性能铁律（Iron Law of Processor Performance）](#sec-iron-law)，它指出了缩短程序执行时间的几个不同切入点：

```{embed} #eq-iron-law
```

要提升性能，我们可以按下面几种思路来设计体系结构：

1. **提高时钟频率（clock rate）** $f_s$，从而缩短每个时钟周期的时间。如果你是正在搭建系统的计算机工程师，想提升性能，第一件想做的事大概就是调"心率"——把时钟速度的旋钮拧上去。

    以今天的技术水平，我们已经摸到了实际可用的上限——通用计算机大约 5GHz。我们基本上就停在这里了，原因是功耗（power dissipation）和**功耗墙（power wall）**，也就是说，我们根本没办法把这些芯片散热到能再快很多的程度。见 @fig-moores-multicore。
1. **降低 CPI**（每指令周期数，cycles per instruction）。既然无法提高完成单条指令的速度，我们就转而考虑在同一个周期内完成多条指令。我们简单讨论过**指令级并行（instruction-level parallelism）**[^ilp]；在本单元中，我们还介绍了 [SIMD 体系结构](#sec-simd)，即一条指令操作多路数据流。SIMD 可以看作在一个周期内完成多条指令的一种方式。

1. **同时执行多个任务**。在铁律之外，我们还可以利用**多个 CPU** 来执行相关或不相关的任务（见[下文](#sec-task-plp)）。

1. **以上全都做**：高时钟频率、SIMD，以及多个并行任务。

[^ilp]: ILP 体系结构：[超标量处理器（superscalar processor）](#sec-superscalar)的 CPI 小于 1。流水线（pipelining）不会让 CPI 变大，但会大幅提高时钟速度。

:::{figure} images/moores-multicore.png
:label: fig-moores-multicore
:width: 100%
:alt: "多折线时间序列图，标题为 50 Years of Microprocessor Data，比较了数十年间晶体管数量、单线程性能、时钟频率与核心数量的变化，数据来源为 Karl Rupp 的微处理器趋势数据。"

50 年微处理器数据。来源：[Karl Rupp: 42 Years of Microprocessor Trend Data](https://www.karlrupp.net/2018/02/42-years-of-microprocessor-trend-data/)，2018 年。[GitHub 源码](https://github.com/karlrupp/microprocessor-trend-data/tree/master/50yrs)。
:::

本节我们讨论如何把单个程序及其数据切分到并行空间里。我们会介绍两个紧密相关的概念：

* （本节）**多核**系统：一个系统中有多个可以同时运行的处理器（也就是**核心（core）**）；以及
* （下一节）**多线程**：一个程序拥有多路可以同时运行的指令流。

别急着往前跑。我们先把注意力只放在**硬件**这一层：多核。

```{embed} #fig-great-idea-new-school
```

## 多核处理器

本课程关注的是我们手机、手表和电脑里的**多核机器（multicore machine）**。**多核处理器（multicore processor）**在单个集成电路（integrated circuit）上集成了多个处理器（"**核心**"）。2020 年代初 iPad 和 iPhone 上使用的 Apple A14 芯片就是这样一个多核系统。在下图中可以看到，每个核心都标注为 CPU（中央处理器，central processing unit）。

```{embed} #fig-apple-a14
```

(sec-task-plp)=
### 多核处理器的使用场景

多核处理器有两种常见用法：

* **划分工作（partition work）**：把单个任务的工作分给几个核心。例如，每个核心负责一个大矩阵乘法（matrix multiplication）的一部分。本课程重点关注这类应用。
* **作业级并行（job-level parallelism）**：各核心处理互不相关的问题，运行在不同核心上的进程之间几乎不通信、甚至完全不通信。例如，HTTP 网页请求被分发到不同核心上处理，一个核心跑 Google Slides，另一个核心跑 Twitch。[^cs162]

[^cs162]: 想进一步了解作业级并行（也叫**进程级并行（process-level parallelism）**），可以去看我们的高年级操作系统课程。

(sec-multiprocessor)=
### 多核执行模型

**多核执行模型（multicore execution model）**（有时也叫多处理器执行模型）有两个组成部分：

1. 每个处理器（核心）独立于其他处理器（核心）执行一条**指令流（stream of instructions）**，也就是**线程（thread）**。我们在[后面的小节](#sec-threads)讨论线程。

    * 每个核心有自己的数据通路（datapath）：PC、寄存器、ALU 等。
    * 每个核心有自己的一套高层缓存：L1 和 L2 缓存。
1. **共享内存模型（shared memory model）**：所有处理器（核心）访问同一块共享内存。我们在[后面的小节](#sec-cache-coherency)讨论缓存一致性（cache coherence）。

    * 所有核心共享主存（primary memory，DRAM），有时还共享 L3 缓存。
    * 优点：处理器（核心）可以通过向共享内存中的公共位置存储、从公共位置加载来协调与通信。芯片上也可以只放一个 DRAM 单元。
    * 缺点：处理器之间的通信必须走较慢的 DRAM 介质；回想我们那个[延迟类比](#fig-3-locality)，这条瓶颈就像每次核间通信都要"去一趟萨克拉门托"。核心之间的同步（synchronization）[^synchronization]会强制执行过程出现一定程度的串行化，而[阿姆达尔定律（Amdahl's Law）](#sec-amdahls-law)终究会让任何多核性能收益走到尽头。

[^synchronization]: 同步（synchronization）指的是多个执行线程（常常位于不同核心上）试图协调如何在同一时刻读／写同一处位置。我们在[后面的小节](#sec-data-race)会看到，同步会强制执行过程出现一定程度的串行化。

[^multicore-terminology]:（抠字眼的脚注）微处理器（microprocessor）是单个集成电路上的一个处理器。多处理器（multiprocessor）就是[上面](#sec-multiprocessor)描述的那种执行模型。所以**多核处理器**其实应该叫"多处理器微处理器"，但如今大多数人用的是前者，因为后者名字重复啰嗦。为什么多处理器的术语这么乱？因为并行处理里许多相关的想法是同时被研究出来的，而现在它们全都在用。

@fig-multicore-model 展示了这个模型。处理器 0 和处理器 1 就是这颗双核多核处理器里的两个核心。

:::{figure} images/multicore-model.png
:label: fig-multicore-model
:width: 90%
:alt: "多核处理器布局图的近视图：两个或多个带标注的核心、私有的 L1 缓存、共享的末级缓存或系统代理，以及简化为方框的时钟或电源域。核间通信路径说明了共享同一块硅片的硬件线程与各自独立芯片之间的区别。"

多核处理器执行模型强制采用共享内存模型。
:::

:::{note} 查看 @fig-multicore-model 的解释
:class: dropdown

* 每个核心有自己的数据通路，以及自己的控制单元、自己的程序计数器、自己的寄存器堆（register file）。因此每个核心都能完全自主运行；一个核心可以执行 `add`，同时另一个核心用完全独立的寄存器执行 `sub` 指令。
* 两个核心访问同一块内存（也就是说，我们不需要把内存硬件翻倍）。[^vm] 这就是**共享内存模型**。
* 两个核心还访问同一个 I/O 接口。

[^vm]:  @fig-multicore-model 里没有画出缓存，但每个核心都会有自己的 L1 和 L2 缓存。我们在后面的小节讨论[虚拟内存](#sec-virtual-memory)。
:::

本章探讨多核系统的设计：

1. 这个多处理器应该支持多少个处理器（核心）？

    * 取决于目标工作负载（workload）。
    * 大多数系统：多个"在约束条件下能拿到的最好的单核"。
    * 功耗敏感的系统（例如手机）：把"几个最好的单核"和"几个最省电的单核"放在同一颗芯片上。2026 款 MacBook 用的 Apple M4 芯片就是这么设计的：[^apple-m4]

    ```{code} bash
    $ sysctl -a | grep "physicalcpu:"
    hw.perflevel0.physicalcpu: 4
    hw.perflevel1.physicalcpu: 6
    hw.physicalcpu: 10
    ```

1. 不同处理器（核心）如何共享数据？通过共享内存多处理器，如[上文](#sec-multiprocessor)所述。

1. 不同处理器如何协调／通信？等我们讲到[同步](#sec-locks)时会再多谈。从高层看：

    * 内存中的共享变量，以及加载／存储（load/store）指令
    * 通过同步原语（synchronization primitive，例如锁（lock））来协调对共享数据的访问，这些原语一次只允许一个处理器访问

[^apple-m4]: 想更多了解 Apple 的性能核与能效核，可以看[维基百科](https://en.wikipedia.org/wiki/Apple_M4)以及 2024 年 Apple 的新闻稿 ["Apple introduces M4 Pro and M4 Max"](https://www.apple.com/newsroom/2024/10/apple-introduces-m4-pro-and-m4-max/)。

## 更多并行计算系统

并行存在于不同的尺度上——并不限于本课程讨论的多核系统。

从历史上看，**并行计算系统（parallel computing system）**主要指**分布式计算系统（distributed computing system）**：多台机器通过以太网（Ethernet）连起来，共同处理一个事先切分好的作业的各部分。如今，分布式计算系统指的是**超级计算机**和**数据中心**。前者是国家实验室里成排的大规模服务器机架，用来大量处理浮点数据，做气候模拟、神经网络等等。[^savio] 后者则是今天支撑我们云计算框架的系统。

[^savio]: 可以看看 UC Berkeley 的 [Savio 超级计算机](https://research-it.berkeley.edu/services-projects/high-performance-computing-savio)。

:::{figure} images/datacenter-google.jpg
:label: fig-datacenter-google
:width: 80%
:alt: "Google 数据中心走道的宽幅室内照片，两侧是一排排服务器机架、线缆桥架与顶部照明，地点在爱荷华州 Council Bluffs。"

位于爱荷华州 Council Bluffs 的 Google 数据中心。[Google Europe Blog 2012](https://europe.googleblog.com/2012/10/googles-data-centres-inside-look.html)，[数据中心照片库](https://datacenters.google/discover-more/photo-gallery/)。
:::

想进一步了解**仓库级计算（warehouse-scale computing）**，可以看本课程的加餐讲座。
