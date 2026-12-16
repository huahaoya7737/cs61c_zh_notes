---
title: "链表：完整实现"
---

(sec-ll-full)=
## 学习目标

* 用 C 实现链表（linked list）这种数据结构。
* 用头文件（header，`.h` 文件）把链表的接口（interface）与其实现分离开。

我们在[上一节](#sec-ll-add-front)的基础上，为链表实现一整套完整的功能。

:::{warning} 不同的代码，不同的学习目标

这一节和[上一节](#sec-ll-add-front)的代码在链表头（head）的声明方式上不一样。这是有意为之，为的是聚焦不同的学习目标：

* [上一节](#sec-ll-add-front)练习双指针（double pointer）。
* 这一节有意把链表的定义与其实现分离开。

本节最重要的收获（takeaway）是头文件与源文件的分离。至少到 2026 年春季为止，本课程并不要求你自己定义头文件。[^temperature]

[^temperature]: 如果你好奇，[Wikibooks](https://en.wikibooks.org/wiki/C_Programming/Headers_and_libraries)上有一个内容完整、持续更新的例子，实现了一个简单的温度单位库，解释比这里给的要详细。
:::

## 链表库

在这一节里，我们要用 C 实现一个供别人使用的链表。

* **创建（create）**一个链表。
* 在链表前端**添加（add）**一个新节点（其中含有一份给定字符串的副本）。
* **打印（print）**链表中的所有字符串。
* **释放（free）**并删除整个链表。

### 头文件与源文件

理想情况下，我们希望把实现的内部细节，与我们对外公布的链表用法隔离开来。C 为这件事提供了一个简单的约定：**头文件**（`.h` 头文件）与**源文件***（`.c` 文件）。

* 头文件：声明 `struct` 名字或 `typedef`、声明函数签名等等。
* 源文件：实现函数等等。

这样做之后，我们可以编译源文件，然后以“头文件 + 已编译的源文件二进制”的形式分发我们的链表。另一个程序员只需要包含这个头文件（例如 `#include <linked_list.h>`），而不需要重新编译那份源文件二进制。

关于这个编译与链接（linking）的过程，我们会在后面某一章讨论。

## 规定接口：`linkedlist.h`

为了避免污染全局命名空间，我们给函数名加上 `list_` 前缀。下面这个头文件定义了链表的接口：

(card-ll-header)=
:::{card}
头文件：`linkedlist.h`
^^^

```{code} c
:linenos:
#ifndef LINKEDLIST_H
#define LINKEDLIST_H

typedef struct _node node_t;           // 前向声明
typedef struct _linked_list linked_list_t;  // 不透明的链表类型

// 创建一个新的空链表
linked_list_t* list_create(void);

// 在链表前端添加一个节点
void list_add_front(linked_list_t *list, const char* data);

// 打印链表
void list_print(const linked_list_t *list);

// 释放链表及其所有相关内存
void list_free(linked_list_t *list);

#endif
```

:::

说明：

* 第 1-2 行：这两个宏防止重复包含，例如防止项目里多个 C 文件都包含这个头文件。
* 第 4 行：这是一个**前向**声明（forward declaration）。之所以叫“前向”，是因为我们还没有定义 `struct _node`（我们在源文件里连同其实现一起定义它）。
* 第 4-5 行：结构体名 `struct _node` 和 `struct _linked_list` 是**不透明**的（opaque），因为库的使用者不需要显式地使用 `_node` 和 `_linked_list`，这也是我们在名字前面加 `_` 的原因。

## 实现：`linkedlist.c`


(card-ll-source)=
:::{card}
源文件：`linkedlist.c`
^^^

```{code} c
:linenos:

#include "linkedlist.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct _node {
   char *data;
   node_t *next;
};

struct _linked_list {
   node_t *head;
};

// 创建一个新的空链表
linked_list_t *list_create(void) {
   linked_list_t *list = malloc(sizeof(linked_list_t));
   if (!list) return NULL;
   list->head = NULL;
   return list;
}

// 在前端添加一个节点，假设链表不为 NULL
void list_add_front(linked_list_t* list, const char* data) {
   node_t* node = malloc(sizeof(node_t));
   if (NULL == node) { printf("Error in list_add_front: Couldn't allocate node_t\n"); exit(1);}
   node->data = (char *) malloc(strlen(data) + 1); // 多出来的一个字节
   if (NULL == node->data) { printf("Error in list_add_front: Couldn't allocate string\n"); exit(1);}
   strcpy(node->data, data);
   node->next = list->head;
   list->head = node; // 与之前不同
}

// 打印链表
void list_print(const linked_list_t *list) {
   node_t *current = list->head;
   while (current) {
       printf("%s -> ", current->data);
       current = current->next;
   }
   printf("NULL\n");
}

// 释放链表存储以及数据
void list_free(linked_list_t *list) {
   node_t *current = list->head;
   while (current) {
       node_t *next = current->next;
       free(current->data);
       free(current);
       current = next;
   }
   free(list);
}
```

:::

说明：

* 第 6 - 13 行：由于头文件里已经定义了 `typedef`，我们在函数声明里可以直接使用 `typedef` 名。不过，`struct _node` 和 `struct _linked_list` 的定义仍然必须用它们那不透明的 `struct` 名字。
* 第 31 行：如前所述，这个实现与[上一节](#sec-ll-add-front)的 `add_to_front` 略有不同。
* 第 49-50 行：我们必须先释放堆上分配的 `data` 字符串，再释放节点 `current` 本身，顺序不能反过来。这样做可以避免我们在释放 `current` 之后又去使用它。

## 使用：`list_demo.c`

现在我们就在下面的程序里用一用这个链表接口。


(card-ll-demo)=
:::{card}
示例程序 `list_demo.c`
^^^

```{code} c
:linenos:
#include "linkedlist.h"
#include <stdio.h>

int main(void) {
   linked_list_t *list = list_create();
   if (NULL == list) { printf("Error in main: Couldn't allocate linked_list_t`\n"); return(1);}

   list_add_front(list, "Alice");
   list_add_front(list, "Bob");
   list_add_front(list, "Cara");

   list_print(list);  // Cara -> Bob -> Alice -> NULL

   list_free(list);
   return 0;
}
```

:::

说明：

* 第 1 行：我们没有包含 `linkedlist.c` 这个源文件！只要包含头文件 `linkedlist.h`，就足以把 `main` 里需要用到的结构体和函数名前向声明好。
* 第 4 行：`main` 参数里的 `void` 表示 `main` 不接收任何命令行参数。[^main-void]

[^main-void]: 这样的声明是否比 `int main()` 之类的写法更好，是有争议的。参见[StackOverflow](https://stackoverflow.com/questions/12225171/difference-between-int-main-and-int-mainvoid)。

### 运行演示

下面的演示仅供参考。

```bash
$ ls
linkedlist.c linkedlist.h list_demo.c Makefile
$ make
gcc -Wall -Wextra -std=c17 -c list_demo.c -o list_demo.o
gcc -Wall -Wextra -std=c17 -c linkedlist.c -o linkedlist.o
gcc -Wall -Wextra -std=c17 -o list_demo list_demo.o linkedlist.o
$ ./list_demo 
Cara -> Bob -> Alice -> NULL
```

我们并不要求你在本课程里写 Makefile，所以如果你好奇，就点开下面这个。

:::{note} 展开查看 `Makefile` 的内容
:class: dropdown

```bash
# 编译器
CC = gcc

# 编译器选项
CFLAGS = -Wall -Wextra -std=c17

# 目标可执行文件
TARGET = list_demo

# 源文件
SRC = list_demo.c linkedlist.c

# 目标文件（把 .c 换成 .o）
OBJ = $(SRC:.c=.o)

# 默认规则
all: $(TARGET)

# 把目标文件链接成可执行文件
$(TARGET): $(OBJ)
	$(CC) $(CFLAGS) -o $(TARGET) $(OBJ)

# 把 .c 文件编译成 .o 并生成依赖
%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

# 包含依赖文件（如果存在）
-include $(DEP)

# 清理构建产物
clean:
	rm -f $(OBJ) $(TARGET) $(DEP)
```
:::

## 小结

我们可以用 C 实现库的 API（application program interface，应用程序接口）。

* `.h` 文件里的头文件规定了 API。注意你的命名，别把全局命名空间弄乱！
* 在 `.c` 文件里实现 API（这些文件应当 `#include` 那个 `.h` 文件）
* 在其它 `.c` 文件里使用它们（这些文件同样应当 `#include` 那个 `.h` 文件）
