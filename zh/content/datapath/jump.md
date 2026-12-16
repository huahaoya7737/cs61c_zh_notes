---
title: "支持跳转"
---

(sec-datapath-jump)=
## 学习目标

* 实现一个支持无条件跳转（`jal` 与 `jalr`）的数据通路。
* 比较为 `jal` 和 `jalr` 设置的控制信号。
* 解释为什么无条件跳转不使用分支比较器。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/op--CudioaA
:width: 100%
:title: "[CS61C FA20] 第 19.5 讲 - 单周期 CPU 数据通路 II：加入 JAL"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/l5ML8v9R8w8
:width: 100%
:title: "[CS61C FA20] 第 19.4 讲 - 单周期 CPU 数据通路 II：把 JALR 加入数据通路"
:::

::::

:::{note} 复习跳转指令

RISC-V 有两条无条件跳转指令。
关于无条件跳转的总体介绍，请复习[这一节](#sec-jumps)。

* `jal`（Jump and link）：唯一的 J-Type 指令；复习 [J-Type 细节](#sec-j-type)。
* `jalr`（Jump and link register）：一条 I-Type 指令；复习 [`jalr` 指令格式细节](#sec-jalr-itype)。

:::

## 为 `jal` 更新数据通路

要支持 `jal`：

* RegFile：我们不读寄存器，但写一个寄存器 `rd`。要写入的值是 `pc + 4`，也就是指向下一条指令的“链接”。
* PC：我们既**读** PC，也**写** PC。要写入的值是 `pc + imm`。

R-Type、I-Type、S-Type 和 B-Type 数据通路里的很多部件都可以复用。我们需要**更新**两个块，如 @fig-jal-new-blocks 所示。

::::{figure} images/jal-new-blocks.png
:label: fig-jal-new-blocks
:width: 100%
:alt: "跳转数据通路更新的示意：立即数生成器扩展以支持 J-Type，写回 MUX 加宽以纳入 PC 加 4 这个链接值。"

更新立即数生成器块和 `WBSel` 多路选择器。
::::

**立即数生成器**：升级[立即数生成器](#sec-datapath-immgen)，使其支持 J-Type 指令中的立即数。

**Mux**：`WBSel` 多路选择器现在必须在**三个值**之间选择 `wdata`（要写入 `R[rd]` 的数据）：

* 算术与逻辑类的 R-Type 或 I-Type 指令：ALU 的输出（`alu`），它现在同时接到 `addr` 和新的 MUX 上。
* 加载指令：DMEM 的输出（`mem`）。
* 跳转指令：`pc + 4`。

## 走一遍 `jal` 的数据通路

<!-- ::::{figure}
:label: anim-datapath-jal
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-jal.pptx
:width: 100%
:title: "走一遍 `jal` 数据通路的幻灯片。"
:::
`jal` 数据通路。用菜单栏逐步播放动画，或者下载一份 PDF/PPTX 文件。
:::: -->

::::{figure}
:label: anim-datapath-jal
:alt: "嵌入式幻灯片：在单周期数据通路上走查 jal 的 PC 相对跳转与链接，包括链接地址的保存与分支目标的 MUX 选择。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vRG-3tt1Kr0wyvIhKtNd4_QUT38Kn7gL8ulf_jXpKi8sUlQJ4Vk9cRW0woMIXuXbQ/pubembed?start=false&loop=false
:width: 100%
:title: "走一遍 `jal` 数据通路的幻灯片。"
:::
`jal` 数据通路。用菜单栏逐步播放动画，或者访问[原始的 Google 幻灯片](https://docs.google.com/presentation/d/1NTWJNNbw4Pk-2SlUlo8JLNw8fOSHKXvQ/edit?usp=sharing)。
::::

1. **取指（Instruction Fetch）**：时钟周期开始时，读 PC，从 IMEM 取出当前指令。把 `pc` 和 `pc + 4` 送给各个块。

    在下个时钟上升沿之前，把 ALU 的输出接到 PC 的输入。

1. **译码（Instruction Decode）**：为 J-Type 指令构造立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行（Execute）**：用 ALU 计算 `pc + imm`。因为控制信号是 `ASel=1` 和 `BSel=1`，ALU 前面那两个 MUX 会分别选中 `pc` 和 `imm`。因为 `ALUSel=Add`，这两个值会被 ALU 加起来，得到 `pc + imm`。

1. **访存（Memory）**：（我们不访问 DMEM，这一步跳过。）

1. **写回（Write Back）**：把 `pc + 4` 这个输出写进目标寄存器，方法是把 `WBSel` 多路选择器的输出接到 RegFile 的 `wdata` 输入。

    在下一个时钟上升沿前后，`wdata`、`RegWEn` 和 `rd` 应当在 RegFile 的建立时间和保持时间内保持稳定。


:::{note} `jal` 指令的控制信号

* 把 `ImmSel` 配成 `J` 型立即数。
* 把 `RegWEn` 置为 `1`，即写回 RegFile。
* 把 `BrUn` 置为_无关_ (*)[^dont-care]。`jal` 指令不使用分支比较器。
* 把 `ASel` 置为 `1`。
* 把 `BSel` 置为 `1`。
* 把 `ALUSel` 置为 `Add`。
* 把 `MemRW` 置为 `Read`。这意味着**不**写 DMEM。
* 把 `WBSel` 置为 `2`（以便在 @anim-datapath-jal 中选中 `pc + 4`）。
* 把 `PCSel` 置为 `taken`。

[^dont-care]: 关于“无关”的解释，见[存储指令的控制信号](#sec-control-store)。

:::

## 为 `jalr` 更新数据通路

要支持 `jalr`：

* RegFile：我们**读**一个寄存器 `rs1`，并写一个寄存器 `rd`。要写入的值是 `pc + 4`，也就是指向下一条指令的“链接”。
* PC：我们对 `PC` 既**读**又**写**。要写入的值是 `R[rs1] + imm`。

支持 `jalr` **完全不需要**对数据通路做任何更新！因为 `jalr` 是 I-Type，立即数生成器块已经支持它了。对 `jalr` 来说，我们只需要相应地设置控制信号。

## 走一遍 `jalr` 的数据通路

<!-- ::::{figure}
:label: anim-datapath-jalr
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-jalr.pptx
:width: 100%
:title: "走一遍 `jalr` 数据通路的幻灯片。"
:::
`jalr` 数据通路。用菜单栏逐步播放动画，或者下载一份 PDF/PPTX 文件。
:::: -->

::::{figure}
:label: anim-datapath-jalr
:alt: "嵌入式幻灯片：在单周期数据通路上走查 jalr 的寄存器加立即数跳转与链接。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vTeMjM-GcVH1ueYM4pQwmgUPEBfKJ4xf3PgkGmcv3eYiSOGlLuUZ4ty02YeXq1gqw/pubembed?start=false&loop=false
:width: 100%
:title: "走一遍 `jalr` 数据通路的幻灯片。"
:::
`jalr` 数据通路。用菜单栏逐步播放动画，或者访问[原始的 Google 幻灯片](https://docs.google.com/presentation/d/1E4qsF1FVE6fhnl1wTnp824rWql7BIc6r/edit?usp=sharing)。
::::

1. **取指（Instruction Fetch）**：时钟周期开始时，读 PC，从 `IMEM` 取出当前指令。把 `pc + 4` 送给各个块。

    在下个时钟上升沿之前，把 ALU 的输出接到 PC 的输入。

1. **译码（Instruction Decode）**：从 RegFile 读出 `R[rs1]`，为 I-Type 指令构造立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行（Execute）**：用 ALU 计算 `R[rs1] + imm`。因为控制信号是 `ASel=0` 和 `BSel=1`，ALU 前面那两个 MUX 会分别选中 `R[rs1]` 和 `imm`。因为 `ALUSel=Add`，ALU 会把这两个值加起来。

1. **访存（Memory）**：（我们不访问 DMEM，这一步跳过。）

1. **写回（Write Back）**：把 `pc + 4` 这个输出写进目标寄存器，并把 `WBSel` 多路选择器的输出接到 RegFile 的 `wdata` 输入。

    在下一个时钟上升沿前后，`wdata`、`RegWEn` 和 `rd` 应当在 RegFile 的建立时间和保持时间内保持稳定。


:::{note} `jalr` 指令的控制信号

* 把 `ImmSel` 配成 `I` 型立即数。
* 把 `RegWEn` 置为 `1`，即写回 RegFile。
* 把 `BrUn` 置为_无关_ (*)[^dont-care]。`jalr` 指令不使用分支比较器。
* 把 `ASel` 置为 `0`。
* 把 `BSel` 置为 `1`。
* 把 `ALUSel` 置为 `Add`。
* 把 `MemRW` 置为 `Read`。这意味着**不**写 DMEM。
* 把 `WBSel` 置为 `2`（以便在 @anim-datapath-jalr 中选中 `pc + 4`）。
* 把 `PCSel` 置为 `taken`。

:::
