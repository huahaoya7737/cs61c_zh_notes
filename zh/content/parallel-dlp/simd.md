---
title: "SIMD 体系结构"
---

(sec-simd)=
## 学习目标

* 解释逐元素向量加法与逐元素向量乘法为什么是 SIMD 运算。
* 理解 SIMD 的 ISA 是对基础整数/浮点 ISA 的扩展。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/pSkO2Fi9Q0o
:width: 100%
:title: "[CS61C FA20] 第 32.4 讲 - Flynn 分类法、SIMD 指令：SIMD 体系结构"
:::

::::

本节我们讨论 **SIMD 指令**（单指令多数据，Single-Instruction, Multiple Data），它有时也被称为**向量指令（vector instructions）**。虽然我们不会亲手搭一个 SIMD 体系结构，但我们会看到程序员如何利用 SIMD 体系结构来提升性能。

## 数据级并行

SIMD 体系结构通过同时操作多条数据流来利用**数据级并行（Data-Level Parallelism，DLP）**。SIMD 指令不是一次对一个数做运算，而是一次对多个数做运算，而且是在一个时钟周期内完成。

**SIMD 加法**：@fig-simd-add 把 SIMD 加法与标量加法做了对比。在标量这一侧，我们取出一条 `add` 指令，把它作用在一对操作数 `A` 和 `B` 上。在 SIMD 这一侧，我们做的是**向量加法（vector add）**：我们仍然只取出一条 `add` 指令，但现在对向量 `A` 和 `B` 逐元素地做向量加法。对 @fig-simd-add 中 8 个元素的**向量（vector）**来说，向量加法因此是在 8 对操作数（“多数据”）上做*一*次加法（“单指令”）。

:::{figure} images/simd-add.png
:label: fig-simd-add
:width: 90%
:alt: "SIMD 加法与标量加法的并排对比。左侧：八条并行通道画成成对的片段，因此一条 add 指令一次更新八个独立的和。右侧：一条 add 只作用于一个 A 操作数和一个 B 操作数，产生一个结果。标注与通道分组清楚表明 SIMD 把取指与发射的开销分摊到许多数据元素上，而标量每条指令只产出一个结果。"

（左）SIMD 加法；（右）标量加法。
:::

**SIMD 乘法**：一种常见的向量运算是把某个系数向量 `c` 与某个数据向量 `x` 逐元素相乘。这在标量模式下可以用循环实现（@fig-simd-mul），而向量乘法同样是一次取出一条乘法，把它作用到向量中多对操作数上。

:::{figure} images/simd-mul.png
:label: fig-simd-mul
:width: 90%
:alt: "上半部分：Python、C 和 Snap! 中演示向量化乘法写法的简短代码片段。下半部分：示意图，四条并排的操作数通道送入逐元素乘法，再汇入一个四路宽的结果寄存器块。这种并置说明一次向量化乘法对应多个同时执行的标量乘积。"

（左）SIMD 乘法；（右）标量乘法。
:::

:::{note} SIMD 的性能提升

* 我们不必多次取指和译码同一条指令，而只取指、译码一次。
* 向量运算（例如逐元素加法、逐元素乘法）在不同数据流之间是相互独立的。在 @fig-simd-mul 中，某一对操作数相乘的结果不会影响同一向量内另一对操作数相乘的结果。
* 由于空间局部性（spatial locality），访存可以流水化/并发进行。我们可以从存储层次中一次加载一整块数据，并行地在这一块上运算，然后一次性地把这块数据写回存储层次。

:::

## SIMD 体系结构的历史

向量体系结构和 SIMD 体系结构[^vector-vs-simd]已经存在很久了。最早为人所知的 SIMD 机器是 1957 年 MIT 林肯实验室的 TX-2。TX-2 能够处理完整的 36 位宽数据，也可以把它拆成两个 17 位操作数，或拆成四个 9 位操作数。[^bits]

[^vector-vs-simd]: SIMD 体系结构与向量体系结构是不同的，不过二者的区别超出本课程范围。给好奇的读者：多数现代向量体系结构支持一种 “reduce-add” 运算，它把向量中的各元素相加成一个标量结果。SIMD 体系结构不支持这类产生标量结果的运算。引自 [Wikipedia](https://en.wikipedia.org/wiki/Vector_processor)：“纯（固定宽度、无谓词）SIMD 常被误称为‘向量’（因为 SIMD 处理的数据恰好是向量）。”

[^bits]: 记住，标准化的字节/字在那时候还不存在。

:::::{grid} 2
::::{grid-item}
:::{figure} images/simd-ext.png
:label: fig-simd-ext
:width: 100%
:alt: "合成幻灯片：一边是早期与 SIMD 相关系统的横向时间线（包括 MIT 林肯实验室 TX-2 的里程碑），另一边是一张小表格，汇总与这些系统同时代的寄存器宽度或内建函数寄存器系列。时间线刻度和表头足够清楚，能在硬件能力旁边呈现时间上的推进。"

最早的 SIMD 扩展：MIT 林肯实验室 TX-2，1957 年。
:::
::::

::::{grid-item}
:::{figure} images/simd-tx2.png
:label: fig-simd-tx2
:width: 100%
:alt: "MIT 林肯实验室 TX-2 存储体硬件的黑白照片：一排排机柜框架、线束和指示灯部件，是 20 世纪 50 年代末典型的机器样貌。这张照片把早期分体式算术的历史讨论落在真实的物理设备上。"

TX-2 计算机的存储体。MIT 林肯实验室。[来源](https://www.billbuxton.com/Lincoln.html)
:::
::::
:::::

(sec-simd-intel)=
## Intel SIMD 体系结构

SIMD 体系结构在 20 世纪 90 年代后期随 Intel 计算机一起推出时，得到了广泛的商业应用。[^intel] 当时，越来越多的消费者在 PC 上运行越来越多的多媒体应用[^pc]。这些音频和视频应用必然要用到媒体应用，而媒体应用通常涉及一维向量或二维矩阵。

因此，人们实现了能执行 @fig-simd-ops 这类运算的 SIMD 体系结构。这些运算会在宽寄存器中有两个源操作数，对这两个宽寄存器施加运算，然后把结果写入一个目的宽寄存器。

[^pc]: 指个人计算机（Personal Computers），不是程序计数器。

[^intel]: 见：Intel 2009 年的 [Advanced Digtal Media Boost](https://intelmicrotech.blogspot.com/2009/11/intel-advanced-digital-media-boost.html)。

:::{figure} images/simd-ops.png
:label: fig-simd-ops
:width: 100%
:alt: "一条带四条并行通道的 SIMD 算术指令框图。两个源 SIMD 寄存器分别标为 X3 到 X0 和 Y3 到 Y0；每条通道送入一个专门画在源下方的运算气泡（加、乘或其他 OP）。右侧一个目的 SIMD 寄存器收集各通道的输出 X3 OP Y3 到 X0 OP Y0，强调各通道的操作码语义完全相同。"

SIMD 操作数：两个源 SIMD 寄存器操作数，一个目的 SIMD 寄存器。如果源寄存器里打包了四个宽度相同的值，那么目的寄存器同样打包四个相同宽度的值。
:::

(sec-simd-intel-isa)=
### Intel SIMD ISA

Intel 的 SIMD 指令集体系结构（ISA）是对基础 Intel x86/x87 体系结构的**扩展**。Intel SIMD 扩展的命名随着功能的变化而变化。每隔几年，就会有新指令、更宽的寄存器和更多的并行性。

@fig-intel-evolution 展示了不同时期的不同 Intel SIMD ISA。

* MMX（Multimedia Extension，多媒体扩展）是 Intel 奔腾 2 处理器（1997 年）上第一个基于 64 位寄存器的 SIMD 扩展。
* SSE（Streaming SIMD Extension，流式 SIMD 扩展）使用 128 位寄存器，最早出现在奔腾 3 和奔腾 4 上（1999–2000 年）。
* AVX（Advanced Vector Extension，高级向量扩展）使用 256 位寄存器，最早出现于 2011 年。
* AVX-512 使用 512 位寄存器，出现在最近的 Intel 处理器中。

:::{figure} images/intel-evolution.png
:label: fig-intel-evolution
:width: 90%
:alt: "Intel SIMD ISA 各代的横向时间线：从 MMX（1997 年，64 位多媒体寄存器）到 SSE 系列（128 位 XMM）、AVX 与 AVX2（256 位 YMM），再到近期核心上的 AVX-512（512 位 ZMM）。刻度或标注指出更宽的向量和新增的指令组，同时强调较新的 CPU 仍保留对旧 SIMD 操作码的译码以保持向后兼容。"

Intel x86 SIMD 演进：在 x86 和 x87（[浮点数](https://en.wikipedia.org/wiki/X87)）之上的 SIMD 扩展。
:::

所有 Intel 处理器都是向后兼容的，所以像 MMX 这样的老 SIMD 扩展至今仍与我们同在。我们会看到，这如何让 [Intel 内建函数](#sec-intrinsics) 的文档变得复杂。
