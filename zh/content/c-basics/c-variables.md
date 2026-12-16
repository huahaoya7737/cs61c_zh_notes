---
title: "C 变量"
subtitle: "有类型的变量与一份长长的问题清单"
---

## 学习目标

并不指望你一上来就学会 C 中许许多多的细节。但你应该知道怎么声明和初始化变量。

* 在 C 中声明并初始化基本的变量类型。
* 尽可能使用 `stdint.h` 里的 typedef，因为基本整数类型的宽度是与处理器相关的。
* 永远记住：未初始化的变量里装的是垃圾值。
* 记住：C 中所有值都能被当作布尔值，而唯一的 `false` 值是 `0`、`NULL` 和 `false`。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/euf_2BqbdIw?si=a2uoMhvfi4gXmZ2_
:width: 100%
:title: "[CS61C FA20] 第 03.1 讲 - C 入门：基础：介绍与背景"
:::

::::

## C 的基本类型

和 Java 一样，所有 C 变量都是有类型的。

:::{table} C 的基本类型；参见 [Wikibooks](https://en.wikibooks.org/wiki/C_Programming/Language_Reference#Table_of_data_types)。
:label: tab-c-types
:align: center

| 类型 | 说明 | 示例 |
| :--- | :--- | :--- |
| `int` | 整数（包括负数） | `0`, `78`, `-217`, `0x7337` |
| `unsigned int` | 无符号整数（即非负数） | `0`, `6`, `35102` |
| `float` | 浮点小数 | `0.0`, `3.14159`, `6.02e23` |
| `double` | 精度相同或更高的浮点数 | `0.0`, `3.14159`, `6.02e23` |
| `char` | 单个字符 | `'a'`, `'D'`, `'\n'` |
| `short` | 更短的 int | `-7` |
| `long` | 更长的 int | `0`, `78`, `-217`, `301720971` |
| `long long` | 还要更长的 int | `3170519272109251` |
:::

### 变量为什么要有类型？

一个变量的类型在编译期就已固定，在程序运行期间不能改变。这其实能帮助编译器决定如何把程序翻译成为该计算机体系结构设计的机器码：

* 这个变量在内存里占多少个字节？
* 这个变量能支持哪些运算符？

:::{card}
`uint16_t y = 38;`
^^^
* `y` 存放一个 16 位无符号整数。（关于 `uint16_t` 见[下文](#inttypes)）
* `y` 被初始化为 38 的 16 位无符号表示，即这 16 个位 `0000 0000 0010 0110`。
:::

### `sizeof`

:::{warning} `sizeof` 是一个编译期运算符

**变量的大小在编译期就是已知的**。我们几节课后讨论 C 的内存管理时会说明原因。

`sizeof(arg)` **不是函数调用**！相反，C 编译器会把每个 `sizeof(arg)` 的值解析成数据类型或变量 `arg` 的大小，单位是**字节（byte）**，然后继续编译剩下的程序。

:::

变量的类型不能变，但你可以对值做类型转换，也可以定义新的变量类型。这一点在[那份长长的问题清单](sec-laundry-list=)里讨论。

### 整数类型的大小


:::{tip} 快速检查

关于 C 的 `int` 数据类型，下列说法哪些是正确的？
请选出所有适用项。

* A. 是补码整数
* B. 包含 $[−32767, +32767]$ 区间内的所有整数
* C. `sizeof(int) = 2`
* D. `sizeof(int) = 16`
* E. `sizeof(int) = 4`
* F. `sizeof(int) = 64`
* G. 以上都不对

注：$2^{15} = 32768$。

:::

:::{note} 显示答案
:class: dropdown

只有 (A) 在所有处理器上都总是成立。C 标准并没有规定 `int` 的大小；它只保证 `int` 至少 8 位宽。
:::

C 标准并没有规定所有整数类型的绝对大小！标准只规定**`char` 是 1 个字节宽**。其他所有类型都只有_相对_大小的保证：

$$
\texttt{sizeof(long long)} \geq \texttt{sizeof(long)}  \geq \texttt{sizeof(int)} \geq \texttt{sizeof(short)}
$$

记住，C 是为效率而生的。早期人们就认定：`int` 的大小，就是对补码数做读、写、运算最有效率的那个大小。所以如果数据通路是为 32 位值构建的，32 位机器上的整数往往就是 4 字节（4 字节 = 32 位）；64 位机器上则往往是 8 字节（8 字节 = 64 位），但并非总是如此。

:::{table} C、Java 和 Python 中的整数类型
:label: tab-int-types
:align: center

| 语言 | 整数的大小（以位为单位） |
|:--- | :--- |
| Python | $\geq$ 32 位（普通 int），无限（long int） |
| Java | 32 位 |
| C | 取决于计算机；16 或 32 或 64 |
:::

那么，要写一个 C 程序，人_真的_得了解硬件的那些细枝末节。但这就丢掉了可移植性的好处：假设某段代码需要 $N$ 位宽的数据类型（比如因为我们想表示 $2^N$ 个非整数的东西），它可能用了 `int`，然后换一台机器就得改类型才能正常工作。

(inttypes)=
:::{hint} 使用 `inttypes.h` 或 `stdint.h`

我们鼓励你使用 `inttypes.h` 或 `stdint.h`，它们是 C 标准库的一部分[^inttypes-vs-stdint]。它们指定了像 `uint8_t`、`int32_t` 这样的无符号和有符号类型[^typedef-int]，宽度以位为单位写明。所以 `int32_t x;` 会把 `x` 声明为一个 32 位宽的有符号整数，采用补码表示。

:::

[^typedef-int]: 更精确地说，`inttypes.h` 声明了许多形式为 `intN_t` 和 `uintN_t` 的 `typedef` 名字，它们分别指定位宽 `N` 的补码整数类型和无符号整数类型。

[^inttypes-vs-stdint]: 关于 `inttypes.h` 与 `stdint.h` 的区别，见 [StackOverflow](https://stackoverflow.com/questions/7597025/difference-between-stdint-h-and-inttypes-h)。就这门课而言，用哪个都行。

## 变量的声明与初始化

**提醒一句**：C 里有很多“未定义行为（undefined behavior）”。一个 C 程序完全可能在这台计算机上这样运行，在另一台上又是另一种运行方式。甚至在同一台机器上，每次执行都可能不一样！[^heisenbug]

[^heisenbug]: “海森堡 bug（Heisenbug）”是指那种看起来随机、难以复现，而且一调试就似乎消失或改变的 bug。相比之下，“玻尔 bug（Bohrbug）”是可重复、可复现的。

考虑下面的代码。会打印出什么？

```{code} c
:linenos:
#include <stdio.h>
int main(int argc, char *argv[]) {
    int32_t x = 0;
    int32_t y;
    
    printf("before: x=%d, y=%d\n", x, y);
    x++;
    y += x;

    printf(" after: x=%d, y=%d\n", x, y);
    return 0;
}
```

我在 CS 61C 的机器上试着运行了它，第一次得到的输出如下；后来我插入了一些注释，输出就变了：

```
before: x=0, y=22621
 after: x=1, y=22622
```

:::{warning} 与 Java 不同，C 的变量声明**不会**把变量初始化为默认值。

看第 4 行。第 4 行只是把 `y` **声明**为 `int` 类型；它并没有把 `y` **初始化**成任何默认值。

为什么第 8 行不会报错？回想一下，任何 32 位的值都可以被解释为一个补码整数。编译期，编译器根据 `x` 和 `y` 的类型，认定 `y += x;` 是一个合法运算。运行期，程序就简单地取出 `y` 处的那 32 个位，加上 `x` 的值，然后再写回这 32 个位。
:::


在改过注释、重新运行之后，我第二次得到了不一样的输出。这是怎么回事？

## C 的 `bool` 类型

`bool` 类型从 C23 起是内置类型。对于更早的版本（例如 C17），我们需要 `#include <stdbool.h>` 才能得到 `true` 和 `false` 的定义。

C 中的值都是有真值的（truthy）——意思是每个值都能被解释成真或假。

* 假值：
  * `0`，即这个值的所有位都是 0
  * `NULL`，它也被定义为 `0`，但通常用于指针。后面再讲。
  * `false`，前提是用到了 `stdbool.h`
* 真值：其他一切值。[^truthy-python]

[^truthy-python]: Python 也有 truthy 和 falsy 的概念。见 [Stack Overflow](https://stackoverflow.com/questions/39983695/what-is-truthy-and-falsy-how-is-it-different-from-true-and-false)。


:::{tip} 快速检查

下面的代码会做什么？

```c
if (42) {
  printf("meaning of life\n");
}
```

:::

:::{note} 显示答案
:class: dropdown

它会打印 `meaning of life`（外加一个换行），因为不管用多宽的整数，常量 `42` 的位表示都是非零的。所有非零的位表示都是 `true`。
:::
