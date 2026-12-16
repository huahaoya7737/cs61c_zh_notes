---
title: "泛型"
---

:::{warning} ⚠️⚠️⚠️ 在找 IEC 前缀？
像 MiB、GiB 这样的 IEC 前缀严格来说不属于 C 的内容，但这一讲里讲到了。它们放在侧边栏最下方：[IEC 前缀与十进制前缀](#sec-iec-prefixes)。
:::

(sec-generic-swap)=
## 学习目标

* 理解为什么泛型指针（`void *`）不能被解引用
* 用 `memcpy` 和 `memmove` 在泛型函数里访问内存

本节我们专心实现**泛型**交换。回顾一下[引言](#sec-generics)里给泛型函数定的目标：

1. 泛型应该不管参数类型是什么都能工作。
1. 泛型应该靠访问内存块来工作，不管这些块里存的是什么数据类型。

我们把这些高层的想法翻译成泛型交换的伪代码（pseudocode）：

(code-swap-pseudo)=
```c
void swap(void *ptr1, void *ptr2) {
  // 1. 把 data1 的副本存到临时存储里

  // 2. 把 data2 复制到 data1 的位置

  // 3. 把临时存储里的数据复制到 data2 的位置
}
```

上面的参数大致达到了泛型函数的第一个目标。通过用 `void *` 把 `ptr1` 和 `ptr2` 声明成泛型指针，我们相当于假设 `ptr1` 和 `ptr2` 所指的位置上确实有需要交换的数据。（后面会看到，这个函数签名还得做些调整。）

那函数体呢？前面那个 [`swap_int` 函数](#code-swap-int)用解引用运算符（`*`）从 `ptr1` 和 `ptr2` 所指的内存里读数据、往那里写数据。本节会看到，解引用泛型指针_行不通_，我们必须另外探索访问内存的操作。

## 不能解引用 `void *`

很自然，我们会想照着[前面](#sec-swap-motivation) `swap_int`、`swap_short` 和 `swap_string` 的套路写一个泛型交换函数。但下面这段代码_不行_：

(code-swap-faulty)=
```{code} c
:linenos:
/* 会产生编译错误 */
void swap_faulty(void *ptr1, void *ptr2) {
  void temp = *ptr1;
  *ptr1 = *ptr2;
  *ptr2 = temp;
}
```

我们试着用 `gcc` 编译，编译器_很不高兴_：

```
$ gcc -c -o swap.o swap.c -Wall -std=c99 -g
swap.c: In function ‘swap_faulty’:
swap.c:10:8: error: variable or field ‘temp’ declared void
   10 |   void temp = *ptr1;
      |        ^~~~
swap.c:10:15: warning: dereferencing ‘void *’ pointer
   10 |   void temp = *ptr1;
      |               ^~~~~
swap.c:10:15: error: void value not ignored as it ought to be
   10 |   void temp = *ptr1;
      |               ^
swap.c:11:3: warning: dereferencing ‘void *’ pointer
   11 |   *ptr1 = *ptr2;
      |   ^~~~~
swap.c:11:11: warning: dereferencing ‘void *’ pointer
   11 |   *ptr1 = *ptr2;
      |           ^~~~~
swap.c:11:9: error: invalid use of void expression
   11 |   *ptr1 = *ptr2;
      |         ^
swap.c:12:3: warning: dereferencing ‘void *’ pointer
   12 |   *ptr2 = temp;
      |   ^~~~~
swap.c:12:9: error: invalid use of void expression
   12 |   *ptr2 = temp;
      |         ^
```

这段代码跑不起来有两个主要原因。第一，我们不能声明没有类型的变量，所以 `void temp;` 这样的声明会报错。第二，解引用 `void *` 指针_得不到_[_任何能用的东西_](https://www.gnu.org/software/c-intro-and-ref/manual/html_node/Void-Pointers.html)。

想一想解引用一个指针到底意味着什么，比如声明并初始化为 `int32_t *p = ...;` 的 `p`。这意味着 `p` 是一个 `int32_t` 值的地址，所以用 `*p` 解引用会_访问那 4 个字节的内存_。这也让编译器能把后面 `(*p) + 4` 这样的语句翻译成整数运算，_因为它知道 `*p` 是一个 `int32_t` 类型的值_。

:::{hint} 只能解引用有类型的指针！
要解引用一个指针，我们必须在**编译时（compile time）**就知道要访问内存里的多少个字节。泛型指针（`void *`）**不能**使用解引用运算符！
:::

:::{warning} `void **` 是_可以_解引用的！

相比之下，`void **` **不是**泛型指针，因为它指向的是一个已知类型。非常容易让人糊涂的是，下面这段代码能正常编译、正常运行：

```c
void **doubleptr = …;
printf("%p\n", *doubleptr);
```

注意，_任何_指针的大小在编译时都是已知的，因为所有指针都是一个字（word）那么大。`sizeof(*doubleptr)` 就是 `sizeof(void *)`，也就是一个地址的大小。在这段代码里，`printf` 调用中解引用 `doubleptr` 得到的是一个泛型指针，即一个地址。_泛型指针是有类型的_——它的类型就是 `void *`！

:::

## 用 `memcpy`、`memmove` 做泛型内存访问

泛型不能使用解引用运算符（`*`），因为泛型指针所指数据的类型是未知的。替代方案是用 C 标准库里的两个函数：`memcpy` 和 `memmove`。

```c
void *memcpy(void *dest, const void *src, size_t n); 
void *memmove(void *dest, const void *src, size_t n); 
```

这两个 `string.h` 里的泛型函数把 `n` 个字节（byte）从内存区域 `src` **复制**到内存区域 `dest`。换句话说，它们让我们能用 `void *` 指针读写内存里的数据！

:::{hint} 为了性能，请用 `memcpy`，除非你确定内存区域有重叠。

Linux 的 `memcpy` man 手册页里写着：“两块内存区域不得重叠。”

相比之下，`memmove`：“内存区域可以重叠：复制的效果是，先把 `src` 里的字节复制到一个不与 `src` 或 `dest` 重叠的临时数组里，然后再把这些字节从临时数组复制到 dest。”

由于上面这一点，`memcpy` 通常更快[^memmove-slow]

[^memmove-slow]: memmove 的[某些实现](https://clc-wiki.net/wiki/memmove)确实会使用临时存储（就像 C99 那样），这有耗尽内存的风险。更多内容见 [StackOverflow](https://stackoverflow.com/questions/4415910/memcpy-vs-memmove)。

:::

## 泛型交换

我们来看看泛型的 `memcpy` 会怎样替换 [`swap_int` 函数](#code-swap-int)里某条语句中的解引用：

```c
// 在 swap_int 里：
// ptr1、ptr2 都声明为 int *
*ptr1 = *ptr2; 
```

这条语句其实就是一次 `memcpy`——它把 `ptr2` 处那个 `int` 的字节复制到 `ptr1` 处对应的字节里！

```c
// 等价于 swap_int 里的 *ptr1 = *ptr2;
memcpy(ptr1, ptr2, sizeof(int));
```

`memcpy` 需要知道从源到目标要复制多少字节。回想[前面某一章](#sec-array-decay)：用指针作参数时，函数_不会知道_指针指向多少数据。所以我们必须更新[伪代码](#code-swap-pseudo)，额外加上一个表示大小的参数：

(code-swap-pseudo-size)=
```c
void swap(void *ptr1, void *ptr2, size_t nbytes) {
  // 1. 把 data1 的副本存到临时存储里

  // 2. 把 data2 复制到 data1 的位置

  // 3. 把临时存储里的数据复制到 data2 的位置
}
```

### 实现

终于，可以动手实现我们的**泛型交换**函数 `swap` 了！

:::{card}
泛型交换函数
^^^
(code-swap-generic)=
```{code} c
:linenos:
void swap(void *ptr1, void *ptr2, size_t nbytes) {
  // 1. 把 data1 的副本存到临时存储里
  char temp[nbytes];
  memcpy(temp, ptr1, nbytes);

  // 2. 把 data2 复制到 data1 的位置
  memcpy(ptr1, ptr2, nbytes);

  // 3. 把临时存储里的数据复制到 data2 的位置
  memcpy(ptr2, temp, nbytes);
}
```
:::

上面的 `swap` 函数用了 `memcpy`，因此它假设 `ptr1` 指向 `nbytes` 大小的内存、`ptr2` 也指向 `nbytes` 大小的内存，并且这两块内存区域互不重叠。

:::{warning} 那个 `char temp[nbytes]` 声明是怎么回事？

我们那个非泛型的 [`swap_int` 函数](#code-swap-int)把 `temp` 声明成一个足够装下 `sizeof(int)` 个字节的局部变量。要在泛型函数里做同样的事，就得声明一块类似的临时“泛型”存储。

因为 C 里规定 `sizeof(char)` 就是一个字节（byte），所以我们只要声明一个局部的 `char` 数组，也就是一个**缓冲区（buffer）**，就能得到这种泛型存储。
:::

现在，我们用这个新的泛型 `swap` 来交换两个 `int`：

(code-swap-generic-main)=
```{code} c
:linenos:
int data1 = 22;
int data2 = 61; 
swap(&data1, &data2, sizeof(data1));
```

这个函数调用看起来和[我们非泛型的 `swap_int` 调用](#code-swap-int-main)几乎一模一样！和之前一样，我们传入想交换的两个值所在的位置。唯一多出来的，就是现在还要额外传入值的大小，这里我们假设两个值大小相同。

下面的幻灯片用一个小例子走一遍 `swap` 的执行过程。一开始，`data1` 在地址 `0x100` 处存着 `22`，`data2` 在地址 `0x104` 处存着 `61`。假设 `sizeof(int)` 等于 4。


:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vTd9HX8X0gtVYXfqM9Fv7-BkzzX7HHsRTjQLMV8zu9FqBTT0-NKepc9RWIJW9lKReYLZAPo16cX3G4V/pubembed?start=false&loop=false
:width: 100%
:title: "动画，逐条演示 C 泛型实现一节中列出的文字。访问[原始 Google Slides](https://docs.google.com/presentation/d/1pIqociLW0G65W5Bm4kPh9Kjq7UB64VdcOkhaA1zStxg/edit?usp=sharing)"
:::

## 应用：`swap_ends`

最后，我们来考虑作用于一个泛型值数组的泛型函数。这里要做指针算术（pointer arithmetic）！

我们想用 `swap` 函数写一个 `swap_ends`，用来交换数组里第一个和最后一个元素。

下面[这段代码](#code-swap-ends-main)会把数组 `arr` 更新成 @fig-swap-ends 所示的样子：

(code-swap-ends-main)=
```{code} c
int main() {
  ...
  int32_t arr[] = {1, 2, 3, 4, 5};
  int32_t n = sizeof(arr)/sizeof(arr[0]);
  swap_ends(arr, n, sizeof(arr[0])); // 待实现
  ...
}
```

:::{figure} images/swap-ends.png
:label: fig-swap-ends
:width: 60%
:alt: "swap_ends 之后的数组示例：地址 0x100 到 0x110 处的五个连续整数现在依次是 5, 2, 3, 4, 1，说明第一个和最后一个元素被交换了。"

`swap_ends` 交换 `arr` 数组里的元素 `1` 和 `5`。
:::

函数 `swap_ends` 的输入和输出如下：

```c
void swap_ends(void *arr, size_t nelems, size_t nbytes);
```

* `arr`：指向一个内存块的泛型指针（回想一下，所有“数组”参数都会退化成指针）
* `size_t nelems`：数组里元素的个数
* `size_t nbytes`：每个元素的大小，以字节计

后两个参数分别指明：(1) `arr` 处那块内存（“数组”）有多大；(2) 怎样在块内按顺序访问各个元素。把 `nelems` 和 `nbytes` 合起来，我们就能访问到数组里的最后一个元素。

:::{tip} 填空

看下面 `swap_ends` 的不完整实现。空白处应该填什么？

```c
void swap_ends(void *arr, size_t nelems, size_t nbytes) {
    swap(arr, ______ , nbytes); 
}
```

* **A.** `arr + nelems - 1`
* **B.** `arr + (nelems - 1)*nbytes`
* **C.** `(char *) arr + (nelems - 1) * nbytes`
* **D.** `(char *) (arr + (nelems - 1) * nbytes)`
* **E.**  别的东西

:::

**答案**：我们先想想 `swap` 做了什么。它接收两个指针，把这两个位置上各 `nbytes` 的数据交换掉。要交换 @fig-swap-ends 里数组的两端，我们希望传给 `swap` 的是 `0x100` 和 `0x110`。

选项 C 明确地做到了这一点：

* `(char *) arr`：把泛型的 `arr` 强制转换成 `char *`，以便做**按字节的算术（bytewise arithmetic）**。
* 在 `(char *) arr` 指针上加上 `(nelems - 1) * nbytes`。
  * 这里因为指针指向 `char`，指针算术**实际上就是按字节**进行的。
  * 要指向最后一个元素，我们先跳到数组末尾（按字节算），再往回退一个元素的长度（按字节算）。

`swap_ends` 的最终实现：

```c
void swap_ends(void *arr, size_t nelems, size_t nbytes) {
    swap(arr, (char *) arr + (nelems - 1) * nbytes, nbytes); 
}
```

:::{note} 其他选项：非标准 C

选项 B 和 D 也能工作（不带 `(char *)` 强制转换），但它们[并非标准 C](https://stackoverflow.com/questions/10058234/void-vs-char-pointer-arithmetic)，C 标准并没有定义 `void *` 指针上的指针算术。不过这两个选项在课程机器上用 `gcc` 编译运行都没问题，因为 `gcc` 是编译到 _GNU_ C 的编译器。

:::


(sec-generic-strings)=
## `string.h` 里更多的泛型

C 标准库里的 `string.h` 头文件既有字符串函数，_也有_处理内存的函数，比如 `memcpy`、`memmove` 和 `memset`。

乍一看，你可能会觉得这个头文件的名字有点误导。不过我们已经看到，处理内存的函数是按字节逐个操作的。而且按定义，字符串本来就是碰巧以空字符结尾的字节数组！既然字节数组可以用 `char *` 指针访问，很多字符串函数的实现干脆就假定操作数是 `char *`。

例如，glibc 里 `strncpy` 的实现就用了 `memset` 和 `memcpy`。Linux 的 man 手册页是这么写的：

```
... at most n bytes of src are copied. Warning: If there is no null byte among
the first n bytes of src, the string placed in dest will not be 
null-terminated. If the length of src is less than n, strncpy() writes 
additional null bytes to dest to ensure that a total of n bytes are written.

...[returns] a pointer to the destination string dest.
```

 下面是 glibc 里[完整实现](https://codebrowser.dev/glibc/glibc/string/strncpy.c.html)的简化版：

```{code} c
:linenos:
char *strncpy(char *dest, const char *src, size_t n) {
  size_t size = strnlen(src, n); // min(strlen(src), n)
  if (size != n) 
    memset(dest + size, '\0', n - size);
  return memcpy(dest, src, size);
}
```

:::{note} 讲解
:class: dropdown

逐行解释：

1. 函数声明。
1. `size` 被设为 $\min ($`strlen(src)`, `n` $)$。Linux man 手册页里说：“`strnlen()` 函数返回 `strlen(s)`，前提是这个值小于  `maxlen`；如果 `s` 指向的前 `maxlen` 个字符里没有空终止符（`'\0'`），就返回 `maxlen`。”
1. 回想一下：不带花括号的条件语句会把紧随其后的那条语句当作条件体的唯一语句（这里就是第 4 行）。
1. 在 `src` 长度之外写入空终止符。如果 `n` 至少是 `strlen(src) + 1` 个字节，这一行就能让结果以空字符结尾。
1. 从 `src` 复制 `size` 个字节到 `dest`。

:::
