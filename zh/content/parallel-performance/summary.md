---
title: "小结"
---

## 总而言之$\dots$



## 教材阅读

P&H 1.7, 1.8, 2.11, 4.10, 4.11, 5.10, 6.1-6.3, 6.5, 6.7

## 补充参考

P&H 第二版里关于 `dgemm` 矩阵乘法的参考：

* 第 1.10 节：二维 Python 代码（没有配图，直接写在正文里）
* 图 2.43：最朴素的 C 代码
* 图 3.19：Intel 内建函数（intrinsic）、AVX512（实际上是图 3.22）
* 图 3.22：（并不存在，但被好几张图引用）
* 图 4.78：（并不存在，但被好几张图引用）
* 图 4.82：循环展开（loop unrolling），实际上是图 4.78
* 图 5.21：缓存分块（cache blocking）
* 图 5.48：缓存分块 + 循环展开
* 图 6.31：OpenMP

如果你对 numpy 感兴趣：
* [xgemm in clBLAS](https://github.com/clMathLibraries/clBLAS/blob/cf9113982fdfc994297d372785ce76eb80911af2/src/library/blas/xgemm.cc#L606)
* [group__GEMM in clBLAS](http://clmathlibraries.github.io/clBLAS/group__GEMM.html#ga15b5b2ba7a28915e41f63342c108949%E2%80%A6)
* [pyclBLAS](
https://github.com/jroose/pyclblas/blob/a6267bd518d4a59536b896b87be674ebcf428b3a/src/pyclblas.py#L4477)
* [NumPy matmul](https://github.com/numpy/numpy/blob/240732d6993bba2ef673f1d1995c4b2b4bef1b2e/numpy/core/src/umath/matmul.c.src#L113-L191)

## 练习
检验一下你的掌握情况！

### 概念复习

### 短练习
