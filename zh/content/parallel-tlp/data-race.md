---
title: "数据竞争、临界区"
---

(sec-data-race-overall)=
## 学习目标

* 定义数据竞争（data race）。
* 在 OpenMP 中用临界区（critical section）来同步线程。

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

正如[前面](#sec-thread-state)讨论过的，线程运行在共享内存模型（shared memory model）之下，不同的线程可以读、写内存中相同的位置。

来看下面这段程序。用**四个** OpenMP 线程运行它之后，`x` 可能取哪些值？

```{code} c
:label: code-data-race

#include <stdio.h>
#include <omp.h>
int main() {
  int x = 0;                        /* 共享变量 */
  #pragma omp parallel
  {
    x += 1;
  }
}
```

(sec-data-race)=
## 数据竞争

两次内存访问如果满足下面几条，就构成一次**数据竞争**：

* 它们来自不同的线程，却访问同一个位置；
* 其中至少有一次是写；并且
* 它们是一前一后发生的。

在我们的多线程执行模型里，不同线程的指令在执行时是**交错**（interleave）的，数据竞争就是这样产生的。[^data-hazard]

[^data-hazard]: 数据竞争**不是**[*数据冒险*](#block-def-hazard-data)。*数据冒险*来自流水线处理器架构上的指令级并行，而**数据竞争**即使在单周期处理器上也会发生。**数据竞争**的根源在于没有确定线程*之间*的指令执行顺序——也就是没确定哪个线程先访问内存。

我们把[示例代码](#code-data-race)里的并行段翻译成下面三条 RISC-V 指令。有四个 OpenMP 线程，就有四组、每组三条指令要执行。每个线程访问的都是（共享）内存中同一个变量 `x`，但做算术时用的是各自寄存器 `t0` 的副本，于是就产生了数据竞争。


```{code} bash
lw t0 0(sp)   # x @ sp
addi t0 t0 1
sw t0 0(sp)
```

这十二条指令的交错执行方式有很多种，所以 `x` 的最终值并不总是相同的。[^correctness] 我们来看下面的几种情形。

[^correctness]: 形式上，一个多线程程序只有在任意线程交错方式都得到相同结果时，才算正确。我们的[示例代码](#code-data-race)就是一个不正确的程序。感兴趣的同学可以算一下：加载与存储指令对的先后顺序共有 $8!/(2!)^4 = 2520$ 种可能（如果认为所有线程完全相同，则是 105 种）。

::::{tab-set}
:::{tab-item} 情形 1

情形 1：所有线程顺序执行。

| 线程 | 指令 | `x` 的内存访问 |
| :-- | :-- | :-- | 
| 1 | 加载 | 读 `x`: 0 |
| 1 | 存储 | 写 `x`: 1 |
| 2 | 加载 | 读 `x`: 1 |
| 2 | 存储 | 写 `x`: 2 |
| 3 | 加载 | 读 `x`: 2 |
| 3 | 存储 | 写 `x`: 3 |
| 4 | 加载 | 读 `x`: 3 |
| 4 | 存储 | 写 `x`: 4 |

`x` 的最终值：4
:::

:::{tab-item} 情形 2

情形 2：线程之间“完美”交错。

| 线程 | 指令 | `x` 的内存访问 |
| :-- | :-- | :-- | 
| 1 | 加载 | 读 `x`: 0 |
| 2 | 加载 | 读 `x`: 0 |
| 3 | 加载 | 读 `x`: 0 |
| 4 | 加载 | 读 `x`: 0 |
| 1 | 存储 | 写 `x`: 1 |
| 2 | 存储 | 写 `x`: 1 |
| 3 | 存储 | 写 `x`: 1 |
| 4 | 存储 | 写 `x`: 1 |

`x` 的最终值：1
:::

:::{tab-item} 情形 3

情形 3：线程 1 的存储排在最后。

| 线程 | 指令 | `x` 的内存访问 |
| :-- | :-- | :-- | 
| 1 | 加载 | 读 `x`: 0 |
| 2 | 加载 | 读 `x`: 0 |
| 2 | 存储 | 写 `x`: 1 |
| 3 | 加载 | 读 `x`: 1 |
| 3 | 存储 | 写 `x`: 2 |
| 4 | 加载 | 读 `x`: 2 |
| 4 | 存储 | 写 `x`: 3 |
| 1 | 存储 | 写 `x`: 1 |

`x` 的最终值：1
:::
::::

## OpenMP 中的临界区

为了让多线程程序正确，我们常常需要**同步**（synchronize）线程，也就是协调它们的执行。
最常见的情况是：我们必须判断出某个线程什么时候写完，这样别的线程再去读才是安全的。

:::{warning} 同步

多线程最难的部分，就是通过同步线程来理解并维持程序的正确性[^correctness]。

:::

同步可以在用户级例程里指定，也就是在高层语言里指定。**临界区**（critical section）是这样一段代码：它在同一时刻只能由一个线程执行，从而保证同步。一个线程一旦进入临界区，就可以安全地执行该临界区里的全部代码，因为它知道此刻自己是执行这一段的*唯一*线程。

我们讨论两个 OpenMP 的同步构件：

* `#pragma omp critical`：在并行代码段内部创建一个临界区。[OpenMP 文档](https://www.openmp.org/spec-html/5.0/openmpsu89.html)
* `#pragma omp barrier`：强制所有线程等待，直到所有线程都到达屏障。[OpenMP 文档](https://www.openmp.org/spec-html/5.0/openmpsu90.html)

回到我们的[示例代码](#code-data-race)，我们可以指定一个临界区，从而避免任何数据竞争：

```{code} c
:label: code-data-race-critical

#include <stdio.h>
#include <omp.h>
int main() {
  int x = 0;                        /* 共享变量 */
  #pragma omp parallel
  {
    #pragma omp critical    
    {
      x += 1;
    }
  }
}
```

:::{warning} 阿姆达尔定律（Amdahl's law）

注意，所谓正确的程序，就是线程按顺序执行给定临界区的程序。可是在我们[修改后的代码](#code-data-race-critical)里，整个程序现在变成了一个巨大的临界区！我们实际上设计出了一个串行程序。如果临界区太大，阿姆达尔定律就会把性能上的收益砍掉。

说到底，OpenMP 最有用的地方是任务分摊（worksharing），比如用在 `for` 循环上。对于要处理大量共享内存的程序，还有更好的选择。
:::

## 数据竞争示例

### OpenMP Hello World：加法


:::{hint} 快速自测

假设我们把[OpenMP Hello World](#code-hello-world-openmp)改成[下面的代码](#code-hello-world-openmp-add)。用 12 个 OpenMP 线程运行这个程序时，打印出来的 `x` 值会是有序的吗？为什么？

:::

```{code} c
:linenos:
:label: code-hello-world-openmp-add

#include <stdio.h>
#include <omp.h>
int main() {
  int x = 0;                        /* 共享变量 */
  #pragma omp parallel
  {
    int tid = omp_get_thread_num(); /* 私有变量 */
    #pragma omp critical    
    {
      x++;
    }
    printf("Hello World from thread = %d, x = %d\n", tid, x);

    #pragma omp barrier
    if (tid == 0) {
      printf("Number of threads = %d\n", omp_get_num_threads());
    }
  }
}
```

:::{note} 显示答案
:class: dropdown

不会；是变化的。某一次运行的输出：

```{code} bash
Hello World from thread = 11, x = 10
Hello World from thread = 01, x = 1
Hello World from thread = 06, x = 11
Hello World from thread = 07, x = 7
Hello World from thread = 09, x = 8
Hello World from thread = 03, x = 9
Hello World from thread = 04, x = 5
Hello World from thread = 10, x = 3
Hello World from thread = 08, x = 2
Hello World from thread = 00, x = 12
Number of threads = 12
Hello World from thread = 02, x = 6
Hello World from thread = 05, x = 4
Final value of x: 12
```

因为第 10 行处在临界区里，所以 `x` 的值被正确地更新了。可是第 12 行的 `printf` *并不*属于临界区，一个 `x` 值更大的线程完全可能在 `x` 值更小的线程之前打印。  

:::

:::{hint} 快速自测

看[前面一节](#sec-dgemm-mimd)讨论过的 DGEMM OpenMP 代码：

```{embed} #code-dgemm-openmp
```

为什么那里没有指定临界区，可是每个（任务分摊的）线程都在更新 `C` 的元素？
:::

:::{note} 显示答案
:class: dropdown

首先，复习一下[数据竞争](#sec-data-race)的定义。

考虑最内层循环里的全部内存访问（也就是对所有的 `j` 和 `k` 取值），并假设两个不同的线程分别执行 `i = 0` 和 `i = 1` 这两次迭代。下面我们说明，这些内存访问没有一个会造成竞争：

* 变量 `sum` 声明在并行段内部，它不在线程之间共享。
* 读元素 $A_{ik}$：没有数据竞争，因为两个线程的访问都不是写。
* 读元素 $B_{kj}$：没有数据竞争，因为两个线程的访问都不是写。
* 写元素 $C_{ij}$：没有数据竞争。虽然两个线程的访问都是写，但元素 $C_{0j}$ 和 $C_{1j}$ 是不同的元素，所以写的是不同的位置。[^cache-coherency]

[^cache-coherency]: 如果存储层次里有缓存，两个线程很可能各自在本地缓存里都有一份同一个 `C` 块的副本。所以虽然不存在数据竞争，这些副本却是“不同步”的。关于**缓存一致性**（cache coherency）的更多内容，见[后面一节](#sec-cache-coherency)。

上面的论证不失一般性，也就是说，它适用于 [DGEMM OpenMP 代码](#code-dgemm-openmp)中所有可能的任务分摊配置。

:::
