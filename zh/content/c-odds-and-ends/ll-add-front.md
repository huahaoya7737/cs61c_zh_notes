---
title: "链表：add_front"
---

(sec-ll-add-front)=
## 学习目标

* 编写在动态内存中使用结构体（struct）和 typedef 的代码
* 练习用 `malloc` 在堆（heap）上分配内存
* 编写使用双指针（double pointer）作为参数的函数

在这一节和[下一节](#sec-ll-full)中，我们来看一个例子：用结构体、指针和动态内存（堆）实现一个存放 C 字符串的链表（linked list）。

:::{warning} 不同的代码，不同的学习目标

这一节和[下一节](#sec-ll-full)的代码在链表头（head）的声明方式上不一样。这是有意为之，为的是聚焦不同的学习目标：

* 这一节练习双指针。
* [下一节](#sec-ll-full)有意把链表接口（interface）的定义与其实现分离开。

:::

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/sJaSIlZzBPk?si=4Ar6Alh95EZZrdg
:width: 100%
:enumerated: false
:title: "[CS61C FA20] 第 05.2 讲 - C 内存管理：链表示例"
:::

::::

本讲义讨论的代码与课堂视频有细微差别：

* 命名约定已更新为更接近 C 的风格（例如 `snake_case`；typedef 一律以 `_t` 结尾）
* 讲义代码呈现的是一个比较贴近真实的链表场景：`head` 指针在 `main` 中声明，然后通过 `add_to_front` 函数更新（因此参数是双指针）

## `node_t` 结构体


**链表（linked list）**是一种可以递归描述的数据结构，定义见[下文](#code-ll-def)：

(code-ll-def)=
```{code} c
:linenos:
typedef struct _node node_t;
struct _node {
    char *data;
    node_t *next;
};
```

每个 `node_t` 有两个字段：`data`，它有一个指针（也就是说，节点“存着”一个字符串）；以及 `next`，它是指向另一个 `node_t` 的指针。这种递归结构意味着：一个节点的 `next` 指针指向另一个 `node_t`，后者又指向再下一个 `node_t`，如此下去，直到最后一个节点的 `next` 成员为 `NULL`，表示链表结束。

为了让代码更干净，我们用了 `typedef`。第 1 行把 `node_t` 声明为 `struct _node` 的别名——此时 `struct _node` 只是被前向声明，还没有定义。从第 2 行开始，才定义 `struct _node` 的各个字段。[^typedef-struct]

[^typedef-struct]: 关于 `typedef` 与 `struct` 的约定，可以读[StackOverflow](https://stackoverflow.com/questions/71270954/how-to-properly-use-typedef-for-structs-in-c)上的讨论。

## 链表代码：`add_to_front`

我们来看一段向已有链表添加字符串的代码。

在[下文](#code-ll-add)的代码中，`head` 被定义为指向链表第一个节点的指针。链表一开始是空的，也就是 `head` 什么都不指（`NULL`）。然后，第 4 行调用 `add_to_front`。从这个调用返回之后，我们期望 `head` 现在指向一个节点，而这个节点里存着传入字符串的一份*副本*。[^ll-str-malloc]

[^ll-str-malloc]: 学生常问：为什么 `add_to_front` 要新建一个节点、让它指向字符串的*副本*？字符串本来就已经存在了，为什么不直接指向它？我的看法是：`add_to_front` 在创建一个新节点，理想情况下这个节点的数据应该归它自己管。如果我们把节点内存的分配与释放都交给节点函数来做，那么节点数据里出现悬空指针（dangling pointer）的风险就降低了。最后，大多数链表的应用都要修改节点数据；我们先把字符串常量复制到动态内存中，才好修改它。

(code-ll-add)=

```{code} c
:linenos:

# include <string.h>
int main() {
  node_t *head = NULL;
  add_to_front(&head, "abc");
  …  // 在这里释放节点和字符串…
}

void add_to_front(node_t **head_ptr, char *data) {
  node_t *node = (node_t *) malloc(sizeof(node_t));
  node->data = (char *) malloc(strlen(data) + 1); // 多出来的一个字节
  strcpy(node->data, data);  // strcpy 也会复制空终止符
  node->next = *head_ptr;
  *head_ptr = node;
}
```

考虑上面的 `add_to_front` 函数。这个函数接收两个指针：一个指向链表（**双指针** `node_t **head_ptr`），一个字符串 `char * data`。
回想一下，指针是一种轻量的方式，用来把数据传进函数，即使链表或字符串本身相当大。

但为什么要用双指针？我们一行一行地跟踪代码，之后再来讨论这个问题。

### [第 4 行](#code-ll-add)：`main`

传入的第一个参数是一个地址（`&head`）；换句话说，`head_ptr` 是*指向* `head` 的**指针**。传入的第二个参数是一个字符串常量（即只读数组）。虽然 C 是值传递（pass-by-value），但数组参数会退化成指向首元素的指针，所以 `data` 是指向字符串常量中第一个字符的指针。

:::{figure} images/ll-line04.png
:label: fig-ll-line04
:width: 100%
:alt: "add_to_front 的参数绑定：head_ptr 收到 head 的地址，head 当前的值是 NULL；data 指向字符串常量 abc，其末尾有一个空终止字节。"

`add_to_front` 的参数赋值
:::

### [第 9 行](#code-ll-add)：为新节点分配堆空间

这个 `malloc` 调用在动态内存（即堆）中创建了一个新的 `node_t` 结构体。在示意图里，`node` 指向堆地址 `0x300` 处新分配的 `node_t`。此时，这个节点的内容——无论是 `data` 还是 `next` 字段——都是垃圾值，因为 C 不会替你初始化它们。

:::{figure} images/ll-line09.png
:label: fig-ll-line-09
:width: 100%
:alt: "节点分配之后，局部指针 node 保存了新 node_t 的堆地址 0x300，该节点的 data 与 next 字段仍未初始化。"

第 9 行
:::

### [第 10 行](#code-ll-add)：为新节点的字符串分配堆空间

等号右边：这个 `malloc` 调用在动态内存中创建了一个新的字符数组。在复制字符串之前，我们先在堆上给它腾出位置[^ll-str-malloc]。

字符串被定义为以空终止的字符数组；因此给字符串 `malloc` 空间永远是 `strlen(string) + 1`。我们用 `strlen(string)` 求出字符串有多长，但要记住 `strlen` 不把空终止符算进去。如果字符串是 `"abc"`，`strlen` 会说三，但实际上你需要四个字节，才能把 `'\0'` 也放进去。

等号左边：`malloc` 返回的指针随后通过箭头记号（`node->data`）被设为 `node` 的 `data` 字段——箭头记号是基于指针的写法，顺着 `node` 找到它的 `data` 字段。

:::{figure} images/ll-line10.png
:label: fig-ll-line-10
:width: 100%
:alt: "分配字符串存储之后，node->data 被设为堆地址 0x350，它指向为 abc 和空终止符保留的四个未初始化字节。"

第 10 行
:::

### [第 11 行](#code-ll-add)：`strcpy` 复制字符串数据

一旦预留好这块未初始化的空间，我们就调用 `strcpy`（字符串复制）把值搬过去。这个调用把字符 `'a'`、`'b'`、`'c'` 以及一个空终止符复制进我们新分配的空间。[^ll-str-strcpy]

[^ll-str-strcpy]: `strcpy` 是个吓人的函数。`man` 手册里说：“`strcpy(dst, src)` 把 `src` 指向的字符串复制到 `dst` 指向的缓冲区中的字符串。程序员负责分配足够大的目标缓冲区，即 `strlen(src) + 1`。”

:::{figure} images/ll-line11.png
:label: fig-ll-line-11
:width: 100%
:alt: "strcpy 之后，node->data 处的堆字节里是 a、b、c 和空终止符，而 node->next 仍未初始化。"

第 11 行
:::

### [第 12 行](#code-ll-add)：更新新节点的 next 指针

接下来，我们设置 `node` 的 `next` 字段。这是“共享”的一个绝佳例子；新节点的 next 指针现在指向链表原来的头。注意我们用 `*head_ptr` 做解引用（它是一个指向节点的双指针）。在这里，`head_ptr` *指向* `NULL`，所以对 `head_ptr` 解引用得到地址 `NULL`，我们把它复制进结构体。

:::{figure} images/ll-line12.png
:label: fig-ll-line-12
:width: 100%
:alt: "把 *head_ptr 赋给 node->next，就把 NULL 存进了 next 字段，于是新节点成了只有一个节点的链表的尾。"

第 12 行
:::

### [第 13 行](#code-ll-add)：更新链表的头

最后，我们必须更新链表的头，它被定义为指向链表第一个节点的指针。“head”目前是 `NULL`，但应该被更新为 `0x300`，也就是我们刚刚创建的结构体的地址——按定义，这正是 `node` 所指的东西。因此，把 `*head_ptr`（`head_ptr` 所指的值）设为 `node`（0x300）就够了。

:::{figure} images/ll-line13.png
:label: fig-ll-line-13
:width: 100%
:alt: "把 *head_ptr 更新为 node，就把 0x300 写进了 head，于是链表头现在指向新分配的节点，该节点的 data 指向 abc。"

第 13 行
:::

### [第 4 行](#code-ll-add) 函数调用之后返回 `main`

回想一下，函数里声明的变量在函数退出后会被栈回收。堆上分配的 `node_t` 结构体和字符串仍然存在，但局部指针 `node` 消失了。不过，我们仍然能跟踪到刚才创建的节点，因为双指针让我们可以直接更新 `head` 变量的值。

:::{figure} images/ll-line05.png
:label: fig-ll-line-05
:width: 100%
:alt: "返回 main 之后的状态：局部变量 node 已消失，但 head 现在保存 0x300，仍然能到达堆上的节点和复制来的字符串 abc。"

在第 4 行的函数调用之后返回
:::

## 小结

这个例子展示了如何在 C 中流畅地使用结构体和指针。我们还会继续给你看更多例子，让你对内存管理的工作方式越来越熟悉。祝你好运，下一节见！
