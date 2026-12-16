---
title: "小结"
---

:::{warning} ⚠️⚠️⚠️ 在找 IEC 前缀？
像 MiB、GiB 这样的 IEC 前缀严格来说不属于 C 的内容，但这一讲里讲到了。它们放在侧边栏最下方：[IEC 前缀与十进制前缀](#sec-iec-prefixes)。
:::


## 总结$\dots$

* 泛型函数（generic function，简称泛型 generic）用 void * 指针在内存上操作。
  * 泛型在 C 标准库里随处可见！（`malloc`、……）
  * 泛型要求对内存有扎实的理解；摆弄任意字节（byte），就有越过数据边界的风险，比如把一个 int 的两半拼成“弗兰肯斯坦”怪物。

* 写泛型时：
  * 泛型指针不支持解引用（dereference）。
  * 改用按字节处理的函数（`memcpy`、`memmove`）。
  * 指针算术（pointer arithmetic）：先用（`char *`）强制转换成字节数组。

* 函数指针（function pointer）让 C 里能写高阶函数（higher-order function），比如 map、filter、排序等。

## 教材阅读

K&R 7.8.5, 8.7
