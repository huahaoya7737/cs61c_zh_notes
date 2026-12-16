---
title: "DGEMM：性能基准测试"
---

(sec-dgemm-sisd)=
## 学习目标

* 解释为什么 C 的 DGEMM 比 Python 的 DGEMM 跑得快。
* 理解在实际工程中，像 NumPy DGEMM 这样的库实现已经足够快，因为它们用上了本单元介绍的这些优化。
* 比较矩阵乘法上的几种串行优化：循环展开（loop unrolling）、`register` 关键字，以及转置矩阵。
* 比较不同的 `gcc` 优化选项（flag）下的性能：`-O0`、`-O2`、`-O3`。

请复习一下[前面一节](#sec-dgemm)里的 DGEMM（Double GEneral Matrix Multiplication，双精度通用矩阵乘法）算法。

:::{embed} #card-dgemm
:::

## 演示信息

(sec-dgemm-benchmark)=
:::{hint} DGEMM 基准测试

本章介绍的每一项优化，我们都在同一台机器上、用同一个 DGEMM 基准测试来评估性能，从而量出这项具体改进带来的加速比。

* GCC：除非特别说明，都不开优化（选项 `-O0`）
* 矩阵维度：512 乘 512（具体的矩阵可能因程序而异）
* 计时库：`<time.h>`（OpenMP 除外）
* 机器：课程 hive 机器

示例基准测试代码见课堂讲解。基准测试代码将在以后的学期放到课程讲义里。

<!-- TODO put benchmark here, not in Drive -->

:::

**GCC 选项**：目前，除非特别说明，所有 C 基准程序在 `gcc` 里都**不开任何优化选项**，也就是传入 `-O0`。
我们在[后面一节](#sec-dgemm-sequential)讨论 `gcc` 的优化选项。

```bash
gcc -g3 -std=c11 -Wall -O0 matmul.c run_matmul.c -o run_matmul
```

(sec-time-h-timing)=
**计时**：对非线程程序（不使用 [OpenMP](#sec-openmp)[^openmp-timing]），我们用 C 标准库 `<time.h>` 里的时钟。`CLOCKS_PER_SEC`[^time-h] 这个名字用来把 `clock()` 函数返回的值换算成秒。

[^time-h]: 关于 `CLOCKS_PER_SEC` 和 `clock()` 的更多信息，见 `<time.h>` 的 [UNIX 规范](https://pubs.opengroup.org/onlinepubs/7908799/xsh/time.h.html)。

```{code} c
:label: code-time-h
#include <time.h>
int main() {
  ...

  clock_t start = clock();
  matrix_d_t* C = dgemm(A, B);
  clock_t end = clock();

  // 以秒为单位的执行时间
  double delta_time = (double) (end - start)/CLOCKS_PER_SEC;
  ...
}
```

[^openmp-timing]: 多线程程序的计时见[后面一节](#sec-dgemm-mimd)。

**机器**：**本节**的演示跑在**共享的**课程 hive 机器上。Intel(R) Core(TM) [i7-8700T](https://www.intel.com/content/www/us/en/products/sku/129948/intel-core-i78700t-processor-12m-cache-up-to-4-00-ghz/specifications.html) 处理器。6 个核（每核 2 个线程），缓存大小 12MiB。

不管是好是坏，hive 机器都是共享的。我们测的时间从程序开始一直到程序结束，而机器上可能还有别的用户在用。所以这些时间带来的改进，肯定只是一个上界 :-)

:::{warning} 报告的时间

我们报告的是每个程序单次运行的时间。就我们的目的而言，关心的只是各项优化之间的**数量级**。

在实际工程中，应该报告（1）若干次运行（比如 3 到 5 次）的平均运行时间，以及（2）最小运行时间，或者某种刻画运行时间散布程度的指标。这些指标才能更好地反映由服务器负载和矩阵复杂程度带来的波动。

:::

想要更准确的数据，我们推荐读 Leiserson et al. 2020。[^leiserson]

[^leiserson]: Charles E. Leiserson et al. "There’s plenty of room at the Top: What will drive computer performance after Moore’s law?" _Science_ Volume 368, Issue 6495 (2020). [DOI:10.1126/science.aam9744](https://doi.org/10.1126/science.aam9744) 代码在 [GitHub](https://github.com/neboat/Moore/tree/v1.0.1) 上，[Zenodo](https://zenodo.org/records/3715525) 上有相应说明。

## DGEMM 1：`int` 与 `double`、FLOPs

DGEMM 里**双精度**的那部分很有挑战，因为它需要大量浮点运算。整数乘法和加法比对应的浮点运算更快：

```bash
dgemm:  0.770195 seconds
igemm:  0.734030 seconds
```

:::{note} 点击展开“IGEMM”（整数通用矩阵乘法）
:class: dropdown

```{code} c
:linenos:
:label: igemm-simple
typedef struct {
  int nrows; 
  int ncols; 
  int* data;
} matrix_t;
        
matrix_t *init_mat(int nrows, int ncols);
matrix_t *load_mat(FILE* f);
void print_mat(matrix_t *mat);
void free_mat(matrix_t *mat);

matrix_t *igemm(matrix_t *mat_A, matrix_t *mat_B) {
  if (mat_A->ncols != mat_B->nrows) return NULL;
    matrix_t *mat_C = init_mat(mat_A->nrows, mat_B->ncols);
    
  for (int i = 0; i < mat_A->nrows; i++) {
    for (int j = 0; j < mat_B->ncols; j++) {
      int sum = 0; 
      for (int k = 0; k < mat_A->ncols; k++) {
        sum += mat_A->data[i*mat_A->ncols+k]*mat_B->data[k*mat_B->ncols+j];
      }
      mat_C->data[i*mat_C->ncols+j] = sum;
    } 
  } 
  return mat_C;
} 
```

:::

要衡量**指令条数（instruction count）**，我们也许会发现用一个间接指标更顺手：直接去量那些瓶颈操作花掉的执行时间。

**FLOPS**（Floating Point Operations per Second，每秒浮点运算次数）统计浮点运算（例如浮点加、浮点乘等等）的条数，再按测得的程序执行时间折算。

@tab-flops 给出了标准 Python 或 C 的 DGEMM 实现的 FLOPS（以及 megaflops、gigaflops）。

:::{table} Python 与 C 的 FLOPS 对比。
:label: tab-flops

| N | Python (MFLOPS) | Python (GFLOPS) | C (GFLOPS) |
| :--- | :--- | :--- | :--- |
| 32 | 5.4 | 0.0054 | 1.30 |
| 160 | 5.5 | 0.0055 | 1.30 |
| 480 | 5.4 | 0.0054 | 1.32 |
| 960 | 5.3 | 0.0053 | 0.91 |

:::

## DGEMM 2：C 与 Python

与 [C 的 DGEMM 基准代码](#code-dgemm)对应的 Python 代码：

(card-dgemm-py)=
:::{card}
DGEMM：Python
^^^

```{code} python
:linenos:
:label: code-dgemm-py
def matmul(A, B, N): 
    C = [0 for _ in A]
    for i in range(N):
        for j in range(N):
            for k in range(N):
                C[i*N + j] += A[i+k*N] * B[k+j*N]
```
:::

对 512 $\times$ 512 的矩阵乘法分别运行 C 和 Python 并计时：

```bash
C:      0.770195 seconds
Python: 32.67397 seconds
```

用 C 实现 DGEMM，比用 Python 实现 DGEMM 快了 40 倍以上！这份性能来自程序执行的操作条数变少了。P&H 2.21 里写道：

> 加速的原因，从根本上说在于使用了编译器而不是解释器，也在于 C 的类型声明让编译器能够生成效率高得多的代码。

## DGEMM 3：C 与 Python NumPy

那我们是不是该把所有数学和科学计算都搬回 C 来写？实际工程中并非如此。现代科学计算库利用了我们要在接下来几节里讨论的许多性能优化。

NumPy 是一个 Python 库，专门为支持大型多维数组和矩阵而设计。NumPy 里的矩阵乘法假设矩阵 `A` 和 `B` 都是 `numpy.ndarray`：

(card-dgemm-numpy)=
:::{card}
DGEMM：Python NumPy
^^^

```{code} python
:linenos:
:label: code-dgemm-numpy

import numpy as np

...
A = np.array(A).reshape((N, N))
B = np.array(B).reshape((N, N))
C = A * B
```
:::

现在换成 NumPy：

```bash
C:      0.770195 seconds
NumPy:  0.000964 seconds
```

没错——用 NumPy 比我们的 C 基准快了将近 800 倍！与其重新发明轮子，为了你以后工作里的实际需要，**我们建议直接用 Python 的 NumPy 这类科学计算库**。

NumPy 通过利用并行和缓存分块（cache blocking）来加速矩阵乘法，这些内容本单元后面会讲。

## DGEMM 4：`register` 关键字

我们把[前面那个 C 版 dgemm 基准](#card-dgemm)改一下：让最内层的循环变量 `k`、指向矩阵 `A` 和 `B` 中元素的指针，以及最终要写进矩阵 `C` 对应元素的 `sum` 值，都使用寄存器。

::::{tab-set}
:::{tab-item} 用寄存器的 DGEMM
```{code} c
:linenos:
:label: code-dgemm-reg

matrix_d_t *dgemm(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols != B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);

  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      register double sum = 0;
      register double *ptr_A = (A->data) + (i*A->ncols);
      register double *ptr_B = (B->data) + j;
      register int k = 0;
      for(; k < C->ncols; ){
          sum += (*ptr_A) * (*ptr_B);
          ptr_A++;
          ptr_B += B->ncols;
          k++;
      }
      C->data[i*C->ncols+j] = sum;
    }
  }
  return C;
}
```
:::

:::{tab-item} DGEMM（原始版）

```{embed} #code-dgemm
```
:::
::::

:::{note} 显示解释

第 11 行用了不太常规的循环语法，它最接近下面这种写法：

```
for(k = 0; k < C->ncols; ) {...}
```

注意 `sum` 的初值已经在第 7 行声明过了；如果我们有一个零寄存器（例如 `x0`），这有可能减少指令条数。说到底，把第 11 行写得更常规一些、把额外的优化交给编译器，代码会更好读。

:::

在 512 $\times$ 512 的矩阵乘法上：

```bash
C          0.768672 seconds
registers: 0.277462 seconds
```

把频繁访问的值搬进寄存器，我们得到了 2.8 倍的提升！

## DGEMM 5：用矩阵转置做缓存分块

这一节里，我们先转置 $B$ 矩阵，把它按列主序存放（变量 `B_T`）。另外我们还带上前面那项 `register` 优化。

::::{tab-set}
:::{tab-item} 转置 + 寄存器
```{code} c
:label: code-dgemm-reg-transpose
:linenos:

matrix_d_t *dgemm(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  matrix_d_t *B_T = transpose_mat_d(B);
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      register double sum = 0;
      register double *ptr_A = A->data+(i*A->ncols);
      register double *ptr_B_T = B_T->data+(j*B_T->ncols);
      register int k = 0;
      for (; k < A->ncols;) {
        sum+=(*ptr_A) * (*ptr_B_T);
        ptr_A++;
        ptr_B_T++;
        k++;
      }
      C->data[i*C->ncols+j] = sum;
    }
  }
  free_mat_d(B_T);
  return C;
}
```
:::
:::{tab-item} 寄存器版

```{embed} #code-dgemm-reg
```
:::
::::

:::{note} 显示解释
:class: dropdown

* 第 4 行转置 `B` 得到 `B_T`。`B_T` 按列主序存放矩阵 $B$ 的元素。
* 第 9 行访问 $B$ 的第 `j` 列（做法是指向 `B_T` 的第 `j` 行）
* 第 14 行把指针挪到 $B$ 第 `j` 列的下一个元素（做法是让 `ptr_B_T` 指针自增）

顺便说一句：我们用的是一个直白的转置实现，没什么花哨的东西。

```{code} c
matrix_d_t *transpose_mat_d(matrix_d_t *mat) {
    // 新的数据数组是“转置”过的，ncols x nrows
    // data_ij = orig_data_ji
    matrix_d_t *transpose = init_mat_d(mat->ncols, mat->nrows);
    for (int i = 0; i < transpose->nrows; i++) {
        for (int j = 0; j < transpose->ncols; j++) {
            transpose->data[i*transpose->ncols+j] = mat->data[j*mat->ncols+i];
        }
    } 
    return transpose;
}
```
:::

在 512 $\times$ 512 的矩阵乘法上：

```bash
C          0.768672 seconds
registers: 0.277462 seconds
transpose: 0.204523 seconds
```

这个性能提升可能比你预期的要小。可以理解：第 4 行的矩阵转置会引入缓慢的内存访问，尽管它让矩阵乘法核心的三重循环里的访问变快了。转置这项优化对大的矩阵应该更快，对小的矩阵反而更慢。[^numpy-transpose]

[^numpy-transpose]: 在实际工程中（如果你去看 NumPy 的源码），转置后的矩阵和原矩阵都会用在矩阵乘法里；可以很自然地认为转置是提前算好、需要时再更新的。如果你好奇，可以看本节末尾给出的 NumPy 开源代码参考。

## DGEMM 6：GCC 优化

我们把[原始 DGEMM](#code-dgemm)、[`register` 版 DGEMM](#code-dgemm-reg)、[转置版 DGEMM](#code-dgemm-reg-transpose)分别用不同的 `gcc` 优化选项编译运行，结果报告在 @tab-dgemm-gcc 里。

:::{list-table} 不同优化选项下 DGEMM（矩阵乘法）的运行时间（单位：秒）。
:header-rows: 1
:label: tab-dgemm-gcc

* - 程序
  - `-O0`
  - `-O1`
  - `-O2`
  - `-O3`
* - [DGEMM](#code-dgemm)（原始版）
  - 0.768672
  - 0.193948
  - 0.197389
  - 0.193935
* - [用寄存器的 DGEMM](#code-dgemm-reg)
  - 0.277462
  - 0.191474
  - 0.191921
  - 0.126439
* - [DGEMM 转置版](#code-dgemm-reg-transpose)（带寄存器）
  - 0.204523
  - 0.132441
  - 0.132383
  - 0.126460
:::

为什么循环展开（`-O3`）没有生成快得离谱的代码？在我们现在的代码里，完全有可能是因为循环展开受到了限制：外层循环**太大了**（大小是 N）。为了让代码更适合循环展开，我们可以再加一层嵌套循环（迭代 `UNROLL` 次），然后让 `gcc` 去优化它。[^dgemm-unroll]

[^dgemm-unroll]: 我们也许会在本课程将来的版本里实现 DGEMM 的展开。目前，这个实现就留给真正有兴致的人去做吧。:-)
