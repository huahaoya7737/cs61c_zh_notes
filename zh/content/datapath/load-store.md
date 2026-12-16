---
title: "支持加载与存储"
---

(sec-datapath-load-store)=
## 学习目标

* 实现一个数据通路（datapath），让它支持加载（load，I-Type）与存储（store，S-Type）。
* 解释为什么某些控制信号可以被标记为“无关”（don't care，记作 *）。
* 为课程项目实现部分加载与部分存储，并对 DMEM 模块的最低要求形成基本认识。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/TnDpXz75SGA
:width: 100%
:title: "[CS61C FA20] 第 19.1 讲 - 单周期 CPU 数据通路 II：支持加载"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/Sra2m_9mgCU
:width: 100%
:title: "[CS61C FA20] 第 19.2 讲 - 单周期 CPU 数据通路 II：存储的数据通路"
:::

::::

## 构建一个能访问 DMEM 的处理器

加载与存储参与[五步流程](#sec-five-steps)中的 `MEM` 阶段。因此我们要引入额外的逻辑，把 DMEM 接到 ALU 和 RegFile 上。@fig-lw-new-blocks 描述了加载指令访问 DMEM 的情形。

::::{figure} images/lw-new-blocks.png
:label: fig-lw-new-blocks
:width: 100%
:alt: "加载数据通路的新增部分：DMEM 接到由 ALU 算出的地址上，另有一个写回多路选择器在 ALU 结果与内存数据之间做选择。"

对于加载指令的 `MEM` 阶段，把 DMEM 接到 ALU 上，并在 `WB`（Write Back，写回）阶段之前用一个多路选择器（mux）。
::::

**DMEM**：要读取某个地址上的内存，我们用 ALU 把地址算出来，即 `alu = R[rs1] + imm`。这正好复用了算术与逻辑 I-Type 指令的电路。

**Mux**：现在我们在 ALU 和 DMEM 之后加一个多路选择器，由控制信号 `WBSel` 决定 `wdata`（要写进 `R[rd]` 的数据）取下面两个值中的哪一个：

* 算术与逻辑 R-Type 或 I-Type 指令：取 ALU 的输出（`alu`），它现在同时接在 `addr` 和这个新的多路选择器上。
* 加载指令：取 DMEM 的输出（`mem`）。

<!-- ::::{figure}
:label: anim-datapath-lw
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-load.pptx
:width: 100%
:title: "追踪 `lw` 数据通路的幻灯片。"
:::
`lw` 数据通路。用菜单栏逐步播放动画，或下载 PDF/PPTX 文件的副本。
:::: -->

(sec-datapath-load)=
## 追踪加载的数据通路

回想一下，[加载](#sec-load-word)指令属于 [I-Type](#sec-rv-load)，因为它们读一个寄存器、带一个立即数（immediate），并把从内存读出的一个 32 位值写进一个寄存器。

对于 `lw`，我们用和 `addi` 类似的数据通路，只是改用 ALU 算出一个地址送进 DMEM。状态更新如下：

* RegFile：我们**读** _一个_ 寄存器 `rs1`，写一个寄存器 `rd`。要写的值是一个**字（word）**（再说一次，因为是 `lw`），它是从内存读出来的。
* PC：我们**读** PC，也**写** PC。要写的值是 `pc + 4`。
* DMEM：我们**读**地址 `R[rs1] + imm` 处的内存字。

::::{figure}
:label: anim-datapath-lw
:alt: "嵌入式幻灯片，演示 load word 指令在单周期数据通路上如何计算地址、读内存并把结果写回寄存器。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vRxeC98vPTgADlY5t3P_seJfptV4jyHqG7xxR6X7tcr52EXVEiCtcOQBg_0cgacHA/pubembed?start=false&loop=false
:width: 100%
:title: "追踪 `lw` 数据通路的幻灯片。"
:::
`lw` 数据通路。用菜单栏逐步播放动画，或访问[原始的 Google 幻灯片](https://docs.google.com/presentation/d/1UahZFjwYvnpvTWXY9JrPKPvzLzPE00Jg/edit?usp=sharing)。
::::

1. **取指（Instruction Fetch）**：把 PC 自增到下一条指令（见 [R-Type 数据通路](#sec-datapath-add)）。从 IMEM 读出指令 `inst`。

1. **译码（Instruction Decode）**：从 RegFile 取出 `R[rs1]`，为 [I-Type 指令](#tab-i-type)拼出立即数 `imm`（见 [I-Type 数据通路](#sec-datapath-i-type)）。同时配置控制逻辑：
    * `ImmSel` 设为 `I` 型立即数。
    * `RegWEn` 设为 `1`。
    * `BSel` 设为 `1`。
    * `ALUSel` 设为 `Add`。
    * `MemRW` 设为 `Read`。
    * `WBSel` 设为 `0`。

    过一段延迟之后，立即数生成器模块把它的输出信号 `imm` 更新为经过符号扩展（sign extension）的 32 位立即数值，寄存器值 `R[rs1]` 也读出来了，控制信号也已经置好。

1. **执行（Execute）**：因为控制线 `BSel=1` 为 ALU 的输入 `B` 选中了生成的立即数 `imm`，所以 ALU 计算 `R[rs1] + imm`。

1. **访存（Memory）**：读地址 `alu = R[rs1] + imm` 处的内存。过一段延迟之后，输出信号 `mem` 的值就是 `Mem[R[rs1] + imm]`。

1. **写回（Write Back）**：把 DMEM 的输出写进目标寄存器，也就是把 `WBSel` 多路选择器的输出接到 RegFile 的 `wdata` 输入上。

    在下一个上升时钟沿前后，`wdata`、`RegWEn` 和 `rd` 应当在 RegFile 的建立时间（setup time）与保持时间（hold time）内保持稳定。

(sec-datapath-store)=
## 追踪存储的数据通路

相比之下，[存储](#sec-store-word)指令属于 [S-Type](#sec-s-type)，因为它们读两个寄存器、带一个立即数，并且写内存。存储不往寄存器里写数据。

我们**不需要**为存储新增模块，但我们还需要做到：

* 升级立即数生成器（Immediate Generator），让它支持 S-Type 指令的立即数；我们建议你稍后读一读[那一节](#sec-datapath-immgen)。
* 把 `R[rs2]` 接到 `wdata`（DMEM 的输入信号）上。

::::{figure}
:label: anim-datapath-sw
:alt: "嵌入式幻灯片，演示 store word 指令在单周期数据通路上如何计算地址并写内存。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vRiHxdtVBLJ-3cMkMSg7t09c_DM0b4oXInmUggpSThdg0P3Cp4O7gh4ojtZhFfd8g/pubembed?start=false&loop=false
:width: 100%
:title: "追踪 `sw` 数据通路的幻灯片。"
:::
`sw` 数据通路。用菜单栏逐步播放动画，或访问[原始的 Google 幻灯片](https://docs.google.com/presentation/d/1QO1RMuVSP-5Y_18RVc8Oy_QMXSK0JYqN/edit?usp=sharing)。
::::

1. **取指**：把 PC 自增到下一条指令（见 [R-Type 数据通路](#sec-datapath-add)）。

1. **译码**：从 RegFile 取出 `R[rs1]` 和 `R[rs2]`，并为 S-Type 指令拼出立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行**：因为控制线 `BSel=1` 为 ALU 的输入 `B` 选中了生成的立即数 `imm`，所以 ALU 计算 `R[rs1] + imm`。

1. **访存**：保持住 `addr` 和 `wdata`（DMEM 的输入），在地址 `alu = R[rs1] + imm` 处写内存。

    在下一个上升时钟沿前后，`wdata`（DMEM 输入）、`MemRW` 和 `addr` 应当在 DMEM 的建立时间与保持时间内保持稳定。

1. **写回**：（我们不写 RegFile，所以这一步跳过。）

(sec-control-store)=
:::{note} 存储指令的控制信号

* `ImmSel` 设为 `S` 型立即数。
* `RegWEn` 设为 `0`。这意味着**不**写回 RegFile。
* `BSel` 设为 `1`。
* `ALUSel` 设为 `Add`。
* `MemRW` 设为 `Write`。这意味着在下一个上升时钟沿写 `DMEM`。
* `WBSel` 设为 _随便什么_。

我们**不关心**（don't care）信号 `WBSel`，因为 `RegWEn` 已经置为 `0`。我们把“无关”记作 `*`，意思是对于存储指令，`WBSel` 取 `0` 或 `1` 都一样。

:::

(sec-datapath-partial-load-store)=
## 部分加载与部分存储：课程项目细节

这一节讨论如何实现部分加载与部分存储。本节里的细节只针对课程项目。我们先介绍课程项目 DMEM 模块的额外功能。

:::{note} 复习部分加载与部分存储

我们建议你在继续之前，先复习[前面某一节](#sec-partial-load-store)关于部分加载与部分存储的内容。
:::

回想一下[前面某一节](#sec-rv-aligned)：按照 RISC-V 标准，字（word）的加载与存储应当给出字对齐的地址。因此本课程（以及课程项目）中的 DMEM 访存遵循下面这些约定：

* 所有 DMEM 访存都是**字**访问。地址必须是 32 位宽，并且是 **4 的倍数**。
* 加载一次读一个字（4 个字节）。
* 存储一次最多写 4 个字节，写哪几个字节由[位掩码](#sec-bitmasks)指定。

考虑 @fig-aligned-memory，它把内存中的每个字节都画出来，并用它的 32 位地址来指称。

* 在一次访问里，DMEM 只能访问图中某一个红框内的 4 个字节，例如内存地址 `0-1-2-3` 或 `12-13-14-15` 上的字节。
* 在一次访问里，DMEM 不能跨图中两个红框去访问 4 个字节，例如内存地址 `13-14-15-16` 上的字节。那需要两次访问。

:::{figure} images/aligned-memory.svg
:label: fig-aligned-memory
:width: 30%
:alt: "按字节编址的内存分行画出，每个对齐的 4 字节字边界外用红框标出，用来说明哪些字访问是合法的。"
对齐内存示意图（每 4 个字节一个红框）。
:::

:::{note} 不要考虑字节序
字节序（endianness）只有在你要把一组 4 个字节解释成一个字（例如整数、地址），再在它上面做某种运算时，才变得相关。在这个抽象层次上，我们只需要关心加载和存储的是哪些位，而不必关心这些位是什么意思。
:::

(sec-datapath-dmem-details)=
### 字对齐的 DMEM

* **DMEM 强制访存使用 4 字节倍数的地址。** DMEM 会把你给的任何地址的最低 2 位置零（也就是向下取整到最近的 4 的倍数），然后从这个改过的地址开始访问 4 个字节。

    举例来说，如果你给 DMEM 的地址是 `19` = `0b010011`，DMEM 会把最低 2 位置零得到 `16` = `0b010000`，然后从这个改过的地址开始访问 4 个字节（`16-17-18-19`）。

    你不需要自己去把最低 2 位置零——提供的 DMEM 实现会自动对你给的任何地址做这件事。

* **假设指令中的访存不跨字边界。** 所有指令都应当遵守 RV32I 标准约定，不会在内存中跨字边界（也就是说，一次访问永远不会跨过 @fig-aligned-memory 里的红线）。
  * 所有 `lw` 和 `sw` 指令使用的内存地址都以 `0b00` 结尾（即都是 4 的倍数）。
  * 所有 `lh`、`lhu`、`sh` 指令使用的内存地址以 `0b00`、`0b01` 或 `0b10` 结尾（永远不会是以 `0b11` 结尾的地址[^why]）。
  * 所有 `lb`、`lbu`、`sb` 指令可以使用任意内存地址。[^why]

* **DMEM 只使用低 16 位。** 由于 Logisim 的规模限制，存储单元只使用所给地址的低 16 位，高 16 位会被丢弃。这意味着内存只能存 $2^{16}$ 个字节的数据。

    提供的测试总是把地址的高 16 位设为 0，你写的任何测试在与内存打交道时也应当避免使用高 16 位。

* **部分存储**：具体的细节（例如单元测试）见下面一节。

[^why]: 这些情况为什么跨／不跨 32 位字边界，我们留给你自己判断。

### 部分加载

课程项目里的 `partial_load.circ` 电路，负责接收从 DMEM 读出的 32 位数据，抽出需要的数据，再对它做处理，最后放进一个 32 位寄存器。这个子电路的信号见 @tab-partial-load。

:::{table} 课程项目中部分加载子电路的信号。
:label: tab-partial-load

| **名称** | **方向** | **位宽** | **描述** |
| :--- | :--- | :--- | :--- |
| `Instruction` | 输入 | 32 | 正在执行的加载指令。 |
| `MemAddress` | 输入 | 32 | 要读的内存地址。[^addr-vs-access] |
| `DataFromMem` | 输入 | 32 | 从 DMEM 读出的数据。 |
| `DataToReg` | 输出 | 32 | 要放进寄存器的数据。 |
:::

[^addr-vs-access]: 注意：`MemAddress` 这个地址的最低两位（例如由指令算出来的那两位）**不会**被置零。不过 DMEM 在访存之前会把地址转成 4 的倍数。

**行为**：对于加载，DMEM 总是从 4 字节倍数的地址开始读 32 位内存。然后部分加载子电路用指令本身来决定要抽出哪些字节。

**例 1**。假设有一条 `lb` 指令，地址是 `6` = `0b000110`。

* DMEM 会读出地址 `4-5-6-7` 上的 4 个字节。
* 我们只要地址 `6` 上的那个字节（再说一次，是 `lb` 指令）。
* 地址 `6` 的最低 2 位是 `0b10`，所以我们要的是 DMEM 读出数据里的第 2 个字节（从 0 开始数，即第 16-23 位）。

**例 2**。假设有一条 `lh` 指令，地址是 `9` = `0b001001`。

* DMEM 会读出地址 `8-9-10-11` 上的 4 个字节。
* 我们要的是地址 `9-10` 上的那两个字节（再说一次，是 `lh` 指令）。
* 地址 `9` 的最低 2 位是 `0b01`，所以我们要从第 1 个字节（从 0 开始数）开始抽，一共抽两个字节，即 DMEM 读出数据的第 8-23 位。

:::{table} 如果有用：课程项目部分加载子电路里应当处理的所有情形。`SignExt` 表示符号扩展。
:label: tab-partial-load-details

| 指令 | `MemAddress[1:0]`[^addr-vs-access] | 要放进 `DataToReg` 的值 |
| :--- | :--- | :--- |
| `lb` | `00` | `SignExt(DataFromMem[7:0])` |
| `lb` | `01` | `SignExt(DataFromMem[15:8])` |
| `lb` | `10` | `SignExt(DataFromMem[23:16])` |
| `lb` | `11` | `SignExt(DataFromMem[31:24])` |
| `lh` | `00` | `SignExt(DataFromMem[15:0])` |
| `lh` | `01` | `SignExt(DataFromMem[23:8])` |
| `lh` | `10` | `SignExt(DataFromMem[31:16])` |
| `lw` | `00` | `DataFromMem` |

:::

### 部分存储

课程项目里的 `partial_store.circ` 电路，负责接收从寄存器来的数据，对它做处理，再把相关的字节存进内存。这个子电路的信号见 @tab-partial-store。

:::{table} 课程项目中部分存储子电路的信号。
:label: tab-partial-store

| **信号名** | **方向** | **位宽** | **描述** |
| :--- | :--- | :--- | :--- |
| `Instruction` | 输入 | 32 | 正在执行的存储指令。 |
| `MemAddress` | 输入 | 32 | 要写入的内存地址。[^addr-vs-access] |
| `DataFromReg` | 输入 | 32 | 从寄存器来的数据。 |
| `MemWEn` | 输入 | 1 | 控制信号，表示这条指令是否允许写内存。 |
| `DataToMem` | 输出 | 32 | 要写入内存的数据。 |
| `MemWriteMask` | 输出 | 4 | 写掩码，表示 `DataToMem` 的每个字节是否会被写进内存。 |
:::

**行为**：对于存储，DMEM 会把经过位掩码处理的数据写到 4 字节倍数的地址上。4 位**写掩码（write-mask）** `MemWriteMask` 的每一位对应这个字的 4 个字节；如果 `MemWriteMask` 里某一位是 0，DMEM 就不会把 `DataToMem` 中对应的那个字节写进内存。

**例 1**：假设有一条 `sb` 指令，地址是 `3` = `0b000011`。

* 在这个字的字节地址 `0-1-2-3` 当中，我们其实只想写地址 `3` 上的那一个字节，因为地址 `3` 的最低 2 位是 `0b11`（而且它是 `sb` 指令）。
* 构造一个 32 位的值，让第 24-31 位是我们要存进内存的那 8 位。[^doesnt-matter]
* 构造一个 4 位的写掩码 `0b1000`，它的意思是只把第 3 个字节写进内存，内存字里其他的字节保持不变。

**例 2**：假设有一条 `sh` 指令，地址是 `2` = `0b000010`。

* 在这个字的字节地址 `0-1-2-3` 当中，我们其实想写地址 `2` 和 `3` 上的那两个字节，因为地址 `2` 的最低 2 位是 `0b10`（而且它是 `sh` 指令）。
* 构造一个 32 位的值，让第 16-31 位是我们要存进内存的那 16 位。[^doesnt-matter]
* 构造一个 4 位的写掩码 `0b1100`，它的意思是只把第 2 和第 3 个字节写进内存，内存字里其他的字节保持不变。

[^doesnt-matter]: 低位 0-23 可以全是 0，不过实际上因为有 `MemWriteMask`，这几位并不重要。

注意，`sh` 和 `sb` 指令把数据放在 32 位值的低位，也就是分别放在低 16 位和低 8 位。见 @tab-partial-store-details。

:::{table} 如果有用：课程项目部分存储子电路里应当处理的所有情形。（也回忆一下[存储不做符号扩展](#sec-partial-load-store)。）
:label: tab-partial-store-details

| 指令 | `MemAddress[1:0]`[^addr-vs-access]  | `DataToMem[31:24]` | `DataToMem[23:16]` | `DataToMem[15:8]` | `DataToMem[7:0]` | `MemWriteMask` |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `sb` | `00` | `0` | `0` | `0` | `DataFromReg[7:0]` | `0001` |
| `sb` | `01` | `0` | `0` | `DataFromReg[7:0]` | `0` | `0010` |
| `sb` | `10` | `0` | `DataFromReg[7:0]` | `0` | `0` | `0100` |
| `sb` | `11` | `DataFromReg[7:0]` | `0` | `0` | `0` | `1000` |
| `sh` | `00` | `0` | `0` | `DataFromReg[15:8]` | `DataFromReg[7:0]` | `0011` |
| `sh` | `10` | `DataFromReg[15:8]` | `DataFromReg[7:0]` | `0` | `0` | `1100` |
| `sw` | `0b00` | `DataFromReg[31:24]` | `DataFromReg[23:16]` | `DataFromReg[15:8]` | `DataFromReg[7:0]` | `1111` |

:::

课程项目的提示／提醒：

* 记住：当指令不是存储指令时，我们**不应该写**。当 `MemWEn` 控制信号为 0 时，`MemWriteMask` 应当置为 `0b0000`。
* `DataToMem` 里没有被写进文件的那几个字节（也就是 `MemWriteMask` 为 0 的地方）理论上可以取任意值[^doesnt-matter]，但 @tab-partial-store-details 在表里把它们列成 0。这一部分的单元测试也假定这些字节会是 0。
