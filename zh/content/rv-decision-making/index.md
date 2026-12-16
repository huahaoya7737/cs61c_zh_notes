---
title: "程序计数器"
---

(sec-rv-pc)=
## 学习目标

* 理解程序计数器（PC）寄存器在指令之间是如何更新的。
* 理解处理器如何利用 PC 决定要加载并执行哪一条指令。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/X6SbnHmeN6w
:width: 100%
:title: "[CS61C FA20] 第 09.2 讲 - RISC-V 决策 II：机器程序浅说"
:::

::::

到这里为止，我们已经看到：在程序执行过程中，值存放在**寄存器（register）**里。**汇编指令（assembly instruction）**对寄存器进行操作，并在寄存器与内存之间加载或存储数据。

接下来两章，我们会讨论 RISC-V 内存模型的基础知识。

## 再谈存储程序

在[前面的某一节](#sec-stored-program)中，我们讨论过**存储程序（stored-program）**计算机的概念，今天所有的通用计算机实际上用的都是这种结构：

> 数据不一定只能表示数字；它也可以表示程序本身。

回顾一下：汇编语言通常由编译器产生。[^call] 然后由汇编器产生机器可读的代码。这些代码通常保存为一个可执行文件，再被加载到内存的 **text** 段里：

:::{figure} #fig-c-mem-layout
:width: 50%
:alt: "C 地址空间示意图：text 位于最低地址，data 在 text 之上，堆（heap）在 data 之上向上生长，栈（stack）从最高地址向下生长，堆与栈之间是未使用的空间。"

C 的内存布局（重印自[这一节](#sec-mem-layout)的 @fig-c-mem-layout）。
:::

[^call]: 我们会在[后面的一节](#sec-call)里详细展开编译器—汇编器—链接器—加载器这一流程。

RISC-V 有类似的内存模型。每条 RISC-V 汇编指令都存储为**机器码（machine code）**，也就是一串位（bit）。每条汇编指令翻译成一条 32 位的机器指令（在 RV32I 中，字（word）宽 32 位）。例如，指令 `slli x12 x10 0x10` 翻译成位串 `0x01051613`。[^instruction-formats] 这些 32 位机器指令就组成了机器码可执行文件。

机器码可执行文件太大，装不进寄存器，所以它驻留在**内存**中（在 C 里，这就是 text 段）。程序本身实质上是一串 RISC-V 指令，每条 32 位宽，通常按顺序执行，直到处理器遇到[分支或跳转](#sec-branches)。

[^instruction-formats]: 我们后面会看到这个翻译是怎么做的。

(sec-program-counter)=
## 程序计数器（PC）

计算机怎么知道该执行哪条指令？处理器同样是用一个**寄存器**来记这个值的！引自 [RV32I 规范](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-2-programmers-model-for-base-integer-isa)：

> 还有一个额外的非特权寄存器：程序计数器 `PC` 保存当前指令的地址。

**程序计数器**（PC[^pc]）实质上是一个指向内存的指针，它是一个名为 `pc` 的寄存器。[^pc-name] `pc` 寄存器**不是**编号从 `x0` 到 `x31` 的那 32 个寄存器之一。它是一个_单独_的寄存器，一般不会在指令里被显式指定为读写的目标。

[^pc]: 是程序计数器（Program Counter），不是个人电脑（Personal Computer）。

[^pc-name]: Intel 把程序计数器叫作指令指针（Instruction Pointer，IP）。Verilog 语法里写作 PC，不过 [RISC-V 非特权手册](https://docs.riscv.org/reference/isa/unpriv/rv32.html)把它写作 `pc`。


我们重温[概念性计算机布局](#fig-von-neumann)，它来自[前面](#sec-architecture-elements)的讨论；现在我们把注意力放在 @fig-program-counter 里的程序计数器上。

:::{figure} images/program-counter.png
:label: fig-program-counter
:width: 80%
:alt: "处理器与内存的框图：数据通路中包含程序计数器、寄存器和 ALU；一条标着“指令地址”的橙色箭头从 PC 指向内存中的程序区域，标着“读取指令”的箭头则返回控制单元。"

程序计数器保存当前指令的地址。
:::

左边的处理器由一个控制单元和一个数据通路组成。内存位于右侧。数据通路内部是我们的 32 个寄存器和 PC，PC 是处理器内部的寄存器，保存下一条待执行指令的**字节地址**。

控制单元[^control]按如下方式使用 PC：

1. 读取 PC，
1. 从内存中取出一条指令，
1. 用数据通路执行这条指令，然后
1. 更新 PC，使它指向下一条指令。

(sec-rv32i-pc-4)=
:::{warning} 指令都是一个字宽
每条 RV32I 指令都是一个字宽，所以相邻两条指令之间相隔 4 个字节。这个设计选择体现了 RISC-V 的简洁性：几乎所有东西都保持字宽（例如寄存器宽度，以及用 `lw` 和 `sw` 进行的访存）。

默认情况下，PC 增加 4 个字节，对应下一条顺序指令。
:::

[^control]: 我们在后面设计处理器时再讨论控制单元。现在引入程序计数器，是为了把整套汇编指令讲清楚。

### 例子：算术指令

下面的动画演示了一个玩具例子：执行一条算术指令时，**既**会更新目的寄存器，**也**会更新程序计数器寄存器。

:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vRzEG3hI-o7XL7oL1njxPvQq0jr7uR3pVlBTtBX6KM82YUC1wROduPqaLwCiS7iU_y9p0hbTTiooPYn/pubembed?start=false&loop=false
:width: 100%
:title: "动画，逐步演示执行算术指令如何同时更新目的寄存器和程序计数器寄存器，细节见本节。访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/1nt1Qum-w_TcAtcdsT9iVIBhmDbTvjEuiFnK4bv7NeRE/edit?usp=sharing)"
:::

上面这个例子里，处理器执行一条指令的过程如下：

1. 处理器读取 `pc`，它当前保存的是 `0x00000008`。
1. 处理器读取内存中地址 `0x00000008` 处的指令，即 `slli x12 x10 0x10`。
1. 处理器通过读寄存器、写寄存器来执行这条指令。如果 `x10` 中存放的是 `0x0000 34FF`，那么 `x12` 会被更新为 `0x34FF0000`。
1. 处理器把 `pc` 更新为 `0x00000008 + 4`，即 `0x0000000c`。

有些指令会要求以不同方式更新 PC。这类指令叫作**分支（branch）**，它们会把一个全新的地址装入 PC。这就是接下来两章的主题。
