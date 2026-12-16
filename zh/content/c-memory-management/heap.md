---
title: "堆（heap）"
---

(sec-heap)=
## 学习目标

* 对比堆的动态内存与栈内存。
* 对每一个用 `malloc`、`realloc` 或 `calloc` 分配的块执行 `free`
* 练习阅读 Linux 的 `man` 手册页，以确定 C `stdlib` 函数的具体行为。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/J6mhHw7UTPM?si=uK2zpU_N6wkfs5zv
:width: 100%
:enumerated: false
:title: "[CS61C FA20] 第 05.1 讲 - C 内存管理：动态内存分配"
:::

看到 9:36
::::

## 堆上的动态内存分配

当我们必须在多次函数调用之间维护持久的、可调整大小的内存时，堆（heap）上的动态存储就派上用场了，比如我们要写程序、通过多次不同的函数调用来构建数据结构的时候。

在 Java 里最接近的类比是使用 Java 关键字 `new`，它会为一个对象动态分配内存。不过 Java 有一个后台垃圾回收器（garbage collector），会在动态分配的对象不再被使用时把它们释放掉。在 C 里，我们需要手动释放堆上的空间；空间不够时甚至还得手动调整大小。正是这些关键差异，导致了 C 语言中内存泄漏（memory leak）的最大来源，也导致了超出本课程范围的更复杂程序里的各种 bug。

堆上的内存是借助 `stdlib.h` 中的标准 C 库函数来管理的：

* `malloc`：**m**emory **alloc**ation，也就是在堆上分配一个内存块
* `free`：释放堆上的内存
* `realloc`：把之前分配的内存块，重新分配到堆上一个更大或更小的内存块。

我们先在高层次上描述堆的操作，然后深入看这几个函数各自的签名。这会让我们了解那些在栈内存上不必考虑的潜在陷阱和细节。

## 堆的操作

我们先把堆与栈对比着描述。动态内存（也就是堆里的存储）可以在程序运行时被分配（`malloc`）、被调整大小（`realloc`）、被释放（`free`）。因此我们不一定需要在编译时就知道堆上每个内存块的大小；与之相对，在栈上，每个局部变量的大小都必须先确定，才能确定每个栈帧的大小。

栈是一块相对较小的内存池，内存块以栈帧（stack frame）的形式分配，彼此相邻。相比之下，堆通常是**巨大**的——远大于栈——而且内存块的分配不一定是连续的。

堆内存块的具体位置，交给 C 标准库里实现的一个内置堆分配器（heap allocator）来安排（想多了解可以读本章的[可选小节](#sec-heap-allocator)）。@fig-c-heap 画出了堆分配器可能怎样处理四次内存请求。

1. 请求 R1：`malloc` 100 字节空间。堆分配器在堆的较低位置找到一个块。
1. 请求 R2：`malloc` 10 字节空间。堆分配器找到一个靠近 R1 的块。
1. 用 `free` 释放请求 R1 的那 100 字节空间。堆分配器把原来的块标记为已释放、可供未来的请求使用。
1. 请求 R3：`malloc` 50 字节空间。堆分配器可以选择把当初为 R1 分配的那块空间的一部分分配出去，也可以选择把它放到一个全新的位置。这两种做法都有可能让堆产生**碎片化**（fragmentation），使未来的请求拿不到连续的块。

:::{figure} images/c-heap.png
:label: fig-c-heap
:width: 100%
:alt: "四步堆分配时间线：请求 R1 分配 100 字节，请求 R2 分配 10 字节，R1 被释放，随后请求 R3 的 50 字节可能被放进复用的低处空洞，也可能被放到上方另一块独立区域。该图说明了分配器的选择以及潜在的碎片化。"

一个堆分配器处理请求 R1、R2、R3 和一次 `free`，可能使堆产生碎片化的过程。
:::

我们并不期望你知道堆分配器如何决定把内存分配到哪里（好奇的话可以看本章的[可选小节](#sec-heap-allocator)）。你只要知道我们必须小心：不要对堆函数返回给我们的内存位置做*任何*假设。我们只能相信单次请求返回的是一块连续的内存；但是连续几次堆内存请求得到的块，彼此可能相距很远。

## 用于堆管理的 C `stdlib` 函数

### `void *malloc(size_t n)`

`malloc` 是一个函数，它接收你想要的字节数，返回一个指向**未初始化空间**的指针。换句话说，从那个指针开始的 `n` 个字节，最初装的是垃圾数据。

* **参数** `size_t n`：一种无符号整数类型，大到足以"数"出内存的字节数。
* **返回值**：`void *` 指针，也就是指向泛型（generic）空间的指针（在[后面某一节](#sec-generics)中可以了解更多）。返回值为 `NULL` 表示堆上已经没有更多可用内存了。

自己假定对象的大小，会写出误导性的、不可移植的代码，所以下面的例子里我们都用 `sizeof`[^explicit-typecast]。

:::{card} 分配一个结构体
^^^
```{code} c
:linenos:
typedef struct { ... } treenode_t; 
treenode_t *tp = malloc(sizeof(treenode_t)); 
if (!tp) { ... }
```
:::

:::{card} 分配一个含 20 个 `uint32_t` 的数组：
^^^
```c
uint32_t *ptr = malloc(20*sizeof(uint32_t));
if (!ptr) { ... }
```
:::

[^explicit-typecast]: 本节展示的**隐式类型转换**（implicit typecast）会把 `malloc` 的返回值从 `(void *)` 类型转换成比如 `(treenode_t *)`，并且假定这样能工作。在**现代 C 中，隐式类型转换是没问题的**。但在前 ANSI C 中，隐式的指针类型转换会产生警告，所以更推荐 `treenode_t *tp = (treenode_t *) malloc(sizeof(treenode_t)` 这样的**显式**类型转换写法。最后，C++ 完全是另一门语言，这样的隐式指针转换会产生错误。当你把 C 代码在不同系统之间移植时，这些差异值得牢记。更多内容见 [StackOverflow](https://stackoverflow.com/questions/605845/should-i-cast-the-result-of-malloc-in-c/33047365#33047365)。

**检查是否为 `NULL`**：我们总是想检查 `malloc` 是否成功，这样才能安全退出，而不是崩溃。把这种失败模式跟 `main` 的失败模式对比一下：`main` 返回零表示成功。而在这里，我们知道恰好有一个值永远不会是合法的内存地址：`NULL`，一旦访问它，程序就会崩溃。

**给 `malloc` 的返回值做类型转换**。一般来说，我们会把返回的泛型指针**类型转换**成有类型的指针。这意味着我们把 `malloc` 返回的地址解释成某个特定变量类型所在的位置。例如，如果我们要为一个 `uint32_t` 数组分配堆空间，转换成 `uint32_t *` 指针就便于做指针运算、数组访问和整数运算。

:::{tip} 快速检查
考虑上面那段分配结构体的代码。如果有的话，什么被分配在堆上？什么又在栈上？
:::

:::{note} 显示答案
:class: dropdown

* 第 1 行：`typedef struct` 不分配内存。它只是定义了 `treenode_t`。
* 第 2 行右边（RHS，right-hand side）：`malloc(sizeof(treenode_t))` 在堆上分配了 `sizeof(treenode_t)` 字节的内存。
* 第 2 行左边（LHS，left-hand side）：`treenode_t *tp` 是一个**局部变量**。这个声明至少要在栈帧上分配 `sizeof(tp)`（也就是一个指针的大小）。仅凭 C 代码，我们说不准整个栈帧到底分配了多少数据，但至少必须是 `sizeof(tp)`，除非 C 编译器决定用硬件寄存器来优化（后面会讲）。
:::

### `void free(void *ptr)`

`free` 是一个函数，它接收一个堆上的指针并把它释放掉。

* **参数 `void * ptr`**：一个指针，里面存的是最初由 `malloc`/`realloc` 返回的地址。
* **返回值**：没有返回值。

因为 C 的堆不做自动垃圾回收，所以作为 C 程序员，我们必须总是 `free` 掉我们在堆上分配的内存。一个好类比来自电影 [_教父_（1972）](https://www.imdb.com/title/tt0068646/)[^godfather]：

> ……这几乎就像是去找教父帮个忙。
> 
> 你：[_双手交叠_] 教父……我想从你这里要点内存……
> 
> 教父：[_抚摸着怀里的猫_] 有那么一天——而那一天也许永远不会到来——我可能会找你帮我一个忙。但在那一天之前，我会用 `malloc` 把这个给你，条件是你用完之后必须把它 `free` 掉……

[^godfather]: 想看一段精彩的 [_教父_（1972）](https://www.imdb.com/title/tt0068646/) 式表演，请看课程视频。时间戳 3:24

:::{card} 分配/释放堆内存
^^^
```c
uint32_t *ptr = malloc(20*sizeof(uint32_t));
...
free(ptr); // 隐式类型转换为 (void *)
```
:::

如果你不 `free` 内存，就有**内存泄漏**的风险——意思是内存在堆上被分配出来却从未被访问，最终你会把内存耗尽。对于服务器这类长时间运行的程序，内存泄漏这类错误可能导致在运行了很久很久之后出现极难调试的崩溃。

如果你没有*正确地* `free` 内存，程序会在之后崩溃或表现得非常诡异，造成非常难查的 bug。下面是 Linux 手册页里相应的一段（输入命令 `man free`）：

```
The free() function shall cause the space pointed to by ptr to be
deallocated; that is, made available for further allocation. If
ptr is a null pointer, no action shall occur. Otherwise, if the
argument does not match a pointer earlier returned by a function
in POSIX.1‐2008 that allocates memory as if by malloc(), or if the
space has been deallocated by a call to free() or realloc(), the
behavior is undefined.
```

换句话说，当你释放内存时：传入 `malloc` 返回的那个原始地址，并且不要"重复释放"。上面这些做法都会产生未定义行为。在上面的例子里，`malloc` 出来的堆块的起始地址就是 `ptr` 中存的那个地址。虽然把 `ptr+1` 传给 `free` 在技术上仍然指向这个内存块内部的某个地方，但取决于 `free` 是怎么实现的，`free(ptr+1)` 可能让程序崩溃……或者更糟……

为什么堆不在运行时检查这些错误？在 C 里，内存分配的性能实在太关键了，根本没有时间做这件事。通常的结果是：你不知怎么地破坏了内存分配器的内部结构，而你要到很久之后、在代码里完全无关的另一处才会发现。这就像不按时刷牙；你要在几年之后才付出代价，而且还是通过跟你牙齿无关的症状表现出来的……

### `void *realloc(void *ptr, size_t size)`

`realloc` 是一个函数，它把 ptr 处之前分配过的块调整成新的尺寸。这么做的时候，它*可能*需要把所有数据复制到新的位置。

* **参数 `void *ptr`**：一个指针，里面存的是最初由 `malloc`/`realloc` 返回的地址，或者是 `NULL` 这个值。
* **参数 `size_t size`**：一种无符号整数类型，大到足以"数"出内存的字节数。
* **返回值**：`void *` 指针，也就是指向泛型空间的指针。返回值为 `NULL` 表示堆上已经没有更多可用内存了。

来自 Linux 的 `man` 手册页：

```
If ptr is a null pointer, realloc() shall be equivalent to
malloc() for the specified size.

If ptr does not match a pointer returned earlier by calloc(),
malloc(), or realloc() or if the space has previously been
deallocated by a call to free() or realloc(), the behavior is
undefined.

The order and contiguity of storage allocated by successive calls
to realloc() is unspecified. The pointer returned if the
allocation succeeds shall be suitably aligned so that it may be
assigned to a pointer to any type of object and then used to
access such an object in the space allocated (until the space is
explicitly freed or reallocated). Each such allocation shall yield
a pointer to an object disjoint from any other object. The pointer
returned shall point to the start (lowest byte address) of the
allocated space. If the space cannot be allocated, a null pointer
shall be returned.

...

RETURN VALUE
Upon successful completion, realloc() shall return a pointer to
the (possibly moved) allocated space. If size is 0, either:

*  A null pointer shall be returned and, if ptr is not a null
    pointer, errno shall be set to an implementation-defined
    value.

*  A pointer to the allocated space shall be returned, and the
    memory object pointed to by ptr shall be freed. The
    application shall ensure that the pointer is not used to
    access an object.
```

下面的代码逐条讨论这些要点：

```{code} c
:linenos:
uint32_t *ip;

/* 1 */
ip = realloc(NULL, 10*sizeof(uint32_t));
if(!ip) { ... } // 检查是否为 NULL
...

/* 2 */
ip = realloc(ip, 20*sizeof(uint32_t));
if(!ip) { ... } // 检查是否为 NULL
...

/* 3 */
realloc(ip, 0);
```

:::{note} 解释

和 `malloc` 一样，我们总是想检查 `realloc` 返回的指针是不是 `NULL`，那意味着内存已经用完了。情况 1 和情况 2 我们都这么做。

1. 第 4 行：等价于 `ip = malloc(10*sizeof(uint32_t));`
1. 第 9 行：把原来那个能存 10 个 `uint32_t` 的块重新分配到能存 20 个 `uint32_t` 的块。这么做时，更新后的块保留了前 10 个元素的内容，也就是原来块里的那些内容。因为更新后的块的地址可能跟原来的块不同，所以要把 `ip` 更新成新地址。如果发生了搬移，堆分配器会释放原来的块，所以程序员只负责释放新的块。
1. 第 14 行：对某些 `free` 的实现来说，等价于 `free(ip);`
:::

### `void *calloc(size_t nelem, size_t elsize);`

很多 C 程序员更喜欢用 `calloc` 来分配内存，因为与 `malloc` 不同，它会把分配块里的所有位都**初始化**为零。以下是 `man` 手册页里的内容：

```
The calloc() function shall allocate unused space for an array of
nelem elements each of whose size in bytes is elsize.  The space
shall be initialized to all bits 0.
```

和 `malloc`、`realloc` 一样，`calloc` 返回的任何指针都应该先检查是不是 `NULL`。

## 堆内存出问题的时候

跟堆打交道很棘手。内存可以在任何时刻被分配/释放！下面是一些陷阱：

* **内存泄漏**：你忘记释放不再使用的堆内存。
* **释放后使用**（use after free）：你释放了一个内存块，但之后还在某处使用那个指针。
* **重复释放**（double free）：你把同一块内存释放了两次。

:::{tip} 快速检查

这段代码里有多少个内存管理错误？0、1、2、3，还是别的？

```{code}c
:linenos:
void free_mem_x() {
  int fnh[3];
  ...
  free(fnh); 
}

void free_mem_y() {
  int *fum = malloc(4*sizeof(int));
  free(fum+1);
  ...
  free(fum);
  ...
  free(fum);
  }
```
:::

:::{note} 显示答案
:class: dropdown

有 3 个错误：

* 第 4 行：对栈上分配的内存调用 `free()`
* 第 9 行：`free()` 的不是 `malloc()` 返回的那个指针
* 第 13 行：重复 `free()`
:::

### 内存泄漏 / 忘记 `free()`

运行时不会检查程序员有没有管好内存。内存的性能实在太关键，早期 C 语言的设计者实际上已经认定：没有时间在后台检查和管理内存。没有自己管理内存的通常后果是：你破坏了堆分配器的内部结构，而你要到很久之后、在代码里完全无关的另一处才发现！

**内存泄漏**是指没有 `free()` 已经分配的内存。

* 初始症状：什么都没有。在你触及临界点之前，内存泄漏其实并不构成问题。
* 后期症状：性能莫名其妙地断崖式下跌。存储层次（memory hierarchy）的表现往往一直很好，直到它突然不好，然后就接连撞上好几道悬崖。
* ……然后你的程序就被干掉了！因为当你再要内存时，操作系统（OS）说了"不行"。我们讲虚拟内存（virtual memory）时会说到这个。

### 释放后使用

回想一下，**悬空引用**（dangling reference）是指指针已经被释放了，你却还在继续使用它。在下面的代码里，第 7 行有一处悬空引用，因为它在 `foo` 已经于第 5 行被释放之后还使用了 `foo`。

```{code} c
:linenos:
int *foo;
… 
foo = malloc(sizeof(int));
…
free(foo);
…
bar(foo); // !!!
```

释放之后的读取可能读到被破坏的数据！如果有别的东西接管了那块内存，你的程序很可能就读到错误的信息。指向已释放内存的悬空引用还可能破坏其他数据，让你的程序在*很久*之后才崩溃。

### 重复释放

来自 `man` 手册页（`man malloc`）：

```
The  free() function frees the memory space pointed to by ptr,
which must have been returned by a previous call to malloc(),
calloc(),  or realloc().  Otherwise, or if free(ptr) has 
already been called before, undefined behavior occurs.  If 
ptr is NULL, no operation is performed.
```

所谓"未定义行为"的确切性质取决于你的程序和你的体系结构，但可能包括释放后使用（如前所述），或者破坏堆的内部数据（取决于你机器上堆分配器是怎么实现的）。

### 忘记 realloc() 可能会搬移数据

来自 `man` 手册页（`man malloc`）：

```
The realloc() function returns a pointer to the newly allocated 
memory, which is suitably aligned for any built-in type, or 
NULL if the request failed.  The returned pointer may be the 
same as ptr if the allocation was not moved (e.g., there was 
room to expand the allocation in-place), or different from ptr 
if the allocation was moved to a new address.
```

**例子**：下面的代码在第 3 行调用 `realloc`，却没有把返回值重新赋给 `nums` 指针。这种情况下，如果 `realloc` 把块搬到了别处，那么 `nums` 现在可能指向无效内存；而且，我们也不再拥有指向新分配块的指针了。

```{code} c
:linenos:
int *nums = malloc(10*sizeof(int));
int *g = nums;
realloc(nums, 20*sizeof(int));
```

下面的代码试图修正上面的问题，在第 3 行正确地重新赋值给 `nums`。然而，由于 `g` 里仍然存着 `nums` 的旧值，现在 `g` 可能指向无效内存，因为已经无法保证 `g == nums` 了。

```{code} c
:linenos:
int *nums = malloc(10*sizeof(int));
int *g = nums;
nums = realloc(nums, 20*sizeof(int));
```

## Valgrind

一般来说，要抓住内存管理错误，可以使用 [Valgrind](https://valgrind.org/) 这样的工具。Valgrind 会让你的程序慢一个数量级，但对测试和调试 C 代码来说是无价的。它会加入许多检查，能抓住大多数（但不是全部）错误，包括本章描述的最常见的情况：内存泄漏、误用 `free()`，以及写到数组末尾之外。
