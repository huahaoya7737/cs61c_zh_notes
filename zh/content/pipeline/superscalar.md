---
title: "超标量"
subtitle: 本节内容不在考查范围内
---

(sec-superscalar)=
## 学习目标

* 理解超标量处理器（superscalar processor）的 CPI < 1。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/M95RT-gqah8
:width: 100%
:title: "[CS61C FA20] 第 23.3 讲 - 流水线 III：超标量"
:::

::::

为了进一步提升性能，我们可以尝试好几种策略：

1. **提高时钟频率。** 受工艺和功耗的限制。
2. **加深流水线级数。** 通过更深的流水线让指令执行“重叠”起来，比如 10 级或 15 级。每一级的工作量更少，意味着时钟周期更短、功耗更低。但三类冒险出现的**可能性都更大**。而且停顿更多，意味着我们的平均 CPI 会大于 1。
3. 设计**超标量处理器**。台式机、笔记本、手机等设备里往往就有几个这样的处理器，同时还搭配着更简单的 5 级流水线处理器。

从宏观上看，超标量处理器是**多发射（multiple-issue）**的，意思是它们每个时钟周期启动多条指令。在超标量处理器里，多个执行单元并行执行指令，每个执行单元都有自己的流水线。

:::{figure} images/superscalar-processors.png
:label: fig-superscalar
:width: 100%
:alt: "超标量时间线：多条指令借助并行的发射槽，在同一个时钟周期开始执行。"

超标量处理器每个时钟周期启动多条指令。
:::

处理器硬件还必须具备某种动态的“乱序（out-of-order）”执行能力，也就是动态地重排指令，以减小冒险带来的影响。

要注意，超标量处理器是在单个处理器里用多条流水线执行多条指令，这一点应该和多核处理器（multicore processor）区分开来：多核处理器是每个核上跑各自的线程。

超标量处理器每个时钟周期启动多条指令。在我们的[处理器性能铁律（Iron Law of Processor Performance）](#sec-iron-law)里，超标量处理器的平均 CPI < 1，因为 IPC > 1（每个时钟周期完成多条指令）。

<!-- reprint of iron-law -->
<!-- ```{math} :label: superscalar-law
\frac{\text{time}}{\text{program}} = \frac{\text{instructions}}{\text{program}} * \frac{\text{cycles}}{\text{instructions}} * \frac{\text{time}}{\text{cycles}}
``` -->

:::{figure} images/arm-a53-benchmark.png
:label: fig-arm-a53-benchmark
:width: 70%
:alt: "ARM Cortex-A53 基准测试图：纵轴为 CPI，并标出一条 CPI 等于 1 的水平参考线。"

ARM A53 基准测试（黄色水平线处 $\text{CPI}=1$）。
:::
