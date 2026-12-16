---
title: "OpenMP 示例"
---

## 例 1：数组

:::{card}
OpenMP C 程序：`for.c`
^^^

```{code} c
:linenos:
#include <stdio.h>
#include <omp.h>
int main() {
  omp_set_num_threads(4);
  int a[] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};
  const int N = sizeof(a)/sizeof(int);

  #pragma omp parallel for
  for (int i = 0; i < N; i++) {
    printf("thread %d, i = %2d\n", omp_get_thread_num(), i);
    a[i] = a[i] + 10 * omp_get_thread_num();
  }

  for (int i = 0; i < N; i++) {
    printf("%02d ", a[i]);
  }
  printf("\n");
  return 0;
}
```

:::

输出：

```{code} bash
$ gcc -fopenmp -o for for.c
$ ./for
thread 0, i =  0
thread 1, i =  3
thread 2, i =  6
thread 3, i =  8
thread 0, i =  1
thread 1, i =  4
thread 2, i =  7
thread 3, i =  9
thread 0, i =  2
thread 1, i =  5
00 01 02 13 14 15 26 27 38 39 
```

## 例 2：计算 $\pi$

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/bqdaOK9mHeU
:width: 100%
:title: "[CS61C FA20] 第 34.3 讲 - 线程级并行 II：计算 Pi"
:::

::::

我们可以用数值积分来计算 $\pi$[^compute-pi]：

$$\pi = \int_0^1 \frac{4.0}{1+x^2} dx$$

[^compute-pi]: 复习一下微积分（例如 [wikipedia](https://en.wikipedia.org/wiki/Pi)），或者相信我。简述如下：单位圆满足笛卡尔坐标方程 $x^2 + y^2 = 1$。圆上半部分的弧长是 $\pi = \int_{-1}^1 \frac{dx}{\sqrt{1 - x^2}}$。用微积分法则就能得到 $\pi = \int_0^1 \frac{4}{1+x^2} dx$。

我们可以用黎曼和（Riemann's sum），把这个积分近似成 $N$ 个矩形之和：

$$\pi \approx \sum_{i=0}^N F(x_i) \Delta x,$$

其中第 $i$ 个矩形的宽度是 $\Delta x$，高度是 $F(x_i) = \frac{4}{1+x^2}$，取在区间 $i$ 的中点处。

::::{figure}
:label: fig-openmp-pi
:alt: "本节讨论的用数值积分估算 pi 的嵌入幻灯片及相应的 OpenMP 并行循环结构示意图。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vQj4u8ExC2O8m288BGtkBQzM8SE0bj8TQDCTo9a06ZGIZ-fFBP2y4CDS9Ih_3U0hw/pubembed?start=false&loop=false
:width: 100%
:title: "本节代码对应的幻灯片。访问 [原始 Google Slides](https://docs.google.com/presentation/d/1XyhToa61fNXXBWOOerjT5AgiJs_-iLQI/edit?usp=sharing&ouid=113745915748997113650&rtpof=true&sd=true)"
:::

下面代码的幻灯片版本，还多了一些示意图。
::::


:::::{tab-set}
::::{tab-item} 串行计算 Pi
```{code} c
#include <stdio.h>

int main(void) {
  const long num_steps = 10;
  double step = 1.0/((double) num_steps);
  double sum = 0.0;
  for (int i = 0; i < num_steps; i++) {
    double x = (i + 0.5) * step;
    sum += 4.0 * step/(1.0 + x*x);
  }
  printf("pi = %6.12f\n", sum);

  return 0;
}
```

输出：

```{code} bash
pi = 3.142425985001
```

看起来像 $\pi$，但精度不太够。我们把 `num_steps` 调大，并且并行化。
::::
:::{tab-item} 并行化 1
```{code} c
#include <stdio.h>
#include <omp.h>

int main(void) {
  const long num_steps = 10;
  double step = 1.0/((double) num_steps);
  double sum = 0.0;
  #pragma omp parallel for
  for (int i = 0; i < num_steps; i++) {
    double x = (i + 0.5) * step;
    sum += 4.0 * step/(1.0 + x*x);
  }
  printf("pi = %6.12f\n", sum);

  return 0;
}
```

问题：每个线程都需要访问共享变量 `sum`。但多个线程同时更新 `sum`，会造成[数据竞争（data race）](#sec-data-race-overall)！
:::

:::{tab-item} 并行化 2
先算出一个 `sum` 数组，按黎曼和的各个分量分块存放。然后把这个 `sum` 数组的元素加起来。

```{code} c
#include <stdio.h>
#include <omp.h>

int main(void) {
  const int NUM_THREADS = 4;
  omp_set_num_threads(NUM_THREADS);

  double sum[NUM_THREADS];
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    sum[tid] = 0;
  }

  const long num_steps = 10;
  double step = 1.0/((double) num_steps);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    for (int i = tid; i < num_steps; i+= NUM_THREADS) {
      double x = (i + 0.5) * step;
      sum[tid] += 4.0 * step/(1.0 + x*x);
      printf("i = %3d, tid = %3d\n", i, tid);
    }
  }

  double pi = 0;
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    pi += sum[tid];
  }
  printf("pi = %6.12f\n", pi);

  return 0;
}
```

输出：

```{code} bash
$ ./pi
i =  1,  tid =  1
i =  0,  tid =  0
i =  2,  tid =  2
i =  3,  tid =  3
i =  5,  tid =  1
i =  4,  tid =  0
i =  6,  tid =  2
i =  7,  tid =  3
i =  9,  tid =  1
i =  8,  tid =  0
pi = 3.142425985001
```
:::

:::{tab-item} 并行化 3：扩大规模

扩大规模：`num_steps` = 10{sup}`6`

```{code} c
#include <stdio.h>
#include <omp.h>

int main(void) {
  const int NUM_THREADS = 4;
  omp_set_num_threads(NUM_THREADS);

  double sum[NUM_THREADS];
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    sum[tid] = 0;
  }

  const long num_steps = 1000000;
  double step = 1.0/((double) num_steps);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    for (int i = tid; i < num_steps; i+= NUM_THREADS) {
      double x = (i + 0.5) * step;
      sum[tid] += 4.0 * step/(1.0 + x*x);
      // printf("i = %3d, tid = %3d\n", i, tid);
    }
  }

  double pi = 0;
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    pi += sum[tid];
  }
  printf("pi = %6.12f\n", pi);

  return 0;
}
```

输出：

```{code} bash
$ ./pi
pi = 3.141592653590
```

验证一下有几位数字是对的！
:::
:::::
<!-- tab-set -->

这个例子改编自 SC08 的 OpenMP “Hands On Tutorial”。[^openmp-sc08] 查看原始[幻灯片 PDF](https://www.openmp.org/wp-content/uploads/omp-hands-on-SC08.pdf)。
[^openmp-sc08]: Tim Mattson 与 Larry Meadows，SC08 OpenMP “Hands On Tutorial”，2008 年。[在 OpenMP 网站上访问](https://www.openmp.org/uncategorized/sc08-openmp-hands-on-tutorial-available/)

(sec-openmp-for-ex)=
## 例 3：进一步讨论 `for` 指令

本节展开讲[前面一节](#sec-openmp-for)里介绍过的 OpenMP `for` 指令。看下面这个程序，它用一个循环给堆上分配的一个超大数组逐个赋值：

```{code} c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  for (int i = 0; i < LENGTH; i++) {
      arr[i] = ...;
  }
}
```

在下面的卡片之间切换，比较这个程序的不同并行化写法。假设这台机器上的 `OMP_NUM_THREADS` 是 12。

:::::{tab-set}
::::{tab-item} 代码 1
:sync: tab-openmp-for-1
```{code} c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    for(int i = 0; i < LENGTH; i++) {
      arr[i] = ...;
    }
  }
}
```
::::

::::{tab-item} 代码 2
:sync: tab-openmp-for-2
```{code} c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    int num_threads = omp_get_num_threads();
    for(int i = tid; i < LENGTH; i+= num_threads) {
      arr[i] = ...;
    }
  }
}
```
::::

::::{tab-item} 代码 3
:sync: tab-openmp-for-3
```{code} c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    int num_threads = omp_get_num_threads();
    int thread_start = tid * LENGTH / num_threads;
    int thread_end = (tid+1)*LENGTH / num_threads;
    for(int i = thread_start; i < thread_end; i++) {
      arr[i] = ...;
    }
  }
}
```
::::

::::{tab-item} 代码 4
:sync: tab-openmp-for-4
```{code} c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    #pragma omp for
    for(int i = 0; i < LENGTH; i++) {
      arr[i] = ...;
    }
  }
}
```
::::

::::{tab-item} 代码 5
:sync: tab-openmp-for-5
```{code} c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel for
  for(int i = 0; i < LENGTH; i++) {
    arr[i] = ...;
  }
}
```
::::
:::::
<!-- tab-set-->

<!-- GOT TO HERE

make two different tab sets, which are synced-->

:::::{tab-set}
::::{tab-item} 解说 1
:sync: tab-openmp-for-1
重复做同样的工作。这个 for 循环被重复了 12 次，所以每个数组元素被赋值 12 次。
::::

::::{tab-item} 解说 2
:sync: tab-openmp-for-2
在多个线程之间“交错”访问数组。如果有 12 个 OpenMP 线程，那么线程 0 访问元素 0、12、24 等；线程 1 访问元素 1、13、25 等。这是一种可能浪费带宽的访存模式。
::::

::::{tab-item} 解说 3
:sync: tab-openmp-for-3
按线程把数组“分块”。如果有 12 个 OpenMP 线程，那么线程 0 访问元素 0 到 `LENGTH/12 - 1`；线程 1 访问元素 `LENGTH/12` 到元素 `2*LENGTH/12`，依此类推。与代码 4 和代码 5 相同。
::::

::::{tab-item} 解说 4
:sync: tab-openmp-for-4

与代码 3 和代码 5 相同。这里 `#pragma omp for` 指令指定了循环的工作共享，再由 OpenMP 来规划分配。
::::


::::{tab-item} 解说 5
:sync: tab-openmp-for-5

与代码 3 和代码 4 相同。和代码 4 一样，循环的工作共享由 OpenMP 来规划分配，只是由于用了合并指令 `#pragma omp parallel for`，代码可读性更好。
::::

:::::
<!-- tab-set-->
