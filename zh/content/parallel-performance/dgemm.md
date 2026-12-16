---
title: "DGEMM：矩阵乘法"
---

(sec-dgemm)=
## 学习目标

* 解释 DGEMM 基准测试：行主序（row-major order）的矩阵乘法。
* 解释为什么 C 写的 DGEMM 比 Python 写的 DGEMM 跑得快。
* 理解在实际工程中，像 NumPy DGEMM 这样的库实现已经足够快，因为它们用上了本章介绍的这些优化。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/_z_0l6FmnbU
:width: 100%
:title: "[CS61C FA20] 第 32.2 讲 - Flynn 分类法、SIMD 指令：矩阵乘法"
:::

::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/V-uBL49SFK0
:width: 100%
:title: "[CS61C FA20] 第 32.6 讲 - Flynn 分类法、SIMD 指令：矩阵乘法示例"
:::

::::

我们该从哪里入手评估性能？回忆一下我们讨论过的[处理器性能铁律](#sec-iron-law)（iron law of processor performance）：要评估性能，必须先确定一个**程序基准测试（benchmark）**。在接下来几讲里，我们会针对同一个核心基准测试，逐项评估不同的优化手段；这个基准测试是今天许多工程、数据和图像处理任务的核心：**矩阵乘法（matrix multiplication）**。

:::{figure} images/matmul-ml.png
:label: fig-matmul-ml
:alt: "机器学习风格的矩阵乘法示意图：神经网络从输入到输出的各层依次排开，每一层都有输入权重，并且伴随矩阵-矩阵乘法或矩阵-向量乘法。"
:width: 80%

图中展示了一个机器学习应用。这里面有大量的矩阵-矩阵乘法和矩阵-向量乘法，例如多层神经网络的每一层里都有。矩阵乘法在其他领域的任务里同样是核心操作，例如图像滤波和降噪。
:::

## 矩阵乘法

矩阵乘法对矩阵 $A$、$B$、$C$ 定义为 $C = AB$。如果 $\mathbb{R}$ 表示全体实数构成的集合，那么这三个矩阵的维度分别是：$A \in \mathbb{R}^{n \times d}, B \in \mathbb{R}^{d \times m}, C \in \mathbb{R}^{n \times m}$。

要算出结果矩阵 $C$ 的每一个元素，我们取 $A$ 的一行与 $B$ 的一列做**点积（dot product）**。两个向量的**点积**，就是把两个向量逐元素相乘，再把所有乘积加起来。@fig-matmul-00 演示了怎么算出 $C$ 的第 0 行第 0 列元素 $C_{00}$：把（从 0 开始编号的）$A$ 的第 0 行和 $B$ 的第 0 列逐元素相乘，然后把结果全部加起来。

:::{figure} images/matmul-00.png
:label: fig-matmul-00
:alt: "由三个矩阵矩形组成的示意图，每个矩形由代表单个元素的小方块拼成。左边第一个矩形是一个宽矩阵 A，其中第 0 行被高亮标出。中间的矩形是一个高矩阵 B，其中第 0 列被高亮标出。右边结果矩阵是一个方阵，其中 (0,0) 元素被高亮，示意 A 的第 0 行与 B 的第 0 列的点积如何得到 C 的 (0,0) 元素。"
:width: 60%

取 $A$ 的第 $0$ 行与 $B$ 的第 $0$ 列做点积，就得到 $C_{00}$。
:::

同样地，要算 $C_{01}$，我们可以把 $A$ 的第 0 行和 $B$ 的第 1 列逐元素相乘再求和，如 @fig-matmul-ij 所示。

:::{figure} images/matmul-ij.png
:label: fig-matmul-ij
:alt: "计算结果矩阵中 Cij 的一般示意图：矩阵 A 的第 i 行与矩阵 B 的第 j 列做点积。图中同样用三个矩形表示，并高亮了一行、一列以及最终得到的那个元素，以此说明矩阵乘法的过程。"
:width: 60%

取 $A$ 的第 $i$ 行与 $B$ 的第 $j$ 列做点积，就得到 $C_{ij}$。
:::

```c
// 最基础的矩阵乘法
void dgemm(int N, double **A, double **B, double **C) {
  for (int i = 0; i < N; i++) {
    for (int j = 0; j < N; j++) {
        // 计算 C 的第 i 行、第 j 列
        double sum = 0;
        for (int k = 0; k < size; k++) {
        sum += A[i][k] * B[k][j];
        }
        C[i][j] = sum;
    }
  }
}
```

上面的代码假设矩阵以二维数组的形式存储，但这样会让我们的内存分析变复杂——尤其是涉及缓存（cache）的空间局部性（spatial locality）和存储层次（memory hierarchy）的时候。因此下面我们介绍行主序的实现，后面的基准测试任务就用它。

## DGEMM 代码基准

上面这个矩阵乘法任务通常称为 DGEMM，它是 **D**ouble-precision **GE**neral **M**atrix **M**ultiply（双精度通用矩阵乘法）的缩写。

下面的代码把矩阵 $A$、$B$、$C$ 分别表示为变量 `A`、`B`、`C`。进一步的假设是：

* 在堆（heap）上分配；
* 是**方阵**，维度为 $n \times n$；并且
* 元素存放在 `double` 数组里，按**行主序**排列。

(card-dgemm)=
:::{card}
DGEMM：双精度通用矩阵乘法
^^^

```{code} c
:linenos:
:label: code-dgemm
matrix_d_t *dgemm(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols != B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
    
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

@fig-dgemm 展示了 [DGEMM 代码](#code-dgemm)里计算 $C_{ij}$ 的最内层循环，其中取 $i = j = 0$。

:::{figure} images/dgemm.png
:label: fig-dgemm
:alt: "三个矩阵的示意图，展示 DGEMM 的嵌套循环结构以及 i、j、k 三个维度上的下标映射关系。矩阵 A 的第 0 行与矩阵 B 的第 0 列相乘，得到矩阵 C 的 (0,0) 元素。"
:width: 100%

对 $8 \times 8$ 的方阵 A 和 B 做 DGEMM。$C_{00}$ 由 A 的第 `i = 0` 行与 B 的第 `j = 0` 列做点积算出。
:::


### 矩阵维度

P&H 教材假设所有矩阵都是方阵，用一个 `N` 同时指定行数和列数。对矩阵乘法不太熟悉的人来说，把维度归并成这一个值虽然让代码更简单，却可能让人更难在脑子里想象矩阵乘法的样子。

为了课程演示的需要，我们假设 DGEMM 处理的是一个结构体（struct），它把行数、列数和矩阵数据存在一起，如下面的[辅助代码](#card-dgemm-helper)所示。所有矩阵都是指向**堆分配**结构体的**指针（pointer）**；它们由 `init_mat_d` 分配、由 `free_mat_d` 释放。

(card-dgemm-helper)=
:::{card}
DGEMM 辅助函数
^^^
```{code} c
:linenos:
typedef struct {
    int nrows; 
    int ncols;
  double* data;
} matrix_d_t;
            
matrix_d_t *init_mat_d(int nrows, int ncols);
matrix_d_t *load_mat_d(FILE* f);
void print_mat_d(matrix_d_t *mat);
void free_mat_d(matrix_d_t *mat);
```
:::

:::{table} `matrix_d_t` 结构体下矩阵乘法的各个维度。

| 矩阵 | C 声明 | 行数 | 列数 |
| :-- | :-- | :-- | :-- |
| $A$ | `matrix_d_t *A;` | `A->nrows` 或 $n$ | `A->ncols` 或 $d$ |
| $B$ | `matrix_d_t *B;` | `B->nrows` 或 $d$ | `B->ncols` 或 $m$|
| $C$ | `matrix_d_t *C;` | `C->nrows` 或 $n$ | `C->ncols` 或 $m$|
:::

往后我们都用这种写法，不过所有计时基准测试以及后面各个优化版本，都假设矩阵是方阵，即 $n = d = m$。我们还会进一步假设 $n$ 是**2 的幂**（至少是 4 的倍数）。我们会测试：

* $512 \times 512$
* $1024 \times 1024$
* $2048 \times 2048$
* 等等。

在实际工程中，矩阵维度是作为参数传进去的，这样就避开了 `struct`，把间接访问（indirection）压到最少。将来某个学期我们大概会回头重写这个基准测试，让性能测量更清晰。

### 行主序

假设矩阵 $A$、$B$、$C$ 存成 `A`、`B`、`C`。在代码里，这些矩阵就是“`double` 数组的数组”。按约定，这些数组以**行主序**存放矩阵元素。[^col-major]

[^col-major]: **行主序**的约定用在 C 和 Python（例如 NumPy）里，而**列主序（column-major order）**的约定也出现在其他语言（例如 FORTRAN）中。一种解释是：在 C 里 `A[i][j]` 几乎必然意味着行主序，因为它可以改写成 `(A[i])[j]`，其中 `A[i]` 是一整行。更多内容见 [Wikipedia](https://en.wikipedia.org/wiki/Row-_and_column-major_order)。

在 @fig-matmul-row-major 中，`A[i]` 的每个元素构成矩阵 $A$ 的第 $i$ 行；而且第 $i+1$ 行的第 0 个元素紧跟在第 $i$ 行的最后一个元素之后，如 @fig-matmul-row-major 所示。

:::{figure} images/matmul-row-major.png
:label: fig-matmul-row-major
:alt: "矩阵内存布局示意图，展示 A、B、C 三个矩阵在内存中按行主序存放的顺序。上方矩形是宽为 N、高为 8 的矩阵，元素标为 1 到 16。下方矩形展示该矩阵的 N×8 个元素在内存连续空间中依次铺开的样子。"

假设所有矩阵都按**行主序**存储。
:::

我们再回来看 [DGEMM 基准代码](#code-dgemm)的内层循环。在两个标签页之间切换，看看在假设所有矩阵都按行主序存储时，怎么算出 $C_{ij}$，也就是 $C$ 中第 `i` 行第 `j` 列的那个元素。

::::{tab-set}
:::{tab-item} 行主序

```{code} c
double sum = 0; 
for (int k = 0; k < A->ncols; k++) {
  sum += A->data[i*A->ncols+k]*B->data[k*B->ncols+j];
}
C->data[i*C->ncols+j] = sum;
```
:::

:::{tab-item} 二维
```{code} c
double sum = 0;
for (int k = 0; k < size; k++) {
sum += A[i][k] * B[k][j];
}
C[i][j] = sum;
```
:::
::::

:::{note} 显示解释
:class: dropdown

* $A$ 的第 `i` 行第 `k` 列：先求出第 `i` 行的地址 `A->data + i*A->ncols`，再往后挪 `k` 个元素，就得到本行第 `k` 个元素的地址。
* $B$ 的第 `k` 行第 `j` 列：先求出第 `k` 行的地址 `B->data + k*B->ncols`，再往后挪 `j` 个元素，就得到本行第 `j` 个元素的地址。
* $C$ 的第 `i` 行第 `j` 列：先求出第 `i` 行的地址 `C->data + i*C->ncols`，再往后挪 `j` 个元素，就得到本行第 `j` 个元素的地址。
:::
