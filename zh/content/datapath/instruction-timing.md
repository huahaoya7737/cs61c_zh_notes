---
title: "指令时序"
---

(sec-instruction-timing)=
## 学习目标

* 练习解读时序图（timing diagram）中的波形。
* 给定一条指令，找出它在单周期数据通路（datapath）中的关键路径（critical path）。
* 根据指令执行的五个阶段估算指令时序。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/eLT0FOLdtn8
:width: 100%
:title: "[CS61C FA20] 第 20.3 讲：单周期 CPU 控制——指令时序"
:::

::::

我们该怎样给单周期数据通路定时？时钟频率（clock frequency）该定多少？本节我们用[一条 RISC-V 指令的五个步骤](#sec-five-steps)来建立一个指令时序的近似估算。

```{embed} #sec-five-steps
```

## `add` 的时序图

先来看我们熟悉的 `add` 指令里的各种延迟。回顾 @anim-datapath-add-full 中的 `add` 数据通路。

<!-- ::::{figure}
:label: anim-datapath-add-full
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-add-full.pptx
:width: 100%
:title: "Slides tracing through the `add` Datapath (Full)."
:::
The `add` datapath, updated from an [earlier section](#sec-datapath-r-type)'s simple `add`-only datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

::::{figure}
:label: anim-datapath-add-full
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vTNTZZVVOA6hREQLorL6y7AEwzfidYgLpsBBc9YEAda0Dxih_yFBL3ykPOPSysa7w/pubembed?start=false&loop=false
:width: 100%
:alt: "完整的 add 数据通路追踪幻灯片，展示一条 add 指令在一个周期内用到的所有主要总线与控制线。"
:title: "追踪 `add` 数据通路的幻灯片（完整版）。"
:::
`add` 数据通路，由[前面某一节](#sec-datapath-r-type)只支持 `add` 的简单数据通路更新而来。用菜单栏逐步浏览动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/10ORU8oWu4rSY7J6uSWl_6OxrJLVLt9EQ/edit?usp=sharing)。
::::

@fig-timing-add 展示了在地址 `0x100` 处执行 `add x1 x2 x3` 指令、随后在地址 `0x104` 处执行 `add x6 x7 x9` 指令的波形。

:::{figure} images/timing-add.png
:label: fig-timing-add
:alt: "两条连续 add 指令的时序波形，展示 PC、指令、寄存器读、ALU 与写回在一个时钟周期内的稳定过程。"

`add` 的时序图。只画出相关的信号波形。

:::

:::{note} 对 @fig-timing-add 的说明

1. **取指令（Instruction Fetch，`IF`）**。

    * 在时钟上升沿，用输入信号更新程序计数器（PC）寄存器。经过一段延迟 $t_{clk-to-q}$ 后，程序计数器的值 `0x100` 出现在输出信号 `pc` 上。

    * 同时并行地进行以下几件事：[^concurrent]
    
        * 用简单加法器把 PC 递增到下一条指令的地址。经过一段延迟后，信号 `pc + 4` 就绪，其值 `0x104` 出现在 PCSel 多路选择器的输入端。[^bundle-delay]

        * 从 `IMEM` 取出一条指令。经过一段延迟后，`inst[31:0]` 更新为 `add x1 x2 x3` 的机器码。

1. **译码（Instruction Decode，`ID`）**。同时并行地进行以下几件事：[^concurrent-2]
    * 从 RegFile 取出源寄存器 `rs1` 和 `rs2` 的值。经过一段延迟后，输出信号 `R[rs1]` 和 `R[rs2]` 就绪，其值正是寄存器 `x2` 和 `x3` 的值。
    * 对指令译码，确定[控制逻辑信号](#tab-control-truth-table)。
1. **执行（Execute，`EX`）**。
    * 用两个多路选择器选出送给 ALU 的输入信号。经过一段延迟后，这些输入信号上就是两个源寄存器的值。[^mux-delay]
    * 再经过一段延迟，ALU 的输出信号 `alu` 被置为两个源寄存器 `x2` 与 `x3` 之和。
1. **访存（Memory，`MEM`）**。（这条指令不访问内存，所以分析中不计入访存延迟。）
1. **写回（Write Back，`WB`）**。用 `WBSel` 多路选择器把 `alu` 输出信号选作 `wb` 信号，送到 RegFile 的 `wdata` 输入端。经过一段延迟后，该信号被置为两个源寄存器之和。

    另外还要算上建立时间（setup time）：`wb` 信号必须在时钟上升沿之前保持稳定。

[^concurrent]: 这些过程耗时相当，不过哪个更长取决于具体工艺。在 @fig-timing-add 中，加法器恰好比 `IMEM` 的取指令完成得更快。

[^concurrent-2]: 在 @fig-timing-add 中，控制逻辑对指令的译码恰好比 `RegFile` 的读寄存器完成得更快。后面的分析中我们沿用这个先后假设。

[^bundle-delay]: 注意，这类波形表示的是带十六进制值的线束（bundle of wires）（对比时钟的二进制高-低信号）。PC 的输出 `pc` 这一组线是同时更新的，因为[触发器（flip-flop）](#sec-flip-flops)是并行连接的。相比之下，`pc+4` 输出并不是同时稳定的。由于[加法器](#sec-adder-subtractor)是把单比特加法器串级起来的，最低位比更高位更早稳定。在时序图中，我们总是画出跳变到正确值的那一刻。对 `pc+4` 来说，这发生在最高位的传播延迟之后。

[^mux-delay]: 有两个多路选择器，分别由 ASel 和 BSel 控制。两个传播延迟是并发发生的，所以只算一个多路选择器的传播延迟。

:::

## 各指令的关键路径延迟

不同指令用到数据通路中不同的部件。我们现在更新[关键路径](#sec-critical-path)的定义：只考虑对该指令**真正重要**的那些、在时序元件（clocked element）输入与输出之间的路径。例如，访问 DMEM 对 `add` 无关紧要；而为写回准备好 RegFile 的数据，对 `sw` 也无关紧要。

:::{table} 各部件时序的说明。
:label: tab-timing

| 延迟 | 说明 |
| :-- | :-- |
| $t_{\texttt{clk-to-q}}$ | 把寄存器输入值传到输出所需的 clk-to-q 延迟。 |
| $t_{\texttt{setup}}$ | 在时钟上升沿之前保持寄存器输入稳定所需的建立时间。 |
| $t_{\texttt{mux}}$ | 通过一个多路选择器的传播延迟；假设所有多路选择器延迟相同。 |
| $t_{\texttt{add}}$ | 通过简单加法器的传播延迟，该加法器把 PC 递增到下一条指令的地址。 |
| $t_{\texttt{RegFile}}$ | 从 RegFile 读出一个寄存器值的延迟。 |
| $t_{\texttt{IMEM}}$ | 从 IMEM 读出指令的延迟。 |
| $t_{\texttt{DMEM}}$ | 从 DMEM 读出一个字的延迟。 |
| $t_{\texttt{ALU}}$ | 通过 ALU 的传播延迟。 |
| $t_{\texttt{Imm}}$ | 通过立即数生成器的传播延迟。 |
| $t_{\texttt{BrComp}}$ | 通过分支比较器的传播延迟。 |
:::

::::{tip} 计算下面每条指令沿关键路径的延迟。

1. `add`
1. `lw`
1. `beq`

选项：
* **A.** $t_{\texttt{clk-to-q}} + t_{\texttt{Add}} + t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + t_{\texttt{BrComp}} + t_{\texttt{ALU}} + t_{\texttt{DMEM}} + t_{\texttt{mux}} + t_{\texttt{Setup}}$
* **B.** $t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{Setup}}$
* **C.** $t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + \max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\} + t_{\texttt{ALU}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{DMEM}} + t_{\texttt{Setup}}$
* **D.** $t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + \max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\} + t_{\texttt{ALU}} + 3 \cdot t_{\texttt{mux}} + t_{\texttt{Setup}}$
* **E.** 其他情况

::::

::::{note} `add` 的答案
:class: dropdown

**B**。我们要考虑两个“环路”：[^concurrent-2]

* PC 更新环路，从 PC 输出量到 PC 输入：$t_{\texttt{clk-to-q}} + t_{\texttt{Add}} + t_{\texttt{mux}} + t_{\texttt{setup}}$
* 经过 ALU 的环路，从 PC 输出量到 RegFile 输入：$t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{Reg}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{mux}} + t_{\texttt{setup}}$

```{math}
\begin{aligned}
\text{Critical path delay}
  =& t_{\texttt{clk-to-q}} \\
    & + \max \{ t_{\texttt{Add}} + t_{\texttt{mux}}, t_{\texttt{IMEM}} + t_{\texttt{Reg}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{mux}} \} \\
    & + t_{\texttt{setup}} \\
  =& t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{Reg}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{mux}} + t_{\texttt{setup}} \\
  =&t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{Setup}}
\end{aligned}
```

关键路径走的是经过 ALU 的那个更长的环路。
::::

<!-- ::::{figure}
:label: anim-datapath-beq-full
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-beq-full.pptx
:width: 100%
:title: "Slides tracing through the `beq` Datapath (Full)."
:::
The `beq` datapath, updated from an [earlier section](#sec-datapath-b-type)'s simpler datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

::::{figure}
:label: anim-datapath-beq-full
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vRFDNojlD-1rvzMR9dQTJ8JZ2CllIZwaS6yYCdE1CumfoKjRXqeOekErcrTywda-w/pubembed?start=false&loop=false
:width: 100%
:alt: "完整的 beq 数据通路追踪幻灯片，含分支比较器、PC 目标值计算以及依赖控制信号的 PC 选择路径。"
:title: "追踪 `beq` 数据通路的幻灯片（完整版）。"
:::
`beq` 数据通路，由[前面某一节](#sec-datapath-b-type)更简单的数据通路更新而来。用菜单栏逐步浏览动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/1iI-seGm2A7lSpHoGKM81b67utfyINT1H/edit?usp=sharing)。
::::

:::{note} `beq` 的答案
:class: dropdown

**E**。其他情况。

这个推导我们留给你自己完成。注意你可能需要为控制逻辑新设一些占位延迟……！
:::

<!-- ::::{figure}
:label: anim-datapath-lw-full
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-lw-full.pptx
:width: 100%
:alt: "Full lw datapath trace slide including IMEM fetch, ALU address generation, DMEM read, and writeback mux path to RegFile."
:title: "Slides tracing through the `lw` Datapath (Full)."
:::
The `lw` datapath, updated from an [earlier section](#sec-datapath-load-store)'s simpler datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

::::{figure}
:label: anim-datapath-lw-full
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vQqpuC67HJ6YsCXhnQ5YA1zqtUPBy-KRSnwjJzHgYdry8wwPkA6fm5pvToseVpxhQ/pubembed?start=false&loop=false
:width: 100%
:alt: "按阶段划分的时序草图，标出用于估算单周期指令延迟的 IF、ID、EX、MEM 与 WB 区间。"
:title: "追踪 `lw` 数据通路的幻灯片（完整版）。"
:::
`lw` 数据通路，由[前面某一节](#sec-datapath-load-store)更简单的数据通路更新而来。用菜单栏逐步浏览动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/1QV6naVOhLr3PVoKszzY-ipUCigknXs3D/edit?usp=sharing)。
::::

::::{note} `lw` 的答案
:class: dropdown

**C**。load 用到了数据通路全部五个阶段的硬件。我们仍然考虑穿过数据通路的两个“环路”[^concurrent-2]：

* PC 更新环路，仍然从 PC 输出量到 PC 输入。
* 长得多的那个环路，从 PC 输出经过 ALU **和** DMEM，量到 RegFile 输入。现在要额外考虑 load 用到的硬件：
  * **译码（Instruction Decode）**：立即数生成块设置 `imm`，与 RegFile 取出源寄存器值 `R[rs1]` 是同时进行的。我们把这段延迟记为两者中较大的那个，$\max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\}$。
  * **执行（Execute）**：ALU 的输出算出内存地址，因此要算上 $t_{\texttt{ALU}}$。
  * **访存（Memory）**：这时 DMEM 的读就有关了，因此要算上 DMEM 的读时间 $t_{\texttt{DMEM}}$。

```{math}
\begin{aligned}
\text{Critical path delay}
  =& t_{\texttt{clk-to-q}} \\
   & + \max \{ t_{\texttt{add}} + t_{\texttt{mux}}, \\
   & t_{\texttt{IMEM}} + t_{\texttt{Imm}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{DMEM}} + t_{\texttt{mux}}, \\
   & t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{DMEM}} + t_{\texttt{mux}} \} \\
   & + t_{\texttt{setup}} \\
  =& t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + \max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\} + t_{\texttt{ALU}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{DMEM}} + t_{\texttt{setup}}
\end{aligned}
```
::::



:::{warning} Load 用到了全部[五个步骤](#sec-five-steps)！

虽然几乎所有指令都只用到五个步骤中的三四个，但 load 是唯一既要读 DMEM（访存阶段）**又**要写回 RegFile 的指令。
:::

## 单周期数据通路的时钟很慢

要确定单周期数据通路的**时钟频率**，我们算出每条指令关键路径的延迟，然后取所有指令中的**最坏情况**延迟作为时钟周期。

为了给前面的分析配上具体数字，我们用 @tab-timing-steps 来*简化*时间估计。该表假设[一条 RISC-V 指令的五个步骤](#sec-five-steps)每一步的耗时都由主要功能硬件单元决定。

:::{table} 假设[五个步骤](#sec-five-steps)每一步的耗时都由一个主要硬件单元主导。多路选择器、控制单元、PC 访问、立即数生成和分支预测带来的延迟可以忽略不计。
:label: tab-timing-steps

| 步骤 | 操作时间 | 主要硬件单元 |
| :--- | :--- | :--- |
| 取指令（`IF`） | 200 ps | 从 IMEM 读出一个指令字。 |
| 译码（`ID`） | 100 ps | 从 RegFile 读出寄存器值。 |
| 执行（`EX`） | 200 ps | 在 ALU 中做算术/逻辑运算。 |
| 访存（`MEM`） | 200 ps | 对 DMEM 读或写数据。 |
| 写回（`WB`） | 100 ps | 写回 RegFile。对单周期，我们假设这就是 WBSel 多路选择器的延迟加上建立时间。 |

:::

于是我们可以对一条用满所有阶段的指令——比如前面那条 `lw`——画出 @fig-timing-phases 这个简化时序图。
我们还可以做出
@tab-timing-instructions，它给出各种指令格式所需的时间。

:::{figure} images/timing-phases.png
:label: fig-timing-phases
:alt: "按阶段划分的时序图，标出用于估算单周期指令延迟的 IF、ID、EX、MEM 与 WB 区间。"

[一条 RISC-V 指令的五个步骤](#sec-five-steps)在单周期数据通路中的近似时序图。

:::

:::{table} （P&H 图 4.28）由各阶段的简化时间算出的每条指令总时间。
:label: tab-timing-instructions

| 指令 | IF (200ps) | ID (100ps) | EX (200ps) | MEM (200ps) | WB (100ps) | 总计 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `add` | X | X | X | | X | 600ps |
| `beq` | X | X | X | | | 500ps |
| `jal` | X | X | X | | X | 600ps |
| `lw` | X | X | X | X | X | 800ps |
| `sw` | X | X | X | X | | 700ps |
:::

虽然上面的 @tab-timing-instructions 给出的是完成每条指令的最短时间，但要注意：单周期数据通路和所有同步数字系统一样，共用一个时钟。

:::{warning} 单周期数据通路的时序是按最慢的指令来定的

尽管有些指令最快只要 500 ps，我们的单周期数据通路设计却要求每条指令的时间都是 **800 ps**，因为时钟周期必须留够最慢那条指令的时间：**load**。

在单周期数据通路中，这意味着**最高时钟频率 1.25 GHz**——尽管每个单独阶段最多只花 200 ps。
:::

还要注意，每条指令的关键路径往往是*串行*地访问主要硬件单元。换句话说，在每个时钟周期的大部分时间里，我们的大部分硬件都是空闲的，并没有在算出更多数据！

这些性能问题，以及更多别的问题，我们将在接下来*流水线化*的数据通路设计中解决。敬请期待！