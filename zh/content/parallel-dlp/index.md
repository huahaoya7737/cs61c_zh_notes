---
title: "Flynn 分类法"
---

(sec-flynns-taxonomy)=
## 学习目标

* 解释“并行化一个程序”是什么意思。
* 说出 Flynn 分类法的四个不同类别：SISD、SIMD、MISD 和 MIMD。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/sbXviUwXRxA
:width: 100%
:title: "[CS61C FA20] 第 32.3 讲 - Flynn 分类法、SIMD 指令：Flynn 分类法"
:::

::::

我们能不能在串行处理器上更高效地写顺序 C 代码？我们在[前面某一节](#sec-dgemm-sequential)里讨论过一些优化。我们可以写汇编代码，用循环展开（loop unrolling）这类“微”优化做得更好——但总的来说，如今的编译器已经相当不错，想赢过它们并不容易。我们也可以改写程序，让它更好地利用存储层次（memory hierarchy），就像我们之前做缓存分块（cache blocking）练习时探索的那样。

但我们要怎样利用**硬件**的进步呢？这就是本节的主题。

## 并行：软件与硬件

由于处理器设计向并行急剧转向，跟并行（parallelism）相关的术语非常多，而且彼此关系密切。@tab-hw-sw-parallelism 是对 P&H 6.1 的改写，用来厘清软件一侧与硬件一侧所用的术语。最容易混淆的往往是**并发（concurrency）**与**并行（parallelism）**。[^stackoverflow]

[^stackoverflow]: 关于并发与并行的更多内容，见 [StackOverflow](https://stackoverflow.com/questions/1050222/what-is-the-difference-between-concurrency-and-parallelism)。

:::{table} 并发在软件视角下与并行在硬件视角下的对照。
:label: tab-hw-sw-parallelism

<style>
    .hwsw-table {
        width: 100%;
        border-collapse: collapse;
        text-align: center;
        font-family: sans-serif;
    }
    .hwsw-table th, .hwsw-table td {
        border: 1px solid #ddd;
        padding: 12px;
    }
    .hwsw-table thead tr, .hwsw-table .label-cell {
        background-color: #f2f2f2;
        font-weight: bold;
    }
</style>

<table class="hwsw-table">
    <thead>
        <tr>
            <th></th>
            <th colspan="2">软件</th>
        </tr>
        <tr>
            <th class="label-cell">硬件</th>
            <th>顺序</th>
            <th>并发</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td class="label-cell"><b>串行</b></td>
            <td>在单核系统上运行的基础矩阵乘法</td>
            <td>在单核系统上运行的操作系统</td>
        </tr>
        <tr>
            <td class="label-cell"><b>并行</b></td>
            <td>在现代笔记本电脑上运行的基础矩阵乘法</td>
            <td>在现代笔记本电脑上运行的操作系统</td>
        </tr>
    </tbody>
</table>
:::

说明：

* 软件本质上是顺序的或并发的。
* 硬件是串行的或并行的。
* 并发的软件既可以在串行硬件上运行，也可以在并行硬件上运行；同理，顺序的软件既可以在串行硬件上运行，也可以在并行硬件上运行。
* **“并行化”一个程序**，按通常的说法，就是想清楚如何写出一个能在并行硬件上高效运行的软件程序。这既可以包括让天生顺序的软件在并行硬件上获得高性能，也包括随着核（处理器）数量的增加，让并发运行的处理器在多核系统上获得高性能。

最后一点最重要。

## Flynn 分类法

现在我们转向用 **Flynn 分类法（Flynn's Taxonomy）** 对串行和并行**硬件**进行分类。[^flynn] @tab-flynn-taxonomy 中的四个条目，依据**数据流（data stream）**与**指令流（instruction stream）**区分出不同的并行层级。

[^flynn]: Michael J. Flynn 教授曾任斯坦福大学荣休教授。1962 年，他提出了一种计算机体系结构的分类法。Flynn 分类法至今仍被用来描述现代处理器。[Wikipedia](https://en.wikipedia.org/wiki/Flynn%27s_taxonomy)

:::{table} [Flynn 分类法](https://en.wikipedia.org/wiki/Flynn%27s_taxonomy)：一个对并行硬件进行分类的体系。
:label: tab-flynn-taxonomy

<style>
    .flynn-table {
        width: 100%;
        border-collapse: collapse;
        text-align: center;
        font-family: sans-serif;
    }
    .flynn-table th, .flynn-table td {
        border: 1px solid #ddd;
        padding: 12px;
    }
    .flynn-table thead tr, .flynn-table .label-cell {
        background-color: #f2f2f2;
        font-weight: bold;
    }
</style>

<table class="flynn-table">
    <thead>
        <tr>
            <th></th>
            <th colspan="2">数据流</th>
        </tr>
        <tr>
            <th class="label-cell">指令流</th>
            <th>单</th>
            <th>多</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td class="label-cell"><b>单</b></td>
            <td>SISD</td>
            <td>SIMD</td>
        </tr>
        <tr>
            <td class="label-cell"><b>多</b></td>
            <td>MISD</td>
            <td>MIMD</td>
        </tr>
    </tbody>
</table>
:::

* [SISD](#fig-sisd)（**单指令单数据，Single Instruction, Single Data**，读作 “SIS-dee”）：一种串行计算机，在指令流和数据流上都不利用任何并行性。
* [SIMD](#fig-simd)（**单指令多数据，Single Instruction, Multiple Data**，读作 “SIM-dee”）：把单条指令流施加到多条数据流上的计算机，用于那些天生可以并行化的运算。
* [MISD](#fig-misd)（**多指令单数据，Multiple Instruction, Single Data**，读作 “MIZ-dee”）：对单个数据流施加多条指令流，用于那些天生可以并行化的数据运算。
* [MIMD](#fig-mimd)（**多指令多数据，Multiple Instruction, Multiple Data**，读作 “MIM-dee”）：多个自主的处理器同时在不同数据上执行不同指令。

展开下面的标签页，可以看到每种体系结构的例子。

<!-- start grid -->
:::::::{grid} 2

::::::{tab-set} <!-- SISD -->

:::::{tab-item} SISD
:::{figure} images/sisd.png
:label: fig-sisd
:width: 100%
:alt: "Flynn 分类法 SISD 示意图：左侧一个数据池，顶部一个指令池，二者都汇入中间的一个处理器单元方框。"
SISD：单指令/单数据流
:::
:::::
:::::{tab-item} SISD 的用途
顺序处理器逐步遍历指令池，把它与内存中的数据配对，每次处理一对指令-数据。

* 我们的 RISC-V 处理器（单周期或五级流水线）
* （超出本课程范围）超标量（superscalar）处理器，因为它的编程模型是顺序的
:::::
::::::

::::::{tab-set}

:::::{tab-item} SIMD
:::{figure} images/simd.png
:label: fig-simd
:width: 100%
:alt: "Flynn 分类法 SIMD 示意图：左侧一个数据池，汇入中间的四个并行处理器单元方框。顶部一个单独的指令池同样汇入这四个并行处理器单元。"
SIMD：单指令/多数据流
:::
:::::
:::::{tab-item} SIMD 的用途
发出一条指令（例如 “add”），让它同时作用于多对数据。这对神经网络、图像处理和科学计算类应用很有用。

* Intel SIMD 指令扩展（见后面关于 [Intel 内建函数](#sec-intrinsics) 的一节）
* NVIDIA 图形处理器（GPU）[^nvidia]

[^nvidia]: 见 [NVIDIA 显卡](https://www.nvidia.com/en-us/geforce/graphics-cards/)。

:::::
::::::

::::::{tab-set}
:::::{tab-item} MISD
:::{figure} images/misd.png
:label: fig-misd
:width: 100%
:alt: "Flynn 分类法 MISD 示意图：一个单数据流的数据池，依次汇入一个处理器单元再到另一个处理器单元；一个指令池则并行汇入这两个处理器单元。"
MISD：多指令/单数据流
:::
:::::
:::::{tab-item} MISD 的用途

如今没有。

* 有历史意义，例如某些类型的阵列处理器
* Nikolic 教授：“这就像问你的鸡蛋要炒蛋还是单面煎，然后你说‘都要’。”

:::::
::::::

::::::{tab-set}
:::::{tab-item} MIMD
:::{figure} images/mimd.png
:label: fig-mimd
:width: 100%
:alt: "Flynn 分类法 MIMD 示意图：一个数据池把四路数据流送入四个并行处理器单元，再送入另外四个并行处理器单元；一个指令池并行地送入第一组处理器单元，第二路指令流并行地送入第二组四个处理器单元。"
MIMD：多指令/多数据流
:::
:::::
:::::{tab-item} MIMD 的用途

任何涉及多个处理器并发运行的系统。

* 多核处理器（例如现代笔记本电脑）
* 仓库级计算机（Warehouse Scale Computers，例如数据中心）

:::::
::::::

:::::::
<!-- end grid -->

(#sec-spmd)=
:::{note} 最常见的是哪一种？

SISD 是我们在 CS 61C 里到目前为止一直在用的。不过在现代体系结构中，如今最常遇到的是 **SIMD 和 MIMD**——而且通常同一个系统里两者都有。[^spmd]
:::

[^spmd]: 顺带一提，今天写出来的大多数程序都假定采用 SPMD（单程序多数据，single program, multiple data）模型。在 SPMD 下，我们只写一个程序，让它在 MIMD 计算机的多个处理器上利用多份并行度，并做一些跨处理器的协调。

在接下来的几次课里，我们将探索这些体系结构，并写出利用现有硬件并行性的程序。敬请期待！！！
