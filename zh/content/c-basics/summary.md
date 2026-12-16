---
title: "小结"
---

## 总而言之$\dots$

* 选 C 是为了利用硬件的底层特性。
  * 下次我们会从指针和数组入手，把内存管理讲得详细得多。
* C 经过编译和链接，生成可执行文件。
  * 优点：速度
  * 缺点：编辑-编译循环慢
* C 看起来大体上像 Java，只是没有面向对象编程
  * 抽象数据类型通过结构体来定义；下次再讲
  * `bool`：`0` 和 `NULL` 是假，其他一切都是真。
  * 为了代码可移植，请使用 `intN_t` 和 `uintN_t`！
* 未初始化的变量里装的是**垃圾值**。
  * “玻尔 bug（Bohrbug）”（可重复）与“海森堡 bug（Heisenbug）”（随机）

## 教材阅读

K&R 第 1-5 章

## 其他参考资料

* [C 参考幻灯片](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/garcia_c_reference_slides.pdf)
* [Brian Harvey 的 C 入门](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/HarveyNotesC1-3.pdf)

## 练习
检验一下你掌握的情况！

### 概念复习

:::{exercise}
:label: c-basics-01
1. **对/错**：在编译型语言中，编译时间通常相当快，但运行时间明显比解释型语言慢。
:::

:::{solution} c-basics-01
:label: c-basics-01-sol
:class: dropdown

**错。** 编译时间合理，运行期性能极佳。它会针对给定的处理器类型和操作系统进行优化。

<!--See: [Lecture 3 Slide 18](https://docs.google.com/presentation/d/1Wx65MzIzJa-dJvrE2IwTm7EGNP0DmiXi1haFtBj69No/edit?slide=id.g32e1ad37bb7_0_314#slide=id.g32e1ad37bb7_0_314)-->
:::
