---
title: "6.4 CAL 示例：Hello World"
subtitle: "翻译：编译器、汇编器、链接器"
---

(sec-call-example)=
## 学习目标

* 能够判断某条汇编指令被翻译成机器码发生在 Compile、Assemble、Link 中的哪一步。
* 看一个端到端（end-to-end）的示例：把 `hello.c` 程序翻译成 `a.out` 可执行文件。
* 能够认出汇编指示符。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/ZG8CSM0CaM4
:width: 100%
:title: "[CS61C FA20] 第 13.6 讲 - 编译、汇编、链接、加载：示例"
:::

::::

我们用一个 `hello_world` 例子来描述程序的翻译过程（Compile、Assemble、Link）。

:::{hint} 快速检查

对下面这两条汇编指令，过程中到哪一步时全部机器码位才都确定下来？

1. `add  x6 x7 x8`
1. `jal  x1 fprintf`

编译之后、汇编之后、链接之后，还是加载之后？

:::

:::{note} 显示答案

1. `add  x6 x7 x8` 汇编之后。不需要解析任何地址。
1. `jal  x1 fprintf` 链接之后。`fprintf` 是外部函数（C 的 `stdio.h`）

:::

## 编译器：`hello.c` $\rightarrow$ `hello.s`

`hello.c`：

```{code} c
:linenos:
#include <stdio.h>
int main() {
    printf("Hello, %s\n", "world");
    return 0;
}
```

`hello.s`：
(code-hello-s)=
```{code} c
:linenos:
.text
    .align 2
    .global main
main:
    addi sp sp -4
    sw   ra 0(sp)
    la   a0 str1
    la   a1 str2
    call printf
    lw   ra 0(sp)
    addi sp sp 4
    li   a0 0
    ret
.section .rodata
    .balign 4
str1:
    .string "Hello, %s!\n"
str2:
    .string "world"
```

注意这里有很多**伪指令**：`la`、`call`、`li`、`ret` 等。

:::{note} 点击展开指示符
:class: dropdown

* 第 1 行，`.text`：进入 `text` 段
  * 第 2 行，`.align`：把代码对齐到 2*2 字节
  * 第 3 行，`.global`：声明全局符号 main
* 第 14 行，`section`：进入只读的 `data` 段
  * 第 15 行，`balign`：把数据段对齐到 4 字节
  * 第 17 行，`.string`：以 null 结尾的字符串
  * 第 19 行，`.string`：以 null 结尾的字符串

更多[指示符](#sec-directives)：

| 指示符 | 描述 |
| :--- | :--- |
| `.text` | 把后续内容放进用户的文本段（机器码） |
| `.data` | 把后续内容放进用户的数据段（源文件数据的二进制形式） |
| `.globl sym` | 声明 sym 为全局，可被其他文件引用 |
| `.string str` | 把字符串 str 存进内存，并以 null 结尾 |
| `.word` | 把 n 个 32 位量依次存入连续的内存字（word） |

:::

:::{note} 点击展开标签
:class: dropdown

* 第 4 行，`main`
* 第 16 行，`str1`
* 第 18 行，`str2`
:::

## 汇编器：`hello.s` $\rightarrow$ `hello.o`

汇编器的输出是一个二进制形式的目标文件：

```bash
     ... ff010113 00112623 00000537
00050513 000005b7 00058593 000080e7
00c12083 01010113 00000513 00008067 ...
```

### 文本段

这样不太看得懂，所以我们把其中一些组成部分讲得更细。下面是翻译 `hello.o` 中 `main` 部分的文本段。需要时可以对照 [`hello.s`](#code-hello-s)。

(code-hello-o)=
```{code} bash
00000000 <main>:
0:  ffc10113 addi sp sp -4
4:  00112023 sw   ra 0(sp)
8:  00000537 lui  a0 0x0
c:  00050513 addi a0 a0 0
10: 000005b7 lui  a1 0x0
14: 00058593 addi a1 a1 0
18: 000080e7 jalr ra 0
1c: 00012083 lw   ra 0(sp)
20: 00410113 addi sp sp 4
24: 00000513 addi a0 zero 0
28: 00008067 jalr ra
```

:::{note} 如何读每一行
:class: dropdown

* 冒号左边，例如 `10`：该指令在模块内的相对地址
* 8 位十六进制数，例如（`000005b7`）：32 位宽的机器码，可能含有占位符
* 汇编指令，例如（`lui a1 0x0`）：汇编指令，可能含有占位符
:::

伪指令在可行的地方都被替换掉了。
* `la`[^la] 被替换成 `lui` 和 `addi`
* `call` 被替换成 `jalr`

[^la]: CS61C 的参考卡片（refcard）说 `la` 伪指令解析成一条 `auipc` 和一条 `addi`，这意味着 `la` 总是 PC 相对地址。但是，伪指令到真实指令的这种解析取决于 RISC-V 编译器。在 gcc 里，你可以用 -fpic 或 -fno-pic 标志来指定相对寻址还是绝对寻址（[来源一](https://michaeljclark.github.io/asm.html)、[来源二](https://github.com/gcc-mirror/gcc/blob/master/gcc/config/riscv/riscv.h)）。我怀疑在这个例子里，我们用的是绝对寻址，为的是完整演示地址占位符。更进一步的探究，我留给以后的 CS61C 老师。

这些机器码里含有取值为零的**地址占位符**（例如 `lui a1 0x0` 的机器码是 `000005b7`），表示还有未解析的引用留给链接器去解析。

### 符号表

下面这些内容在文件里本来是二进制，我们用表格来展示：

:::{table} `hello.o` 的符号表
:label: tab-hello-symbol-table

| 标签 | 地址（在模块的段内） | 类型 |
| :-- | :-- | :-- |
| `main` | `0x00000000` | 全局 text |
| `str1` | `0x00000000` | 局部 data |
| `str2` | `0x0000000c` | 局部 data |

:::

### 重定位表

下面这些内容在文件里本来是二进制，我们用表格来展示：

:::{table} `hello.o` 的重定位表
:label: tab-hello-relocation-table

| 地址 | 类型 | 依赖项 |
| :-- | :-- | :-- |
| `0x00000008` | `lui `| `%hi(str1)` |
| `0x0000000c` | `addi` | `%low(str1)` |
| `0x00000010` | `lui` | `%hi(str2)` |
| ... | ... | ... |

:::

## 链接器：`hello.s` $\rightarrow$ `a.out`

下面是 `a.out` 可执行文件的一部分：

```{code} bash
000101b0 <main>:
  101b0: ffc10113 addi sp sp -4
  101b4: 00112023 sw   ra 0(sp)
  101b8: 00021537 lui  a0 0x21
  101bc: a1050513 addi a0 a0 -1520 # 20a10 <str1>
  101c0: 000215b7 lui  a1 0x21
  101c4: a1c58593 addi a1 a1 -1508 # 20a1c <str2>
  101c8: 288000ef jal  ra 10450    # <printf>
  101cc: 00012083 lw   ra 0(sp)
  101d0: 00410113 addi sp sp 4
  101d4: 00000513 addi a0 zero 0
  101d8: 00008067 jalr ra
```

* 把所有 .o 文件压合到一起
* 更新符号表
* 对重定位表中的每一项：
  * 用真实地址替换占位符
  * 更新机器码。注意 `lui` 的高位立即数被加了 1；参见[前面一节](#sec-li-lui)关于 U 型（U-Type）指令格式和 `li` 伪指令的内容。
