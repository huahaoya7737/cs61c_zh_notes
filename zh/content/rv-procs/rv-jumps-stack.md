---
title: "跳转与栈帧"
---

(sec-jump-rv-stack)=
## 学习目标

* 识别无条件跳转指令与伪指令（pseudoinstruction）的使用场景——特别是要知道如何跳转到过程、以及如何从过程返回。
* 比较 RISC-V 栈帧与 C 栈帧。
* 写出分配和释放栈帧的 RISC-V 指令。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/XPlSOQKV8mM
:width: 100%
:title: "[CS61C FA20] 第 10.3 讲 - RISC-V 过程：内存分配"
:::

::::
::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/XZAHwb7Smj0
:width: 100%
:title: "[CS61C FA20] 第 09.3 讲 - RISC-V 决策 II：RISC-V 函数调用"
:::

从 9:10 开始

::::

(sec-jumps)=
## 跳转指令

在过程之间转移控制权，说白了就是无条件跳转到程序里别的指令。要注意的是，如果一个过程（**调用者**）调用了另一个过程（**被调用者**），那么被调用者必须知道怎么**返回**到调用者那里。

回忆一下，无条件跳转就是这样一类指令：执行它时，把 PC 设成另一条指令的地址。所以我们需要的跳转指令得能记住指令的**返回地址**。

:::{note} 一对重要的指令

使用名字叫 `ra` 的寄存器（它其实是 1 号寄存器 `x1`），配合下面这两条指令：

* **把控制权转移给过程。** `jal ra fnLabel`，同时把返回地址保存到寄存器 `ra`，并跳转到 `fnLabel` 的地址，从而把控制权转移给被调用者。
* **把控制权交回出发点。** `jr ra`，跳转到保存在寄存器 `ra` 里的返回地址。

:::

上面说的"保存返回地址"，指的是把**下一条指令**的地址 `PC + 4` 存进指定的寄存器 `ra`。"跳转到某个地址"，指的是更新 `PC`，这样在下一个周期，计算机就去执行另一条顺序之外的指令。

下面我们详细讲一讲。

### 跳转伪指令与真实指令

无条件跳转理解起来并不算绕（我们希望如此）。不过有一点很重要：它们的用途虽然很多，但 @tab-rv-jumps 里展示的**真实**无条件跳转指令只有两条：`jal` 和 `jalr`。其余的（`jr`、`ret`、`j,` 以及另一个 `jal`）都是**伪指令**。

:::{table} 无条件跳转；控制类指令和伪指令见 RISC-V 绿卡的 [Control](#tab-rv32i-control) 与 [Pseudoinstructions](#tab-rv32i-pseudoinstructions) 两栏。
:label: tab-rv-jumps
:align: center

| 指令或伪指令 | 名称 | 说明 | 若是伪指令，展开为 |
| --- | --- | --- | --- |
| `jal rd label` | Jump And Link | `R[rd] = PC + 4;`<br/>`PC = PC + offset` |  - |
| `jalr rd rs1 imm` | Jump And Link Register | `R[rd] = PC + 4;`<br/>`PC = R[rs1] + imm` | - |
| `j label` | Jump | `PC = PC + offset` | `jal x0 label` |
| `jal label` | Jump And Link (Pseudo) | `R[ra] = PC + 4`<br/>`PC = PC + offset` | `jal ra label` |
| `jr rs1` | Jump Register | `PC = R[rs1]` | `jalr x0 rs1 0` |
| `ret` | RETurn (`jr ra`) | `PC = R[ra]` | `jalr x0 ra 0` |

:::

上面这张表里有两条真实指令。

**J**ump **a**nd **L**ink，也就是**跳**转并**链**接（`jal rd label`）。它把**下一条指令**的地址 `PC + 4` 写进寄存器 `rd`。然后把 `PC` 设成标签 `label` 所对应指令的地址，完成一次无条件跳转。所谓**链接（linking）**，是指我们建立了一条可以用来回到调用者的链。从这个角度说，`jal` 其实应该叫"先链接再跳转（Link and Jump）"。

* 伪指令 `j label` 用来实现条件语句和循环，这一点[前面某一节](#sec-branches)讨论过。`jal x0 label` 等于把链接／返回地址丢掉了，因为寄存器 `x0` 在硬件上恒为零。
* 伪指令 `jal label` 会展开成 `jal ra label`，其中寄存器名 `ra` 就是**返回地址**，也就是 1 号寄存器 `x1`。为什么这样安排，我们下面解释。

**J**ump **a**nd **L**ink **R**egister，也就是**跳**转并**链接**到**寄存器**（`jalr rd rs1 imm`）。它把"返回地址"（`PC + 4`）链接到寄存器 `rd`。然后把 `PC` 设成 `R[rs1] + imm`，完成一次无条件跳转。

* 伪指令 `jr rs1` 就是指令 `jalr x0 rs1 0`，意思是丢掉链接，直接跳到寄存器 `rs1` 里的地址。
* 伪指令 `ret` 就是指令 `jalr x0 ra 0`，等价于 `jr ra`。丢掉链接，直接跳到名为 `ra` 的寄存器里存着的返回地址。

:::{tip} 快速检查

`jal` 和 `jalr` 为什么要两个都留着？

:::

:::{note} 展开看解释
:class: dropdown

`jal` 通过**标签**指定跳转目标。`jal` 能支持过程调用，因为按理说，你应该知道你正在调用的那个过程叫什么名字。

`jalr` 通过**寄存器**指定跳转目标。`jalr` 能支持过程返回，因为你不一定知道调用你的那个过程叫什么名字（你也不该指望自己是在那个过程的开头被调用的）；你只需要知道该返回到哪个地址。后面某一章我们会看到，`jalr` 如何支持*绝对寻址*下的跳转。
:::

## `leaf` 函数示例

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/THhKfRlQTyU
:width: 100%
:title: "[CS61C FA20] 第 10.1 讲 - RISC-V 过程：函数调用示例"
:::
::::

(sec-rv-stack)=
## RISC-V 栈帧

在[前一节](#sec-example-sp)里，我们已经看到过怎么把数组存到栈上、又从栈上读回来。**栈指针（stack pointer）**保存着栈顶的地址。本节我们讨论在一次**函数调用**之间，栈帧是怎么被分配和释放的。

我们在讲 [C 的栈](#sec-stack)时看过[一个动画](#fig-c-stack-anim)，它演示了函数调用之间压入和弹出栈帧的过程。重点是：

> 栈向下增长。栈指针（`sp`）指向栈顶，也就是当前栈帧的地址。

RISC-V 的栈帧（基本上）和 C 的栈帧一样工作。按照 [RV32I 寄存器约定](#sec-register-conventions)，栈指针存放在 **`sp` 寄存器**里，也就是 2 号寄存器 `x2`。

一个 RISC-V 过程可以选择使用栈帧，办法就是操作 sp：

* 被调用者拿到控制权时，在**序言**里通过**递减** `sp` 来分配／压入栈帧（再强调一次，栈是向下增长的）。

* 被调用者收尾时，在**尾声**里通过**递增** `sp` 来释放／弹出栈帧。

@fig-rv-stack-anim 里的幻灯片演示了通过栈指针在栈上分配与释放空间的过程。

::::{figure}
:label: fig-rv-stack-anim
:alt: "嵌入式幻灯片：在向下增长的栈上，演示嵌套过程的序言与尾声过程中 RISC-V 栈指针的递减与递增。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vRmZPYooswNdpDJwrvmnf4LB5h0emERgb162lLWy88ytNPuWI-qcS0X_HiNt5XQgIPvtQ4Ed-6nW2I2/pubembed?start=false&loop=false
:width: 100%
:enumerated: false
:title: "一个逐步演示本节所讲的、用栈指针在内存栈上分配与释放空间的动画。查看[原始 Google 幻灯片](https://docs.google.com/presentation/d/1Ns11j8poIPDE7Bwg-qg5Dk6pokKuU-LdP_c8SwWpFTU/edit?usp=sharing)"
:::
RISC-V 中栈内存管理的一个扩展动画。
::::

:::{note} 对 @fig-rv-stack-anim 的解释
:class: dropdown

1. `main` 通过把 `sp` 递减 `12`，为自己的栈帧分配了 12B 的空间。这件事发生在 `main` 的第一行，说明栈帧分配是 `main` 序言的一部分。从 `main` 的角度看，栈指针 `sp` 里是 `0xFFFFFFD4`，这就是 `main` 栈帧的底部。在某个时刻，`main` 调用了 `fooA`。
1. 在 `fooA` 的序言里，`fooA` 通过把 `sp` 递减 `8`，分配了 8B 的栈空间。从 `fooA` 的角度看，栈指针 `sp` 里是 `0xFFFFFFCC`，这就是 `foo` 栈帧的底部。
1. 在 `fooA` 的尾声里，它通过把 `sp` 递增 `8`，释放了同样这 8B 的空间。在用 `jr ra` 返回之前，`fooA`（作为被调用者）已经把 `main` 的栈指针恢复成了 `0xFFFFFFD4`。
1. 当 `main` 重新拿到"控制权"时，它看到的栈指针是正确的，`0xFFFFFFD4`。

跨过一次函数调用，调用者 `main` 的栈指针是被保留下来的。这种寄存器调用约定我们在[另一节](#sec-rv-calling-convention)讨论。
:::

```{warning} 并不是所有 RISC-V 过程都需要栈空间！

有些过程的本地存储占用很小；也许它们等价的 C 代码只用了几个 32 位变量。翻译这类过程时，我们可以避开昂贵的加载／存储内存操作，改用[寄存器约定](#tab-calling-convention)把逻辑限制在易失／临时寄存器上。
```

和 C 里一样，压入和弹出栈帧无非是把栈指针递减和递增。所以前一个被调用者留下来的数据，可能还留在被标记为"空闲"的内存里，等着下一个被调用者在上面乱写。潜在的安全问题参见 [C 的栈那部分的讨论](#sec-stack)。
