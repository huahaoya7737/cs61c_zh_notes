---
title: "引言"
---

:::{warning} ⚠️⚠️⚠️ 在找 IEC 前缀？
像 MiB、GiB 这样的 IEC 前缀严格来说不属于 C 的内容，但这一讲里讲到了。它们放在侧边栏最下方：[IEC 前缀与十进制前缀](#sec-iec-prefixes)。
:::

(sec-generics)=
## 学习目标

* 找出堆（heap）内存管理里用到的泛型函数。
* 理解为什么泛型能支撑 C 里的通用代码。

本章我们再来练两个与指针有关的概念，借此磨练 C 的内存操作本领。

正如[前面一章](#sec-pointers)提到的，通常指针只能指向一种类型。声明 `int *p;` 等于告诉我们 `p` 应该指向一个 `int` 值，同时也决定了 `p` 在指针算术（pointer arithmetic，每次调整多少字节的步长）和解引用（dereference，一次读多少字节）这类运算符下怎么工作。

本节我们讨论 `void *` 指针，它是一种能指向任何东西的**泛型指针（generic pointer）**。泛型通过减少**代码重复（code duplication）**来支撑通用代码。整个 C 语言里到处都在用泛型：给任意类型的数组排序、在任意类型的数组里查找、释放装着任意类型数据的内存，等等。

针对每一种这样的用途只定义一个函数，我们就能在多种变量类型上调用它。这样要改进什么，只需改一处，而不是改好几处几乎一样的地方。也正因为如此，我们必须更深入地理解内存，好让自己在写泛型时不引入 bug。

我们对泛型有两个目标：

1. 泛型应该不管参数类型是什么都能工作。
1. 泛型应该靠访问内存块来工作，不管这些块里存的是什么数据类型。

第一条不言自明；第二条等[后面](#sec-generic-swap)就清楚了。

## 标准 C 库里的泛型函数

虽然我们说过要少用泛型以免惹出程序 bug，可你其实早就碰过第一批泛型了！看一下 `stdlib.h` 里那几个堆内存管理函数：

* `void *malloc(size_t n)`
* `void free(void *ptr)`
* `void *realloc(void *ptr, size_t size)`

这些函数就是**泛型函数（generic function）**（简称**泛型（generic）**[^java]），因为它们对被分配或被释放的内存是什么类型不做任何假设。正如[前面一节](#sec-heap)所说，我们把 `malloc` 和 `realloc` 的返回值强制转换成合适的指针类型，再放进局部的、有类型的指针变量里使用。

[^java]: Java 也支持泛型，用途之一就是支持创建能装下任意引用类型的数据结构，例如  `DataStructure<T>`

(sec-swap-motivation)=
## 动机：`swap_int`、`swap_short`、`swap_string`

### `swap_int`

假设我们写一个交换整数的函数 `swap_int`：

(code-swap-int)=
```{code} c
:linenos:
void swap_int(int *ptr1, int *ptr2) {
  int temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

因为 C 是按值传递（pass-by-value）的，要交换在另一个函数作用域里声明的整数，就得把参数以指针的形式传进去。例如，我们可以这样调用 `swap_int`：

(code-swap-int-main)=
```{code} c
int x = 2;
int y = 5;
swap_int(&x, &y);
```

下面的幻灯片走一遍一个小例子，它假设一开始 `x` 在地址 `0x100` 处存着 `2`，`y` 在地址 `0x104` 处存着 `5`。`swap_int` 调用之后，`x` 和 `y` 还在原来的地址上，但值已经互换，分别变成 `5` 和 `2`。

:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vSPi9zeMb9_6MHbefYmj3qLUG360ZXXl6jFvy4nCSf5dhSJN7BmIVoT5x2LWBnNAUktlzvhtYoNuZ2G/pubembed?start=false&loop=false
:width: 100%
:title: "动画，逐条演示本节中引出 swap_int、swap_short 和 swap_string 的文字。访问[原始 Google Slides](https://docs.google.com/presentation/d/1pjgFhJh-Rx3CapS7gbUSkjjqCC3OrL9k7MMT14lau8o/edit?usp=sharing)"
:::

点击下面展开动画的讲解。

:::{note} 讲解
:class: dropdown

`swap_int` 函数借助指针解引用和自己本地的 `temp` 变量，把内存里对应的值更新正确。

* 函数调用：局部变量 `x` 和 `y` 的_地址_分别作为 `ptr1` 和 `ptr2` 传给 `swap_int` 调用。`ptr1` 存着地址 `0x100`，`ptr2` 存着地址 `0x104`。
* [第 2 行](#code-swap-int)：局部变量 `temp` 复制了 `ptr1` 处的值，也就是 `2`（当前存在地址 `0x100`）。
* [第 3 行](#code-swap-int)：把 `ptr1` 处的值设为 `ptr2` 处值的副本。右边的 `*ptr2` 解引用 `ptr2`，求值为 `5`（因为地址 `0x104` 处那些字节合起来就是一个 `int`）。左边的 `*ptr1` 表示目标位置——地址 `0x100` 处的整数字节。
* [第 4 行](#code-swap-int)：把 `ptr2` 处的值设为 `temp` 的副本。右边求值为一个 `int`，即值 `2`。左边的 `*ptr2` 表示要存这些字节的目标位置——地址 `0x104` 处。
:::

### `swap_short`

接下来我们写一个交换 short 的函数 `swap_short`（short 是整数类型，不是“短裤”那个意思）：

(code-swap-short)=
```{code} c
:linenos:
void swap_short(short *ptr1, short *ptr2) {
  short temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

除了 `ptr1`、`ptr2` 和 `temp` 的类型声明不同，逻辑还是一样的。

### `swap_string`

`swap_string` 的逻辑也还是一样，它“交换字符串”。

(code-swap-string)=
```{code} c
:linenos:
void swap_string(char **ptr1, char **ptr2) {
  char *temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

这个函数不是去复制一个个 `char` 字节，而是交换两个 `char *` 变量的地址（也就是指向 C 字符串的指针）。我们可以用下面的代码调用 `swap_string`。

(code-swap-string-main)=
```{code} c
char *s1 = "CS";
char *s2 = "61C";
swap_string(&s1, &s2);
```

@fig-swap-string-before 画的是调用 `swap_string` 刚开始时内存的一个小例子；@fig-swap-string-after 画的是调用即将返回之前的内存。

:::{figure} images/swap-string-before.png
:label: fig-swap-string-before
:width: 60%
:alt: "swap_string 的初始状态：ptr1 和 ptr2 分别指向变量 s1 和 s2，其中 s1 存着字符串 CS 的地址 0x0FACE0，s2 存着字符串 61C 的地址 0x0ABBA0，两者都以空字符结尾。"

`swap_string` 被调用。
:::

:::{figure} images/swap-string-after.png
:label: fig-swap-string-after
:width: 60%
:alt: "返回之前 swap_string 的最终状态：s1 现在存着 0x0ABBA0，指向字符串 61C，而 s2 存着 0x0FACE0，指向字符串 CS；内存里的字符串数据没有改变。"

`swap_string` 调用即将返回。
:::

点击下面展开 @fig-swap-string-before 和 @fig-swap-string-after 的讲解。

:::{note} 讲解
:class: dropdown

@fig-swap-string-before：

* [函数调用](#code-swap-string-main)：变量 `s1` 和 `s2` 的_地址_分别作为 `ptr1` 和 `ptr2` 传给 `swap_string` 调用。这两个变量的类型是 `char *`，所以指向它们的指针类型是 `char **`。`ptr1` 存着地址 `0x7F...F0`；`ptr2` 存着地址 `0x7F...F4`。
* `s1` 是一个指针，指向位于 `0x0FACE0` 的字符串。`s1` 在地址 `0x7F...F0` 处存着值 `0x0FACE0`。
* `s2` 是一个指针，指向位于 `0x0ABBA0` 的字符串。`s2` 在地址 `0x7F...F4` 处存着值 `0x0ABBA0`。

@fig-swap-string-after：

* [第 2 行](#code-swap-string)：局部变量 `temp` 复制了 `ptr1` 处的值，也就是 `0x0FACE0`。
* [第 3 行](#code-swap-string)：把 `ptr1` 处的值设为 `ptr2` 处值的副本。右边的 `*ptr2` 解引用 `ptr2`，求值为 `0x0ABBA0`（因为那就是地址 `0x7F...F4` 处的字节）。左边的 `*ptr1` 表示目标位置——地址 `0x7F...F0` 处的字节。
* [第 4 行](#code-swap-string)：把 `ptr2` 处的值设为 `temp` 的副本。右边求值为值 `0x0FACE0`。左边的 `*ptr2` 表示要存这些字节的目标位置——地址 `0x7F...F4` 处。

:::

### 能不能写一个泛型交换？

这三个函数说明：从高层看，交换同一数据类型的两个值，逻辑都是一样的。我们想写一个能完成**泛型交换（generic swap）**的函数。继续往下读！
