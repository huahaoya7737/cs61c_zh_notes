---
title: "引言"
---

## 学习目标

* 掌握术语：RISC、CISC、ISA。
* 从宏观上理解：RISC 架构用快速的硬件支撑一套简单的指令集。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/w7efr8-MRPQ
:width: 100%
:title: "[CS61C FA20] 第 07.1 讲 - RISC-V 入门：RISC-V 汇编语言"
:::

::::

接下来我们要往下钻一层抽象，讲 RISC-V 指令集体系结构（ISA）和 RISC-V 汇编语言。课程早先我们讨论过「抽象」这个伟大思想（Great Idea）（@fig-great-idea-1）：把不同层次的抽象叠起来，用来表示复杂的计算系统。

:::{figure} ../great-ideas/images/1-abstraction.png
:label: fig-great-idea-1
:width: 100%
:alt: "分层抽象示意图：编译器、汇编器，然后是位于 ISA 分界线之上的机器码；ISA 线下方是硬件体系结构与逻辑电路。右侧给出对应的例子，从 C 与 RISC-V 汇编，到二进制、处理器框图，再到 NAND 门逻辑。"

伟大思想 #1：抽象。
:::

最上面是一门高级语言（比如 C）。它下面是汇编语言；再下面是机器码（机器能读的形式）；再往下是像框图这样的实现。再往下，我们看到逻辑门，而逻辑门又是用晶体管搭起来的。

### 指令集体系结构

这些层次之间，永远存在_定义良好的接口_。本单元我们关注**指令集体系结构（ISA）**，它规定了软件如何与硬件对接。

:::{figure} ../great-ideas/images/old-school-machine-structures.png
:label: fig-old-school-machine-structures
:width: 100%
:alt: "软件栈示意图：从应用程序与操作系统，经编译器、汇编器，往下到一根指令集体系结构横条，其下是横跨处理器、存储器、I/O、数据通路、数字与电路设计、晶体管以及制造工艺的硬件层次。中间区域，从数字设计到操作系统，被标为本课程的重点。"

伟大思想 #1：抽象。
:::

摘自[维基百科](https://en.wikipedia.org/wiki/Instruction_set_architecture)：

> 一般而言，ISA 定义了指令、数据类型、寄存器，以及管理主存的编程接口，例如寻址模式、虚拟内存和内存一致性机制。ISA 还包括可编程接口的输入/输出模型。

(sec-isa-note)=
:::{note} 现代 ISA

现代计算机都遵守 ISA 规范——也就是说，ISA 定义了一台特定计算机支持哪些操作，以及它如何实现这些操作。它规定了几个组成部分：

* **汇编语言**：底层的计算机指令。
* **机器语言**：指令如何用位表示。
* 基本的体系结构特征与设计。

:::

一方面，ISA 是我们规划和编写计算机指令所依据的标准。另一方面，ISA 也是我们设计_计算机与硬件_（例如 CPU）所依据的标准。按照某个 ISA 写出的指令，就能由按照同一个 ISA 设计出来的计算机执行。

### 为什么要学汇编？

实际上，我们自己动手写汇编代码的时候很少。最常见的情况是，汇编语言由编译器产生，再由汇编器（assembler）产生机器可读的代码。

那为什么还要学汇编？

看看论坛网站 [slashdot.org](https://developers.slashdot.org/story/04/02/05/228200/learning-computer-science-via-assembly-language) 上 2004 年一个帖子的节选：

> 有一本[新书](https://archive.org/details/programming-from-the-ground-up)刚刚出版，它基于一个新理念——通过汇编语言来教计算机科学（确切地说，是 Linux x86 汇编语言）。这本书讲的是机器本身如何运转，而不只是语言。我发现平庸程序员和优秀程序员之间的关键差别，就在于懂不懂汇编语言。懂汇编的人往往对计算机本身有更深的理解。虽然今天听着稀罕，但这个理念其实一点都不新——过去可选的余地本来就不多。当年 Apple 电脑只自带 BASIC 和汇编语言，市面上还有给小孩看的汇编语言书。这就是为什么老一辈人常被看作「巫师」：他们必须懂汇编语言编程。也许如今这股用「简单」语言来学习的执念，反而是走错了路。……"

理解汇编，就意味着理解计算机如何执行指令。做到这一点，我们才能用高级语言写出性能高、省资源、成本低的程序。

## RISC 与 CISC

不同的 CPU 实现不同的 ISA：

* [x86](https://en.wikipedia.org/wiki/X86)：Intel i9、i7、i5、i3，以及许多 AMD 处理器
* [ARM](https://en.wikipedia.org/wiki/ARM_architecture_family)：用于许多手机；也是 [Apple silicon 系列](https://en.wikipedia.org/wiki/Apple_M1)的基础
* [MIPS](https://en.wikipedia.org/wiki/MIPS_architecture)，2020 年起已弃用，转而使用
* [RISC-V](https://en.wikipedia.org/wiki/RISC-V)：本课程的重点。

20 世纪 70 年代早期到 80 年代，有一股给计算机造出越来越复杂指令的风潮。毕竟，这个世界是软件的！每条指令都干好几件事，比如同时访问内存和做算术运算。这些复杂指令集能缩小程序的体积，甚至减少每个程序的内存访问次数。然而，用来实现这些指令集的硬件往往设计更复杂、造价更昂贵。后来人们回过头来，把这类体系结构称为复杂指令集计算机（CISC）。

80 年代早期，[John Cocke](https://en.wikipedia.org/wiki/John_Cocke_(computer_scientist))提出了另一种思路，他设计了 IBM 801。这是第一台**精简指令集计算机**（RISC）：让指令集保持小而简单。复杂性被推给软件和编译器，由它们用这些简单指令拼出复杂的操作。这一层更简单，让造出更快的硬件变得_容易得多_！

RISC[^turing] 的思路很快流行起来：同一个程序现在需要更多条汇编指令，但只要相应的硬件能设计成每秒执行多得多的指令，它仍然会比以前跑得快。

这个思路随后被加州大学伯克利分校的 Dave Patterson 教授和斯坦福大学的 John Hennessy 教授发挥到了极致。这两个实验室同时做出了两个非常相似的项目：RISC 项目（在伯克利）和 MIPS 项目（在斯坦福）。RISC 处理器被用于大量的微处理器体系结构。

说到底，RISC 和 CISC（也就是「非 RISC」体系结构）都还相当流行。两种体系结构范式都在快速发展，产业界的各种设计仍在竞相提升性能。市场上，许多跑微软系统的计算机采用的是 Intel 体系结构；最近，Apple 则自己开发了基于 ARM 的芯片。

[^turing]: 这三位早期的 RISC 先驱后来都因对计算机体系结构的贡献获得了 ACM 图灵奖：[Cocke](https://amturing.acm.org/award_winners/cocke_2083115.cfm) 于 1987 年获奖，[Patterson](https://amturing.acm.org/award_winners/patterson_2316693.cfm) 和 [Hennessy](https://amturing.acm.org/award_winners/hennessy_1426931.cfm) 于 2017 年获奖。

## 为什么选 RISC-V？

教学时，我们总得挑一个 ISA。x86 太复杂，而一些较老的或「编造出来的」ISA 往往没有真正的软件栈和编译器。

RISC-V[^isa] ISA 于 2010 年在加州大学伯克利分校开发出来。它问世约十年以来，被用来开发各种规模的计算机系统，从嵌入式系统里的微控制器，到仓库级超级计算机。它支持多种处理器变体——最常见的是 32 位、64 位和 128 位。

RISC-V 极其流行，主要有两个原因：它是**开源的**，而且是**免许可的**。任何人都可以免费使用它，这使它在教学[^teaching]、研究_以及_商业应用中都很受欢迎。RISC-V 的开发由一个不断壮大的、由学术界和产业界领军者组成的国际共享生态[^rv-international]支持。RISC-V 体系结构的全部定义能装进一页纸，这一页叫「Green Card」[^green-card]，名字取自 20 世纪 60 年代著名的 IBM 360 green card。

我们在课上教 RISC-V，因为它简单而优雅——无论对理解汇编语言_还是_对设计计算机体系结构都是如此。Go Bears :-)

[^isa]: [RISC-V 非特权指令集体系结构规范](https://docs.riscv.org/reference/isa/unpriv/unpriv-index.html)

[^rv-international]: [RISC-V International](https://riscv.org/)

[^teaching]: Patterson 教授和 Krste Asanović 教授于 2010 年在伯克利启动了 RISC-V 项目，作为 Par Lab 的一部分，用来发展开放的研究与教学。项目的成果之一是面向本科生和研究生的四门课程体系，它最终发展成了我们今天在伯克利的计算机体系结构课程。更多内容见 [RISC-V 的 About 页面](https://riscv.org/about/)和 [RISC-V 谱系报告](https://riscv.org/about/genealogy/)。

[^green-card]: 这些课程讲义里的[「RISC-V green card」](#sec-green-card)不止一页，因为网页这种形式更易读。如果想要同样内容的双面参考卡片，可以看我们课程网站上的 PDF 版参考卡。
