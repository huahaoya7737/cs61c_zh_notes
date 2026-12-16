---
title: "C 语法"
subtitle: "有类型的变量与一份长长的问题清单"
---

(sec-laundry-list)=
## 学习目标

在需要用到之前，把这份笔记当作参考资料来查。

* 在这份长长的 C 主题清单里找到你要的东西，并用 K&R 那本书补充细节。
* 特别留意 `typedef` 和 `struct`，它们用来声明和组织更复杂的数据类型。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/euf_2BqbdIw?si=a2uoMhvfi4gXmZ2_
:width: 100%
:title: "[CS61C FA20] 第 03.1 讲 - C 入门：基础：介绍与背景"
:::

::::

:::{warning}
在真正需要用到之前，把本笔记的其余部分当作参考资料。其中 `typedef` 和 `struct` 这两个关键字早点知道会特别有用。
:::

### `typedef`

`typedef` 允许你为另一种数据类型创建一个额外的名字（别名）。

```c
typedef uint8_t BYTE;
BYTE b1, b2;
```

上面的代码把 `BYTE` 定义为 `uint8_t` 的另一个名字，于是我们可以把 `b1` 和 `b2` 都声明为 `BYTE` 类型。旁注：我们不建议像上面那样在同一行里声明多个变量；等下次介绍指针时，这会导致类型变得混乱。

### 结构体

`struct` 是一组有结构的变量。一个 `struct` 就是一份抽象数据类型的定义。它感觉很像 Python 里那种有类、有属性（点号字段）的写法，但你能拥有多得多的控制权。

结构体和 `typedef` 经常配合使用[^typedef-struct]。看一个更长的例子：

[^typedef-struct]: 更多内容见 [StackOverflow](https://stackoverflow.com/questions/1675351/typedef-struct-vs-struct-definitions)。

```{code} c
:linenos:
typedef struct {
    uint16_t length_in_seconds;
    uint16_t year_recorded;
} SONG;

SONG song1;
song1.length_in_seconds  =  213;
song1.year_recorded      = 1994;

SONG song2;
song2.length_in_seconds  =  248;
song2.year_recorded      = 1988;
```

:::{note} 代码讲解
:class: dropdown

* 第 1 - 4 行：`SONG` 是 `typedef struct {uint16_t length_in_seconds; uint16_t year_recorded; }` 的别名。
* 第 6 行：把 `song1` 声明为一个结构体，它有两个 `uint16_t` 变量，`length_in_seconds` 和 `year_recorded`。
* 第 7-8 行：给 `song1` 变量里的数据赋值。
* 第 10-12 行：对 `song2` 做类似的事情。
:::

重要：
* 结构体**不是**对象。
* 因此点号（`.`）运算符不是方法调用；它只是访问某个特定位置上的数据。后面再讲。

(sec-preprocessor)=
### C 预处理器宏，`#define`

`#define PI (3.14159)` 是一个 CPP（C Preprocessor，C 预处理器）宏。在编译之前，会根据所有的 `#define` 宏对程序做字符串替换，完成预处理。上面这一行会把所有的 `PI` 替换成 `(3.14159)`，实际上使 `PI` 成了一个“常量”。

你常会看到有人定义 CPP 宏来造出小的“函数”。但要记住，因为 `#define` 实质上就是字符串替换，这些并不是真正的函数——你只是在改动程序的文本而已。

因为 `#define` 实质上是字符串替换，这会产生一些有意思的错误。例如：

```c
#define min(X,Y) ((X)<(Y)?(X):(Y))
next = min(w, foo(z));
```

在编译之前会被翻译成这样：

```c
next = ((w)<(foo(z))?(w):(foo(z)));
```

如果 `foo(z)` 有副作用，那么这个副作用会发生两次！

:::{note} 关于 CPP 的更多内容

C 源文件在编译器看到代码之前，先要经过宏预处理器（C Preprocessor，CPP）。例如，CPP 会把注释替换成一个空格。

所有 CPP 命令都以 `#` 开头：
* `#include "file.h"`：把 `file.h` 插入到输出中
* `#include <stdio.h>`：到标准位置去找 `stdio.h`，除此之外与上一条等价
* `#define PI (3.14159)`：定义一个常量
* `#if/#endif`：有条件地包含文本。如果这个 C 程序要编译到不同机器上、因而需要依赖体系结构的库，这就很有用

想查看预处理的结果，可以在 `gcc` 里用 `-save-temps` 选项。更多关于 [CPP](http://gcc.gnu.org/onlinedocs/cpp/) 和[宏](https://gcc.gnu.org/onlinedocs/cpp/Macros.html)的内容，请阅读 GCC 文档。

:::

### 常量与枚举

关键字 `const` 声明一个**常量**；变量在声明时被赋予一个有类型的值，只赋一次。任何标准 C 变量类型都可以有常量版本，但值在程序整个执行过程中都不能改变。

```c
const float  golden_ratio = 1.618;
const int    days_in_week = 7;
const double the_law      = 2.99792458e8;
```

**枚举（enum）**是处理枚举常量的一个好东西。它声明一组相关的整数常量，比如 red=0、green=1、blue=2：

```c
enum cardsuit {CLUBS, DIAMONDS, HEARTS, SPADES};
enum color {RED, GREEN, BLUE};
```

我的强烈建议是：别掀开引擎盖去看那些位到底是什么。要用抽象；即使你重新排列这个有序集合，你的代码也应该照样能工作。

### 控制流

和 Java 非常相似。除了下面两点，没什么好多说的：

**花括号**：if-else 条件结构和循环的循环体，既可以用花括号包起来，也可以不加花括号单独立着。见[前面一节](#c-vs-java-sec)。

**while 循环**：除了标准的 `while` 循环，C 还有 `do-while` 循环：

```c
do statement while (expression);
```

**switch**：在你遇到 `break` 语句之前，会一直继续执行语句，哪怕是后面那些 `case` 里的语句。

```c
// 这一段会依次执行所有语句
switch (expression){
  case const1:    statements
  case const2:    statements
  default:        statements
}

```

写 C 代码时，我们不推荐 `do-while` 循环，也不推荐那个可怕的 `goto`。但等我们讨论汇编语言里的控制流时，会发现这两个想法都很有用。后面（很久以后）再讲。


### 函数

两个示例函数：

```c
int number_of_people(int class1, int class2) {
  return class1 + class2;
}

float dollars_and_cents(float cost) { return cost; }
```

* 你必须声明你打算从函数返回的数据类型。
* `return` 的类型可以是任何 C 变量类型（或者 `void`），放在函数名的左边。`void` 返回类型意味着不返回任何值；这一点我们课程后面再讲。
* 参数也必须带类型。

变量和函数必须先声明后使用。在较老的 C 版本里，这意味着所有函数声明都要放在文件开头，或者放进头文件里。函数的实现可以写在文件后面。在较新的 C 里，只要函数在本文件中声明过，就可以使用。

## 头文件

头文件（header file）让你可以在不同的源文件之间共享函数和宏。更多信息见 [GCC 头文件文档](https://gcc.gnu.org/onlinedocs/cpp/Header-Files.html#Header-Files)。
