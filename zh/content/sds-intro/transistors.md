---
title: "晶体管与开关"
subtitle: "本节内容不考。作者：John Wawrzynek"
---

(sec-transistors)=
## 学习目标

* 对晶体管与开关建立直观理解。
* 想学更多，请选修 EE 105：微电子器件与电路！

::::{note} 🎥 课程视频：开关
:class: dropdown

:::{iframe} https://www.youtube.com/embed/fbtUreUJxR4
:width: 100%
:title: "[CS61C FA20] 第 14.1 讲 - 同步数字系统入门：开关"
:::

从 5:35 开始

::::

::::{note} 🎥 课程视频：晶体管
:class: dropdown

:::{iframe} https://www.youtube.com/embed/7-zqW5WM4os
:width: 100%
:title: "[CS61C FA20] 第 14.2 讲 - 同步数字系统入门：晶体管"
:::

::::

::::{note} 🎥 补充直观理解：水类比
:class: dropdown

:::{iframe} https://www.youtube.com/embed/BoRlclML3tE?
:width: 100%
:title: "用水的类比详细讲解电学系统的视频。"
:::

::::


::::{note} 🎥 补充直观理解：晶体管
:class: dropdown
:::{iframe} https://www.youtube.com/embed/8f3l8KaVcBg?
:width: 100%
:title: "详细讲解双极型晶体管模型的视频——Blender 动画。"
:::

::::



相关幻灯片：

:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vRnOm001_KVT3IhaHdSJ_6GxXhB5wQAtLrV0c60tdlgD35vtewNsprWXJ9sX-TurxiyCmlE-QHuF7Aj/pubembed?start=false&loop=false
:width: 100%
:title: "动画逐步讲解开关与晶体管的背景和细节，内容与本节的视频相同。访问 [原版 Google Slides](https://docs.google.com/presentation/d/1qe4xrtkAFFO6dUE7RPB5main2ESWy51Q-_-6_RjboqQ/edit?usp=sharing)"
:::



<!--
:::{figure} images/n-channel-mos.png
:label: fig-n-mos
:width: 100%
:alt: "n 沟道 MOSFET 原理图，各端子标注为漏极、栅极、源极，并标出 NMOS 的沟道类型。"

n 沟道 CMOS 的漏极、栅极、源极示意图。
:::

:::{figure} images/p-channel-mos.png
:label: fig-p-mos
:width: 100%
:alt: "p 沟道 MOSFET 原理图，各端子标注为漏极、栅极、源极，并标出 PMOS 的沟道类型。"

p 沟道 CMOS 的漏极、栅极、源极示意图。
:::

:::{figure} images/mos-network.png
:label: fig-mos-network
:width: 100%
:alt: "流程图式示意图：MOS 晶体管网络如何对应到逻辑门，再到更高层的数字构建模块。"

MOS 网络与门的流程图。
:::


:::{figure} images/switch-open.png
:label: fig-switch-open
:width: 100%
:alt: "简单电路，包含电压源、负载和一个断开的开关，因此通路被切断，电流不流动。"

开关断开的电路示意图。
:::

:::{figure} images/switch-closed.png
:label: fig-switch-closed
:width: 100%
:alt: "同样风格的电路，但开关闭合，导电路径接通，电流可以流动。"

开关闭合的电路示意图。
:::

:::{figure} images/switch-series.png
:label: fig-switch-series
:width: 100%
:alt: "两个开关串联接在电源与输出之间，因此只有两个开关都闭合时输出才通电。"

两个开关串联的电路示意图。
:::

:::{figure} images/switch-parallel.png
:label: fig-switch-parallel
:width: 100%
:alt: "两个开关并联，因此只要其中一个开关提供导电路径，输出就通电。"

两个开关并联的电路示意图。
:::
-->
