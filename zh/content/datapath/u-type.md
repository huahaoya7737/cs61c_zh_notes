---
title: "支持 U-Type"
---

(sec-datapath-u-type)=
## 学习目标

* 实现一个支持 U-Type 指令（`lui` 与 `auipc`）的数据通路。
* 解释为什么（我们课程数据通路里的）ALU 需要支持把输入 `B` 直接接到输出。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/8q8l0tXs_Lc
:width: 100%
:title: "[CS61C FA20] 第 19.6 讲 - 单周期 CPU 数据通路 II：加入 U-Type"
:::

::::

到这一步，我们的数据通路已经能支持 R-Type、I-Type、S-Type、B-Type 和 J-Type 指令。只剩一种指令格式：**U-Type**（**高位立即数**，即 upper immediate）指令。继续往下看之前，请复习 [U-Type 指令](#sec-u-type)。

## U-Type 需要做的更新

要支持 U-Type：

* RegFile：我们不读寄存器，但写一个寄存器 `rd`。
* PC：我们既**读** PC，也**写** PC。要写入的值是 `pc + 4`。

我们需要做**两**处更新：

* [**立即数生成器**](#sec-datapath-immgen)现在必须支持 U-Type 指令中的立即数。
* [ALU](#sec-datapath-alu)必须支持让立即数直接通过（也就是只选 ALU 的输入 `B`，忽略输入 `A`）。`lui` 指令需要这个操作。

## 走一遍 `lui` 的数据通路

<!-- ::::{figure}
:label: anim-datapath-lui
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-lui.pptx
:width: 100%
:title: "走一遍 `lui` 数据通路的幻灯片。"
:::
`lui` 数据通路。用菜单栏逐步播放动画，或者下载一份 PDF/PPTX 文件。
:::: -->

::::{figure}
:label: anim-datapath-lui
:alt: "嵌入式幻灯片：在单周期数据通路上走查 lui（load upper immediate），把 U-Type 立即数接入 ALU 的直通路径和寄存器写回。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vQaJ2vmNAHWYtsHOqepOlL_mOnOM3HPvfvhTAO_CLlNLoEo17GiOuslYVycWHUb_w/pubembed?start=false&loop=false
:width: 100%
:title: "走一遍 `lui` 数据通路的幻灯片。"
:::
`lui` 数据通路。用菜单栏逐步播放动画，或者访问[原始的 Google 幻灯片](https://docs.google.com/presentation/d/11CKXsYN9z-0RRWkwVz-Ae6ZvZIcirluV/edit?usp=sharing)。
::::

1. **取指（Instruction Fetch）**：时钟周期开始时，读 PC，从 IMEM 取出当前指令。

    在下个时钟上升沿之前，把 `pc + 4` 接到 PC 的输入。

1. **译码（Instruction Decode）**：为 U-Type 指令构造立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行（Execute）**：取出 `imm` 的值，把它作为 ALU 的输出。

1. **访存（Memory）**：（我们不访问 DMEM，这一步跳过。）

1. **写回（Write Back）**：把 ALU 的输出写进目标寄存器，并把 `WBSel` 多路选择器的输出接到 RegFile 的 `wdata` 输入。

    在下一个时钟上升沿前后，`wdata`、`RegWEn` 和 `rd` 应当在 RegFile 的建立时间和保持时间内保持稳定。

:::{note} `lui` 指令的控制信号

* 把 `ImmSel` 配成 `U` 型立即数。
* 把 `RegWEn` 置为 `1`，即写回 RegFile
* 把 `BrUn` 置为_无关_ (*)[^dont-care]。
* 把 `ASel` 置为_无关_ (*)[^dont-care]。
* 把 `BSel` 置为 `1`。
* 把 `ALUSel` 设为“把输入 `B` 直接接到输出”（课程项目里叫 `bsel`）。
* 把 `MemRW` 置为 `Read`。这意味着**不**写 `DMEM`。
* 把 `WBSel` 置为 `1`（以便在 @anim-datapath-lui 中选中 `alu` 输出）。
* 把 `PCSel` 置为 `not taken`。

[^dont-care]: 关于“无关”的解释，见[存储指令的控制信号](#sec-control-store)。

:::

## 走一遍 `auipc` 的数据通路

<!-- ::::{figure}
:label: anim-datapath-auipc
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-auipc.pptx
:width: 100%
:title: "走一遍 `auipc` 数据通路的幻灯片。"
:::
`auipc` 数据通路。用菜单栏逐步播放动画，或者下载一份 PDF/PPTX 文件。
:::: -->

::::{figure}
:label: anim-datapath-auipc
:alt: "嵌入式幻灯片：在单周期数据通路上走查 auipc（add upper immediate to PC），把 PC 与高位立即数相加，为 PC 相对寻址做准备。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vQTNKmHKQSo2p_zRGfFjMYdnQ5QoIcEeFI57fdjlvmkOQJKbXAZ42_Y6x5iT8TNGw/pubembed?start=false&loop=false
:width: 100%
:title: "走一遍 `auipc` 数据通路的幻灯片。"
:::
`auipc` 数据通路。用菜单栏逐步播放动画，或者访问[原始的 Google 幻灯片](https://docs.google.com/presentation/d/117GS6W-vKD25dAOlAd9ycbFZpMBSAgp1/edit?usp=sharing)。
::::

1. **取指（Instruction Fetch）**：时钟周期开始时，读 PC，从 IMEM 取出当前指令。把 `pc` 送入 `EX` 阶段。

    在下个时钟上升沿之前，把 `pc + 4` 接到 PC 的输入。

1. **译码（Instruction Decode）**：为 U-Type 指令构造立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行（Execute）**：用 ALU 计算 `pc + imm`。因为控制信号是 `ASel=1` 和 `BSel=1`，ALU 前面那两个 MUX 会分别选中 `pc` 和 `imm`。因为 `ALUSel=Add`，ALU 会把这两个值加起来。

1. **访存（Memory）**：（我们不访问 DMEM，这一步跳过。）

1. **写回（Write Back）**：把 ALU 的输出写进目标寄存器，并把 `WBSel` 多路选择器的输出接到 RegFile 的 `wdata` 输入。

    在下一个时钟上升沿前后，`wdata`、`RegWEn` 和 `rd` 应当在 RegFile 的建立时间和保持时间内保持稳定。

:::{note} `auipc` 指令的控制信号

* 把 `ImmSel` 配成 `U` 型立即数。
* 把 `RegWEn` 置为 `1`，即写回 RegFile
* 把 `BrUn` 置为_无关_ (*)[^dont-care]。
* 把 `ASel` 置为 `1`
* 把 `BSel` 置为 `1`。
* 把 `ALUSel` 置为 `Add`。
* 把 `MemRW` 置为 `Read`。这意味着**不**写 `DMEM`。
* 把 `WBSel` 置为 `1`（以便在 @anim-datapath-auipc 中选中 `alu` 输出）。
* 把 `PCSel` 置为 `not taken`。

:::
