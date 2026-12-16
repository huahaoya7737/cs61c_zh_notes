---
title: "能效"
subtitle: 本内容不考
---

(sec-energy-efficiency)=
## 学习目标

* 建立一个衡量能效的可用框架。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/N9pySCtYFHI
:width: 100%
:title: "[CS61C FA20] 第 21.3 讲 - 流水线 I：能效"
:::

::::

能效（energy efficiency）对移动设备和数据中心里的仓库级计算机（warehouse-scale computer）都至关重要。
在一个数据中心里，只要一两年，能源成本就可能超过硬件成本。

还有一点很重要：功率（power）一般_不是_衡量效率的好指标。功率只是能量交换的速率，而真正储存在电池里、电力公司向我们收费的，是能量（energy）。

```{math}
:label: energy-efficiency
\frac{\text{energy}}{\text{program}} = \frac{\text{instructions}}{\text{program}} * \frac{\text{energy}}{\text{instructions}}
```

```{math}
:label: power-eq
\text{power} = \frac{\text{energy (J)}}{\text{second}} = \frac{\text{energy (J)}}{\text{instruction}} * \frac{\text{instructions}}{\text{cycle}} * \frac{\text{cycles}}{\text{second}}
```

更多内容请看视频！

<!--

## Visuals

:::{figure} images/processor-perf-trends.png
:label: fig-processor-trends
:width: 70%
:alt: "跨越数十年的处理器性能趋势图，整体呈随时间增长的上扬曲线。"

48 年来的处理器性能趋势。
:::

:::{figure} images/inv-symbol.png
:label: fig-inv-symbol
:width: 35%
:alt: "反相器门的逻辑符号，一个输入、一个取反输出。"

反相器（INV）符号。
:::

:::{figure} images/inv-schematic.png
:label: fig-inv-schematic
:width: 35%
:alt: "反相器的晶体管级电路图，画出互补的上拉与下拉器件。"

反相器（INV）电路图。
:::

:::{figure} images/clock-rate-power-trends.png
:label: fig-power-trends
:width: 70%
:alt: "时钟频率与功耗随时间变化的趋势图，展示频率增长和功耗上限。"

36 年来的时钟频率与功耗趋势。
:::
-->
