---
title: "DGEMM：用 Intel Intrinsics 写 SIMD"
---

(sec-dgemm-simd)=
## 学习目标

* 把 SIMD 扩展的矩阵乘法与顺序执行的程序作比较。
* 用不同的 `gcc` 优化标志 `-O0`、`-O2`、`-O3` 比较性能。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/_z_0l6FmnbU
:width: 100%
:title: "[CS61C FA20] 第 32.2 讲 - Flynn 分类法、SIMD 指令：矩阵乘法"
:::

::::

继续往下之前，建议先复习：

* [DGEMM 基准测试](#sec-dgemm-benchmark)
* 顺序程序上的[性能优化](#sec-dgemm-sisd)

:::{embed} #fig-dgemm
:::

(sec-dgemm-benchmark-simd)=
:::{hint} SIMD 版 DGEMM 基准测试

更新后的基准设定：

* GCC：不做优化（标志 `-O0`），除非另有说明
* 矩阵维度：512 × 512（具体的矩阵可能因程序而异）
* 计时库：`<time.h>`（OpenMP 除外）
* 机器：课程 hive 机器
* Intel SIMD 扩展：AVX（256 位宽的寄存器，打包 **4** 个双精度浮点值）

示例基准测试代码见课堂讲解。该基准测试将在今后的学期放到课程讲义上。
:::

## DGEMM 7：朴素的 SIMD DGEMM

有了做 SIMD 乘法的能力，我们很自然会想用这些新的 256 位宽寄存器，把 A 的若干行、B 的若干列成块地加载进来，去做点积所需的逐元素乘法，如 @fig-dgemm-simd-naive 所示。

:::{figure} images/dgemm-simd-naive.png
:label: fig-dgemm-simd-naive
:width: 90%
:alt: "朴素 SIMD DGEMM 的示意图，包含三块分别标注为 A、B、C 的矩阵面板。A 的第 0 行与 B 的若干列被框出或加阴影，以显示在一次点积步骤中哪些操作数会被装入宽 SIMD 寄存器；元素 C[0,0] 被强调为累加槽位。该图演示如何把同一个点积中的多个独立乘法打包进一条 SIMD 指令流，再汇总写入 C。"

“朴素”SIMD DGEMM：利用 SIMD 体系结构的寄存器，把*单个*点积内部的多个乘法并行化。图中画出的方框表示哪些值被加载进 256 位宽的寄存器。[^block-assumption]

[^block-assumption]: 在 @fig-dgemm-simd-naive 中，我们假设缓存的块（block）为 256 位。这一假设沿用自我们[缓存分块一节](#sec-cache-blocking)的讨论。
:::

这个朴素的 SIMD 实现比我们的朴素 DGEMM 要好，但比用 C 里 `register` 关键字指定窄寄存器的版本要差：

```bash
C               0.768672 seconds
registers:      0.277462 seconds
simd,naive:     0.416584 seconds
```

非强制性缓存缺失（non-compulsory cache miss）在我们的朴素 SIMD 实现里依然存在——我们仍然在加载 B 的多行，而不是 B 的多列。

## DGEMM 8：转置 SIMD DGEMM

接下来我们做缓存分块：先把 B 转置，再用 256 位宽（装 4 个 double）的寄存器做逐元素乘法：

:::{figure} images/dgemm-simd-transpose.png
:label: fig-dgemm-simd-transpose
:width: 90%
:alt: "与朴素 SIMD 情形相同的三矩阵布局，但 B 显示为转置后的形式，使连续的内存访问与 SIMD 加载对齐。A 的第 0 行以及转置后 B 布局中连续的条带被高亮，表示按 256 位宽填充寄存器；C[0,0] 仍是被高亮的输出单元。该图强调：转置 B 把按列行走变成对 SIMD 内核友好的按行优先访问的块。"

“转置”SIMD DGEMM：使用转置后的 B，把 B 的列加载进来，从而让内存访问更顺畅。图中画出的方框表示哪些值被加载进 256 位宽的寄存器。
:::

```bash
C               0.768672 seconds
registers:      0.277462 seconds
simd,naive:     0.416584 seconds
simd,transpose: 0.275622 seconds
```

这个版本确实更快，但相比我们 `register` 关键字的做法并没有显出多大的好处。

## DGEMM 9：分块 SIMD DGEMM

回忆一下，缓存分块指的是：为了调整内存访问而对算法所做的任何重新设计。我们[之前](#sec-cache-blocking-tiling)讨论过一种用子矩阵做分块的矩阵乘法——用当前的这组 A 的行与这组 B 的列，一次算出 C 的多个元素。

在 @fig-dgemm-simd-block 中，我们假设标量与向量的乘积可以当作一次向量运算来做，前提是这个标量被复制到同长度向量的每一个元素里。

:::{figure} images/dgemm-simd-block.png
:label: fig-dgemm-simd-block
:width: 90%
:alt: "分块 SIMD 矩阵乘法的图示，分为左右两部分。左：C 的一行中有 4 个相邻元素从 C[i,j] 开始被并行累加。右：云状分组中，B 第 k 行的 4 个元素被标量 A[i,k] 缩放，并在 k 的迭代中累加；箭头或下标提示了内层 k 循环。两个面板合起来说明：一个分块如何复用 A 与 B 的数据，同时每一步更新 C 的一小段向量。"

从 $C_{ij}$ 开始，迭代地把 B 第 $k$ 行的 4 个元素（从 $B_{kj}$ 开始）与 $A_{ik}$ 相乘，再把结果加到 C 的 4 个元素上。
:::

我们可以把这个想法扩展成分块的 SIMD 做法，见 @fig-simd-dgemm-animate。

::::{figure}
:label: fig-simd-dgemm-animate
:alt: "一段内嵌幻灯片，演示分块 SIMD 矩阵乘法：哪些矩阵元素被装入宽 SIMD 寄存器，以及部分和在 8 × 8 的例子里如何推进。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vQmMcdwMl4VdgEpOtv6WFcddT58fZmS6APz_ZPHzDX4LasA6KPpDdgOZGdtShY4J4cdS3htIpi4wSZz/pubembed?start=false&loop=false
:width: 100%
:title: "逐步讲解分块 SIMD `dgemm` 矩阵乘法的幻灯片，内容即本节所讨论的部分。"
:::
SIMD `dgemm` 分块矩阵乘法。图中画出的方框表示哪些值被加载进 256 位宽的寄存器。用菜单栏可以追踪动画的播放过程，也可以访问[原始的 Google Slides](https://docs.google.com/presentation/d/1luqaX7cXBd158mvN9ZJDBcNa5O2MK4aWIZcrm1wsXeo/edit?usp=sharing)。
::::

:::{note} 展开解释
:class: dropdown

@fig-simd-dgemm-animate 展示的是一个 8 × 8 的矩阵乘法。

1. `i = 0`。计算 $j = 0, 1, 2, 3$ 时的元素 $C_{0j}$，记它为 $\vec{c}$。设 $\vec{b}$ 为 $B$ 的第 $k$ 行中对应的那部分。

    1a 到 1h：循环 $k = 0, ..., 7$。计算 $A_{ik} \cdot \vec{b}$ 的结果，加到 $\vec{c}$ 的 4 个元素上。
1. 还是 `i = 0`。接下来计算 $j = 4, 5, 6, 7$ 时的元素 $C_{0j}$，记它为 $\vec{c}$。设 $\vec{b}$ 为 $B$ 的第 $k$ 行中对应的那部分。同样循环下标 $k$，把得到的标量乘向量的结果加到 $\vec{c}$ 的元素上。
1. `i = 1`。计算 $j = 0, 1, 2, 3$ 时的元素 $C_{1j}$。
1. `i = 1`。计算 $j = 4, 5, 6, 7$ 时的元素 $C_{1j}$。
:::

这种“分块”（tiled）缓存分块 SIMD 做法，性能比转置 SIMD 做法还略差一点。
```bash
C               0.768672 seconds
registers:      0.277462 seconds
simd,naive:     0.416584 seconds
simd,transpose: 0.275622 seconds
simd,tiled:     0.356344 seconds
```

## DGEMM 10：GCC 优化

最后，我们用不同的 `gcc` 优化标志来编译。在 @tab-dgemm-gcc-simd 中可以看到，即便只是像 `-O1` 这样温和的 `gcc` 优化，SIMD 也远远胜过任何 SISD 做法。

:::{list-table} 不同优化标志下 DGEMM SIMD 的运行时间（单位：秒）。
:header-rows: 1
:label: tab-dgemm-gcc-simd

* - 程序
  - `-O0`
  - `-O1`
  - `-O2`
  - `-O3`
* - [DGEMM](#code-dgemm)（原始版本）
  - 0.768672
  - 0.197168
  - 0.197538
  - 0.193889
* - [带寄存器变量的 DGEMM](#code-dgemm-reg)
  - 0.277462
  - 0.191474
  - 0.191921
  - 0.126439
* - [DGEMM，朴素 SIMD](#code-dgemm-simd-naive)
  - 0.416584
  - 0.048405
  - 0.049970
  - 0.049045
* - [DGEMM 转置 SIMD](#code-dgemm-simd-transpose)
  - 0.275622
  - 0.031824
  - 0.032188
  - 0.031978
* - [DGEMM 分块 SIMD](#code-dgemm-simd-tile)
  - 0.356344
  - 0.033386
  - 0.035177
  - 0.037030
:::

总的来说，大部分的加速并不是来自一次做多个数学运算，而是来自一次做**大块的内存加载/存储**。

## DGEMM 的 SIMD 代码

本节讨论的三个算法都用到了 Intel SIMD 扩展。下面的代码里你会看到，这些 SIMD 指令是用 C 写成[Intel Intrinsics](#sec-intrinsics)的。下一节继续！


::::{tab-set}
:::{tab-item} DGEMM，朴素 SIMD
```{code} c
:linenos:
:label: code-dgemm-simd-naive
:linenos:

matrix_d_t *dgemm_simd(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL; 
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j+=4) { // 一次处理 4 个 double
            avx256_t v_C = avx_load(C->data + i*C->ncols +j);
            for (int k = 0; k < A->ncols; k++) {
                avx256_t s_A = avx_set_num(A->data[(i*A->ncols)+k]);
                avx256_t v_B = avx_load(B->data+k*B->ncols+j);
                // C_ij += a_ik * B_jk（j = 0...3）
                v_C = avx_mul_add(s_A, v_B, v_C);
            }
            avx_store(C->data+i*C->ncols+j, v_C);
    }
  }
  return C;
}
```
:::
:::{tab-item} DGEMM，SIMD 转置
```{code} c
:linenos:
:label: code-dgemm-simd-transpose

matrix_d_t *dgemm_simd_transpose(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  matrix_d_t *B_T = transpose_mat_d(B);
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      double *ptr_A = A->data+(i*A->ncols);
      double *ptr_B_T = B_T->data+(j*B_T->ncols);
      int k = 0;
  
            // 一次处理 4 个 double
            avx256_t v_C = avx_set_num(0);
            for (; k < A->ncols/4*4; k+= 4) {
                avx256_t v_A = avx_load(ptr_A+k);
                avx256_t v_B = avx_load(ptr_B_T+k);
                v_C = avx_mul_add(v_A, v_B, v_C);
            }
  
      double mem[4] __attribute__ ((aligned (64)));
            avx_store(mem, v_C);
            double sum = mem[0] + mem[1] + mem[2] + mem[3];

            // 尾部情况
            for(; k < A->ncols; k++) {
                sum += ptr_A[k]*ptr_B_T[k];
            }
            C->data[i*C->ncols+j] = sum;
    }
  }
  free_mat_d(B_T);
  return C;
}
```
:::
:::{tab-item} DGEMM，SIMD 分块
```{code} c
:linenos:
:label: code-dgemm-simd-tile

static inline void matmul_simd_tile(int si, int sj, int sk,
                 matrix_d_t *A, matrix_d_t *B, matrix_d_t *C) {
    for (int i = si; i < si + BLOCKSIZE; i++) {
        for (int j = sj; j < sj + BLOCKSIZE; j+=4) { // 一次处理 4 个 double
            avx256_t v_C = avx_load(C->data+i*C->ncols+j);

            for (int k = sk; k < sk + BLOCKSIZE; k++) {
                avx256_t s_A = avx_set_num(A->data[(i*A->ncols)+k]);
                avx256_t v_B = avx_load(B->data+k*B->ncols+j);
                v_C = avx_mul_add(s_A, v_B, v_C);
            }
            avx_store(C->data+i*C->ncols+j, v_C);
        }
    }
}
matrix_d_t *dgemm_simd_block(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  for (int si = 0; si < A->nrows; si += BLOCKSIZE) {
    for (int sj = 0; sj < B->ncols; sj += BLOCKSIZE) {
            for (int sk = 0; sk < A->ncols; sk+= BLOCKSIZE) {
                matmul_simd_tile(si, sj, sk, A, B, C);
            }
    }
  }
  return C;
}
```
:::

:::{tab-item} DGEMM（原始版本）

```{embed} #code-dgemm
```
:::

:::{tab-item} AVX intrinsics
```{code} c
:linenos:
:label: code-dgemm-avx

typedef __m256d avx256_t;

// 把内存地址 A 处的 8 个 double 加载进一个 avx256_t
static inline avx256_t avx_load(double *A) {
  return _mm256_load_pd(A);
}

// 把 SRC 处的 avx256_t 存储到 DST。avx256_t 的每个元素会被写到传给 DST 的
// 数组中不同的下标位置上。
static inline void avx_store(double *dst, avx256_t src) {
  _mm256_store_pd(dst, src);
}

// 创建一个 avx256_t，其中每个元素都等于 num
static inline avx256_t avx_set_num(double num) {
  return _mm256_set1_pd(num);
}

// A * B + C
static inline avx256_t avx_mul_add(avx256_t A, avx256_t B, avx256_t C) {
  return _mm256_fmadd_pd(A, B, C);
}
```
:::
::::
<!-- 


:::{figure} images/simd-col-major.png
:label: fig-simd-col-major
:width: 100%
:alt: "左侧：一个云形符号包含一个 4 元素列向量与单个元素的相乘。右侧：两个列向量相乘，第一个与原列向量相同，第二个是新的 4 元素列向量，由原单个元素的四份拷贝构成。一个右向箭头连接两侧，标着 vec_setnum。"

SIMD 标量 `dgemm` 矩阵乘法——结果按列主序存放。
:::

:::{table} SIMD 伪函数及其说明
:label: tab-simd-funcs

| SIMD 伪函数 | 说明 |
| :--- | :--- |
| `vector vec_load(double *A);` | 把内存地址 A 处的 4 个 double 加载进一个向量。 | 
| `void vec_store(double *dst, vector src);` | 把 `src` 存到 `dst`。 |
| `vector vec_setnum(double num);` | 创建一个每个元素都等于 `num` 的向量。 |
| `vector vec_add(vector A, vector B);` | 返回 A 与 B 逐元素相加的结果。 |

::: -->
