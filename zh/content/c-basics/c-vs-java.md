---
title: "C 与 Java 对比"
---


## 学习目标

* 通过一个“Hello World”程序来直观理解 C 程序的结构。
* 粗略比较 C 与 Java。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/A6ELzsvVEnE?si=PjlUZ4Aisa0PJjle
:width: 100%
:title: "[CS61C FA20] 第 03.3 讲 - C 入门：C 与 Java 及 C 语法"
:::

::::

## Hello World

(hello_world_c)=
:::{card}
C 程序：`hello_world.c`
^^^

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
  printf("Hello World!\n");
  return 0;
}
```

:::

(hello_world_java)=
:::{card}
Java 程序：`hello.java`
^^^

```java
public class HelloWorld {
  public static void main(String[] args) {
    System.out.println("Hello world!");
  }
}
```

:::

### 要点

* 在 C 里，我们用 `#include` 导入库。这里导入 `stdio`，是为了用 `printf()`，它把内容打印到标准输出（在这里就是命令行）。
* 有一个 `main` 函数。
  * C 是**面向函数（function-oriented）**的；与 Java 不同，它不是某个对象的方法。
  * `main` 的返回类型不是 `void`，而是整数。
  * 按惯例，C 程序成功时返回 `0`。（主要理由是判断是否等于零更方便；这一点我们很快就回来讲）

### 运行演示

下面的说明主要供参考。细节请看[这一节](#compile-vs-interpret-sec)。

:::{note} 编译并运行 C
:class: dropdown

要运行这个程序，用命令行程序 `gcc` 来编译它。这会生成一个二进制程序，默认名字是 `a.out`（[为什么叫这个名字？](https://en.wikipedia.org/wiki/A.out#:~:text=out%20is%20a%20file%20format,'s%20PDP%2D7%20assembler.)）。然后运行这个二进制程序。

```bash
$ gcc hello_world.c
$ ./a.out
Hello World!
```

实践中，把二进制文件重命名成更有意义的名字，比如 `hello_world`：

```bash
$ gcc -o hello_world hello_world.c
$ ./hello_world
Hello World!
```

你还会发现，为我们的调试器 `gdb` 生成调试符号很有用。

```bash
$ gcc -d -o hello_world hello_world.c
$ gdb hello_world
```

:::

(c-vs-java-sec)=
## C 与 Java

下面的 @tab-c-vs-java 改编自 [C Programming vs. Java Programming](https://introcs.cs.princeton.edu/java/faq/c2java.html) 表格，该表是为普林斯顿大学计算机科学入门课程制作的。把鼠标悬停在脚注上，可以看到每一行的更多信息。

:::{table} (a) C 与 Java；(b) 相似的运算符
:label: tab-c-vs-java
:align: center

| 特性 | C | Java |
| :--- | :--- | :--- |
| 语言范式[^language-paradigm] | 面向函数（编程单元：函数） | 面向对象（编程单元：类 = 抽象数据类型） |
| 编译[^compile-vs-interpret] | `gcc hello.c` 生成机器语言代码 | `javac Hello.java` 生成 Java 虚拟机语言字节码 |
| 执行[^compile-vs-interpret] | `./a.out` 加载并执行程序 | `java Hello` 解释字节码 |
| 动态内存管理[^dmm] | 手动（`malloc`、`free`）（后面再讲） | 自动垃圾回收；`new` 既分配又初始化 |
| 变量声明 | 带类型声明；先声明后使用 | （相同） |
| 函数声明 | 用花括号。`void` 表示无返回值 | （相同） |
| 访问库 | `#include <stdio.h>` | `import java.util.*` |
| 注释 | 多行：`/* ... */`，行尾：`// ...` | （相同） |

| 运算符 | C 与 Java |
| :--- | :--- |
| 算术 | `+`, `-`, `*`, `/`, `%` |
| 赋值 | `=` |
| 复合赋值 | `+=`, `-=`, `*=`, `/=`, `%=`, `&=`, `\|=`, `^=`, `<<=`, `>>=` |
| 按位逻辑 | `~`, `&`, `\|`, `^` |
| 位移 | `<<`, `>>` |
| 布尔逻辑 | `!`, `&&`, `\|\|` |
| 相等判断 | `==`, `!=` |
| 子表达式分组 | `()` |
| 大小关系 | `<`, `<=`, `>`, `>=` |
| 自增与自减 | `++`, `--` |
| 成员选择[^member-selection] | `.`, `->` |
| 条件求值[^conditional-evaluation] | `? :` |
:::

[^language-paradigm]:
    Java 是面向对象的语言；C 大体上是面向函数的语言。在 C 里，核心思想是函数，而在 Java 里是类或抽象数据类型。虽然在 C 里也可以写出类似对象的代码，但如果程序需要对象，那你真的应该用 C++。

[^compile-vs-interpret]:
    我们在[前面一节](#compile-vs-interpret-sec)详细讨论过这一点。

[^dmm]:
    Java 用垃圾回收替你管理内存。在 C 里，所有的安全带和软包墙都没了；内存管理全由你自己做，你很快就会闯祸。下次再讲。

[^member-selection]: 与 Java 略有不同，因为既有结构体，也有指向结构体的指针，下次再讲

[^conditional-evaluation]: `cond ? body_true : body_false`

## 更多要点

**1. 变量命名约定**：在 C 里，用 `snake_case`[^snake-case]，而不是 `camelCase`[^camelcase]。

[^snake-case]: [维基百科](https://en.wikipedia.org/wiki/Snake_case)

[^camelcase]: [维基百科](https://en.wikipedia.org/wiki/Camel_case)

**2. 命令行参数**：在我们的 [`hello_world.c`](#hello_world_c) 程序里，`main` 函数可以通过两个参数接收命令行参数：

* `argc` 是一个整数，统计你有多少个参数。可执行文件本身也算一个参数。如果你运行 `./hello_world my_file` 这样的命令，`argc` 就是 `2`。
* `argv`：是一个指针，指向由参数本身组成的数组，参数以 C 字符串的形式存放。指针、数组和字符串我们下次会更详细地讨论。现在你只需知道：如果你运行 `./hello_world my_file`，第一个[^zero-index]参数是程序自身的路径（`./hello_world`），第二个参数是字符串 `my_file`。

[^zero-index]: 和 Python 一样，C 的数组和字符串下标从零开始。

:::{card}
**命令行参数**：数组语法看着哪里眼熟？
^^^

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
  printf("Received %d args\n", argc);
  for (int i = 0; i < argc; i++) {
    printf("arg %d: %s\n", i, argv[i]);
  }
  return 0;
}
```

:::

**3. 花括号**：C 语言允许对单行语句省略花括号——即使对于 if-else、for 这样的控制结构也可以。这和 Java 里一样，只是我们没告诉过你。:-)

但“能这么写”不等于“该这么写”。因为控制结构的后续行会被认为在循环体之外，省略花括号会导致很多调试错误[^curly-braces]：

[^curly-braces]: Stack Overflow：[Is it a bad practice to use an if-statement without curly braces?](https://stackoverflow.com/questions/2125066/is-it-a-bad-practice-to-use-an-if-statement-without-curly-braces)

:::{card}
**省略花括号**：哪几行会被打印出来？
^^^

```c
#include <stdio.h>
int main(int argc, char *argv[]) {
    int x = 0;
    if (x == 0)
        printf("x is 0\n");
    if (x != 0) // 小心！
        printf("x not 0 line 1\n");
        printf("x not 0 line 2\n");
    return 0;
}
```

:::
