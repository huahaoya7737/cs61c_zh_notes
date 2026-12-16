---
title: "冒险入门"
---

(sec-pipeline-hazards)=
## 学习目标

* 说出 RISC-V 流水线中会遇到的三种冒险。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/71Mb1OjKwbs
:width: 100%
:title: "[CS61C FA20] 第 22.2 讲 - 流水线 II：流水线冒险"
:::

::::

流水线要付的代价之一，是它引入了**流水线冒险（pipeline hazard）**。所谓流水线冒险，或者干脆就叫**冒险（hazard）**，指的是原本打算执行的一条指令没能在“恰当”的时钟周期里执行的情况。换句话说，冒险就是：把一组指令放在一起执行，要么根本做不到，要么会让程序执行出错。

冒险有三类：

+++ {"label": "block-def-hazard-structural"}
[**结构冒险（structural hazard）**](#sec-structural-hazards)：处理器里的硬件支撑不了我们想在同一时钟周期内执行的那组指令。
+++ {"label": "block-def-hazard-data"}
[**数据冒险（data hazard）**](#sec-data-hazards)：指令之间存在数据依赖，有些指令必须等前面的指令做完——否则计算时就会用到过时的值。
+++ {"label": "block-def-hazard-control"}
[**控制冒险（control hazard）**](#sec-control-hazards)：执行流取决于前面的指令。结果执行了错误的指令。
+++

下面讨论如何在硬件里、在执行过程中、或者在程序代码里，用各种方案解决冒险：

* **停顿（stalling）**是解决任何一类冒险的一种低效办法：把指令往后延，直到能在不引发冒险的情况下执行它。因为停顿会损害性能，所以我们会讨论尽可能避开停顿的做法（不过它始终是个不错的最后手段）。参见[这一节](#sec-data-hazards-stall)。
* 明确**硬件要求**，也就是对流水线里具体硬件单元的要求。
* **前递（forwarding）**，也叫旁路（bypassing），做法是在数据通路里多接一些连线，改成结果一算出来就直接拿来用。参见[这一节](#sec-data-hazards-forward)。
* **代码调度（code scheduling）**，即在编译期重新安排指令的次序来避开冒险。

实践中，计算机把这些技术组合起来用，以最大化吞吐量（throughput），并保住流水线带来的**指令级并行（instruction-level parallelism）**的好处。
