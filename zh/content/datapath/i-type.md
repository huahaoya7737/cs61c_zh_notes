---
title: "支持立即数"
---

(sec-datapath-i-type)=
## 学习目标

* 通过复用 ALU 并增加一个立即数生成器（immediate generator）块，实现一个既支持 R-Type 又支持 I-Type 算术/逻辑指令的数据通路（datapath）。
* 解释为什么 ALU 的 `B` 输入处需要一个 MUX。
* 设计一个立即数生成器块，从 32 位指令里输出 32 位的立即数（immediate）。
* 按指令格式扩展立即数生成器块，让它支持 I-、S-、B-、J-、U-Type 等多种立即数格式。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/vtZ6UAboFRk
:width: 100%
:title: "[CS61C FA20] 第 18.5 讲 - 单周期 CPU 数据通路 I：带立即数的数据通路"
:::

::::

## 构建一个 R-Type + `addi` 的处理器

我们把 R-Type 数据通路扩展一下，让它支持 I-Type 的算术与逻辑指令，先从 `addi` 开始。要支持 `addi`：

* RegFile：我们**读** _一个_ 寄存器 `rs1`，写一个寄存器 `rd`。要写入的值是 `R[rs1] + imm`，即被读寄存器的值与一个立即数之**和**。
* PC：我们既**读** PC，也**写** PC。要写入的值是 `pc + 4`。

`addi` 指令更新的状态和 R-Type 指令是同样这两个。但现在我们得把立即数 `imm` 造出来！

做法是：**复用** R-Type 数据通路里已经有的东西，然后考虑还要加哪些块。在 @fig-addi-cloud 里，我们注意到：

* 数据通路里 `PC = PC + 4` 这部分可以不动。
* RegFile 读/写那部分可以复用不少。我们仍然要读 `R[rs1]`、写 `R[rd]`。
* 我们要把两个 32 位值相加，所以大概应该复用 `ALU` 来做“加法”。
  * 接到 ALU 输入信号 `A` 的那根线可以不变。
  * 我们要把输入信号 `B` 改成立即数 `imm`，好让 ALU 算出 `alu = R[rs1] + imm`。

::::{figure} images/addi-cloud.png
:label: fig-addi-cloud
:width: 100%
:alt: "addi 的数据通路叠加图：复用了 R-type 的通路，并高亮标出需要新增立即数生成与 ALU 输入选择的地方。"

`addi`：复用 `PC = PC + 4` 这条回路，最好也复用 ALU 里的“加法”运算。
::::

因此我们需要**额外的逻辑**：对 I-Type 指令，把立即数 `imm` 送进 ALU 的输入 `B`（而不是 R-Type 用的 `R[rs2]`）。@fig-addi-new-blocks 引入这两个新块，并把它们接到已有的数据通路上：

1. 一个新的**多路选择器（MUX）**根据新的控制信号 `BSel` 选择 ALU 的输入 `B`。关于多路选择器，见[前面某一节](#sec-mux)。
    * 把 `BSel` 置为 `1`，送入立即数 `imm`。
    * 把 `Bsel` 置为 `0`，送入寄存器值 `R[rs2]`。
1. 一个新块——**立即数生成器**——根据指令位 `inst` 生成 32 位的值 `imm`。

::::{figure} images/addi-new-blocks.png
:label: fig-addi-new-blocks
:width: 100%
:alt: "更新后的数据通路：新增 ImmGen 块与 BSel 多路选择器，把寄存器数据或立即数送进 ALU 的 B 输入。"

`addi`：加上 `BSel` 多路选择器和 `ImmGen` 块。
::::

(sec-datapath-addi)=
## 走一遍 `addi` 的数据通路

带着这些新知识，我们来走一遍 `addi` 的数据通路。

<!-- ::::{figure}
:label: anim-datapath-addi
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-addi.pptx
:width: 100%
:alt: "addi 数据通路追踪幻灯片：展示控制选择，以及数据从 IMEM 和 RegFile 经 ALU 到写回的流动。"
:title: "走一遍 `addi` 数据通路的幻灯片。"
:::
`addi` 数据通路。用菜单栏逐步播放动画，或下载 PDF/PPTX 文件的副本。 
:::: -->

::::{figure}
:label: anim-datapath-addi
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vTd4As46cq50NW45y6rUi3eNLajyd-yaaiO2hky-fUgX5G5i5vQCgvdo0hQ78c2Bg/pubembed?start=false&loop=false
:width: 100%
:title: "走一遍 `addi` 数据通路的幻灯片。"
:::
`addi` 数据通路。用菜单栏逐步播放动画，或者访问[原始的 Google 幻灯片](https://docs.google.com/presentation/d/1P6cAJaZCHFy5jj-MFHh4L2hy7XHpCH47/edit?usp=sharing)。 
::::

1. **取指（Instruction Fetch）**：把 PC 自增到下一条指令（见 [R-Type 数据通路](#sec-datapath-add)）。从 IMEM 读出指令 `inst`。

1. **译码（Instruction Decode）**：
    * 从 RegFile 读出 `R[rs1]`（见 [R-Type](#sec-datapath-add)）。
    * 把目标寄存器 `rd` 准备好待写入。
    * 构造立即数 `imm`。对 [I-Type 指令](#tab-i-type)，把指令的高 12 位 `inst[31:20]` 接到立即数生成器块的输入。
    * 配置控制逻辑。
        * 把 `ImmSel` 配成 `I` 型立即数（现在只有一种立即数）。
        * 把 `RegWEn` 置为 `1`。
        * 把 `BSel` 置为 `1`。
        * 把 `ALUSel` 置为 `Add`。

    经过一段延迟，立即数生成器块的输出信号 `imm` 更新为经符号扩展的 32 位立即数，寄存器值 `R[rs1]` 已读出，控制信号也已就位。

1. **执行（Execute）**：因为控制线 `BSel=1` 选中了生成的立即数 `imm` 作为 ALU 输入 `B`，所以我们的 ALU 算出 `R[rs1] + imm`。

1. **访存（Memory）**：（我们不访问 DMEM，这一步跳过。）

1. **写回（Write Back）**：把 `alu` 接到 RegFile 的 `wdata` 输入，从而把 ALU 的输出写进目标寄存器（见 [R-Type](#sec-datapath-add)）。

    在接近下个时钟上升沿的时候，`wdata`、`RegWEn` 和 `rd` 应当在 RegFile 的建立时间和保持时间内保持稳定。


:::{note} RegFile 仍然输出两个信号！

在我们的数据通路里，读操作就像组合逻辑：RegFile、IMEM、DMEM 都是根据输入信号去读的。没有任何办法把读操作“关掉”。

数据 `inst[24:20]` 仍然送进 RegFile，RegFile 也照样输出 `R[rs2]`。
但控制信号 `Bsel=1` 意味着 `R[rs2]` 这条数据线被忽略。

一般来说，我们的图里不会把没被选中的数据线点亮。

:::

(sec-datapath-immgen)=
## 立即数生成器块

建议大家多看几个数据通路示例走查之后，再回来看这一节。

:::{note} 立即数生成器是组合逻辑

在完整的 RISC-V 实现里，我们的立即数生成器（@fig-element-immgen）为所有带立即数的指令格式生成 32 位的值。具体输出什么样的 32 位 `imm`，取决于指令 `inst`，它规定了：

* 立即数的“类型”，由指令格式类型决定：I-、S-、B-、J-、U-Type。
* 立即数各位在指令里处于哪些位置，这取决于指令类型。

建议回顾[前面某一节](#sec-imm-swirl)里讲的立即数“位绕排”。

:::

:::{figure} images/element-immgen.png
:label: fig-element-immgen
:alt: "I 型立即数的 ImmGen 块：输入为 inst[31:20]，输出为经符号扩展的 imm[31:0]。该块由 ImmSel 控制信号控制。"

立即数生成器块
:::

:::{table} 立即数生成器的信号。课程项目里若信号名不同，写在括号里。
:label: tab-immgen-signals
:align: center

| 名称 | 方向 | 位宽 | 说明 |
| :-- | :-- | :-- | :-- |
| 输入 | `inst`（`Instruction`） | 32 | 当前正在执行的指令 |
| 输入 | `ImmSel` | 3  | 决定如何重建这个立即数的值 |
| 输出 | `imm`（`Immediate`） | 32 | 指令中立即数的值 |

:::

回忆一下，立即数的各位存在指令的不同位置上，具体位置取决于指令类型。`ImmSel` 信号（由控制逻辑实现）决定这个子电路该生成哪种类型的立即数。

各种立即数的存储格式列在下面的 @tab-immgen-types 里。

:::{table} 来自 [RISC-V 绿色卡片](#sec-green-card)的立即数存储格式。
:label: tab-immgen-types
<table style="border: 1px solid black; border-collapse: collapse; font-family: monospace; width: 100%;">
  <thead>
    <tr style="background-color: #f2f2f2;">
      <th style="border: 1px solid black; padding: 5px; text-align: left;">类型</th>
      <th style="border: 1px solid black; padding: 5px; text-align: left;">ImmSel（默认）</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 31-20 位</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 19-12 位</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 11 位</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 10-5 位</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 4-1 位</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 0 位</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">I</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b000</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="3"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="3"><code>inst[30:20]</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">S</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b001</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="3"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[30:25]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[11:7]</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">B</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b010</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[7]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[30:25]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[11:8]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>0</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">U</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b011</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[31:12]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="4"><code>0</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">J</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b100</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[19:12]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[20]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[30:21]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>0</code></td>
    </tr>
  </tbody>
</table>

:::

观察与提醒：

* I* 型立即数应当按 I 型立即数处理，因为 ALU 在做移位时只用 B 输入的最低 5 位。
* 回忆一下，所有立即数都是 32 位，而且是**符号扩展**的。符号扩展在 @tab-immgen-types 里画成高位重复 `inst[31]`。
* U 型指令要求把立即数左移 12 位（例如参考卡片上 `lui` 写成 `rd = imm << 12`）。这个移位应该在立即数生成器里完成，这样数据通路就不需要再做额外的移位了。

下面几个小节里，我们“迭代地”搭建立即数生成器，先支持 I-Type，再支持 S-Type，然后支持 B-Type。J-Type 和 U-Type 立即数的实现，就留给你和课程项目了。

### I-Type

首先，假设我们的数据通路只支持来自 I-Type 指令的立即数。这时立即数生成器要做两件事，如 @fig-immgen-i-type 所示。
:::{figure} images/immgen-i-type.png
:label: fig-immgen-i-type
:alt: "I 型与 S 型立即数的 ImmGen 示意图：用一个多路选择器选择立即数低位，符号扩展与中间位接线共用。"

立即数生成器块：I-Type
:::

:::{note} 展开讲解
:class: dropdown

1. `imm[31:12]`：**符号扩展**。把**符号位** `inst[31]` 复制到立即数的高 20 位 `imm[31:12]`。
1. `imm[11:0]`：**接线**。把指令的高 12 位 `inst[31:20]` 直接接到输出的低 12 位 `imm[11:0]`。

:::


### I-Type、S-Type

接下来，假设我们的数据通路同时支持 I-Type 和 S-Type 指令的立即数。立即数生成器必须根据立即数类型来决定低位 `imm[4:0]`。在 @fig-immgen-i-s-type 里，我们用一个多路选择器完成这个选择。

:::{figure} images/immgen-i-s-type.png
:label: fig-immgen-i-s-type
:alt: "I 型与 S 型立即数的 ImmGen：用一个多路选择器路由散落的指令位，符号扩展共用。"

立即数生成器块：I-Type、S-Type
:::

:::{note} 展开讲解
:class: dropdown

1. `imm[31:12]`：**符号扩展**。在这两种指令格式里，`inst[31]` 都是立即数的符号位。把**符号位** `inst[31]` 复制到立即数的高 20 位 `imm[31:12]`。
1. `imm[11:5]`：**接线**。把指令位 `inst[31:25]` 直接接到输出 `imm[11:5]`。
1. `imm[4:0]`：**选择**。选出填进 `imm[4:0]` 的这五位：I-Type 取 `inst[24:20]`，S-Type 取 `inst[11:7]`。
:::

(sec-immgen-b-type)=
### I-Type、S-Type、B-Type

最后，假设我们的数据通路支持 I-Type、S-Type 和 B-Type 指令。立即数生成器的设计如 @fig-immgen-i-s-b-type 所示，这时用的多路选择器就更多了。

:::{figure} images/immgen-i-s-b-type.png
:label: fig-immgen-i-s-b-type
:alt: "I 型、S 型与 B 型立即数的 ImmGen：用多个多路选择器路由散落的指令位、符号扩展，以及隐式补零。"

立即数生成器块：I-Type、S-Type、B-Type
:::

:::{note} 展开讲解
:class: dropdown

1. `imm[31:12]`：**符号扩展**。在这三种指令格式里，`inst[31]` 都是立即数的符号位。把符号位 `inst[31]` 复制到立即数的高 20 位 `imm[31:12]`。
1. `imm[11]`：**选择**。I-Type 或 S-Type 取 `inst[31]`，B-Type 取 `inst[7]`。
1. `imm[10:5]`：**接线**。把指令位 `inst[30:25]` 直接接到输出 `imm[10:5]`。
1. `imm[4:1]`：**选择**。I-Type 取 `inst[24:21]`，S-Type 或 B-Type 取 `inst[11:8]`。
1. `imm[0]`：**选择**。I-Type 取 `inst[20]`，S-Type 取 `inst[7]`，B-Type 取 `0`（[隐式](#sec-implicit-zero-b-type)）。

:::

### 课程项目细节

:::{table} 课程项目中默认的 `ImmSel` 编码。你也可以自己另选一套。
:label: tab-immgen-operations

| `ImmGen` 取值 <br/>（项目用） | 立即数类型 |
| :-- | :-- |
| `0b000` | I |
| `0b001` | S |
| `0b010` | B |
| `0b011` | U |
| `0b100` | J |

:::
