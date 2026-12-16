---
title: "线程"
---

(sec-threads)=
## 学习目标

* 能定义线程（thread）、程序（program）和进程（process）。
* 能区分软件线程（software thread）与硬件线程（hardware thread）。
* 能解释操作系统（OS）如何（以及为什么！）进行上下文切换（context switch）。
* 能从高层解释单核处理器如何运行多线程程序，以及多核处理器如何加快这类程序的执行。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/86m2GDIlcxA
:width: 100%
:title: "[CS61C FA20] 第 33.3 讲 - 线程级并行 I：线程"
:::

::::

**线程（thread）**是**执行流（thread of execution）**的简称，它是一条指令流。**进程（process）**是一个正在运行的程序实例。一个进程可以由单个线程的执行构成，也可以由多个**并发（concurrently）**执行的线程构成。

线程是描述和思考并行的一种简便方式，但它的实现相当复杂，超出本课程的范围。不过，我们还是会讲一些细节，帮助你理解**线程执行模型（thread model of execution）**。

## 线程执行模型

(sec-thread-state)=
### 线程状态

每个线程都维护着 @fig-single-multi-thread 所示的状态：

* 它自己各寄存器的值（包括栈指针（stack pointer））
* 它自己程序计数器（PC）的值
* 与其他线程共享的内存（堆（heap）、全局变量）

:::{figure} images/single-v-multi-thread.png
:label: fig-single-multi-thread
:width: 90%
:alt: "并排的两个进程示意图：左边的进程框内只有一个执行线程，带单个栈和寄存器上下文；右边的进程框内包含多个线程，每个线程有自己的栈指针区域，但共享代码段与堆段。标注强调了哪些内容是被复制的、哪些是共享的。"

单线程进程与多线程进程的对比。
:::

### Fork-Join 模型

我们假设多线程进程按照 @fig-fork-join 中的**分叉-汇合模型（fork-join model）**运行：

:::{figure} images/fork-join-model.png
:label: fig-fork-join
:width: 100%
:alt: "Fork-join 时间线：主线程先串行推进，然后在一个 fork 点展开成若干并行的子段，这些子段并发执行，每段都有自己的标注区间，最后由一个 join 屏障把所有路径重新同步回主线程上的单一延续。竖直的同步线标出 fork 与 join 事件。"

主线程之外有多个并行任务时，fork-join 模型随时间的变化。**上图**：并行任务 I 由并发线程 A、B、C 组成；任务 II 由 A、B、C、D 组成；任务 III 由 A、B 组成。**下图**：主线程先 fork 出并行任务 I 的三个线程，然后 join；再 fork 出并行任务 II 的四个线程，然后 join；再 fork 出并行任务 III 的两个线程，然后 join，并结束执行。
:::

* "主线程（main thread）"顺序执行，直到遇到第一个并行任务区域。
* **Fork（分叉）**：遇到第一个并行任务区域时，主线程创建一组并行子线程，这些子线程执行到完成。
* **Join（汇合）**：子线程完成自己的并行任务区域后，会同步（synchronize）并终止，只留下主线程。主线程随后顺序执行，直到需要再 fork 出另一个并行任务区域。

::::{warning} 多线程程序在单核*和*多核系统上都能运行！

线程其实就是一条指令流，要完成某个任务就必须顺序地执行它。到现在为止，我们实际上一直把它叫作"程序"或"进程"。按上面的定义，多线程程序**在多核与单核体系结构上都**可以执行。

回顾一下我们在[前面小节](#sec-flynns-taxonomy)用过的术语：

:::{embed} #tab-hw-sw-parallelism
:::

线程让进程的不同部分可以**并发**执行。多核系统让多个线程可以**并行**执行。

::::

## 关于线程的一个警告

来自 UC Berkeley 荣休教授 Edward Lee：

> 尽管从顺序计算走到线程看起来只是一小步，
> 实际上它是一大步。线程抛弃了顺序计算最本质、最吸引人的几个性质：可理解性、可预测性和确定性。作为一种计算模型，线程极度不确定（nondeterministic），程序员的工作就变成了修剪这种不确定性。
>
> -- "The Problem with Threads." Edward Lee[^lee]

[^lee]: Edward A. Lee. "The Problem with Threads."
[Technical Report No. UCB/EECS-2006-1](http://www.eecs.berkeley.edu/Pubs/TechRpts/2006/EECS-2006-1.html). January 2006.
另见：_Computer_ 39, 5（2006 年 5 月），33–42。[DOI](https://doi.org/10.1109/MC.2006.180)

接下来几节我们就会看到，线程级编程很**难**。

## 在硬件上执行线程

非常抱歉，[^note-terminology]我们还要再引入一组术语，用来描述线程在硬件中是如何工作的：

* **软件线程（software thread）**是构成多线程进程的线程之一。我们口语里说"线程"时，通常指的就是软件线程。
* 每个核心提供一个（或多个）**硬件线程（hardware thread）**，由它实际执行指令。
* **活动线程（active thread）**是当前已映射到某个硬件线程上、正在执行的软件线程。所有不活动的软件线程都在等待，直到它们能够执行。

[^note-terminology]: 出自[前面的小节](#sec-flynns-taxonomy)："由于处理器设计突然转向并行，与并行相关的术语非常多（a LOT）。"

一个叫**操作系统（Operating System）**的特殊程序会把多个软件线程"复用"[^multiplex]到可用的硬件线程上。在操作系统的帮助下，单核 CPU 可以通过在多个线程之间分时共享处理器来"并发"执行许多线程，如 @fig-process-v-time-threads 所示。

[^multiplex]: **复用（multiplex）**的意思是把多个通道合并成一个共享通道（例如[多路选择器（MUX）](#sec-mux)）。在这里，可以把复用理解为多个软件线程"分时共享"同一个硬件线程的方式。

:::{figure} images/process-v-time-threads.png
:label: fig-process-v-time-threads
:width: 40%
:alt: "堆叠的时间线图，比较一个只含单线程的进程与另一个展开成多条控制流的进程。竖直的时间线显示程序计数器向前推进；多线程版本复制了指令指针的轨迹，或者在一个地址空间内显示出并发的执行段。"

在单核 CPU 上执行多个线程时，进程随时间的变化。
:::

(sec-context-switch)=
## 操作系统：线程上下文切换

```{embed} #sec-os-overview
```

在大多数现代计算机上，活动线程的数量远多于可用核心的数量，所以任何时刻大多数（软件）线程都处于空闲状态。操作系统负责（在诸多任务之中）通过一个叫**上下文切换（context switching）**的过程，管理哪个线程在哪个 CPU 上运行。

操作系统执行**线程上下文切换**主要有两个原因：

* 换出被阻塞（blocked）的线程（例如缓存缺失（cache miss）、用户输入、网络访问、磁盘访问）。操作系统切换到另一个线程，以免 CPU 长时间停在那里空转。
* 定时器（例如每 1 ms 切换一次活动线程）。操作系统切换到另一个线程，使得即使硬件线程有限，多个线程也能并发执行。

:::{note} 操作系统让线程得以并发
操作系统利用上下文切换，制造出"有许多活动线程正在并发执行"的错觉。
:::

要切换到进程中的另一个线程，操作系统会做下面这几件事：

1. 通过中断执行，把旧的软件线程从硬件线程上撤下来。把旧软件线程的状态保存到内存，例如寄存器的值（包括 PC 的值）和栈指针。因为同一进程中的线程共享内存，所以各种内存表都保留不动。[^vm]
1. 开始执行另一个软件线程。把它的状态装入硬件线程的寄存器（包括该线程的 PC 值）。然后通过读取 PC 的值（也就是新活动线程下一条指令的地址）来运行这个硬件线程。

[^vm]: 这里的"内存表"是个口语说法，指为了加速访存所需的、属于这个特定进程的所有额外信息。我们指的是缓存和[虚拟内存页表（page table）](#sec-virtual-memory)。

操作系统也可以执行上下文切换来复用不同的进程。进程上下文切换的细节我们留到[后面小节](#sec-context-switch-process)再讲

## 硬件多线程

到目前为止，我们一直认为**一个核心**上运行着**一个硬件线程**。有些体系结构支持**硬件多线程（hardware multithreading）**——即在同一个核心上运行多个硬件线程。

* **逻辑 CPU（logical CPU）**：实际上就是硬件线程的数量。
* **物理 CPU（physical CPU）**是真正的硬件核心数量，而由于多线程，每个核心都可能拥有多个逻辑 CPU。

Intel 芯片使用硬件多线程[^intel]，而许多现代 Apple 芯片不用。下面这条在我们的课程 hive 机器上运行的 `lscpu` 命令[^hive-lscpu]告诉我们：这台机器有六个物理核心，每核两个线程，总共 12 个逻辑 CPU。

```{code} bash
:label: code-hive-lscpu

$ lscpu
CPU(s):                   12
  On-line CPU(s) list:    0-11
Vendor ID:                GenuineIntel
  Model name:             Intel(R) Core(TM) 
                          i7-8700T CPU @ 2.40GHz
    CPU family:           6
    Model:                158
    Thread(s) per core:   2
    Core(s) per socket:   6
    Socket(s):            1
```

[^intel]: Intel 还用了另一个术语来描述硬件多线程：超线程（hyperthreading）。术语真多啊！！

[^hive-lscpu]: `lscpu` 还会列出这台机器可用的扩展：`pu vme de pse tsc msr pae mce cx8 apic sep mtrr pge mca cmov pat pse36 clflush dts acpi mmx fxsr sse sse2 ss ht tm pbe syscall nx pdpe1gb rdtscp lm constant_tsc art arch_perfmon pebs bts rep_good nopl xtopology nonstop_tsc cpuid aperfmperf pni pclmulqdq dtes64 monitor ds_cpl vmx smx est tm2 ssse3 sdbg fma cx16 xtpr pdcm pcid sse4_1 sse4_2 x2a pic movbe popcnt tsc_deadline_timer aes xsave avx f16c rdrand lahf_lm abm 3dnowprefetch cpuid_fault epb pti ssbd ibrs ibpb stibp tpr_shadow flexpriority ept vpid ept_ad fsgsbase tsc_adjust bmi1 avx2 smep bmi2 erms invpcid mpx rdseed adx smap clflushopt intel_pt xsaveopt xsavec xgetbv1 xsaves dtherm ida arat pln pts hwp hwp_notify hwp_act_window hwp_epp vnmimd_clear flush_l1d arch_capabilities ibpb_exit_to_user`

:::{warning} 硬件多线程不在本课程范围内

硬件多线程超出本课程的范围。你只需要知道它存在，这样才能看懂自己电脑的规格参数。更多信息请看课程视频。

:::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/_ZL8Z81yI5w
:width: 100%
:title: "[CS61C FA20] 第 33.4 讲 - 线程级并行 I：多线程"
:::

::::

简单说，硬件多线程模型如 @fig-hardware-multithreading 所示。这里每个核心可以同时运行多个线程。两个硬件线程共享缓存、ALU 单元等资源，但拥有各自独立的状态（PC、寄存器等）。这种设计搭上了"摩尔定律（Moore's Law）"的便车，因为晶体管多得很。

:::{figure} images/hardware-multithreading.png
:label: fig-hardware-multithreading
:width: 70%
:alt: "一个核心的框图，它对外提供多个硬件线程上下文，各有独立的 PC 和寄存器堆，同时共享执行单元与缓存，示意同时多线程或超线程式的重叠执行。"

硬件多线程：多个线程在同一个处理器中处于*活动*状态。
:::

硬件多线程降低了上下文切换的开销。当活动硬件线程遇到缓存缺失时，另一个硬件线程可以很快被换上来运行，直到原硬件线程需要的数据就绪。
