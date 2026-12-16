---
title: "阿姆达尔定律（Amdahl's law）"
---

(sec-amdahls-law)=
## 学习目标

* 给定某项特定的优化，用阿姆达尔定律（Amdahl's law）定量算出程序执行时间的加速比（speedup）。
* 用阿姆达尔定律说明无限并行化（parallelization）的局限，以及不可并行部分所固有的瓶颈。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/QS9b7UDSXr4
:width: 100%
:title: "[CS61C FA20] 第 36.1 讲 - 阿姆达尔定律"
:::

::::

## 为什么需要并行？

为了造出更好的计算机、让我们的应用跑得更快，我们花了相当一部分时间，去理解"造一台更好的计算机"背后的原理。我们已经见过流水线（pipeline）：它在同一时刻处理多条在流水线中的指令，以此来提升性能。

从 90 年代到 2000 年代初，流水线是人们提升处理器性能的主要手段——我们不断把流水线做得越来越深，同时借此把时钟频率（clock frequency）往上推。然而，每出来一代处理器，功耗需求就一个劲地往上涨——说实话，这是不可持续的（@fig-power-density-pred）。最终，摩尔定律（Moore's Law）也趋于平缓。

:::{figure} images/power-density-prediction.png
:label: fig-power-density-pred
:width: 80%
:alt: "来自多核时代分析、覆盖 1970 至 2010 年的功率密度随时间变化趋势预测图。图中标注了与其它热学参照物的比较，包括电热板、核反应堆火箭喷管以及太阳表面。"

功率密度预测图。来源：S. Borkar, Intel, 约 2000 年。
:::

:::{embed} #fig-great-idea-2
:::

为了把功耗控制在合理范围内，人们开始探索**在软件和硬件中使用并行（parallelism）。** 如今，几乎所有高性能程序都以某种方式利用了并行。

:::{warning} 阿姆达尔那条"令人心碎"的定律

在继续往下讲之前，我们先提一句：**并行处理的程序**开发起来要比串行（sequential）程序_难得多_。**串行程序**更简单、更好写，所以我们_必须_能从并行方案里拿到更好的性能或更好的能效，否则就不值得。

本节我们介绍阿姆达尔那条"令人心碎"的定律，它又一次用来评估程序的执行时间——这一回评估的是给定某项优化之后执行时间的_改善量_（也就是程序的"改进"或"增强"）。
:::

## 阿姆达尔定律

程序员刚开始追求性能时常踩的一个坑（P&H 1.11）：

> 误区：以为计算机某一方面得到改进，整体性能就会按改进幅度的大小成比例地提升。

它提醒我们：改进的机会有多大，取决于被改进的那件事占了多少_时间比例_。

**阿姆达尔定律（Amdahl's law）** 就是下面这个直白的式子 @eq-amdahl-01：

```{math}
:label: eq-amdahl-01
:enumerated: true

\text{Exec. time with improvement} = \frac{\text{Exec. time affected by improvement}}{\text{Amount of improvement}} + \text{Exec. time not affected}
```

我们把阿姆达尔定律改写成式 @eq-amdahl-02，用来说明某项程序改进、增强或优化的**加速比（speedup）**：

```{math}
:label: eq-amdahl-02
:enumerated: true

\text{Speedup with enhancement} &= \frac{\text{Exec. time before enhancement}}{\text{Exec. time after enhancement}} \\
```

最后，我们用两个量把它重写一遍：程序中被打优化、被改进影响的那部分比例 $\text{frac}_{\text{optimized}}$，以及这一部分所获得的加速因子 $\text{factor}_{\text{improvement}}$，于是得到式 @eq-amdahl-03：

```{math}
:label: eq-amdahl-03
:enumerated: true

\text{Speedup with enhancement} &= \dfrac{1}{\left(1 - \text{frac}_{\text{optimized}}\right) + \dfrac{\text{frac}_{\text{optimized}}}{\text{factor}_{\text{improvement}}}}
```

阿姆达尔定律告诉我们：程序执行时间的整体改善并不是线性的。

## 阿姆达尔定律：例子

由于某项增强（例如多线程（multithreading）与多核（multicore）），一个程序三分之一的执行时间可以被加速到 2 倍。

:::{figure} images/amdahl-ex01.png
:label: fig-amdahl-ex01
:width: 90%
:alt: "两个矩形用阿姆达尔定律对比有增强与无增强时程序的执行时间。上方矩形中，原程序的三分之一被标为可用并行编程优化的那部分。下方矩形中，这一部分显示为 2 倍加速，因此总执行时间更短。"

由于某项增强，一个程序三分之一的执行时间可以被加速到 2 倍。
:::

这次增强带来的整体程序加速比可以用阿姆达尔定律（式 @eq-amdahl-03）算出来。这里 $\text{frac}_{\text{optimized}} = 1/3$，$\text{factor}_{\text{improvement}} = 2$。

```{math}
\text{speedup} &= \dfrac{1}{2/3 + \frac{1/3}{2}} \\
&= 1.2
```

因为并行也是程序优化的一种，所以_因_并行而获得的性能收益，会受到那些必须串行执行的软件处理所占比例的限制。下面我们把这个限制画出来。

(sec-amdahl-quick-check)=
::::{tip} 小测

假设我们有 128 个处理器，它们能把任何程序中可并行的部分提升到 128 倍。
如果我们想写一个能从这套并行架构上获得 **10 倍加速比**的程序，那么程序中可串行的比例 S 是多少？

:::{figure} images/amdahl-ex02.png
:label: fig-amdahl-ex02
:width: 90%
:alt: "展示阿姆达尔定律的公式：加速比等于串行比例与（并行比例除以改进因子）之和的倒数。该公式给出了在给定可并行比例与指定并行加速比时的整体程序加速比。"

假设程序可以用并行来优化，那么程序中的串行比例为 $s = (1 - \text{fract}_{\text{optimized}})$。
:::

* **A.** 50%
* **B.** 15%
* **C.** 10%
* **D.** 9%
* **E.** 其它
::::

:::{note} 显示答案
:class: dropdown

**D.** 9%。

一种做法是把选项一个个代进去，直到增强后的加速比超过我们想要的 10 倍。我们在[下文](#sec-amdahl-quick-check-sol-02)进一步讨论这个做法。

:::

## 并行：理论上的限制

应用几乎**从不**能被完全并行化；总有一些代码必须串行执行。

打个比方，看 @fig-parallel-analogy：我们和无穷多个同学一起合写一份项目报告。借助云计算技术，每个同学都可以并行地各自查资料、更新共享文档。然而，即便同学的人数趋于无穷，项目里总有一部分不可避免地需要在大量并行工作之前和之后串行执行，比如协调并行工作本身，或者检查一致性、把报告打印出来。这些串行部分还可能越变越大，最终把并行带来的性能收益抵消掉。

:::{figure} images/parallel-analogy.png
:label: fig-parallel-analogy
:alt: "用流程类比说明阿姆达尔定律的限制：一个串行的前置方框引出三条并行泳道，不同的工作者同时取回或更新文件，每条泳道标注了不同的员工姓名；弧形箭头表示同时推进。三条泳道最终汇合到一个串行的收尾方框，代表无法重叠的报告或整合工作，说明并行段的两端仍然留有串行的书挡。"

合理的假设：即便做了并行化，程序中也总有一部分需要串行执行，比如协调并行工作本身。
:::

最简单的情形，假设由 $P$ 个处理器带来的并行加速比是 $\text{factor}_{\text{improvement}} = P$。若令 $s$ 为程序的串行比例，那么最终的加速比受 $s$ 限制：

```{math}
\text{Speedup}(P) &= \frac{\text{Original program time}}{\text{Parallelized program time}} \\
&= \frac{1}{s + \dfrac{1 - s}{P}} \\
&\rightarrow \dfrac{1}{s} \text{ as } P \rightarrow \infty 
```

在理想世界里，当加速因子 $P$ 趋于无穷——哪怕你有上百万、上万亿个处理器——加速比仍然大不过 1/s，由串行部分决定。[^energy]
这个理论上限画在 @fig-amdahl-plot 里。

[^energy]: 能耗在这里也会是个巨大的限制……！
:::{figure} images/amdahl-plot.png
:label: fig-amdahl-plot
:width: 90%
:alt: "阿姆达尔定律图：在不同串行比例下，可达加速比随处理器数量的变化。图中给出并行部分为 50%、75%、90% 和 95% 的程序各自的变化曲线。"

阿姆达尔定律图：加速比与处理器数量的关系。
:::

(sec-amdahl-quick-check-sol-02)=
::::{note} [小测](#sec-amdahl-quick-check)的答案（续）
:class: dropdown

在 128 个处理器处画一条竖线，就能看到：可并行 90% 的程序（即 10% 串行）加速比不到 10 倍，而可并行 95% 的程序（即 5% 串行）加速比超过 16 倍。

:::{figure} images/amdahl-plot-annotated.png
:label: fig-amdahl-plot-annotated
:width: 75%
:alt: "带标注的阿姆达尔加速比随处理器数量变化图，突出显示：当处理器数达到 128 之后，因程序中不可并行部分的存在，所有曲线都开始进入加速比的渐近稳定极限。"

看[小测](#sec-amdahl-quick-check)里描述的那个加速比。
:::

选项 **D**（9% 串行，即 91% 并行）介于两者之间。

::::

说到底，硬件上的并行并不能解决一切问题。我们还得去选择、设计并写出真正能利用起本架构中并行性的软件任务。进入下一节！

<!-- 其它练习

考虑一项增强，它运行起来快 20 倍，但只有
25% 的时间可用
Speedup w/ E = 1/(.75 + .25/20) = 1.31
如果它只有 15% 的时间可用呢？
Speedup w/ E = 1/(.85 + .15/20) = 1.17

阿姆达尔定律告诉我们：要用 100 个处理器获得线性加速比，原来的计算里一个标量部分都不能有！
要用 100 个处理器获得 90 倍的加速比，原程序中可标量的比例必须只有 0.1% 或更少
Speedup w/ E = 1/(.001 + .999/100) = 90.99 -->
