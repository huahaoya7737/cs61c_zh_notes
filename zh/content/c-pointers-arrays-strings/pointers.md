---
title: "指针与 Bug"
---

(sec-pointers)=
## 学习目标

* 掌握 C 指针（pointer）的语法，包括结构体指针的语法。
* 了解 `NULL` 指针是什么，以及为什么有 `NULL` 指针很有用。
* 理解：因为 C 是**按值传递（pass-by-value）**的，所以在进行函数调用时，指针能帮助我们更新内存中的值。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/tS3MOTQraL4
:width: 100%
:enumerated: false
:title: "第 04.1 讲 - C 语言入门：指针、数组、字符串：指针与 Bug"
:::
1:39 - 4:22
::::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/LvewxVYZ2vg
:width: 100%
:enumerated: false
:title: "[CS61C FA20] 第 04.2 讲 - C 语言入门：指针、数组、字符串：有效地使用指针"
:::
::::

本节我们就会看到，指针是极为强大的抽象，它帮助 C 变得高效。但能力越大，责任越大，bug 也越多。本节我们先熟悉 C 里的指针语法，以便理解 bug 会在什么时候、什么地方冒出来。

## 指针语法

(code-ptr-syntax)=
```{code} c
:linenos:
int *p;
int x = 3;
p = &x;
printf("p points to %d\n", *p);
*p = 5;
```

### [第 1-2 行](#code-ptr-syntax)：指针声明

要声明一个指针，用这样的语法：

```c
int *p;
```

这一行告诉编译器：变量 `p` 是一个 `int` 的地址。和所有 C 变量一样，未初始化的变量里装的是垃圾数据，在 @fig-ptr-syntax-line1 里用问号表示。


:::{figure} images/ptr-syntax-line1.png
:label: fig-ptr-syntax-line1
:width: 60%
:alt: "声明之后的初始状态：指针变量 p 位于地址 0x100，但装着一个未初始化的未知值；地址 0x104 处的整数 x 被设为 3。"
声明一个指针变量。
:::

### [第 3 行](#code-ptr-syntax)：取地址运算符 `&`

要取得任何变量的地址，用这样的语法：

```c
p = &x;
```

那个与号（`&`）就是**取地址运算符（address operator）**。通俗地说，第 3 行可以描述为“让 `p` 指向 `x`”，或者说“把 `p` 设为 `x` 的地址”。

在 @fig-ptr-syntax-line4 中，有两个视觉提示展示了这次赋值。第一，有一条蓝色箭头从变量 `p` 的方框出发，指到变量 `x` 的方框。第二，因为图上的箭头没法真的变成比特，所以 `p` 的值也被更新成了 `x` 的地址，也就是 `0x104`。

:::{figure} images/ptr-syntax-line3.png
:label: fig-ptr-syntax-line3
:width: 60%
:alt: "执行赋值 p = &x 之后，指针 p 存着地址 0x104，并指向 x。"

让 `p` 指向 `x`。
:::

### [第 4 行](#code-ptr-syntax)：解引用运算符 `*`

看下一行：

```c
printf("p points to %d\n", *p);
```

我们还没有详细讨论过格式字符串（format string）。简单说，`%d` 在格式字符串里标出一个整数占位符。`printf` 随后把第一个参数解释成整数填进这个占位符，再把更新后的字符串打印到标准输出（stdout）。

星号（`*`）（[也](#deref-two-ways)）是**解引用运算符（dereference operator）**。通俗地说，解引用就是顺着指针走过去，取出它指向的值。如 @fig-ptr-syntax-line4 所示，对 `p` 解引用得到 `0x104` 处的整数值，也就是整数 `3`。

:::{figure} images/ptr-syntax-line4.png
:label: fig-ptr-syntax-line4
:width: 60%
:alt: "指针 p 与 x 之间的黑色箭头表示：对 p 解引用会顺着地址 0x104 走到整数 x，读出值 3。"

顺着指针 `p` 走，即访问 `p` 所指的值。
:::

打印到标准输出的字符串是

```
p points to 3
```

### [第 5 行](#code-ptr-syntax)：解引用并赋值

最后一行：

```c
*p = 5;
```

这里的语法同样用星号 `*` 来解引用。而由于它出现在赋值语句（`=`）的左边，C 会把第 5 行解释为**设置** `p` 所指的值。如 @fig-ptr-syntax-line5 所示，这会把 `0x104` 处的值更新成整数 `5`。

:::{figure} images/ptr-syntax-line5.png
:label: fig-ptr-syntax-line5
:width: 60%
:alt: "x 的新值展示了通过指针赋值的更新过程：*p = 5 把 x 从 3 覆盖成 5，而 p 仍然存着 0x104。"

更新 `p` 所指的值。
:::

因为这只是一个玩具例子，请注意：我们本来也可以通过给 `x` 赋 3 来更新 `0x104` 处的值，比如 `x = 3;`。
接下来，我们看看那些_必须_用指针才能更新值的情形。

(deref-two-ways)=
:::{warning} 星号（`*`）有两种用法：

* **声明**：把变量 `p` 定义为指针（第 1 行）
* **解引用**：读取（第 4 行）或写入（第 5 行）p 所指的值
:::

## C 是按值传递的

C 语言是**按值传递（pass-by-value）**的，意思是函数参数拿到的是实参值的一份**副本**。[^java-pass-by-value] 这一特性有助于在实参作为形参传入之前先对它求值，这一点很有用；但它也限制了我们能更新的值。

[^java-pass-by-value]: Java 也是按值传递的，不过要注意，在 Java 里持有对象的变量本质上就是对象句柄，也就是引用。正是这一区别解释了 Java 基本类型与 Java“对象”作为实参传入时的不同行为。更多内容见 [Stack Overflow](https://stackoverflow.com/questions/40480/is-java-pass-by-reference-or-pass-by-value)。

看这段代码。在 `add_one` 函数里更新 `x` 的值，并不会更新 `main` 里 `y` 的值。

```{code} c
:linenos:
void add_one(int x) {
  x = x + 1;
}
int main() {
  int y = 3;
  add_one(y);
}
```

::::{note} 解释
:class: dropdown

* 第 5 行：声明一个变量 `y`，把它的值设为 `3`。
* 第 6 行：把 `y` 的值复制一份传进去，赋给函数 `add_one` 的形参 `x`。
* 第 2 行：把 `x` 更新为 `x + 1`，也就是把 `x` 设为 4。函数返回。
* 第 6 行，返回之后：`y` 处的值仍然是 `3`。

:::{figure} images/pass-by-value.png
:label: fig-pass-by-value
:width: 30%
:alt: "按值传递的例子：变量 x 和 y 各用一个方框表示，局部形参 x 从 3 变成 4，而调用者的变量 y 仍然是 3。"

`y` 没有被更新。
:::

::::

要从子程序内部改变某个值，我们必须用指针。看下面改过的代码。`main` 传入的是变量 `y` 的_地址_，而 `add_one` 现在的形参是指针类型。子程序 `add_one` 通过解引用指针，去修改 `y` 原来那个地址上的值。

```{code} c
:linenos:
void add_one(int *p) {
  *p = *p + 1;
}
int main() {
  int y = 3;
  add_one(&y);
}
```

::::{note} 解释
:class: dropdown

* 第 5 行：声明一个变量 `y`，把它的值设为 `3`。
* 第 6 行：`add_one` 现在期望一个指针实参。用取地址运算符（`&`）取得 `y` 的地址并传进去。这个值是 `0x100`，它被赋给形参 `p`。
* 第 7 行：
  * 右边：对 `p` 解引用得到 `3`，再加一得到 `4`。
  * 左边：把 `p` 所指的值赋为 `4`，也就是把从地址 `0x100` 开始的 4 个字节设成整数 `4` 的位表示。函数返回。
* 第 6 行，返回之后：`y` 处的值现在被更新成了 `4`。这是因为 `y` 位于内存地址 `0x100`，而 `add_one` 子程序更新了内存中这个地址上的值。

:::{figure} images/pass-by-value-ptr.png
:label: fig-pass-by-value-ptr
:width: 30%
:alt: "按指针传递的例子：p 存着 y 的地址 0x100，通过 p 写入会把 y 从 3 更新为 4。"

在 `add_one` 函数内部，`y` 被更新了。
:::

::::

## 指针：好的、坏的与丑的

在 C 被发明的时候（1970 年代初），编译器还产生不出高效的代码，所以 C 的设计目标是给人类程序员更多灵活性。在按值传递的范式下，把一个指针传给函数，比传一个大的结构体或数组要容易得多。

如今，计算机比早期的计算机快了几十万倍，编译器也高效得多。话虽如此，指针在理解底层系统代码、以及理解其他语言中“按引用传递”的对象范式如何实现时，仍然极其有用。

指针常常能让代码更干净、更紧凑，但它们往往也是 C 里最大的那一个 bug 来源。小心！这些 bug 最常出现在[管理动态内存](#sec-heap)的时候，会造成悬空引用（dangling reference）和内存泄漏（memory leak）。为什么呢？因为指针赋予你访问内存中值的能力，_即使你本来不该有访问权限_。

### 垃圾地址

这里有一个例子。和 C 里所有局部变量一样，声明一个局部指针变量**并不会初始化它**。它只是分配出存放指针的空间！

@fig-garbage-addresses 里的例子展示的代码是能编译的（尽管会有一些警告）。在这个例子里，`ptr` 被分配到一块应当被解释为 `int *` 的空间，也就是一个存放 `int` 的地址。而声明那一刻那块地方恰好是什么字节，这些字节就被解释成用来存放值 `5` 的地址。于是你的程序就表现出未定义行为（undefined behavior）。离谱吧！

:::{figure} images/garbage-addresses.png
:label: fig-garbage-addresses
:width: 60%
:alt: "代码草图：int 指针 ptr 未初始化，语句 *ptr = 5，旁边是装未知比特的 ptr 方框以及指向未知位置的箭头。该图说明通过垃圾地址写入所导致的未定义行为。"

存在 `ptr` 里的那些字节被解释成一个 `int` 的地址。这段代码可能会把 `5` 更新到内存中某个随机的角落。
:::

## 有效地使用指针

讲到这里，希望我们没把你吓到。尽管指针有一些粗糙的棱角，你还是应该期待去摆弄它们！我们来讨论怎样有效地使用指针。

### 指向不同数据类型的指针

指针用来指向某个特定数据类型的变量：

```c
int *xptr;
char *str;
struct llist *foo_ptr;
```

:::{note} 解释
:class: dropdown

* `int *xptr` 声明一个名为 `xptr` 的变量，它指向一个 `int`。
* `char *str` 声明一个名为 `str` 的变量，它指向一个 `char`。
* `struct llist *foo_ptr` 声明一个名为 `foo_ptr` 的变量，它指向一个 `struct llist`。
:::

声明指针的类型，决定了**解引用运算符**（`*`）如何工作，也就是我们“顺着”指针走时要读/写多少个字节。

通常一个指针只能指向一种类型。在[后面的一章](#sec-generics)我们会讨论 `void *` 指针，那是一种**泛型指针**，可以指向任何东西。本课程里我们会克制地使用泛型指针，以帮助避免程序 bug……以及安全问题……以及其他麻烦……话虽如此，在使用 C 标准库（`stdlib`）里的内存管理函数时，我们还是会遇到泛型指针。

我们也可以有指向函数的指针，这一点我们在[后面的一章](#sec-generics)讨论。现在，如果你对语法好奇：

```c
int (*fn) (void *, void *) = &foo;
(*fn)(x, y);
```

第一行里，`fn` 是一个接受两个 `void *` 指针、返回 `int` 的函数。通过这个声明，我们让它指向函数 `foo`。第二行则用实参 `x` 和 `y` 调用这个函数。

### `NULL` 指针

无论指针是什么类型，指向全零地址的那个指针都是特殊的。这就是 `NULL` 指针，类似于 Python 的 `None` 或 Java 的 `null`。

:::{figure} images/null.png
:label: fig-null
:width: 40%
:alt: "用 NULL 初始化指针：char 指针 p 存着全零地址 0x00000000。"

编译器把 `NULL` 解析为一个全零的地址，也就是所有位都是 0 的地址。
:::

地址 `0x0...0` 是**保留**的，意思是既不允许读也不允许写这个地址；这么做了就会触发运行时错误。你可能觉得，对“空指针”读写是坏消息——因为它会让你的程序崩溃——但把它当作“哨兵值（sentinel value）”其实极其有用。我们的意思是：把一个指针设为 `NULL`，就等于告诉我们，它没有指向内存中任何有效的值。

回忆一下，布尔值 `false` 就是全零。这意味着检查一个指针是不是 `NULL` 是_非常_容易的！在下面的代码里，`!p` 当且仅当 `p` 是 `NULL` 时才求值为 `true`。

```c
if(!p) { /* p 是空指针 */ }
if(q) { /* q 不是空指针 */ }
```

(sec-pointer-arithmetic)=
### 指针运算

指针可以做一些算术运算：加法和减法。你可以用整数值去增减指针，这种范式叫做**指针运算（pointer arithmetic）**。

在指针运算里，编译器用数据类型来决定在内存中“跨”多远才能到达下一个值。举例来说，如果 `ptr` 是个指针变量，你写 `ptr + 5`，C 并不总是给 `ptr` 加 5。相反，C 会加上 5 乘以 `ptr` 所指数据类型的大小。如果 ptr 是 `int *`，而 `int` 在内存中占 4 个字节，那么 `ptr + 5` 会给 ptr 里存的地址加上 20。

记住，指针存的是我们这套按字节编址的内存中的地址：

* `ptr + n` 会给 `ptr` 中存的内存地址加上 `n*sizeof(*ptr)` 个字节。

* `pointer - n` 会从 `ptr` 中存的内存地址里减去 `n*sizeof(*ptr)` 个字节。

指针运算在配合[方括号索引](#sec-array-indexing)访问数组元素时特别有用。

注意你不能把两个指针相加（两个地址相加是什么意思？？），但你可以把两个指针相减[^pointer-subtraction]。

[^pointer-subtraction]: 指针相减同样取决于指针类型；更多内容见 [StackOverflow](https://stackoverflow.com/questions/3238482/pointer-subtraction-confusion)。

(foot-multiple-declarations)=
### 结构体指针语法

我们常常喜欢用结构体指针，因为结构体本身可能变得相当大。和结构体、指针搭配使用时，有几块很实用的“语法糖”。

下面的代码声明了两个指针[^multiple-declarations] `ptr1` 和 `ptr2`，分别指向结构体 `coord1` 和 `coord2`：


[^multiple-declarations]: 你可能会注意到，第 8 行把 `*` 分别贴在 `ptr1` 和 `ptr2` 旁边，一次声明了两个指针。我们没有讨论过，但单独声明写成 `coord_t* ptr1;` 也是合法的。大多数现代 C 程序员会尽量避免在一行里声明多个变量。不过你在遗留的 C 应用里会经常看到这种写法。更多内容见 [Reddit](https://www.reddit.com/r/cpp/comments/vm8bwm/how_do_you_declare_pointer_variables/)。

```{code} c
:linenos:
typedef struct {
    int x;
    int y;
} coord_t;

/* 声明 */
coord_t coord1, coord2;
coord_t *ptr1, *ptr2;

... /* 实例化写在这里…… */

/* 点记法 */
int h = coord1.x;
coord2.y = coord1.y;

/* 箭头记法 = 解引用 + 结构体成员访问*/
int k;
k = (*ptr1).x;
k = ptr1->x;  // 等价写法
```

* **点运算符** `.` 用来访问结构体成员。
* **箭头**记法 `->` 是解引用（`*`）加成员访问（`.`）的“语法糖”（也就是简写）。这里，我们取到的是 `ptr1` 所指结构体的 `x` 成员的值。

::::{tip} 快速检查

假设我们从 @fig-struct-pointers-q 所示的变量状态开始。执行下面这段（可编译的）代码之后，状态是什么？

```c
/* 这段代码能编译，但它做了什么？ */
ptr1 = ptr2;
```

:::{figure} images/struct-pointers-q.png
:label: fig-struct-pointers-q
:width: 100%
:alt: "执行 ptr1 = ptr2 之前的初始结构体指针状态：ptr2 存着 0x100，指向一个 x = 3、y = 4 的结构体，而 ptr1 的值未指定。"

执行 `ptr1 = ptr2;` 这一行之前的初始状态。
:::

::::

::::{note} 显示答案
:class: dropdown

状态更新为 @fig-struct-pointers-choiceb。通俗地说，指针 `ptr1` 和 `ptr2` 现在指向内存中同一个结构体，位于地址 `0x100`。

:::{figure} images/struct-pointers-choiceb.png
:label: fig-struct-pointers-choiceb
:width: 100%
:alt: "执行 ptr1 = ptr2 之后的状态：ptr1 和 ptr2 都存着 0x100，指向同一个 x = 3、y = 4 的结构体。"

执行 `ptr1 = ptr2;` 这一行之后的状态。
:::

有时候，回到“指针就是存放**地址**的变量”这个定义会更省事。在这个例子里，我们读出 `ptr2` 处的值（`0x100`），再把它存进 `ptr1`。

::::

## 双重指针（“句柄”）

一个函数要怎样才能改变某个**指针**的值呢？我们先看一个（很自然，但）错误的做法，然后再看解法。

**稻草人[^strawman]做法**：看 @code-pointer-handles-fail。假设编译之后，_第 10 行之前_的内存布局如 @fig-ptr-indexing 所示。

[^strawman]: 维基百科：[Straw Man](https://en.wikipedia.org/wiki/Straw_man)

(code-pointer-handles-fail)=
```{code} c
:linenos:
#include <stdio.h>

void increment_ptr(uint32_t *p) {
    p = p + 1;
}

int main() {
    uint32_t arr[] = {50, 60, 70};
    uint32_t *q = arr;
    increment_ptr(q);
    printf("*q is %d\n", *q);
  return 0;
}
```

:::{figure} images/array-indexing.png
:label: fig-ptr-indexing
:width: 80%
:alt: "失败的单指针版本中调用 increment_ptr 之前的内存布局：arr 里存着 50、60、70，位于内存地址 0x120 的指针 q 存着 0x100，指向 arr[0]。"

@code-pointer-handles-fail 中执行第 10 行之前的内存布局。数组我们会在[本章后面](#sec-array)讨论。
:::

打印输出：`*q is 50`

:::{note} 有问题：@code-pointer-handles-fail 并没有更新 `q`
记住——C 是**按值传递**的。当我们调用 `increment_ptr(q)` 时，传进去的是 `q` 的值。如下面的示意图所示，这意味着形参 `p` 拿到的是 q 的值的副本（**地址** `0x100`），然后 `p` 被更新为 `0x104`。然而当函数返回时，`q` 依然没变。
:::

**更好的做法**。@code-pointer-handles-success 里的代码通过传入一个_指向指针的指针_来修正这个问题，这种指针也叫**双重指针（double pointer）**或**句柄（handle）**。运行下面的代码会打印：`*q is 60`。

(code-pointer-handles-success)=
```{code} c
:linenos:
#include <stdio.h>

void increment_ptr(uint32_t **h) {
    *h = *h + 1;
}

int main() {
    uint32_t arr[3] = {50, 60, 70};
    uint32_t *q = arr;
    increment_ptr(&q);
    printf("*q is %d\n", *q);
  return 0;
}
```

:::{figure} images/pointer-handles-success.png
:label: fig-pointer-handles-success
:width: 70%
:alt: "两栏的句柄例子：调用期间，双重指针 h 存着指针 q 的地址 0x120，而 q 指向 arr[0]（值 50）。把指针 q 从 0x100 更新为 0x104 之后，q 现在指向 arr[1]（值 60）。"

@code-pointer-handles-success：调用 `increment_ptr` 期间（上）与返回 `main` 之后（下）的内存布局。
:::

:::{note} 显示解释
:class: dropdown

成功：@code-pointer-handles-success 用双重指针更新了 `q`

* 第 10 行，函数调用（@fig-pointer-handles-success 上图）：`&q` 把 `q` 的**地址** `0x120` 作为实参传给 `increment_ptr`。
* 第 3 行：形参 `h` 被赋为 `0x120`。`h` 是一个**双重指针**，意思是顺着它跟两次应当能到达一个 32 位无符号整数：
  * `h` 的值是 `0x120`。
  * （“跟一次”）`*h` 访问地址 `0x120` 处的值，这个值本身又是一个地址 `0x100`。
  * （“跟两次”）`**h` 就是 `*(*h)`，它访问地址 `0x100` 处的值，也就是那个 32 位无符号整数 `50`。
* 第 4 行，右边：`*h + 1` 给 `0x100` 加一。这个值是有_类型_的：它是一个 32 位无符号整数的地址。因此给 `0x100` 加一得到下一个这种值的地址，即 `0x104`。
* 第 4 行，左边：把值 `0x104` 赋给 `h` 所指的东西，也就是 `0x120` 处的值。换句话说，内存地址 `0x120` 处的值被更新为 `0x104`。
* 第 10 行，返回时（@fig-pointer-handles-success 下图）：内存中的更新保留了下来！
:::
