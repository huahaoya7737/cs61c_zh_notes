---
title: "Intel Intrinsics"
---

(sec-intrinsics)=
## 学习目标

* 理解 Intel Intrinsics 如何在高级语言 C 中把 Intel SIMD ISA 暴露出来。
* 写出利用 Intel Intrinsics 的 C 代码。
* 给定一个 Intel intrinsic，能解释它的寄存器宽度以及（如果适用）打包的数据类型。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/MHIrM4VFzBk
:width: 100%
:title: "[CS61C FA20] 第 32.5 讲 - Flynn 分类法、SIMD 指令：SIMD 数组处理"
:::

::::

我们[之前](#sec-simd-intel-isa)已经讨论过，Intel 的 SIMD 指令集体系结构（ISA）是对基础 Intel x86/x87 体系结构的**扩展**。ISA 规定的是**汇编指令**。本节我们先在高层次上讲一讲汇编指令的格式，然后把重点放在如何用 **Intel Intrinsics** 从高级语言 C 程序中调用这些汇编指令。

## Intel ISA（续）

SIMD 指令作为基础指令集的扩展存在，不同的系统支持的 SIMD 指令也不同。

### Intel SIMD 寄存器

Intel SIMD 体系结构使用的“宽”寄存器，与 x86/x87 里的通用寄存器和浮点寄存器是分开的。例如，SSE2 扩展有 128 位的寄存器。如 @fig-intel-simd-regs 所示，这些 128 位宽的寄存器可以按不同的方式解释成**打包**（packed）在一起的值：两个 64 位的字、四个 32 位的字，等等。

:::{figure} images/intel-simd-regs.png
:label: fig-intel-simd-regs
:width: 100%
:alt: "比较同一组物理寄存器位在 SSE 与 AVX 下可以如何解释的示意图。上图：128 位的 XMM 通道画成一叠矩形，列举了四个单精度 float、两个 double、16 个字节、8 个 16 位字、4 个 32 位双字、2 个 64 位四字，或一个 128 位整块等打包方式。下图：256 位的 YMM 通道，显示 8 个 float 或 4 个 double 并排打包。标注给出每条通道的位宽，便于读者把 intrinsic 类型对应到寄存器的图景上。"

Intel SSE/AVX-128 的 128 位宽寄存器与 AVX 的 256 位宽寄存器，能打包的数据类型与个数各不相同。在 Intel 体系结构中，字（word）是 16 位，所以单精度浮点是一个双字（double-word，32 位），双精度浮点是一个四字（quadword，64 位）。
:::

顺带一提，来自旧扩展的寄存器操作的是现代扩展寄存器的低位部分，如 @fig-intel-simd-regs-compatible 所示。

:::{figure} images/intel-simd-regs-compatible.png
:label: fig-intel-simd-regs-compatible
:width: 50%
:alt: "AVX 的 YMM 寄存器与旧式 XMM 寄存器的兼容性示意图。前景：三个宽的 YMM 寄存器块（省略号表示还有更多物理寄存器），每块横跨 256 位。背景：淡淡的半宽 XMM 覆盖层只占据每个 YMM 的低 128 位，说明 SSE 指令仍然只针对低位的通道，而 AVX 指令可以使用完整宽度。箭头或阴影交代了 XMM 与 YMM 名字之间的别名关系。"

AVX 的 256 位宽 YMM 寄存器。旧式的 SSE 指令（使用 XMM 寄存器）仍然可以用来操作 YMM 寄存器的低 128 位。
:::

### Intel SIMD 汇编指令

汇编指令，比如 SSE 中的那些，操作的是 SSE 寄存器。展开下面这段代码，可以看到 SSE 扩展汇编指令的例子。

:::{note} SSE：单精度浮点值相加
:class: dropdown

要完成的计算：

```{code} c
// 伪代码
vec_res.x = v1.x + v2.x;
vec_res.y = v1.y + v2.y;
vec_res.z = v1.z + v2.z;
vec_res.w = v1.w + v2.w;
```

SSE 指令序列：

```{code} bash
# v1.w | v1.z | v1.y | v1.x -> xmm0
movaps  address-of-v1, %xmm0 

# v1.w+v2.w | v1.z+v2.z | v1.y+v2.y | v1.x+v2.x -> xmm0
addps   address-of-v2, %xmm0  

movaps  %xmm0, address-of-vec_res
```
:::

Intel 的汇编指令本课程不会多讲。既然我们用 `gcc` 这样的编译器把 C 翻译成汇编，那我们干脆就用 **Intel intrinsics** 把这类指令直接写进我们的高级语言 C 程序里。

### 最后几点说明

RISC-V 没有标准的向量库，所以我们在课程的 hive 机器上使用 x86 的 SIMD 扩展操作符。
实际上这倒没太大关系，因为算术的写法与 RISC-V 是相似的。

还有几点：

* 程序计数器（PC）仍然只有一个，所以我们无法把分支或跳转指令向量化。
* 因为可用的指令有限，我们无法对向量的各个分量做不同的数学运算。
* SIMD 体系结构最大的长处来自高效的加载与存储（当然，并行执行算术运算也带来一些小的效率提升）。不过，有了 SIMD 寄存器，我们只能方便地从内存**连续的一段**里加载/存储。[^vector-vs-simd]
* 每条指令都需要自己的一套电路，所以我们受限于 CPU 出厂时自带的那些指令。大的寄存器需要相当多的电路，实现起来很贵，而且每条指令往往比标准指令要花更多的周期。

[^vector-vs-simd]: 再说一次，向量体系结构不是 SIMD 体系结构，尽管 SIMD 体系结构实现了某些向量操作。再说一次，一个重要区别是：SIMD 操作只能访问连续的内存，而向量体系结构的操作没有这个限制。

## Intel Intrinsics

**Intel Intrinsics**（内建函数，intrinsic）是一批 C 函数和过程，它们提供了访问汇编语言的入口。
有了内建函数，我们就可以间接地用汇编写程序。一条 Intel intrinsic 与一条 Intel SIMD 扩展的汇编指令（如 SSE、AVX）之间是一一对应的关系。

### 变量声明

C 有带类型的变量（这一点与汇编不同，汇编里只有存放位的硬件寄存器）。要用 Intel intrinsics，我们必须把寄存器声明为某个特定 Intel intrinsic 变量类型的 C 变量。

:::{figure} images/intrinsic-reg.png
:label: fig-intrinsic-reg
:width: 90%
:alt: "为一个已声明的 Intel intrinsic 变量（例如 __m256d）标注的寄存器条。一条水平长条被等分成四个宽度相同的槽，从左到右标为 X3 到 X0，每个槽代表 256 位 AVX 寄存器里的一个双精度通道。图注把这张图与那个打包了四个 double、用于向量化算术的 C intrinsic 类型联系起来。"

在 Intel 的 AVX 扩展家族里，寄存器是 256 位宽的。对应的 Intel intrinsic 声明 `__m256d reg;` 表示 `reg` 是一个 256 位宽的 AVX 寄存器，打包了 4 个双精度浮点值。
:::

:::{table} Intel Intrinsic 数据类型。
:label: tab-intrinsics-types
| 类型 | Intel Intrinsic 家族 | 说明 |
| :--- | :--- | :-- |
| `__m256` | AVX | 用于存放 float 的 256 位寄存器 |
| `__m256d` | AVX |  用于存放 double 的 256 位寄存器 |
| `__m256i` | AVX |  用于存放 32 位整数的 256 位寄存器 |
| `__m128`, `__m128d`, `__m128i` | SSE | 128 位寄存器 |
:::

声明好之后，我们就可以像用 C 变量那样使用这个 Intel intrinsic 名字。要紧的是，这个名字是与可用的寄存器绑定的，所以我们不能随便就去初始化一个 `__mm256d` 的数组之类的。

### 过程

声明了 Intel intrinsic 变量之后，我们就可以调用 Intel intrinsics 了。它们看起来像函数和过程，但每一次函数调用都直接映射到 SIMD 硬件上的一条汇编指令。

:::{table} SSE 示例：Intel intrinsic 映射到 SSE SIMD 扩展的汇编指令。SSE 的 Intel intrinsic 数据类型是 `_m128`（128 位宽寄存器）。
:label: tab-intrinsic-sse

| Intel Intrinsic | 汇编指令 | 说明 |
| :-- | :-- | :-- |
| `_mm_load_ps`	| `movaps` | 加载/存储操作。对齐的、打包的单精度浮点 |
| `_mm_store_ps` | `movaps` | 加载/存储操作。对齐的、打包的单精度浮点 |
| `_mm_add_pd` | `addpd` | 打包的 double 相加 |
| `_mm_mul_pd` | `mulpd` | 打包的 double 相乘 |

:::

## 理解 Intel Intrinsics 的命名格式

好在大多数 Intel intrinsic 的过程和数据类型在格式上都差不多。@fig-intrinsics-format 给了一份指南。

:::{figure} images/intrinsics-format.png
:label: fig-intrinsics-format
:width: 100%
:alt: "讲解 Intel intrinsic 命名惯例的教学海报，含三个竖排面板。上：通用模板串 _mm<width>_<operation>_<element type>，并逐个解释以下划线分隔的各个字段。中：完整示例 _mm256_add_epi32，显示 256 位向量里 8 条 32 位有符号整数通道，以及该助记符如何编码宽度、add 和打包 32 位整数。下：一个加载示例，目标为装有四个 32 位 float 的 128 位寄存器，并说明 intrinsic 后缀所隐含的内存对齐要求。"

Intel 指令与格式。
:::

:::{note} 展开解释
:class: dropdown

在 @fig-intrinsics-format 中可以看到，intrinsic 的签名遵循这个形式：`_mm<register_width>_<instruction>_<datatype>`。[^epi]

[^epi]: `epi32` 和 `ps` 中的 `p` 代表“packed”（打包）。`epi32` 中的 `e` 很可能代表“extended”（扩展，例如从 MMX 扩展到 SSE），而 `si64` 中的 `s` 很可能代表“scalar”（标量）。见 [Stack Overflow](https://stackoverflow.com/questions/70911872/what-are-the-names-and-meanings-of-the-intrinsic-vector-element-types-like-epi6)

`__m256i _mm256_add_epi32 (__m256i a, __m256i b);` 两个 256 位宽的参数，打包 32 位整数，返回一个 256 位宽、打包 32 位整数的结果。摘自 [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html#ig_expand=4760,4769,986,305,3107,4022,4016,6546,4648,218,476,92&techs=SSE_ALL,AVX_ALL&text=_mm256_add_epi32)：

  > 把 a 和 b 中打包的 32 位整数相加，结果存入 dst。

`__m128 _mm_load_ps (float const* mem_addr);` 参数是一个指向单精度 `float` 的指针。返回一个 128 位宽、打包 4 个 `float` 的结果。摘自 [Intel Intrinsics Guide]：

  > 从内存加载 128 位（由 4 个打包的单精度（32 位）浮点元素组成）到 dst。mem_addr 必须按 16 字节边界对齐，否则可能产生通用保护异常。
:::

:::{hint} 阅读 Intel Intrinsics 文档

熟悉 Intel Intrinsics 最好的办法，就是看懂 @fig-intrinsics-format，并把手边的文档备好：[Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html)

:::

## 示例

:::{hint} 快速检查

[下面的伪代码](#code-simd-ex-pseudo)做了什么事？我们把 Intel Intrinsics 抽象掉了，这样你可以专注在代码的向量流程上。

:::

```{code} c
:linenos:
:label: code-simd-ex-pseudo

void simd_example_pseudo() {
    int arr[8] = {3, 1, 4, 1, 5, 9, 2, 6};
    // 1. 
    sse128_t sum_sse = sse_set_zero();
    // sum_sse: {0, 0, 0, 0}

    // 2. P
    sse128_t tmp = sse_load(arr);
    sum_sse = sse_add(sum_sse, tmp);
    // sum_sse: {3, 1, 4, 1}

    // 3. 
    tmp = sse_load(arr + 4);
    // tmp: {5, 9, 2, 6}
    sum_sse = sse_add(sum_sse, tmp);
    // sum_sse: {3 + 5, 1 + 9, 4 + 2, 1 + 6}
    // sum_sse: {8, 10, 6, 7}

    // 4. 
    int tmp_arr[4];
    sse_store(tmp_arr, sum_sse);
    int sum = tmp_arr[0] + tmp_arr[1] + tmp_arr[2] + tmp_arr[3];
    printf("sum: %d\n", sum);
}
```

:::{note} 展开答案
:class: dropdown

1. 建立 4 个元素的部分和数组 `sum_sse`。
1. 处理数组 `arr` 的第 0-3 个元素，把它们放进 `sum_sse`。
1. 处理数组 `arr` 的第 4-7 个元素，把它们加到 `sum_sse` 上。
1. 计算 `sum_sse` 中各元素之和。做法是把 `sum_sse` 里打包的值存进一个 C 的 `int` 数组 `tmp_arr`，然后用普通的 C 把 `tmp_arr` 的值加起来。
:::

我们把这段伪代码用 Intel Intrinsics 重写一遍，你能解释[下面的代码](#code-simd-ex-sse)是怎样实现上面那段向量伪代码的吗？

::::{tab-set}
:::{tab-item} Intel Intrinsics
```{code} c
:label: code-simd-ex-sse
:linenos:
int simd_example_sse() {
    int arr[8] = {3, 1, 4, 1, 5, 9, 2, 6};

    // 1.
    __m128i sum_sse = _mm_setzero_si128();
    // sum_sse: {0, 0, 0, 0}

    // 2.
    __m128i tmp = _mm_loadu_si128((__m128i *) arr);
    sum_sse = _mm_add_epi32(sum_sse, tmp);
    // sum_sse: {3, 1, 4, 1}

    // 3.
    tmp = _mm_loadu_si128((__m128i *) (arr + 4));
    sum_sse = _mm_add_epi32(sum_sse, tmp);
    // sum_sse: {3 + 5, 1 + 9, 4 + 2, 1 + 6}

    // 4.
    int tmp_arr[4];
    _mm_storeu_si128((__m128i *) tmp_arr, sum_sse);
    int sum = tmp_arr[0] + tmp_arr[1] + tmp_arr[2] + tmp_arr[3];

    printf("sum: %d\n", sum);
    return sum;
}
```
:::

:::{tab-item} 向量伪代码
```{embed} #code-simd-ex-pseudo
```
:::
::::

:::{hint} 快速检查

看一下 [SSE 代码](#code-simd-ex-sse)第 21 行的 `sum` 变量。为什么我们不能用一次 Intel intrinsic 过程调用的结果来算出 `sum`？
:::

:::{note} 展开答案
这不是“单指令多数据”操作，因为各条数据通道之间并不独立。把数组元素累加起来（一种“累积求和”）意味着后面的加法依赖于前面的加法。
:::

:::{hint} 快速检查

看一下 [SSE 代码](#code-simd-ex-sse)第 14 行和第 20 行用到的加载与存储指令：

* `tmp = _mm_loadu_si128((__m128i *) (arr + 4));`
* `_mm_storeu_si128((__m128i *) tmp_arr, sum_sse);`

`loadu` 和 `storeu` 里的 `u` 是什么意思？为什么这对 SIMD 体系结构很重要？

:::

:::{note} 展开答案

从 [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html#ig_expand=4760,4769,986,305,3107,4022,4016,6546,4648,218,476,92,4013,4106&techs=SSE_ALL,AVX_ALL&text=_mm_loadu_si128) 里 `_mm_loadu_si128` 的说明：

> 从内存加载 128 位整数数据到 dst。mem_addr 不需要按任何特定边界对齐。

翻一翻 [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html#ig_expand=4760,4769,986,305,3107,4022,4016,6546,4648,218,476,92,4013,4106,4029,4029&techs=SSE_ALL,AVX_ALL&text=load_si128)，我们会找到一个非常相似的函数签名 `_mm_load_si128`：

> 从内存加载 128 位整数数据到 dst。mem_addr 必须按 16 字节边界对齐，否则可能产生通用保护异常。

换句话说，`_mm_loadu_si128` 更灵活，允许加载在内存中没有按（Intel 的字）边界对齐的打包值。`_mm_loadu_si128` 比 `_mm_load_si128` 慢。
:::

@tab-simd-intel 列出了另外一些常用操作。注意这里我们用的是 `vector` 伪代码；这与很多期末考试题的做法一致。

:::{table} 用 Intel Intrinsics 表示 SIMD 操作示例
:label: tab-simd-intel

| SIMD 伪代码 | Intel Intrinsic（SSE 或 AVX） | 说明 |
| :--- | :--- | :--- |
| `vector vec_load(int32_t *A);` | `__m128i _mm_loadu_si128(__m128i *p)` | 把内存地址 A 处的 4 个整数加载进一个向量。 |
| `void vec_store(int32_t *dst, vector src);` | `void _mm_storeu_si128(__m128i *p, __m128i a)` | 把 `src` 存到 `dst`。 |
| `vector vec_setnum(int32_t num);` | n/a | 创建一个每个元素都等于 `num` 的向量。 |
| `vec_setnum(0);` | `__m128i _mm_setzero_si128()` | 创建一个所有元素都为 0 的向量。 |
| `vec_setnum(*p);` | `__m256d _mm256_broadcast_sd(double const *p)` | 创建一个所有元素都设为某个 double（来自内存）的向量。 |
| `vector vec_add(vector A, vector B);` | `__m128i _mm_add_epi32(__m128i a, __m128i b)` | 返回 A 与 B 逐元素相加的结果。 |

:::

## SIMD 指令的常见错误

* 试图直接访问 SIMD 寄存器的某个 32 位片段（例如通过强制类型转换）
  * 必须显式地做加载/存储，因为寄存器与内存不是一回事
* 试图用未对齐的地址做 `_mm_load` 或 `_mm_store`
  * 实在不行就用 `loadu` 或 `storeu`，或者想办法让地址对齐。
  * 对于 `malloc` 出来的内存，`aligned_alloc`（来自 C 的 `<stdlib.h>`，C11 及以后）可以给你一个已对齐的地址。
  <!-- * 对于局部变量，可以设置属性。 -->
* 忘了处理“尾巴”情况
  * 如果你的数据不是长度恰为 SIMD 寄存器大小（例如 4）的整数倍的数组，那么数据集最后几轮迭代就得一个一个处理，而不是一次处理 4 个。
* 用了太多的 SIMD 寄存器（或者建了一个很大的寄存器数组）
  * 这最终会拖慢你的代码，因为编译器不得不反复把 SIMD 寄存器加载/存储到栈上。
