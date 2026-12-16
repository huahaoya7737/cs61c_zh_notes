---
title: "循环"
---

## 学习目标

* 把 C 的循环翻译成 RISC-V 汇编指令。
* 在汇编里看到一个 `for` 循环。


::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/OWxcAqFNkpo
:width: 100%
:title: "[CS61C FA20] 第 08.3 讲 - RISC-V lw、sw、决策 I：决策"

8:50 开始
::::


:::{hint} 学会一个循环，就学会了所有循环


C 里有好几种循环：`while`、`for`、`do-while`。

你可能在 CS 61A 那样更早的课里记得：每种循环结构都能改写成另一种循环（拿 for 循环和 while 循环试试）。等我们学会用一种循环写条件分支，就能把同样的分支办法用到所有循环上。

:::

下面我们详细讲 `for` 循环的实现，其余的循环留给你以后参考。

## C 代码

下面这个 C 循环把数组 `arr` 中的 20 个整数加起来，结果存到 `sum` 里。

(code-c-for-loop)=
:::{code} c
:linenos:

int arr[20];
... // 用数据填满 arr
int sum = 0;
for (int i=0; i<20; i++) {
    sum += arr[i];
}
// ...
:::

在汇编里实现循环，和在 C 里用 `goto` [语法](#sec-goto-warning)写循环很像。点开看看怎么用 `goto` 和[标签](#sec-labels)改写上面的循环。

::::{note} 点开看 `goto` 循环
:class: dropdown

(code-goto-for-loop)=
:::{code} c
:linenos:
      int arr[20];
      …
      int sum = 0;
      int i = 0;
Loop: if(i >= 20) goto End
      sum += arr[i];
      i++;
      goto Loop
End:  // …
:::

(sec-goto-warning)=
:::{warning} `goto` 不是好的 C 编程习惯
在真实的 C 代码里别写 `goto`！原因见本页[附录](#sec-appendix-goto)。
:::

::::


## RISC-V 翻译

下面是[原来那段 C 代码](#code-c-for-loop)的完整汇编翻译。

(code-for-loop-rv)=
```{code} bash
    add   x9  x8  x0
    add  x10  x0  x0
    add  x11  x0  x0
    addi x13  x0  20
Loop:
    bge  x11 x13 End
    lw   x12  0(x9)
    add  x10 x10 x12
    addi  x9  x9   4
    addi x11 x11   1
    j Loop
End:
    ...
```

### 寄存器分配

:::{tip} 快速检验

顺着代码走一遍时，试着想清楚用到的寄存器编号与[原来那段 C 代码](#code-c-for-loop)里的局部变量是怎么对应起来的。

读[上面的汇编](#code-for-loop-rv)，把左边的寄存器与右边的一个 C 表达式配对。

| 寄存器 | C 表达式 |
| :--: | :-- |
| **1.**   `x8` | **A.** `sum` |
| **2.**  `x11` | **B.** `i` |
| **3.**   `x9` | **C.** `20` |
| **4.**  `x12` | **D.** `arr[0]` |
| **5.**  `x10` | **E.** `&arr[0]` |
| **6.**  `x13` | **F.** `arr[i]` |
| | **G.** `&arr[i]` |

**提示**：寄存器 `x8` 保存 `arr` 的地址。

:::

:::{note} 显示答案
:class: dropdown

看答案时对照[上面的汇编](#code-for-loop-rv)。

1. 寄存器 `x8` 保存 `&arr[0]`，即 `arr` 第一个元素的地址（等价于 `arr` 的地址）。
1. 寄存器 `x11` 保存 `i`，也就是循环变量。线索来自 `Loop` 之前那条 `add x11 x0 x0` 指令，以及跳回 `Loop` 开头之前那条 `addi x11 x11 1` 指令。
1. 寄存器 `x9` 保存 `&arr[i]`，即 `arr` 当前元素的地址。线索来自第一条指令 `add x9 x8 x0`，以及跳回 `Loop` 开头之前那条**整数指针算术**指令 `add x9 x9 4`。
1. 寄存器 `x12` 保存 `arr[i]`，即 `arr` 的当前元素（是值，不是地址）。线索来自用 `lw x12 0(x9)` 对它做的“初始化”[^wording]，以及它在循环里的使用 `add x10 x10 x12`。
1. 寄存器 `x10` 保存 `sum`，即 `sum` 的当前值。线索是 `Loop` 里那条单独出现的 `add x10 x10 x12` 指令。
1. 寄存器 `x13` 里放的是立即数 `20`，由 `addi x13 x0 20` 设定。这个值用在 `bge` 分支指令里，而分支指令比较的必须是**寄存器**。

[^wording]: 注意，物理寄存器一直都在，所以寄存器是没法“初始化”的。在执行 `lw` 指令之前，`x12` 里只是别的数据；执行 `lw` 之后，`x12` 里保存的就是这段指令序列需要的那几位。
:::


### 逐行讲解

再看一遍汇编，这次带注释。把鼠标悬停在上面可以对照[原来那段 C 代码](#code-c-for-loop)。

```{code} bash
:linenos:
    add   x9  x8  x0 # &arr[0]
    add  x10  x0  x0 # sum = 0
    add  x11  x0  x0 # i=0
    addi x13  x0  20
Loop:
    bge  x11 x13 End # 如果 i >= 20，就分支
    lw   x12  0(x9)
    add  x10 x10 x12 # sum += arr[i]
    addi  x9  x9   4 # &arr[i+1]
    addi x11 x11   1 # i++
    j Loop
End:
    ...
```

**第 1 行**。`add x9 x8 x0`。把第一个（也就是第零个）元素放到寄存器 `x9` 里。

**第 2 行**。`add x10 x0 x0`。在寄存器 `x10` 里把 `sum` 初始化为 0。[^wording-2]

[^wording-2]: 寄存器 `x10` 并没有被“初始化”；它只是一个存放位的物理存储位置。我们说“初始化”，指的是 C 变量。这里，寄存器 `x10` 被用来保存 `sum` 变量的值；被初始化为 0 的是 `sum` 这个变量。

**第 3 行**：`add x11 x0 x0`。在寄存器 `x11` 里把循环变量 `i` 初始化为 0。

**第 4 行**：`addi x13 x0 20`（`li x13 20`）。把值 `20` 放到寄存器 `x13` 里，供分支指令使用。

**第 5–6 行**：`bge x11 x13 End`。如果当前循环变量大于或等于 20，就分支到第 13 行的 End 指令。

* 若 `R[x11] >= R[x13]` 为真，`bge` 就退出循环。
* 否则若为假，则 `i < 20`，于是继续在循环里执行。
* 注意，标签 `Loop` 和 `End` 并不是指令；它们绑定在指令地址上（也就是说，`Loop` 就是 `bge` 指令的地址）。

**第 7 行**：`lw   x12  0(x9)`。取出 `arr[i]` 的值，放到寄存器 `x12` 里。

**第 8 行**：`add  x10 x10 x12`。把 `arr[i]` 加到寄存器 `x10` 里的当前和上；把结果写回寄存器 `x10`。

**第 9 行**：`addi  x9  x9   4`。取出下一个元素的地址，即 `&arr[i+1]`。把寄存器 `x9` 里的字节地址加上 4（`sizeof(int)` 是 4）。

**第 10 行**：`addi x11 x11 1`。把 `i` 加一。分支指令的比较需要它。

**第 11 行**：`j Loop` 跳回分支指令。

**第 12 行**：如果能执行到这条指令，说明我们已经退出循环了。

### 运行演示

你可以在 Venus 这样的 RISC-V 模拟器里运行下面的演示。

:::{note} `arr20.s`
:class: dropdown

```bash
.data
output: .word   1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20

.text
    # `output` 是一个指向 int 数组的指针
    # 把 x8 设为 `output`
    la    x8 output

    add   x9  x8  x0
    add  x10  x0  x0
    add  x11  x0  x0
    addi x13  x0  20
Loop:
    bge  x11 x13 End
    lw   x12  0(x9)
    add  x10 x10 x12
    addi  x9  x9   4
    addi x11 x11   1
    j Loop
End:
    mv a0 x10
    jal print_int

    # 给 ecall 传 10 会终止程序
    li a0 10
    ecall

# 打印一个整数
# 输入值：a0：要打印的整数
# 不返回任何东西
print_int:
    # 要打印一个整数，我们需要在 a0 设为 1 的情况下发起 ecall
    # 将要被打印的东西存放在寄存器 a1 里
    # 这一行把要打印的整数复制到 a1
    mv a1 a0
    # 把寄存器 a0 设为 1，这样 ecall 才会打印
    li a0 1
    # 打印这个整数
    ecall
    # 返回调用它的函数
    jr ra
```

:::

## 控制结构归约

我们介绍一些“goto 式”（嘿嘿）的办法，把常见的循环归约成更容易直接翻译成汇编的结构。

### `if` 条件

看下面这段 C 代码。这里的归约用了[例 1](#sec-branch-ex1)和[例 2](#sec-branch-ex2)里的思路：用一条 `goto` 语句把条件翻过来。

```c
if(cond) {
    line1;
    line2;
}
line3;
```

:::{note} 显示归约
:class: dropdown

```c
if(!cond) goto AfterIf;
line1;
line2;

AfterIf:
    line3;
```
:::


### `while` 循环

```c
while(cond) {
    line1;
    line2;
} 
line3;
```

:::{note} 显示归约
:class: dropdown

```c
Loop:
    if(!cond) goto AfterLoop;
    line1;
    line2;
    goto Loop;

AfterLoop:
    line3;
```
:::

### 带 `break` 的 `while` 循环

下面这段代码里，`break` 归约成一条 `goto` 语句：

```c
while(true) {
    line;
    break;
}
line;
```

:::{note} 显示翻译
:class: dropdown

```c
while(true) {
    line;
    goto AfterWhile;
}
AfterWhile:
    line;
```

:::

### `for` 循环

```c
for(startline;cond;incline) {
    line1;
    line2;
} 
line3;
```

我们建议先把 `for` 循环翻译成等价的 `while` 循环：

```c
startline;
while(cond) {
    line1;
    line2;
    incline;
} 
line3;
```

最后再用 `goto` 归约。

:::{note} 显示归约
:class: dropdown

```c
startline;

Loop:
    if(!cond) goto AfterLoop
    line1;
    line2;
    incline;
    goto Loop

AfterLoop:
    line3;
```
:::

### `do-while` 循环

C 代码是：

```c
do {
    line1;
    line2;
} while(cond)
line3;
```

:::{note} 显示归约
:class: dropdown

```c
Loop:
    line1;
    line2;
    if(cond) goto Loop;
 
line3;
```
:::


(sec-appendix-goto)=
## 附录：`goto`

在 C 中，`goto Label;` 语句把下一条要执行的行设为[标有](#sec-labels) `Label` 的那一行。这个被标号的行可以在程序里的任何其他地方。


(sec-goto-warning-2)=
:::{warning} `goto` 不是好的 C 编程习惯
在真实的 C 代码里别写 `goto`！

[goto](https://en.wikipedia.org/wiki/Goto)的用法在早期编程语言中曾经很流行，大概是因为它反映了汇编语言执行指令的方式。如今，现代 C 和更高级的语言提倡用 `if-else`、`for` 和 `while` 循环等结构化控制流语句。
:::

@fig-goto-xkcd 给了我们一个幽默的（虽说可能是虚构的）理由，说明为什么在 C 编程里不该用 `goto`。

:::{figure} images/goto-xkcd.png
:label: fig-goto-xkcd
:alt: "四格 xkcd 漫画：一位程序员没有重构代码，而是选择了 goto main_sub3；编译之后，一只伶盗龙袭来；这个笑话是在警告不要随意使用 goto。"
:align: center
:width: 80%

用 `goto` 可能招来伶盗龙的袭击。（[xkcd](https://xkcd.com/292/)，[explainxkcd](https://www.explainxkcd.com/wiki/index.php/292:_goto)）
:::

尽管如此，我们还是分享几个 C 里的 `goto` 例子，给那些想多练练“更适合直接翻译成汇编”的代码的同学。我们建议你带着一点保留地看待这些例子。

### `malloc` 例子

看下面这段代码。我们想改写它，以便在任何一次 `malloc` 调用失败、返回 `NULL` 时作出处理。

```c
int* a = malloc(sizeof(int)*1000);
int* b = malloc(sizeof(int)*1000000);
int* c = malloc(sizeof(int)*1000000000);
FILE* d = fopen(filename);
```

下面这段代码是一种尝试，不过它没有释放在失败之前已经 `malloc` 出来的块。

```c
int* a = malloc(sizeof(int)*1000);
if(a == NULL) allocation_failed();
int* b = malloc(sizeof(int)*1000000);
if(b == NULL) allocation_failed();
int* c = malloc(sizeof(int)*1000000000);
if(c == NULL) allocation_failed();
FILE* d = fopen(filename);
if(d == NULL) allocation_failed();
```

最后这段代码用 `goto`，在任何一处失败时释放此前已经分配的块。

```c
int* a = malloc(sizeof(int)*1000);
if(a == NULL) goto ErrorA;
int* b = malloc(sizeof(int)*1000000);
if(b == NULL) goto ErrorB;
int* c = malloc(sizeof(int)*1000000000);
if(c == NULL) goto ErrorC;
FILE* d = fopen(filename);
if(d == NULL) {
           free(c);
ErrorC:    free(b);
ErrorB:    free(a);
ErrorA:    allocation_failed();
}
```
