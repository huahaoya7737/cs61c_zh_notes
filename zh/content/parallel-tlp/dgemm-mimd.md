---
title: "DGEMM：用 OpenMP 实现 MIMD"
---

(sec-dgemm-mimd)=
## 学习目标

* 比较多线程矩阵乘法与串行程序。
* 比较使用不同 `gcc` 优化选项时的性能：`-O0`、`-O2`、`-O3`。

本节是我们在性能提升之旅上为把 DGEMM 适配到课程 hive 机器底层硬件而走的最后、也是最大的一步。我们用 OpenMP 来写可以利用多个核的多线程代码。

在继续之前，建议复习：

* [DGEMM 基准测试](#sec-dgemm-benchmark)
* 串行程序上的[性能优化](#sec-dgemm-sisd)
* [SIMD 架构上的 DGEMM](#sec-dgemm-simd)

:::{embed} #fig-dgemm
:::

(sec-dgemm-benchmark-mimd)=
:::{hint} MIMD 版的 DGEMM 基准测试

更新后的基准设定：

* GCC：不做优化（选项 `-O0`），除非另有说明
* 矩阵维度：512 乘 512（具体矩阵可能因程序而异）
* 计时库：`<openmp.h>`（不是 `<time.h>`）
* 机器：课程 hive 机器（6 核、12 硬件线程）
* Intel SIMD 扩展：AVX（256 位宽的寄存器，可打包**四个**双精度浮点值）

示例基准代码见课堂讲解。基准测试将在以后某个学期挂到课程讲义上。
:::

**计时** 对于非多线程程序，我们用 C 标准库 `<time.h>` 来测量程序时间。但在 Linux 上，`clock()` 统计的是所有线程的 CPU 时间，这会导致总体上的**高**估。在下面的程序里，我们改用 `omp_get_wtime()`，从主线程获取**挂钟时间（wall time）**；这个时间在主线程内部是一致的，但跨线程之间并不一致。更多内容见 [OpenMP 文档。](https://www.openmp.org/spec-html/5.0/openmpsu160.html)。

::::{tab-set}
:::{tab-item} OpenMP 计时
```{code} c
:label: code-openmp-timing
#include <omp.h>
int main() {
  ...

  double start = omp_get_wtime();
  matrix_d_t* C = dgemm(A, B); // 多线程
  double end = omp_get_wtime();

  // 执行时间，单位为秒
  double delta_time = end - start;
  ...
}
```
:::
:::{tab-item} <time.h> 计时
```{embed} #code-time-h
```
:::
::::

## DGEMM 11：OpenMP 版 DGEMM

在[下面的代码](#code-dgemm-openmp)里，第 5 行就是让这段代码跑在多个处理器上的唯一一处插入。第 5 行 `#pragma omp parallel for` 是一条 OpenMP pragma，它告诉编译器在最外层循环上使用多个线程。编译出来的程序把最外层循环的工作分摊到课程 hive 机器的 12 个线程上。对于 512 乘 512 的矩阵乘法，每个线程于是处理大约 42 次循环迭代。

::::{tab-set}
:::{tab-item} DGEMM，MIMD
```{code} c
:linenos:
:label: code-dgemm-openmp
:linenos:

matrix_d_t *dgemm_openmp(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols != B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);

  #pragma omp parallel for
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      double sum = 0;
      for (int k = 0; k < A->ncols; k++) {
        sum += A->data[i*A->ncols+k]*B->data[k*B->ncols+j];
      }
      C->data[i*C->ncols+j] = sum;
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
::::

即使不做任何 `gcc` 编译优化，我们的多线程 OpenMP DGEMM 相比之前试过的所有优化版本已经_快得惊人_，_甚至比 NumPy 还快_：

```bash
C                  0.768672 seconds
python NumPy:      0.000964 seconds
registers:         0.277462 seconds
simd,naive:        0.416584 seconds
openmp:            0.131526 seconds
```

## DGEMM 12：OpenMP 分块 SIMD 版 DGEMM

这是我们最后一个程序优化。回想一下我们[前面](#sec-flynns-taxonomy)说过的话：

:::{embed} #sec-spmd
:::

[下面的代码](#code-dgemm-openmp-simd-tile)把我们几个核心优化组合起来：

* 用 Intel 内建函数（intrinsic）借助 SIMD 完成浮点运算。
* 用缓存分块（cache blocking）把 C 的多个元素的计算切成块，一次算一批。
* 用 OpenMP 把最外层循环分摊到所有线程上。

::::{tab-set}
:::{tab-item} DGEMM，OpenMP 分块 SIMD
```{code} c
:linenos:
:label: code-dgemm-openmp-simd-tile
:linenos:

static inline void matmul_simd_tile(int si, int sj, int sk,
                 matrix_d_t *A, matrix_d_t *B, matrix_d_t *C) {
    for (int i = si; i < si + BLOCKSIZE; i++) {
        for (int j = sj; j < sj + BLOCKSIZE; j+=4) { // 一次 4 个 double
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
matrix_d_t *dgemm_openmp_simd_block(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  #pragma omp parallel for
  for (int sj = 0; sj < B->ncols; sj += BLOCKSIZE) {
      for (int si = 0; si < A->nrows; si += BLOCKSIZE) {
            for (int sk = 0; sk < A->ncols; sk+= BLOCKSIZE) {
                matmul_simd_tile(si, sj, sk, A, B, C);
            }
    }
  }
  return C;
}

```
:::
:::{tab-item} DGEMM 分块 SIMD
```{embed} #code-dgemm-simd-tile
```
:::
:::{tab-item} AVX 内建函数
```{embed} #code-dgemm-avx
```
::::

把 Intel SIMD 内建函数和 OpenMP 结合起来，就得到了到目前为止最快的矩阵乘法：

```bash
C                  0.768672 seconds
python NumPy:      0.000964 seconds
registers:         0.277462 seconds
simd,naive:        0.416584 seconds
openmp:            0.131526 seconds
openmp,simd,tiled: 0.069595 seconds
```

## DGEMM 13：GCC 优化

我们再来用 @tab-dgemm-gcc-mimd 里不同的 `gcc` 优化选项编译一次。在某些优化选项下，SIMD 版本的表现还比较接近。但总体来看，OpenMP 多线程版本跑得很快；只改这么点代码就能拿到这样的性能提升，格外有吸引力。

:::{list-table} 不同优化选项下多线程 DGEMM 的运行时间（单位：秒）。
:header-rows: 1
:label: tab-dgemm-gcc-mimd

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
* - [DGEMM，朴素 SIMD](#code-dgemm-simd-naive)
  - 0.416584
  - 0.048405
  - 0.049970
  - 0.049045
* - [DGEMM 分块 SIMD](#code-dgemm-simd-tile)
  - 0.356344
  - 0.033386
  - 0.035177
  - 0.037030
* - [DGEMM，多线程](#code-dgemm-openmp)
  - 0.131526
  - 0.050824
  - 0.039006
  - 0.046711
* - [DGEMM，多线程、分块 SIMD](#code-dgemm-openmp-simd-tile)
  - 0.069595
  - 0.012494
  - 0.012640
  - 0.013847
:::
