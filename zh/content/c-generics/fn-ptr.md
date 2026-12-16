---
title: "函数指针"
---

:::{warning} ⚠️⚠️⚠️ 在找 IEC 前缀？
像 MiB、GiB 这样的 IEC 前缀严格来说不属于 C 的内容，但这一讲里讲到了。它们放在侧边栏最下方：[IEC 前缀与十进制前缀](#sec-iec-prefixes)。
:::


## 学习目标

* 理解函数指针的语法。
* 声明并初始化函数指针，以及调用函数指针所指向的函数。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/PlIYbp0fgY4
:width: 100%
:enumerated: false
:title: "第 04.4 讲 - C 入门：指针、数组、字符串：函数指针示例"
:::
::::


### 函数指针

在[前面一章](#sec-pointers)里，我们简单提过**函数指针（function pointer）**。

```c
int (*fn) (void *, void *) = &foo;
(*fn)(x, y);
```

第一行里，`fn` 是一个接受两个 `void *` 指针、返回一个 `int` 的函数。通过这个声明，我们把它设为指向函数 `foo`。第二行则用参数 `x` 和 `y` 调用这个函数。

函数指针让我们可以定义**高阶函数（higher-order function）**，比如 map、filter 和泛型排序。

通常一个指针只能指向一种类型。在[后面一章](#sec-generics)我们会讨论 `void *` 指针，也就是能指向任何东西的**泛型指针（generic pointer）**。这门课里我们会克制地使用泛型指针，好帮助避免程序 bug……还有安全问题……以及别的一些麻烦……话虽如此，在用 C 标准库（`stdlib`）里的内存管理函数时，我们还是会遇到泛型指针。

## 示例代码与输出

这个程序实现了 `mutate_map`，它把给定的函数映射到 `int` 数组的每个元素上。值得注意的是，`mutate_map` 定义了一个函数指针参数。

(card-code-fn-ptr)=
:::{card}
示例程序 `map_func.c`
^^^
(code-fn-ptr)=
```{code} c
:linenos:
#include <stdio.h>

/* 把函数映射到 int 数组上 */
void mutate_map(int arr[], int n, int(*fp)(int)) {
    for (int i = 0; i < n; i++)  
        arr[i] = (*fp)(arr[i]);
}

/* 打印 int 数组 */
void print_array(int arr[], int n) {
    for (int i = 0; i < n; i++)  
        printf("%d ", arr[i]);
    printf("\n");
}

int multiply2 (int x) {  return  2 * x;    }
int multiply10(int x) {  return 10 * x;   }

int main() {
    int arr[] = {3,1,4}, n = sizeof(arr)/sizeof(arr[0]);
    print_array(arr, n);

    mutate_map(arr, n, &multiply2);
    print_array(arr, n);

    mutate_map(arr, n, &multiply10);
    print_array(arr, n);

    return 0;
}
```

:::

这段代码把整数数组 `arr` 乘以二，然后再把 `arr` 乘以十，靠的是对 `mutate_map` 的两次连续调用。两次 `mutate_map` 调用分别传入指向 `multiply2` 和 `multiply10` 的不同函数指针。

运行编译出来的 `map_func` 可执行文件（executable），会得到下面的输出：

```bash
$ ./map_func
3 1 4 
6 2 8 
60 20 80 
```

:::{note} 更多讲解
:class: dropdown

* **第 4 行：声明参数 `fp`。** `fp` 参数是一个函数指针。它接受一个 `int` 参数，返回一个 `int`。
* **第 23、26 行：传入函数指针参数。** 第 23 行和第 26 行的函数调用分别把 `multiply2` 和 `multiply10` 作为函数指针参数传进去。取地址运算符（`&`）是为了可读性才写的，严格来说并不需要。[^fn-reference]
* **第 6 行：调用 `fp`。** 语法 `(*fp)(arr[i])` 调用 `fp` 所指向的函数，并传入参数 `arr[i]`。和前面一样，解引用运算符（`*`）是为了可读性才写的，对函数指针来说严格来说并不需要。[^fn-reference]

:::

[^fn-reference]: `(*fp)(arg)` 和
`fp = &fname` 属于风格上的选择，C 标准并不要求这么写。不过为了可读性，强烈建议这么写。StackOverflow 上有[多篇](https://stackoverflow.com/questions/7518815/function-pointer-automatic-dereferencing)关于这个话题的[文章](https://stackoverflow.com/questions/7518815/function-pointer-automatic-dereferencing)。
