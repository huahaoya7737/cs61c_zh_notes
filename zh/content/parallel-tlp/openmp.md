---
title: "OpenMP"
---

(sec-openmp)=
## 学习目标

* 定义 OpenMP 线程。
* 编写利用 OpenMP 并行化的 C 代码，使用编译指令 `#pragma omp parallel`。
* 编写利用 OpenMP for 循环工作共享的 C 代码，使用编译指令 `#pragma omp parallel for`。解释工作共享是什么意思。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/--GhW3gvalE
:width: 100%
:title: "[CS61C FA20] 第 34.2 讲 - 线程级并行 II：OpenMP"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/vyTwKNWKpLw
:width: 100%
:title: "[CS61C FA20] 第 34.1 讲 - 线程级并行 II：并行编程语言"
:::

::::

**OpenMP** 的全称是 “Open Multi-Processing”（开放多处理），它是一个 API[^api]，为 C、C++ 和 Fortran 提供了语言扩展。OpenMP 用 [fork-join 模型](#fig-fork-join)实现**多线程的共享内存并行**。

[^api]: 应用程序编程接口（Application Programming Interface）

OpenMP 是一套可移植、标准化的 API，很多编译器都支持，包括 GCC。我们可以用高层代码写出并行程序，然后轻松编译：

* 在你的 C 代码里包含 `<omp.h>` 库：`#include <omp.h>`
* 给 `gcc` 编译器多传一个选项：`gcc -fopenmp foo.c`

在 C 语言里，OpenMP 使用的是称为 **编译指令（pragma）** 的编译器指示。pragma 是 C 预处理器提供的一种[语言扩展机制](#sec-preprocessor)。[^pragmas] OpenMP 之所以用这套机制，是因为不认识某条 pragma 的编译器按规定会忽略它，这就意味着内嵌 OpenMP pragma 的 C 代码仍然可以在单机串行的电脑上编译并运行。

[^pragmas]: 本课程不涉及的其他常见 pragma 实现：结构体打包（structure packing）、符号别名（symbol aliasing）、浮点异常模式。

## OpenMP 版 Hello World

:::{card}
OpenMP C 程序：`hello_world.c`
^^^
```{code} c
:label: code-hello-world-openmp
:linenos:

#include <stdio.h>
#include <omp.h>
int main() {
  /* 分叉出一个线程组，其中 tid 是私有变量 */
  #pragma omp parallel
  {
    int tid = omp_get_thread_num(); /* 获取线程 id */
    printf("Hello World from thread = %d\n", tid);
    /* 只有主线程做这件事 */
    if (tid == 0) {
      printf("Number of threads = %d\n",
             omp_get_num_threads());
    }
  } /* 所有线程汇合到主线程并终止 */
  return 0;
}
```

输出：

```{code} bash
$ ./hello_world
Hello World from thread = 0
Number of threads = 12
Hello World from thread = 2
Hello World from thread = 7
Hello World from thread = 1
Hello World from thread = 9
Hello World from thread = 5
Hello World from thread = 8
Hello World from thread = 3
Hello World from thread = 11
Hello World from thread = 10
Hello World from thread = 4
Hello World from thread = 6
```
:::

在上面的代码里，主线程分叉出一组并行的子线程。每个子线程并发地执行并行区域（由 `parallel` 指令划定），之后控制权返回主线程。

## OpenMP 构造

### 并行区域

**并行区域（parallel region）** 是一段并行执行的代码，由 `parallel` 构造划定。在[上面的代码](#code-hello-world-openmp)里，并行区域横跨第 6 行到第 14 行。

### OpenMP 线程

OpenMP 会创建**软件线程（software thread）**，数量由环境变量 `OMP_NUM_THREADS` 指定。执行时，每个 OpenMP（软件）线程被多路复用到可用的硬件线程上。

要指定线程数，在并行区域外面调用 `omp_set_num_threads(x);`。否则默认情况下，OpenMP 线程数被设为机器上硬件线程的最大数量。我们在[前面](#code-hive-lscpu)看到过，课程用的 hive 机器有 12 个硬件线程。

:::{table} OpenMP 软件线程
:label: tab-openmp-threads

| OpenMP 内建函数 | 说明 |
| :--- | :--- |
| `omp_set_num_threads(x);` | 把线程数设为 x。 |
| `num_th = omp_get_num_threads();` | 获取线程数。 |
| `tid = omp_get_thread_num();` | 获取线程 ID 编号。 |

:::

指定比硬件线程更多的 OpenMP 线程当然是可以的。同一台机器上很可能还有别的并发任务在跑。如果你的 OpenMP 并行区域有大量 I/O 或访存操作，多路复用（multiplexing）在某种程度上是不可避免的。要当心共享机器上过多的上下文切换：在高峰时段给 OpenMP 程序计时，可能不知不觉量到的是共享机器的工作负载，而不是基准测试的目标。等我们构建 [OpenMP DGEMM 基准测试](#sec-dgemm-benchmark-mimd)时，再细讲 OpenMP 的计时。

### 共享变量与私有变量

OpenMP 既有共享变量，也有私有变量。

* **共享变量（shared variable）**：所有线程读/写同一个变量。共享变量包括在并行区域外面声明的变量、堆上分配的变量，以及静态变量。
* **私有变量（private variable）**：每个线程有自己的一份变量副本。私有变量是在并行区域内部声明的变量；它们会被分配到该线程自己的栈帧上（关于线程状态，复习[这一节](#sec-thread-state)）。

```{code} c
  int var1, var2;
  char *var3 = malloc(…);
  #pragma omp parallel private(var2)
  {
    int var4;
    // var1 共享（默认）
    // var2 私有
    // var3 共享（堆上）
    // var4 私有（线程自己的栈）
    …
  }
```

(sec-openmp-for)=
## 用 `for` 实现 OpenMP 工作共享

在我们的 [hello world 例子](#code-hello-world-openmp)里，并行区域的工作在所有 OpenMP 线程上被复制了一遍。实际中，我们可能想写多线程程序来做**工作共享（worksharing）**：把工作 _切分/划分_，再 _分配_ 到各个 OpenMP 线程上。

OpenMP 的 `for` 构造可以和并行区域内的 `for` 循环关联起来。有了这个构造，运行时系统会决定把哪一段循环迭代分给哪个线程。从高层看，这段代码

```{code} c
#include <omp.h>

omp_set_num_threads(4);
#pragma omp parallel for
for (int i=0; i<100; i++) { 
    ...
}
```

会生成四个子线程：

1. `for (int i=0; i<25; i++) { … }`
1. `for (int i=25; i<50; i++) { … }`
1. `for (int i=50; i<75; i++) { … }`
1. `for (int i=75; i<100; i++) { … }`

上面这个 `#pragma omp parallel for` 指令的例子，对本课程中的大多数工作负载已经够用了。给好奇的同学说明一下，这里其实涉及两条指令：

* `#pragma omp parallel` 声明一个并行区域
* `#pragma omp for` 声明并行区域内一个做工作共享的 for 循环

如果一个并行区域就是一整个 `for` 循环，我们可以用 `#pragma omp parallel for` 把这两条声明合并起来。好奇的同学可以去看[相关例子](#sec-openmp-for-ex)。

## OpenMP 之外

并行编程没有放之四海而皆准的解决方案。OpenMP 假定的是 fork-join 模型，而不同的应用需要不同的模型。@tab-tlp-pros-cons 列出了 OpenMP 并行编程模型的优点。

:::{table} 用 OpenMP 实现线程级并行：优点和缺点。
:label: tab-tlp-pros-cons

| 前提假设 | 优点 | 缺点 |
| :-- | :-- | :-- |
| 线程是一种显式的编程模型，程序员对并行化有完全的控制权 | - 编译指令简单易用 <br/> - 遗留的串行代码无需重写 | - 编译器必须支持 OpenMP（例如 gcc 4.2）<br/> - 核数一多，阿姆达尔定律（Amdahl's law）就会找上你 |
| 多个线程运行在共享内存环境中。 | - 降低内存需求<br/>- 程序员不必（太）操心数据放置 | - 代码只能跑在共享内存环境里<br/> - 共享资源的使用同步很困难 |

:::

并行编程的需求可能非常因问题而异——科学计算、机器学习、Web 服务器、I/O 密集的应用等等。因此，可能需要别的模型，例如面向进程级并行、以并发独立任务为基础的消息传递（message passing）。

:::{note} 展示一些并行编程语言
:class: dropdown

* ActorScript
* Ada
* Afnix
* Alef
* Alice
* APL
* Axum
* Chapel
* Cilk
* Clean
* Clojure
* Concurrent C
* Concurrent Haskell
* Concurrent ML
* Concurrent Pascal
* CUDA
* Curry
* E
* Eiffel
* Erlang
* Fortran 90
* Go
* Io
* Janus
* Java
* JoCaml
* Join
* Joule
* Joyce
* LabVIEW
* Limbo
* Linda
* Modula-3
* MultiLisp
* Occam
* occam-π
* Orc
* Oz
* Pict
* Reia
* SALSA
* Scala
* SISAL
* SR
* Stackless Python
* SuperPascal
* VHDL
* XC
:::
