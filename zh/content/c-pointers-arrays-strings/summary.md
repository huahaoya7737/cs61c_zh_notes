---
title: "小结"
---

## 结语$\dots$

* C 的指针和数组**基本上是一回事**（pretty much the same）[^huge-caveat]，只是在函数调用时不一样。
* C 知道怎么**给指针加一**。
* C 是一门高效的语言，但**保护很少**：
  * 数组边界**不检查**
  * 变量**不会自动初始化**
* 用句柄（handle）来改变指针。
* 字符串是带空终止符（null terminator）的字符数组。长度是字符的个数，但内存需要多留 1 个字节放 \0。
* **当心**：高效的代价是程序员要操更多心。“C 给了你一大堆额外的绳子，别拿它把自己吊死！”

[^huge-caveat]: 数组和指针最大的差别在于它们在内存中的位置；这个差别引出了你在本章看到的许多细节。想了解一个能帮你理解这个区别的内存布局总体框架，请见[下一章](#sec-mem-layout)。

## 教材阅读

K&R：第 5-6 章

## 补充参考

* 荣休教授 Brian Harvey 的 [C 语言笔记](https://inst.eecs.berkeley.edu/~cs61c/resources/HarveyNotesC1-3.pdf)

## 练习
检查一下你掌握了没有！

### 概念复习

:::{exercise}
:label: c-ptrs-01
1. **判断正误**：声明字符数组的正确写法是 `char[] array`。
:::

:::{solution} c-ptrs-01
:label: c-ptrs-01-sol
:class: dropdown

**错误。** 正确的写法是 `char array[]`。

<!--参见：[第 4 讲 幻灯片 20](https://docs.google.com/presentation/d/1qSZZ1_rcPgtix08uJtxgkueccjWzwiCRrr4fhsGueJw/edit?slide=id.g32c0b5df322_0_692#slide=id.g32c0b5df322_0_692)-->
:::

:::{exercise}
:label: c-ptrs-02
2. **判断正误**：C 是一门按值传递（pass-by-value）的语言。
:::

:::{solution} c-ptrs-02
:label: c-ptrs-02-sol
:class: dropdown

**正确。** 如果你想传任何东西的引用，就应该用指针。

<!--参见：[第 4 讲 幻灯片 5](https://docs.google.com/presentation/d/1qSZZ1_rcPgtix08uJtxgkueccjWzwiCRrr4fhsGueJw/edit?slide=id.g32af6a99fd0_0_10#slide=id.g32af6a99fd0_0_10)-->
:::

:::{exercise}
:label: c-ptrs-03
3. 什么是指针？它和数组变量有什么共同点？
:::

:::{solution} c-ptrs-03
:label: c-ptrs-03-sol
:class: dropdown

就像我们爱说的：“一切只不过是位。”指针就是一串位，被解释成一个内存地址。数组则表现得像指向为该数组分配的那块内存中第一个元素的指针。不过，数组名不是变量；也就是说，`&arr` 就是 `arr`，而 `&ptr` 不等于 `ptr`，除非发生了什么魔法（那是什么意思呢？）。

<!--参见：[第 4 讲 幻灯片 5](https://docs.google.com/presentation/d/1qSZZ1_rcPgtix08uJtxgkueccjWzwiCRrr4fhsGueJw/edit?slide=id.g32af6a99fd0_0_10#slide=id.g32af6a99fd0_0_10)-->
:::

:::{exercise}
:label: c-ptrs-04
4. 如果你试图对一个不是指针的变量做解引用，会发生什么？如果对一个不是指针的变量调用 free 呢？
:::

:::{solution} c-ptrs-04
:label: c-ptrs-04-sol
:class: dropdown

它会把那个变量底层的位当作指针，并试图访问那里的数据。C 几乎允许你做任何你想做的事，不过如果你试图访问一个“非法”的内存地址，它会段错误（segfault），原因我们会在课程后面学到。这也是 C 不被认为“内存安全”（memory safe）的原因：不小心的话，你会打中自己的脚。如果你 free 一个已经被 free 过的变量，或者 free 一个不是由 malloc/calloc/realloc 得到的变量，那就要出坏事了。这种行为是未定义的，会终止执行，结果是报一个“invalid free”错误。

<!--参见：[第 4 讲 幻灯片 18](https://docs.google.com/presentation/d/1qSZZ1_rcPgtix08uJtxgkueccjWzwiCRrr4fhsGueJw/edit?slide=id.g32a3dfb97c2_1_32#slide=id.g32a3dfb97c2_1_32)-->
:::
