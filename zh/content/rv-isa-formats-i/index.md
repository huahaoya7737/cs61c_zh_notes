---
title: "机器语言"
---

(sec-machine-instructions)=
## 学习目标

* 知道机器指令遵循一定的指令格式。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/DsDnNqL4gCo
:width: 100%
:title: "[CS61C FA20] 第 11.1 讲 - RISC-V 指令格式 I：引言"
:::

::::

回顾[前面](#sec-isa-note)讲过的：一个 ISA 规定了[汇编指令](#sec-assembly-language)、机器指令，以及一些基本的体系结构特征，比如[寄存器](#sec-rv32i-registers)、[访存](#sec-load-store)和[指令执行](#sec-rv-pc)。

要完整地用起这个 ISA，我们就得写[机器指令](#sec-machine-language)——它是汇编指令的位表示。

:::{warning} 程序的二进制文件与 ISA 绑定

程序是以二进制形式发布的，也就是汇编好的机器码。每个程序都绑定到某一套具体的指令集上，而不同体系结构有不同的指令集（比如手机和 PC）。一个 RISC-V 程序的可执行文件在 Intel 机器上是跑不起来的！[^backwards-compatible]

[^backwards-compatible]: 话虽如此，很多指令集都是向后兼容的，并且随时间不断演进。例如，今天最新的 PC 用 x86 ISA，却仍然能跑 Intel 8088（1981 年）的程序！

:::

## 指令格式

在讨论[指令执行](#sec-rv-pc)和程序计数器时我们学过，所有 RV32I 指令都是[一个字那么大](#sec-rv32i-pc-4)。[^instruction-word] 这种简化对 RISC-V 是行得通的：指令和数据字一样大（32 位），因此它们能复用同一套硬件来做访存。

那我们怎么把 `add x1 x2 x3` 翻译成 32 位的字 `00000000001100010000000010110011` 呢？

[^instruction-word]: 我们讲的是 RV32I（32 位整数指令）。RV32、RV64、RV128 用的都是同一套 32 位指令。

RISC-V 定义了六种基本的**指令格式（instruction format）**，相似的指令用同一种格式。每种指令格式都把指令字切成若干**字段（field）**；每个字段都告诉处理器一点关于这条指令的信息。

我们希望你把这两章当成一场解谜：你要学会读懂 [RISC-V 绿卡](#sec-green-card)最右边那几列，以及[指令类型](#tab-rv32i-types)那张表。

* 本章：R-Type、I-Type、S-Type
* 下一章：B-Type、U-Type、J-Type
