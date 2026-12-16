---
title: "处理器性能的铁律"
---

(sec-iron-law)=
## 学习目标

* 解释处理器性能「铁律」公式里各个组成部分的含义。
* 运用处理器性能「铁律」，在程序基准测试上比较不同处理器架构。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/4vLGgSuP27E
:width: 100%
:title: "[CS61C FA20] 第 21.2 讲 - 流水线 I：处理器性能铁律"
:::

::::

衡量处理器性能最主要的指标之一，就是执行一个程序所需的时间，也叫**程序执行时间（program execution time）**。不过，影响这个性能指标的参数通常有很多。

为了把这些参数理清，我们把它们拆解成所谓的处理器性能**「铁律」（iron law）**。式 @eq-iron-law 给出了这个经典的 CPU 性能公式：

```{math}
:enumerated: true
:label: eq-iron-law
\frac{\text{time}}{\text{program}} = \frac{\text{instructions}}{\text{program}} \cdot \frac{\text{cycles}}{\text{instructions}} \cdot \frac{\text{time}}{\text{cycles}}
```

这个公式用分数的形式，把**程序执行时间**（$\text{time}/\text{program}$，以 s、ms、ns 等为单位）展开成三个因子的乘积，分别涉及指令条数、每条指令的周期数和时钟周期。P&H 1.6 中写道：

> 这个公式之所以特别有用，是因为它分离出了影响性能的[三个]关键因素。知道了某项改动对这三个参数的影响，我们就可以用这些公式来比较两种不同的实现，或者评估某个设计方案。

### 每个程序的指令条数

$$\frac{\text{instructions}}{\text{program}}$$

式 @eq-iron-law 的第一个因子，是**程序基准测试（program benchmark）**中的指令条数。程序基准测试由下面这些因素决定：

* 任务规格。例如，做图像压缩和下一盘围棋完全是两回事。
* 算法及其运行时间，比如 O(N{sup}`2`) 或 O(N)[^big-o]。
* 编程语言。高层语言能紧凑地描述一个任务，但可能「膨胀」成非常多的汇编指令；直接用汇编来写或许效率更高，可是我们已经看到，用汇编写代码很繁琐。
* 编译器，它和编程语言紧密相关。有些编译器（或编译选项）生成的汇编代码指令条数最少，有些则生成潜在控制冒险或数据冒险最少的汇编代码。
* ISA（指令集体系结构）。大多数 RISC 架构需要的汇编级指令比 CISC 类处理器更多，不过这一点不能孤立地当作「固定」结论。

[^big-o]: 关于大 O 记号，参见 CS 61B 或同等的数据结构与算法课程。

### 每条指令的周期数（CPI）

$$\frac{\text{cycles}}{\text{instructions}}$$

式 @eq-iron-law 的第二个因子是**每条指令的周期数（cycles per instruction，CPI）**。P&H 1.6 中写道：

> 由于不同指令做的事情不同，耗时就可能不同，所以 CPI 是程序中执行的所有指令的一个平均值。

例子：
* RISC-V [单周期处理器](#sec-single-cycle)：CPI = 1。
* 本章讨论的 RISC-V [五级流水线处理器](#sec-five-stage-pipeline)：CPI $\approx$ 1。由于[流水线冒险](#sec-pipeline-hazards)引起的停顿，CPI 常常略大于 1。
* **复杂指令**：如果用在程序基准测试里，CPI >> 1。举个例子，假设某个 ISA 把 C 的 `strcpy` 函数规定成一条汇编级的 `strcpy`。这条汇编级 `strcpy` 消耗的周期必然比一条汇编级 `add` 多得多。
* [超标量处理器（superscalar）](#sec-superscalar)：CPI < 1。

要测量 CPI，就让处理器跑一个程序基准测试。在同一个程序基准测试上，不同处理器的 CPI 会不同，因为 ISA 和处理器实现都不一样。不过，CPI 仍然提供了比较**同一 ISA 的两种不同实现**的一种办法，因为程序基准测试（以及程序中的指令条数）是一样的。

### 时钟周期

$$ \frac{\text{time}}{\text{cycles}}$$

时钟周期（clock period）是单个时钟周期所占的时间，它是时钟频率的倒数，以秒为单位（或 ms、ns 等）。时钟周期由下面这些因素决定：[^ee-105]

* 处理器实现，比如经过组合逻辑的[关键路径](#sec-critical-path)。
* 经过逻辑门的延迟，由工艺决定（例如 5nm 与 14nm 与 28nm）
* 功耗预算。例如，台式机处理器跑在 4GHz 这样的时钟频率上，但耗掉的能量比手机多得多，手机的频率更接近 2-2.5 GHz。功耗还由供电电压决定。电压降低会让晶体管变慢，但能提高能效。想了解更多，可以读一读关于能效的[选读章节](#sec-energy-efficiency)。

[^ee-105]: 想了解更多，可以选修 EE 105 这样的高年级课程。

## 使用铁律

P&H 1.6 中写道：

> 请始终记住，衡量计算机性能唯一完整而可靠的量度是时间。例如，为了降低指令条数而更换指令集，换来的机器可能时钟周期更长、CPI 更高，反而把指令条数上的改进抵消掉了。同样，由于 CPI 取决于所执行指令的类型，执行指令条数最少的代码未必是最快的。

举个例子，设想我们想减小「每个程序的指令条数」这个因子的波动。这比看上去要难，而且取决于你想比较什么：

* 比较一个处理器在**两个不同任务**上的性能，比如图像压缩和围棋。让编程语言和编译器保持一致。既然用的是同一个处理器，ISA 自然也就是同一个。
* 比较同一 ISA 的**两种实现**，让汇编指令程序保持一致（这样就固定了任务、算法、编程语言和编译器）。
* 要比较两个 ISA，就让任务的高层语言实现保持一致。尽量找一个对两个 ISA 做了类似优化的编译器。

### 指令吞吐量

**指令吞吐量（instruction throughput）**可以用单位时间内完成的指令条数来度量，它是后两个因子之倒数的乘积。等价地说，它等于 CPI 的倒数乘以时钟频率 $f$。

```{math}
:enumerated: true
:label: eq-throughput
\begin{aligned}
\text{throughput} &= \frac{\text{instructions}}{\text{time}} \\
&= \frac{\text{instructions}}{\text{cycles}} \cdot \frac{\text{cycles}}{\text{time}} \\
&= \frac{f}{\text{CPI}}
\end{aligned}
```

我们注意到，指令吞吐量其实已经隐含在铁律之中，它就是式 @eq-iron-law 后两个因子之倒数的乘积：

```{math}
\begin{aligned}
\frac{\text{time}}{\text{program}} &= \frac{\text{instructions}}{\text{program}} \cdot \frac{\text{cycles}}{\text{instructions}} \cdot \frac{\text{time}}{\text{cycles}} \\
&= \frac{\text{instructions}}{\text{program}} \cdot \frac{1}{\text{throughput}} \\
\end{aligned}
```

```{math}
:enumerated: true
:label: eq-throughput-2
\begin{aligned}
\frac{1}{\text{throughput}} &= \frac{\text{cycles}}{\text{instructions}} \cdot \frac{\text{time}}{\text{cycles}}
\end{aligned}
```

::::{exercise} 快速自测
:label: ex-processor-speed
假设我们有两台处理器 A 和 B，用图像压缩这样的任务来评估性能。哪台处理器执行这个程序更快？

:::{table} 处理器性能对比示例。
:label: tab-processor-speed
:align: center

|  | 处理器 A | 处理器 B |
| :--- | :--- | :--- |
| 指令条数 | 100 万 | 150 万 |
| 平均 CPI | 2.5 | 1 |
| 时钟频率 | 2.5 GHz | 2 GHz |
:::

::::

::::{solution} ex-processor-speed
:label: ex-processor-speed-sol
:class: dropdown

尽管执行的指令更多、时钟频率也更低，**在这个任务上处理器 B 更快**！处理器 B 明显更好的 CPI 帮它扳回了其他劣势。

:::{table} 处理器性能对比示例。
:label: tab-processor-example
:align: center

| 指标 | 处理器 A | 处理器 B |
| :--- | :--- | :--- |
| 指令条数 | 100 万 | 150 万 |
| 平均 CPI | 2.5 | 1 |
| 时钟频率 `f` | 2.5 GHz | 2 GHz |
| **程序执行时间** | 1 ms | 0.75 ms |
| **指令吞吐量（每 ns）** | 1 inst/ns | 2 inst/ns |
:::

处理器 A 的程序执行时间：

$$10^6 \times 2.5 \times 1/(2.5 \times 10^9) = 1 \times 10^{-3} = 1 \text{ms}$$

处理器 B 的程序执行时间：
$$(1.5 \times 10^6 )\times 1 \times 1/(2 \times 10^9) = 1.5/2 \times 10^{-3} = 0.75 \text{ms}$$

::::

::::{exercise} 快速自测
:label: ex-cpi-tf

与 CPI 相关的一个指标是 IPC，即每周期指令数（instructions per cycle）。下列说法哪些正确？选出所有正确的选项。

1. IPC 是再多给一个时钟周期能完成的指令条数的平均值。
1. CPI 是多完成一条指令平均需要的周期数。
1. CPI 是执行每条指令平均需要的时钟周期数。

::::

::::{solution} ex-cpi-tf
:label: ex-cpi-tf-sol
:class: dropdown

1. 正确
1. 正确
1. **错误**。如果有多条指令在同时执行，这个 CPI 定义会把时间「重复计算」。这个定义描述的是**指令延迟（instruction latency）**。
::::
