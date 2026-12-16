---
title: "递归过程调用"
---


## 学习目标

* 识别一个过程的序言和尾声。
* 以递归过程为例，练习过程调用。
* 识别无条件跳转指令与伪指令的使用场景——特别是要知道如何跳转到过程、以及如何从过程返回。

我们建议你把 [RISC-V 绿卡](#sec-green-card)的[寄存器约定那一节](#tab-calling-convention)打开放在手边。我们还建议你参考过程调用的[基本步骤](#sec-rv-procedure-call-steps)（[重新回顾版](#sec-rv-procedure-call-steps-revisited)）。


```{embed} #sec-rv-procedure-call-steps-revisited
```

## 递归示例：`factorial`

看下面这个 `factorial` 的汇编实现。为了简洁，我们省掉了一些行；完整代码见本节末尾。

(code-factorial-recursive)=
```{code} bash
:linenos:
main:
  li a0 3
  jal ra factorial
  …
factorial:
  addi sp sp -8
  sw ra 0(sp)
  sw s0 4(sp)
  mv s0 a0
  li t0 1
  bne s0 t0 recurse
  li a0 1
  j epilogue
recurse:
  addi a0 s0 -1
  jal ra factorial
  mul a0 s0 a0
epilogue:
  lw ra 0(sp)
  lw s0 4(sp)
  addi sp sp 8
  jr ra
```

:::{hint} 快速检查
`factorial` 这个过程的序言和尾声分别对应哪些行？
:::

:::{note} 展开看答案
:class: dropdown

先从**尾声**看起，它是有标签的（第 18 行的标签 `epilogue` 对应的是第 19 行的 `lw` 指令）。第 19、20、21 行的指令把值重新加载回保存寄存器 `s0` 和返回地址 `ra`，然后递增栈指针 `sp`。最后，第 22 行的 `jr ra` 返回到调用者函数。

如果尾声是"拆台（tear down）"，那**序言**就是"搭台（set up）"。可以看到，第 6、7、8 行的指令把栈指针 `sp` 递减，并把**被调用者保存**寄存器 `s0` 和 `ra` 存到栈上，这两个寄存器在本过程中是要用到的。
:::

### 讨论题

[把鼠标悬停在这里](#code-factorial-recursive)可以看到 RISC-V 汇编。

:::{note} 展开看等价的 C 代码
```{code} c
:linenos:
// 假设是正数
int factorial(int n) {
  if (n == 1) return 1;
  int a = n * factorial(n-1);
  return a;
}
```
:::

:::{hint} 序言

1. 栈帧有多大？
1. 哪些寄存器会被保存到栈上？
:::

:::{note} 展开看答案
:class: dropdown

1. 8B
1. 我们自己的 `ra`，因为我们（可能）要做一次递归的函数调用。还有调用者的 `s0`
:::

:::{hint} 递归调用
[第 16 行](#code-factorial-recursive)：作为调用者，为什么我们发起递归调用之前要先保存 `s0`？
:::

:::{note} 展开看答案
:class: dropdown

递归的阶乘（对正数而言）计算的是 $\text{factorial}(n) = n! = n \cdot (n - 1)!$，其中 $n > 1$。$\text{factorial}(1) = 1! = 1.$

[调用约定](#sec-rv-calling-convention)意味着 `s0` 这类保存寄存器会跨递归调用被保留下来，所以我们要把实参 `a0`（也就是 $n$）复制到保存寄存器 `s0`，这样在递归调用 $(n-1)!$ 完成之后，我们还能继续用这个值。

:::

:::{hint} 临时寄存器
[第 10-11 行](#code-factorial-recursive)：我们为什么要用临时寄存器 `t0`？
:::

:::{note} 展开看答案
:class: dropdown

分支指令 `bne` 要比较两个寄存器。这条指令检查的是我们的基本情况（base case），按第 10 行看，这个基本情况就是 `1`。所以我们要把立即数 `1` 加载到寄存器 `t0` 里。[^a0-s0] [^base-case-zero]

[^a0-s0]: 既然有 `mv s0 a0` 这条指令，我们其实也可以把分支指令 `bne s0 t0 recurse` 等价地换成 `bne a0 t0 recurse`。这份代码大概是想用前一种写法来区分寄存器 `a0` 的命名约定，因为 `a0` 既是第一个函数参数、又是返回值。寄存器 `s0` 被指定为 $\text{factorial}(n)$ 里 $n$ 的值，而寄存器 `a0` 很快就要变成返回值（见第 12 行）。
[^base-case-zero]: 阶乘在数学上[定义](https://en.wikipedia.org/wiki/Factorial)在所有非负整数上，包括 $0!= 1$。课堂上的代码出于教学考虑，故意忽略了零的情况，好让你看到两个寄存器值都非零时 `bne` 的表现。
:::


:::{hint} 尾声
[第 18-22 行](#code-factorial-recursive) 我们该先恢复寄存器，还是先弹出栈帧？
:::

:::{note} 展开看答案
:class: dropdown

先恢复寄存器，它们的值存在栈上。然后，在返回调用者之前，紧接着弹出栈帧。
:::

:::{hint} [第 13 行](#code-factorial-recursive)
为什么用 `j epilogue`？为什么不用 `jr ra`？
:::

:::{note} 展开看答案
:class: dropdown

返回的时候，**被调用者**永远有责任维护调用约定：恢复保存寄存器、释放栈帧（比如把 `sp` 恢复回来）。虽然第 12、13 行表明被调用者已经到达基本情况，但基本情况同样必须在返回调用者之前把尾声做完。

:::

### 运行演示

下面的代码供参考。

:::{note} 展开看 `recursive.s`
:class: dropdown

```bash
#### 递归求阶乘
.globl factorial

.text
main:
    li a0 4
    jal ra, factorial

    addi a1, a0, 0
    addi a0, x0, 1
    ecall # 打印结果

    addi a1, x0, '\n'
    addi a0, x0, 11
    ecall # 打印换行符

    addi a0, x0, 10
    ecall # 退出

# factorial 接收一个参数：
# a0 里存放要计算阶乘的那个数
# 返回值应当存放在 a0 里

factorial:
    # 序言
    addi sp sp -8
    sw ra 0(sp)
    sw s0 4(sp)
    
    # 主体
    mv s0 a0
    li t0 1
    
    bne s0 t0 recurse
    
    # 基本情况
    li a0 1
    j epilogue
    
recurse:
    addi a0 s0 -1
    jal ra factorial
    mul a0 s0 a0

epilogue:
    lw ra 0(sp)
    lw s0 4(sp)
    addi sp sp 8
    jr ra
```

:::

:::{note} 展开看推荐的 Venus 模拟器设置
:class: dropdown

* 在 `main` 里：
  * `jal ra, factorial`（比如调用 `factorial(4)`）
  * 把 `li a0 3` 改掉，就能模拟 `factorial(3)`
* 在 `factorial` 里设断点：
  * 过程的开头，也就是 `factorial` 标签处
  * 基本情况
  * 递归调用

查看寄存器 `a0` 和 `s0` 的值；建议把寄存器值的显示方式切到 `Decimal`（十进制）视图
:::

## 另一个递归示例

看看这个！

```{code} c
:linenos:
int foo(int i) {
  if (i == 0) return 0;
  int a = i + foo(i-1);
  return a;
}
int j = foo(3);
int k = foo(100);
int m = j+k;
```

```{code} bash
:linenos:
  j main
foo:          # int foo(int i)
  addi sp sp -8 # 序言
  sw ra 0(sp)   # 序言
  sw s0 4(sp)   # 序言
  mv s0 a0      # 把 i 移进 s0
  bne s0 x0 Next # 若 i != 0，就跳过这一段
  li a0 0       # int a = 0;
  j Epilogue    # 跳到尾声
              # （以恢复栈）
Next: 
  addi a0 s0 -1 # int j = i - 1;
  jal ra foo    # j = foo(j);
  add a0 s0 a0  # int a = i + j;
Epilogue: 
  lw ra 0(sp)   # 尾声
  lw s0 4(sp)   # 尾声
  addi sp sp 8  # 尾声
  jr ra         # return a;
main:
  li a0 3       # int j = foo(3);
  jal ra foo    # 调用 foo
  mv s0 a0      # mv rd rs1 就是把 rd 设为 rs1
  li a0 100     # int k = foo(100);
  jal ra foo    # 调用 foo
  mv s1 a0      # 把返回值存进 s1
  add a0 s0 s1  # int m = j+k;
```
