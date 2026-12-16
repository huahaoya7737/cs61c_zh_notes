---
title: "数组"
---

(sec-array)=
## 学习目标

* 声明并初始化 C 数组（array）。
* 理解 C 数组应当被看作连续的内存块，而不是指针（pointer）。数组名和数组中第一个元素的位置是同一回事。
* 把数组下标访问翻译成指针算术（pointer arithmetic），后面再加一次解引用（dereference）操作。
* 当数组用作函数定义中的形参（formal parameter）或函数调用的实参（argument）时，会退化成指针。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/hJNoW4hlZDg
:width: 100%
:enumerated: false
:title: "第 04.3 讲 - C 语言入门：指针、数组、字符串：数组"
:::
::::


::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/J6mhHw7UTPM
:width: 100%
:enumerated: false
:title: "第 05.1 讲 - C 内存管理：动态内存分配"
:::
从 9:36 开始：数组不是指针的例子
::::

我们继续通过 C 数组来研究内存。表面上，C 数组看来和你从 Java 里熟悉的东西相当类似。本节我们会看到，C 里的数组**既不是变量，也不是指针**。在 C 语句里使用时，数组名常常表现得像指针变量名，原因我们很快就会说明。

:::{hint} 一句 K&R 的老话
数组名不是一个变量。
:::

:::{hint} 一句我们的老话
C 数组其实只是内存中一大块带某些属性的、连续的东西。
:::


要**声明**一个有两个元素的数组而不初始化它的值，可以用下面这条语句。这条语句声明了一块内存，足以容纳两个相邻的 `int`。它不初始化任何值，所以我们可以认定元素里装的是垃圾值（garbage）：

```c
int arr_uninitialized[2];
```

要**初始化并声明**一个有两个元素的数组，依次存放 795 和 635：

```c
int arr2[] = {795, 635};
```

或者等价地写成

```c
int arr2[2] = {795, 635};
```

**方括号下标访问**是访问数组元素的一种方式。和许多语言一样，C 规定数组从 0 开始编号：

```c
arr2[0]; // 795
```

(sec-array-indexing)=
## 数组下标访问用的是指针算术

还有别的办法访问数组元素吗？有的，否则我们前面也不会说得那么含糊。

C 数组的方括号下标访问就是我们所说的“语法糖”（syntactic sugar）——意思是，它存在是为了让人读起来方便，而 C 编译器会把它翻译成两个操作：[指针算术](#sec-pointer-arithmetic)后面跟一次**解引用**：

表达式 `arr[i]`**等价于**表达式 `*(arr+i)`。后者把数组名 `arr` 当作指针，先把它加上去，再解引用。

### 例子

假设 @code-array-indexing 编译后产生了 @fig-array-indexing 中的内存布局。`q` 是一个指向 32 位无符号整数的指针，而 `arr` 是一个数组，即一块 24 字节的、连续的 32 位无符号整数。

(code-array-indexing)=
```{code} c
:linenos:
#include <stdio.h>
#include <stdint.h>

int main () {
  uint32_t arr[] = {50, 60, 70}; // 32 位无符号数组
  uint32_t *q = arr;

  printf("    *q: %d is %d\n", *q, q[0]);
  printf("*(q+1): %d is %d\n", *(q+1), q[1]);
  printf("*(q-1): %d is %d\n", *(q-1), q[-1]);
}
```

:::{figure} images/array-indexing.png
:label: fig-array-indexing
:width: 80%
:alt: "指针 q 与数组 arr 的内存布局，其中 arr 在 0x100、0x104、0x108 这三个相邻的字里依次存放 50、60、70。指针 q 存放 0x100，所以 q[0] 和 *q 读出 50，q[1] 和 *(q+1) 读出 60，而 q[-1] 指的是它前面那个未知的字。"

@code-array-indexing 的内存布局。
:::

因为方括号下标访问就是指针算术加解引用的语法糖：

* 第 7 行：指针 `q` 指向地址 `0x100` 处的无符号 32 位整数，也就是 `50`。打印出 `    *q: 50 is 50`。
* 第 8 行：把 `q` 加上一，就指向**下一个** 32 位无符号整数。如果 `q` 指向地址 `0x100` 处的无符号 32 位整数，那么 `q` 加一就指向地址 `0x104` 处的*下一个 32 位无符号整数*，也就是 `60`。打印出 `*(q+1): 60 is 60`。
* 第 9 行：因为方括号下标访问是语法糖，*下标为负并不会产生任何错误*。把 `q` 减一，反而会指向地址 `0xFC` 处的**前一个** 32 位无符号整数，那是个未知的值。这一行大概会打印出垃圾值，例如 `*(q-1): 32490 is 32490`。

## 数组不是指针

K&R 中写道：

> 数组名[（比如 `a`）]和指针[（比如 `pa`）]之间有一个差别必须记住。指针是一个变量，所以 `pa=a` 和 `pa++` 都是合法的。但数组名不是变量；像 `a=pa` 和 `a++` 这样的构造是非法的。

K&R 中还写道：

> 数组的名字，就是其初始元素所在位置的同义词。

因此，指针和数组在配合取地址运算符 `&` 使用时，行为并不相同。看 @code-array-addressing：[^fstring]

[^fstring]: `%d`：有符号十进制，`%x`：十六进制。[Wikipedia](https://en.wikipedia.org/wiki/Printf)

(code-array-addressing)=
```{code}c
:linenos:

int *p, *q, x;
int a[4];
p = &x;
q = a + 1;

*p = 1;
printf("*p:%d, p:%x, &p:%x\n", *p, p, &p);

*q = 2;
printf("*q:%d, q:%x, &q:%x\n", *q, q, &q);

*a = 3;
printf("*a:%d, a:%x, &a:%x\n", *a, a, &a);

```

在 @fig-array-addressing 的内存布局下，输出是：

```
*p:1, p:108, &p:100
*q:2, q:110, &q:104
*a:3, a:10c, &a:10c
```

:::{figure} images/array-addressing.png
:label: fig-array-addressing
:width: 80%
:alt: "指针 p、q，标量 x 和数组 a 的内存布局，展示了 printf 例子里用到的各个地址。它说明 p 和 q 是各自占着地址的指针变量，而 a 命名了一块连续的内存：它的第一个元素在 0x10c 处被置为 3，第二个元素在 0x110 处被置为 2。"

@code-array-addressing 的内存布局。
:::

数组 `a` 的地址就是数组本身的地址，也就是那一大块连续的 `int` 内存块的地址！

:::{note} 展开解释
:class: dropdown

* 我们在[前面一节](#foot-multiple-declarations)讨论过多变量声明。

[^multiple-declarations]: 你可能会注意到，第 8 行通过把 `*` 分别紧贴在 `ptr1` 和 `ptr2` 前面，声明了两个指针。我们没讨论过，不过单独声明 `coord_t* ptr1;` 也是合法的。大多数现代 C 程序员会尽量避免在一行里声明多个变量。但你在遗留的 C 程序里经常能看到这种写法。更多内容可以看 [Reddit](https://www.reddit.com/r/cpp/comments/vm8bwm/how_do_you_declare_pointer_variables/)。

* 第 3 行：`int` 指针 `p` 被初始化为 `int` 变量 `x` 的地址。
  * 第 6 行：取出 `p` 指向的值；把它设为 1。
  * `*p` 对 `p` 解引用，得到地址 `0x108` 处的值，也就是 `1`。
  * `p` 是一个指针变量；`p` 的值是一个地址，即 `0x108`。
  * `&p` 是变量 `p` 的地址，即 `0x100`。
* 第 4 行：`int` 指针 `q` 被初始化为 `a + 1` 的结果，这就是**指针算术**！在这个表达式里，数组名 `a` 是 `a` 中第一个元素的地址；加一得到的是 `a` 中**第二个**元素的地址，即 `0x110`。
  * 第 9 行：取出 `q` 指向的值；把它设为 2。
  * `*q` 对 `q` 解引用，得到地址 `0x110` 处的值，也就是 `2`。
  * `q` 是一个指针变量；`q` 的值是一个地址，即 `0x110`。
  * `&q` 是变量 `q` 的地址，即 `0x104`。
* 第 2 行：数组 `a` 是一块装 4 个 `int` 的内存块。数组从地址 `0x10c` 开始，这同时也是它第一个元素的地址。
  * 第 12 行：数组名 `a` 是 `a` 中第一个元素的地址；语句 `*a = 3;` 取出这个值，并把它设为 3。
  * `*a` 是**指针算术加一次解引用**。数组名 `a` 是 `a` 中第一个元素的地址；解引用就得到了元素本身，也就是 `3`。
  * `a` 按定义就是 `a` 中第一个元素的地址，即 `0x10c`。
  * `&a` **取的是数组 `a` 的地址**，即 `0x10c`。[^address-of-sizeof]

  [^address-of-sizeof]: 我们为怎么解释 `&a` 和 `sizeof(a)` 想了很久（这过程包括坐在一间黑暗的屋子里放很大声的音乐）。这两个操作大概都归结为 C 的合理设计。毕竟总得有**某种**办法来指代一个数组的地址和大小。这两个表达式没有报错，很可能就是“把数组名等同于第一个元素的地址”这条规则的唯一例外。如果读者你有更好的解释，我们很乐意采用。提交一个 pull request 吧！
:::

(sec-array-decay)=
## 数组名在函数中会“退化”

和函数一起使用时，数组会以两种方式**退化**（decay）成指针。下面用 @code-decay 举例。

(code-decay)=
```{code}c
:linenos:
int bar(int arr[], size_t nelems){
   … arr[…] … 
}
int main(void) {
    int a[5], b[10];
    … 
    bar(a, 5);
    …
}
```

**1. 用作函数定义中的形参时。** 在 @code-decay 的第 2 行，定义 `int arr[]` 是定义 `int *arr` 的语法糖。我们建议尽可能用后者，以免混淆。

**2. 作为实参传进函数调用时。** 在 @code-decay 的第 7 行，实参 `a` 是一个数组，但在函数被调用时会退化成指针。这个退化实际上是把 `a` 的地址作为 `bar` 的第一个实参传了进去。

:::{warning} 一定要传入数组长度

被调用的函数永远不知道作为实参传进来的数组有多长。事实上，它甚至不知道自己的指针形参原本是个退化成指针的数组。
光有一个指针不足以推出数组的长度，所以如果你需要跟踪数组长度，就必须另外用一个变量或形参（见 @code-decay 的第 1 行）。
:::

(sec-array-sizeof)=
## 数组与 `sizeof`

我们已经讨论过很多次 `sizeof`。对数组来说，这个编译期运算符会求值为数组的大小，单位是字节。[^address-of-sizeof] 这一观察决定了 @code-array-sizeof 的行为：

(code-array-sizeof)=
```{code} c
:linenos:
void mystery(short arr[], int len) {
    printf("%d ", len);
    printf("%d\n", sizeof(arr));
}

int main() {
    short nums[] = {1, 2, 3, 99, 100};
    printf("%d ", sizeof(nums));
    mystery(nums, sizeof(nums)/sizeof(short));
    return 0;
}
```

:::{tip} “快速”检查
假设是 64 位体系结构，其中 `short` 是 16 位。运行 @code-array-sizeof 时会打印出什么？
:::

:::{note} 展开答案
:class: dropdown

打印输出：`10 5 8`

* 第 10 行里，`sizeof(nums)` 处在数组声明所在的作用域中。求值为五个 `short` 的总大小，即 10。
* 第 4 行里，`len` 的值是 `main` 中 `sizeof(nums)/sizeof(short)` 的求值结果，即 10/2 = 5。
* 第 8 行里，`arr` 是一个函数形参。形参声明 `short arr[]` 是 `short *arr` 的语法糖，所以 `arr` 是一个*指针*。指针的大小是 64 位，所以 `sizeof(arr)` 是 8。

:::

实践中，C 程序员常用 `sizeof(nums)/sizeof(short)` 来数数组 `nums` 里的**元素个数**。注意 `nums` 必须在同一个作用域里声明，否则它就会退化成指针。

## 数组是原始构造！几点提醒

希望这一节已经让你相信，数组是相对原始的构造：

* 数组声明只是在内存里划出连续的一块块空间。
* 数组名和数组中第一个元素的位置是同一回事。
* 数组用作函数形参或函数实参时会退化成指针。

最后，我们再用几点提醒收尾，看看这种原始性如何要求我们养成负责任的 C 编程习惯。

:::{warning} 提醒 1
尽可能把数组大小放在常量里。

与其写要在多处维护整数常量副本的代码，

```c
int i, arr[10];
for(i = 0; i < 10; i++) { ... }
```

不如声明一个“单一事实来源”：

```c
const int ARRAY_SIZE = 10;
int i, a[ARRAY_SIZE];
for(i = 0; i < ARRAY_SIZE; i++) { ... }
```
:::

:::{warning} 提醒 2
访问元素时不会检查数组边界。

访问元素不过是指针算术加一次解引用，所以非常容易不小心访问到数组末尾之外。你能找到下面这段代码里那个隐蔽的 bug 吗？

```c
const int N = 100;
int foo[N];
int i;
...
for(i = 0; i <= N; ++i) {
   foo[i] = 0;
}
```

不正确地访问到数组末尾之外，称为**缓冲区溢出**（buffer overflow）[^buffer-overflow]。这个非常常见的 bug 会破坏程序的其他部分，包括 C 内部的元数据。缓冲区溢出漏洞是可以让程序崩溃的安全漏洞。

[^buffer-overflow]: 想了解更多就去上计算机安全课吧！[Wikipedia](https://en.wikipedia.org/wiki/Buffer_overflow)
:::

:::{warning} 提醒 3
谨慎选择形参的声明方式。

`char *str` 和 `char str[]` **在函数定义中用作形参时**是等价的。实践中这两种你都会见到。K&R 建议尽可能用前者，因为它更明确地说明这个变量是一个指针。
:::

:::{warning} 提醒 4

一定要传入数组长度。见 @sec-array-decay。
:::
