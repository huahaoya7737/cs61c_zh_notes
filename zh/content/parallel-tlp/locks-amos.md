---
title: "锁、原子指令"
subtitle: 本节内容不在考试范围内
---

(sec-locks)=
## 学习目标

* 说明为什么需要锁来实现对共享内存/共享状态访问的同步。
* 用哲学家就餐问题来说明死锁在什么情况下发生。
* 描述汇编中原子指令的行为，例如原子内存操作。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/Eumrdr9Oqys
:width: 100%
:title: "[CS61C FA20] 第 34.4 讲 - 线程级并行 II：同步"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/tJ9dqPYGb4E
:width: 100%
:title: "[CS61C FA20] 第 35.1 讲 - 线程级并行 III：硬件同步"
:::
::::

<!-- TODO: find timestamps and break up this section.
atomic operations
RISC-V critical section
openMP critical section
openMP locks
openMP for loop
deadlock
openMP timing
-->

同步的核心难点在于竞争**共享资源**（shared resource），比如内存中某个特定的位置、某个 I/O 设备，或者（一般地说）某种状态。临界区规定了一些代码段，这些代码段在任意给定时刻至多只能由一个线程独占访问。在实践中，正是这种对一段汇编指令的独占访问，实现了对共享状态的独占访问。那么这些“独占访问”的汇编指令究竟长什么样？

本节我们先引入**锁**（lock）[^spinlocks]的概念，它是一种实现共享状态独占访问的概念性机制。然后我们介绍 RISC-V 中一些**原子**（atomic）汇编指令。

[^spinlocks]: 具体来说，我们会介绍[自旋锁](https://en.wikipedia.org/wiki/Spinlock)。其他同步原语（比如信号量）请去修一门操作系统课程。

## 类比：买牛奶

你和你的室友想就怎么买牛奶达成一致。你们俩使用同一套流程。假设两人共用一个冰箱。

**做法 1**：下面这种做法行不通。比如，如果室友出门买牛奶的时候你正好回家，会怎样？等你买完牛奶，冰箱里就会有两盒牛奶了！

```{code} c
:label: code-milk-1
if milk not in fridge:
  buy milk at store
  put milk in fridge
```

**做法 2**：一个合理的下一步是：出门买牛奶的时候，在冰箱上贴一张便条。可即便有了这套共享便条的消息机制，我们仍然可能弄出两盒牛奶。点击下面的标签页看看是怎么回事。

::::{tab-set}

:::{tab-item} 代码

```{code} c
:label: code-milk-2

if note not on fridge:
  if milk not in fridge:
    put note on fridge
    buy milk at store
    put milk in fridge
    take note off fridge
```

:::

:::{tab-item} 访问顺序

| 步骤 | 你 | 室友 |
| :--- | :--- | :--- |
| 1 | `if note not on fridge:` | |
| 2 | &nbsp;&nbsp;`if milk not in fridge:` | |
| 3 | | `if note not on fridge:`|
| 4 | | &nbsp;&nbsp;`if milk not in fridge:` |
| 5 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put note on fridge` | |
| 6 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put note on fridge` |
| 7 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` | |
| 8 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` | |
| 9 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`take note off fridge` | |
| 10 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` |
| 11 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` |
| 12 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`take note off fridge` |

:::
::::

我们本可以沿着这条路继续走下去——加更多消息、贴更多便条——但这些方案都没有解决关键问题：你的室友可以插进你“检查冰箱”和“去买牛奶”这两步之间。

## 锁

一个解决方案是用**锁**来把一个线程（这里就是你或你的室友）对共享资源的独占访问授予出去。每个线程（好吧，是你或你的室友）都可以尝试“获取”这把锁，但在任意时刻只有一个线程能持有这把锁。

形式上讲，一把锁有两种操作：[^spinlock]

* **获取**（Acquire）：尝试获取锁。成功就继续往下走；否则等一会儿再重试。
* **释放**（Release）：解开锁并继续（只有原本持有这把锁，这一步才有效）。

你在公共卫生间的小隔间里见过锁的概念。一个人进隔间（共享资源）并把门锁上（“获取”锁）。其他人等这个人把门打开（“释放”锁），表示隔间可用了。

**做法 3**：有了锁，我们就能成功实现一套买牛奶的流程，使得任意时刻冰箱里至多只有一盒牛奶。点击下面的标签页看看是怎么回事。


::::{tab-set}

:::{tab-item} 代码

```{code} c
:label: code-milk-3

acquire fridgelock
  if milk not in fridge:
    buy milk at store
    put milk in fridge
release fridgelock
```

:::

:::{tab-item} 访问顺序

| 步骤 | 你 | 室友 |
| :--- | :--- | :--- |
| 1 | `acquire fridgelock` |
| 2 | | `acquire fridgelock // wait` |
| 3 | &nbsp;&nbsp;`if milk not in fridge:` | |
| 4 | &nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` | |
| 5 | &nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` | |
| 6 | `release fridgelock` | |
| 7 | | &nbsp;&nbsp;`if milk not in fridge:` |
| 8 | | &nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` |
| 9 | | &nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` |
| 10 | | `release fridgelock` |

:::
::::

### 死锁

引入锁也引入了一个新问题：**死锁**（deadlock）。**死锁**是这样一种系统状态：一切都卡住了，因为每个东西都在等别的什么东西，谁也无法推进。

:::{figure} images/traffic-jam.jpg
:label: fig-traffic-jam
:width: 60%
:alt: "一张照片或风格化的俯视图：车辆在路口堵死，每条车道都在等另一条车道，形成一个环，谁也走不了——这正对应加锁时的循环等待。图注把这个视觉隐喻和‘线程持有锁却在等同伴’联系起来。"

死锁的经典例子是交通堵塞：没有一辆车能动，因为每辆车都被别的车挡住了。图片来源：[Reddit](https://www.reddit.com/r/pics/comments/6qulze/traffic_deadlock/)
:::

一个经典的计算机科学例子是**哲学家就餐问题**（dining philosophers problem），它说明死锁是怎么发生的。[^djikstra] 假设有一种特别的面条，必须用两把叉子吃（一把左叉、一把右叉）。每位哲学家要么思考，要么吃。
考虑这样一个方案：每位哲学家都按下面的方式行事：

[^djikstra]: 哲学家就餐问题最早由 Edsger Dijkstra 于 1965 年提出。[Wikipedia](https://en.wikipedia.org/wiki/Dining_philosophers_problem)

:::::{grid} 2

::::{grid-item}

* 只要左叉可用就一直思考；左叉可用了，就把它拿起来；
* 只要右叉可用就一直思考；右叉可用了，就把它拿起来；
* 两把叉子都到手后，吃一段固定的时间；
* 把左叉放下；
* 把右叉放下；
* 从头再来一遍。
::::

:::::

::::{grid-item}

:::{figure} images/dining-philosophers.jpg
:label: fig-dining-philosophers
:width: 60%
:alt: 哲学家就餐问题的插图。

在这个问题里，每位哲学家都有一碗面条，能够到左右两边的两把叉子。[Wikipedia](https://commons.wikimedia.org/wiki/File:Dining_philosophers_diagram.jpg)
:::
::::

这个方案可能导致死锁。假设所有哲学家“同时”（也就是一个接一个、紧接着）抓起自己的左叉。结果所有人都卡在等右叉上，于是永远停在思考状态。

要避免多线程程序里的死锁，我们必须保证多个线程交错进行的多次共享内存访问，不会以某种方式“堵死”前进的道路：一个线程已经拿到了第一把锁、正等着拿第二把锁，可第二把锁已经被第二个线程拿走了，而第二个线程又在等第一把锁。

:::{warning} 锁很棘手

锁只是实现线程之间共享资源同步的一种**手段**。与其直接跟锁打交道，我们建议在高层语言里指定临界区。临界区虽然不能完全避免死锁，但它是更高层的抽象，把对共享状态的独占访问聚在一起。

真好奇的同学注意：OpenMP 有一个 lock 指令。见 [OpenMP 文档](https://www.openmp.org/spec-html/5.0/openmpse31.html)。或者去修一门操作系统课！

:::

### 朴素实现：锁

用我们目前这套指令，任何锁实现在线程交错时都可能引起数据竞争。

考虑共享内存中位于 `0x55550000` 的一把“锁”。设这个地址上的值 `0` 表示锁未加锁（开着），`1` 表示锁已加锁（关着）。假设我们用寄存器 `t0` 检查锁的状态，用 `t1` 临时存放要写进内存中那把锁的立即数。

假设我们用 RISC-V 汇编指令来写 `acquire` 和 `release` 这两个过程。点击下面的标签页，看看两个线程怎么会都以为自己拿到了这把唯一的锁：

::::{tab-set}

:::{tab-item} 代码
```{code} bash
:label: code-lock-naive

# 获取
      li   t1 1
try:  lw   t0 0(s0)
      bnez t0 try
lock: sw   t1 0(s0)

...
# 释放
      sw   x0 0(s0)

```
:::

:::{tab-item} 访问顺序
| 步骤 | 线程 1 | 线程 2 |
| :--- | :--- | :--- |
| 1 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`li t1, 1` | |
| 2 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`li t1, 1` |
| 3 | &nbsp;&nbsp;`try: lw t0, 0(s0)` | |
| 4 | | &nbsp;&nbsp;`try: lw t0, 0(s0)` |
| 5 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`bnez t0, try` | |
| 6 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`bnez t0, try` |
| 7 | `lock: sw t1, 0(s0)` | |
| 8 | | `lock: sw t1, 0(s0)` |

很遗憾，这个 `acquire` 实现实际上等于把我们买牛奶类比里的“贴便条”[做法 2](#code-milk-2)又重现了一遍！
:::


::::


:::{warning} 交错的内存访问

问题出在**获取**锁所需要的两次内存访问之间的那个“缝隙”：

* “测试”（Test）：用 `lw` 读内存，检查锁的状态
* “设置”（Set）：用 `sw` 写内存，更新锁的状态

任何合理的锁实现都必须阻止在这两次内存访问之间插入**任何交错访问**。这两次内存访问必须表现得像**原子地**（atomically）完成的一样。
:::

## 原子指令

要实现锁和其他同步原语，我们需要汇编层面更低层的支持。这种硬件支持必须防止插进来的人（例如另一个线程）在一把锁所需的几次内存访问之间改动值。[^nb] RISC-V 和其他 ISA 都支持用于内存读和内存写的**原子指令**（atomic instruction）。

[^nb]: 注意，无论系统是单处理器还是多核，这种汇编层面的支持都是必需的，因为操作系统的中断会触发线程上下文切换。

**原子指令**是这样一类指令：所有其他指令看起来都必须严格发生在该原子指令的操作之前或之后。

表面上看，原子指令是已有指令的组合，例如对同一个内存位置的一次读和一次写。然而，要想*原子地*完成这次读-写，硬件必须被设计成不允许任何其他访问在这两者之间碰到该内存位置。

实现锁有两种常见做法，[^spinlocks] 两者都有 RISC-V 扩展支持：

* 单条原子指令：一条指令把寄存器与内存交换，例如 `amoswap`，或者比较并交换（compare-and-swap）。[RISC-V Zaamo 扩展](https://github.com/riscv/riscv-zaamo-zalrsc)
* 一对指令等效地原子，例如保留加载（load-reserved）、条件存储（store-conditional）。[RISC-V Zalrsc 扩展](https://github.com/riscv/riscv-zaamo-zalrsc)

这些扩展指令的实现超出本课范围。

### 用原子交换实现锁（Zaamo）

Zaamo 扩展实现了**原子内存操作**（atomic memory operation，**AMO**），它原子地对内存中的一个操作数执行某种运算，并把目标寄存器设为该内存位置原来的值。

RISC-V 的 AMO 是 R 型指令，格式为 `amoinst rd rs2 (rs1)`，它做下面几件事：

* 取出 `rs1` 指向的值，加载到 `rd`
* 用 `rs2` 里的内容对这个值施加运算
* 把结果存回 `rs1` 所指向的位置

RISC-V 支持这些原子指令：swap、add、and/or/xor、min/max、无符号 min/max。

AMO 的锁实现是这样工作的。执行 `acquire` 时，如果锁状态原本也是 1，说明别的线程持有这把锁，于是我们“自旋”（spin），不断重试，直到锁状态原本是 0 为止。

```{code} bash
:label: code-lock-amo

# 获取
        li             t0 1
try:    amoswap.w.aq   t0 t0 (s0)
        bnez           t0 try
locked: # 现在已经是加锁状态

# 释放
unlock: amoswap.w.rl  x0 x0 (s0)
```

上面的代码看起来和我们的[朴素实现](#code-lock-naive)非常像，只不过现在用 AMO 替换了 `lw` 和 `sw`。

单条原子内存交换操作很难实现，因为它要求在一条指令里同时完成内存读和内存写。
从搭建数据通路的过程中我们知道，这不仅困难，而且低效，可能导致整个系统的主频下降。

### 用保留加载/条件存储实现锁（Zalrsc）

原子指令的另一种做法是用一对指令（一条读、一条写），让它们等效地原子。为此，我们采用另一种“成功”的定义：如果这*一对*指令成功执行，就说明在此期间没有别的东西改过这个值。

我们讨论一对常见的原子指令：

* `lr rd (rs1)`：保留加载（Load reserved）。取出 `rs1` 指向的值并加载到 `rd`。同时在某个地方留下一个保留（reservation）。
* `sc rd rs2 (rs1)`：条件存储（Store conditional）。
  * 如果保留仍然有效，就把 `rs2` 里的内容存储到 `rs1` 指向的位置，然后把 `rd` 里的状态置为 `0`（成功）。
  * 如果保留无效（也就是说 `rs1` 指向的值被改过了），就什么都不存，并把 rd 里的状态置为非零（失败）

保留加载/条件存储的锁实现是这样工作的：

```{code} bash
# 获取
        li   t2  1
try:    lr   t1 (s1)
        bne  t1 x0 try
        sc   t0 t2 (s1)
        bnez t0 try
locked: # 什么都不做
...

# 释放
unlock: sw x0 0(s1)
```
