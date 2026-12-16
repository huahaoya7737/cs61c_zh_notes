---
title: "流水线洗衣"
---

(sec-laundry-analogy)=
## 学习目标

* 用洗衣作为类比来理解流水线式的体系结构。
* 比较顺序式体系结构与流水线式体系结构的延迟（latency）和吞吐量（throughput）。
* 理解流水线之所以能提升性能，是靠提高指令吞吐量，而不是靠缩短单条指令的执行时间。指令吞吐量才是重要的指标，因为真实程序要执行数十亿条指令。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/y52uRSQGYms
:width: 100%
:title: "[CS61C FA20] 第 21.4 讲 - 流水线 I：流水线入门"
:::

::::

**流水线（pipelining）**这一概念将提高我们的计算吞吐量。在进入 RISC-V 流水线之前，我们先从一个现实生活中的洗衣例子讲起。任何洗过大量衣服的人，其实都在直觉上用过流水线。洗衣服的四个步骤如 @fig-laundry-setup 所示：
:::{figure} images/laundry-setup.png
:label: fig-laundry-setup
:width: 100%
:alt: "洗衣房布置示意图，把洗衣机、烘干机和叠衣这三项任务映射为流水线式的流水级，每一级依次花费 30 分钟。"

洗衣类比。
:::

1. **洗衣机级**（Washer Stage，30 分钟）。把一桶脏衣服放进洗衣机。
1. **烘干机级**（Dryer Stage，30 分钟）。洗衣机洗完后，把湿的一桶衣服放进烘干机。
1. **"叠衣人"级**（"Folder" Stage，30 分钟）。烘干结束后，把干衣服放到桌上叠好。
1. **"收纳人"级**（"Stasher" Stage，30 分钟）。叠完后，把衣服放进抽屉。

假设我们的洗衣**基准任务（benchmark task）**是：自助洗衣店（或者说共用洗衣房）里有四个人[^laundry-assumptions]，他们都要在周日晚上洗衣服。在 @fig-laundry-setup 中，每个人用一个写着自己编号的洗衣袋表示（1 到 4）。

[^laundry-assumptions]: 这间共用洗衣房有一台洗衣机、一台烘干机、一张叠衣台，还有无穷多但只有一套的抽屉，而且这些抽屉不知怎么就在这间屋子里。

## 顺序式洗衣

先考虑**顺序式**的洗衣方式：同一时间只能有一个人使用这间屋子，[^sequential-assumptions] 如 @fig-laundry-sequential 所示。
1 号从下午 6 点开始，8 点做完全部四个步骤；接着 2 号从 8 点做到 10 点，然后是 3 号，最后是 4 号，他要一直做到凌晨 2 点。

[^sequential-assumptions]: 设想共用洗衣房只有一把钥匙。在洗涤阶段开始时，你瞬间拿到钥匙，开门进去，再把门锁上，让别人进不来。然后就在叠衣阶段结束的那一刻，你瞬间开锁出来，再把门锁上，把钥匙放回去。

:::{figure} images/sequential-laundry.png
:label: fig-laundry-sequential
:width: 100%
:alt: "顺序式洗衣时间表：上一个人的一桶衣服把洗涤、烘干、叠衣和收纳所有流水级都做完之后，下一个人才能开始。"

顺序式洗衣的时间线。
:::

这种执行方式，仅仅**4 桶**衣服就要花上**8 小时**。如果仔细看这四种主要资源，它们大部分时间都被浪费了；毕竟每个人在这四个步骤中，都是独占洗衣机、烘干机、叠衣台和抽屉中的一样。比如洗衣机，在整整两个小时里只用了 30 分钟。

如果我们尝试把这些步骤并发地做起来，让每个人执行不同的步骤，肯定能做得更好。这正是**流水线**背后的直觉。

## 流水线式洗衣

现在考虑**流水线式**的洗衣方式：[^pipelined-assumptions] 1 号一用完洗衣机、把湿衣服拿出来送去烘干机，2 号就可以把自己的脏衣服放进洗衣机，依此类推。在 @fig-laundry-parallel 中，1 号仍然是下午 6 点开始、8 点结束，但现在 4 号可以在晚上 7:30 就早早开始，9:30 就能做完。呼！

[^pipelined-assumptions]: 假设现在门不上锁了。洗衣店老板把这个问题解决了。

:::{figure} images/parallel-laundry.png
:label: fig-laundry-parallel
:width: 50%
:alt: "流水线式洗衣时间表：不同顾客的洗涤、烘干和叠衣工作相互重叠，以优化时间。只要前面的人进入烘干阶段（第 2 级），后一个人就可以开始洗涤阶段（第 1 级）。"

流水线式洗衣的时间线。
:::

这种执行方式，同样**4 桶**衣服只需要**3.5 小时**。在不同的 30 分钟区间里，顾客们共同使用这四种资源，因为他们在完成洗衣流程中不同的步骤（@fig-different-phases）。在 7:30–8 点这个区间，四种资源全都被顾客占用了。

:::{figure} images/customers-different-phases.png
:label: fig-different-phases
:width: 100%
:alt: "流水线式洗衣的两个同步视图：左边是时间线，显示四位顾客各自在前面的人开始烘干阶段时就启动自己的洗涤阶段；右边是某个 30 分钟区间内洗衣各阶段按顺序的推进情况，显示这 30 分钟里每一级分别由不同的顾客使用。"

流水线式洗衣的两个视图：随时间变化的视图（左）与某个时间区间（例如 7:00–7:30）内洗衣房状态的快照（右）。
:::

## 洗衣：延迟与吞吐量

摘自 P&H 4.6：

> 流水线的悖论在于：把一只脏袜子放进洗衣机，到它被烘干、叠好、收好，这段时间在流水线下并没有变短；流水线之所以对很多桶衣服来说更快，是因为所有事情都在并行进行，于是每小时能洗完更多桶。流水线提升的是我们洗衣系统的\*吞吐量\*。所以，流水线不会缩短完成一桶衣服所需的时间，但当我们有很多桶衣服要洗时，吞吐量的提升会缩短完成全部工作所需的总时间。

@tab-laundry-compare 给出了我们的洗衣基准任务上的各项性能指标：

:::{table} 延迟与吞吐量：顺序式洗衣与并行洗衣。
:label: tab-laundry-compare
:align: center

| 度量 | 洗衣类比 | 顺序式 | 流水线式 |
| :--- | :--- | :--- | :--- |
| 程序执行时间 | 完成全部 4 桶衣服的时间 | 8 小时 | 3.5 小时 |
| 指令延迟 | 完成一桶衣服的时间 | 2 小时 | 2 小时 |
| 指令吞吐量 | 每 30 分钟平均完成桶数\* | 0.25 | 1\*|
:::

注（\*）：对我们这个只有 4 位顾客的小任务来说，吞吐量只是近似值。在这个例子里，4 桶衣服在七个 30 分钟区间内完成，大约是每个 30 分钟区间 0.57 桶。不过，如果我们有很多顾客，流水线就会被完全"填满"，此时恰好每 30 分钟有一位顾客完成。我们在 @tab-laundry-compare 中给出的就是这个稳态值。

<!--
:::{figure} images/ipc-timeline.png
:label: fig-ipc-timeline
:width: 100%
:alt: "IPC 风格的时间线：流水线填满之后，每个周期完成一位顾客。"

展示洗衣类比中每个"周期"完成一位顾客的 IPC 时间线图。
:::
-->

(sec-processor-hl)=
## RISC-V 处理器：顺序式与流水线式

让我们把这个洗衣类比翻译回 RISC-V 处理器。

来看一条像 `add t0 t1 t2` 这样的指令，在**单周期处理器**中是如何访问硬件的。与我们计算[指令时序](#sec-instruction-timing)时一样，@fig-single-cycle-processor-hl 用它的[主要硬件单元](#tab-timing-steps)来表示这五个阶段[^pedantic]。

[^pedantic]: 步骤？阶段？流水级？可以看看我们讨论 RISC-V 指令的五个步骤时的[这条注释](#sec-phases-stages)。

:::{figure} images/single-cycle-processor-hl.png
:label: fig-single-cycle-processor-hl
:width: 100%
:alt: "单周期处理器执行一条 add 指令的五个阶段图标，并按硬件资源用阴影标出读与写。这些阶段包括带 IMEM 块的 IF、带 Reg 块的 ID、带 ALU 的 EX、带 DMEM 块的 MEM，以及带 Reg 块的 WB。"

单周期处理器执行指令 `add t0 t1 t2` 的高层示意图。我们对[五个阶段](#sec-five-steps)各采用一个图形表示，每个符号代表该阶段访问的主要硬件资源。阴影表示该单元是被读（即 `IF` 中的 IMEM 和 `ID` 中的 RegFile 右半部分被涂上阴影）还是被写（即 `WB` 中的 RegFile 左半部分被涂上阴影）。对于 R-Type 指令，MEM 是透明的，因为 `add` 不访问数据存储器。
:::

假设我们用这台单周期处理器依次执行三条指令。

```bash
add t0 t1 t2
or  t3 t4 t5
lw  t6 8(t7)
```

在我们的**单周期 CPU**中，_一个时钟周期内只能有一条指令按顺序访问资源_。如 @fig-sequential-processor 所示，执行这三条指令要花 $3 \cdot t_{cycle}$ 的时间，其中 $t_{instruction} = t_{cycle}$。

:::{figure} images/sequential-processor.png
:label: fig-sequential-processor
:width: 100%
:alt: "三条指令的单周期处理器时间线：每条指令占满一个完整周期，并且要等前一条指令完成所有阶段之后才开始。"

三条指令占用单周期处理器的情况。指令时间 $t_{instruction}$ 等于一个时钟周期的长度 $t_{cycle}$。
:::

而在一台**流水线式**处理器中，多条指令在同一个周期里访问不同的资源。沿用洗衣类比，我们希望设计出一台能达到 @fig-pipelined-processor 中时间线的流水线处理器。

:::{figure} images/pipelined-processor.png
:label: fig-pipelined-processor
:width: 100%
:alt: "三条指令在 IF 到 WB 各阶段相互重叠的五级流水线处理器时间线。"

三条指令占用流水线式 RISC-V 处理器的情况。第一个周期，`add` 处于 `IF` 阶段。第二个周期，`or` 处于 `IF` 阶段，而 `add` 已经进入 `ID` 阶段。第三个周期，`lw` 处于 `IF` 阶段，而 `or` 和 `add` 分别进入了 `ID` 和 `EX` 阶段。现在每条指令都要**五个周期**才能执行完，但时钟周期可以按最长那一级的长度来定。
:::

如果我们考察 `add t0 t1 t2` 这条指令如何访问这个_流水线式_处理器，会看到类似 @fig-pipelined-processor-hl 的情况。

:::{figure} images/pipelined-processor-hl.png
:label: fig-pipelined-processor-hl
:width: 100%
:alt: "执行 add 指令的高层流水线处理器资源使用图，显示逐级的硬件活动。"

流水线式处理器执行指令 `add t0 t1 t2` 的高层示意图。阴影的含义见 @fig-single-cycle-processor-hl 的图注。
:::

几点说明：

* 我们用[流水线寄存器](#sec-pipelining-circuits)把每一级隔开，这意味着**每个流水级占用一个时钟周期**。这个设计我们在[下一节](#sec-five-stage-pipeline)里详细讨论。
* `add` 指令现在要**五个周期**才能执行完，所以 $t_{instruction} = 5 \cdot t_{cycle}$。
* 三条指令合起来现在要花 $7 \cdot t_{cycle}$ 的时间执行。
* 每个周期都_短得多_，所以整体程序执行时间比单周期处理器更短。

:::{hint} 流水线处理器的时钟

在流水线处理器中**仍然只有一个时钟**，它被所有流水级共用。时钟周期受制于_最慢_那一级的时长。
:::

流水线处理器中所有流水级的长度都_相同_。我们沿用单周期处理器在各阶段的时长，也就是我们讲[指令时序](#sec-instruction-timing)时的 @tab-timing-steps。在流水线里，尽管 `ID` 和 `WB` 两级中的硬件可能算得更快，但只有一个时钟就意味着它们也要和别的级花一样长的时间。

:::{table} 步骤时序：单周期处理器中的阶段与五级流水线处理器中的流水级。在单周期处理器中，五个步骤必须在单个周期内完成，所以阶段长度就是操作时间。在流水线处理器中，每个步骤的时长都定为一个流水级的长度，而这个长度又必须等于一个时钟周期（因为存在[流水线寄存器](#sec-five-stage-pipeline)）。
:label: tab-timing-steps-compare

| 步骤 | 操作时间 | 单周期中的阶段时长 | 流水线中的流水级时长 |
| :-- | :-- | :-- | :-- |
| 取指（Instruction Fetch，`IF`） | 200 ps | 200 ps | 200 ps |
| 译码（Instruction Decode，`ID`） | 100 ps | 100 ps | 200 ps |
| 执行（Execute，`EX`） | 200ps | 200 ps | 200 ps |
| 访存（Memory Access，`MEM`） | 200ps | 200 ps | 200 ps |
| 写回（Write Back，`WB`） | 100ps | 100 ps | 200 ps |
:::

我们在 @tab-processor-compare 中比较这两种性能。

:::{table} 性能比较：单周期处理器与五级流水线处理器。
:label: tab-processor-compare
:align: center

| 比较项 | 顺序式 | 流水线式 |
| :--- | :--- | :--- |
| 高层示意图 | INSERT | INSERT |
| 步骤时序 | （见 @tab-timing-steps-compare）<br/> 200 ps（`IF`、`EX`、`MEM`）；100 ps（`ID`、`WB`） | 200 ps（所有流水级长度相同） |
| 时钟周期 $t_{cycle}$ | 200 + 100 + 200 + 200 + 100 = 800 ps | 200 ps |
| 指令延迟<br/>$t_{instruction}$ | $t_{cycle}$ = 800 ps | $5 \cdot t_{cycle}$ = 1000 ps |
| 时钟频率 | 1/800 ps = 1.25 GHz | 1/200 ps = 5 GHz |

:::

### 流水线加速比

根据 @tab-processor-compare，我们的**吞吐量增益**，也就是流水线带来的加速比，接近两条指令之间的时间之比。一种做法是拿一个基准程序，比如 100 万条 `lw` 指令[^no-hazards]，分别给单周期处理器和流水线处理器计时：

[^no-hazards]: 我们假设这个程序里没有 [load 数据冒险](#sec-data-hazards-load)。

* 单周期处理器要花 $10^{6} \cdot t_{cycle}$ = 800,000,000 ps。
* 流水线处理器要花 $10^{6} \cdot t_{cycle} + 4 \cdot t_{cycle}$ = 200,000,800 ps，其中那四个周期用来容纳流水线的"启动"时间（此时流水线还没有被全部用上）。

取两者总执行时间之比：

$$ \dfrac{800,000,000 \text{ps}}{200,000,800 \text{ps}} \approx \dfrac{800 \text{ps}}{200 \text{ps}} = 4$$

:::{warning} 为什么不是 5 倍加速？

流水级之间并没有完全平衡，而且流水线本身还有一些额外开销，这些我们会在[下一章](#sec-pipeline-hazards)看到。

:::

(sec-ilp)=
:::{hint} 指令级并行

流水线是一种用同一套处理器硬件**并行执行指令**的方式。

摘自 P&H 4.6：
> 流水线提升性能，靠的是\*提高指令吞吐量，而不是缩短单条指令的执行时间\*。但指令吞吐量才是重要的指标，因为真实程序要执行数十亿条指令。

:::

(sec-waterfall)=
### 瀑布图

与其反复画 @fig-pipelined-processor 里那种小图，我们改用 @tab-pipelined-waterfall 来表示流水线处理器中的指令执行情况。这种**瀑布图（waterfall diagram）**要从左往右读：最左边一列是 RISC-V 指令；其余各列按时间步编号（时钟周期，从 1 开始）。每一行中，某个时间步对应的格子写的是该指令当前正在执行的流水级，没在执行的格子留空。为简单起见，我们把 `MEM` 写成 M。

```{list-table} @fig-pipelined-processor 的瀑布图。
:header-rows: 1
:label: tab-pipelined-waterfall
* - 指令
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 7
* - `add s0 t0 t1`
  - IF
  - ID
  - EX
  - M
  - WB
  -  
  -  
* - `or  t3 t4 t5`
  -  
  - IF
  - ID
  - EX
  - M
  - WB
  -  
* - `lw  t6 8(t7)`
  - 
  - 
  - IF
  - ID
  - EX
  - M
  - WB
```
