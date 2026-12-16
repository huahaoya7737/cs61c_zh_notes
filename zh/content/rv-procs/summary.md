---
title: "小结"
---

## 总结一下$\dots$

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/E2QbJ3pOnts
:width: 100%
:title: "[CS61C FA20] 第 10.4 讲 - RISC-V 过程：小结"
:::

::::

<table border="1" style="border-collapse: collapse; width: 100%;">
  <thead>
    <tr>
      <th style="padding: 10px; text-align: left;">类别</th>
      <th style="padding: 10px; text-align: left;">指令</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">算术</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>add</code></li>
          <li><code>sub</code></li>
          <li><code>and</code></li>
          <li><code>or</code></li>
          <li><code>xor</code></li>
          <li><code>sll</code></li>
          <li><code>srl</code></li>
          <li><code>sra</code></li>
        </ul>
      </td>
    </tr>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">立即数</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>addi</code></li>
          <li><code>andi</code></li>
          <li><code>ori</code></li>
          <li><code>xori</code></li>
          <li><code>slli</code></li>
          <li><code>srli</code></li>
          <li><code>srai</code></li>
          <li><code>li</code> (伪指令)</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">加载/存储</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>lw</code></li>
          <li><code>lb</code></li>
          <li><code>lbu</code></li>
          <li><code>sw</code></li>
          <li><code>sb</code></li>
        </ul>
      </td>
    </tr>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">分支/跳转</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>beq</code></li>
          <li><code>bne</code></li>
          <li><code>bge</code></li>
          <li><code>blt</code></li>
          <li><code>bgeu</code></li>
          <li><code>bltu</code></li>
          <li><code>j</code> (伪指令)</li>
          <li><code>jalr</code></li>
          <li><code>jal</code></li>
          <li><code>jr</code> (伪指令)</li>
        </ul>
      </td>
    </tr>
  </tbody>
</table>

### 调用约定

我们来复习一下，RISC-V 里每一类寄存器被赋予了什么特殊含义。

| **寄存器** | **约定** | **由谁保存** |
|---|----|-----|
| `x0` | 存放**零值** | N/A |
| `sp` | 存放**栈指针** | 被调用者 |
| `ra` | 存放**返回地址** | 调用者 |
| `a0` - `a7` | 存放**参数**和**返回值** | 调用者 |
| `t0` - `t6` | 存放**临时**值，函数调用之后*不保留* | 调用者 |
| `s0` - `s11` | 存放**保存**值，函数调用之后*保留* | 被调用者 |

为了把值保存到寄存器里、再取回来，我们用 `sw` 和 `lw` 指令把字（word）存进内存、从内存里读出，而我们的函数通常按下面这样组织：

```
# 序言
addi sp, sp, -8 # 给两个寄存器腾出空间。（为什么？）
sw s0, 0(sp) # 保存 s0（或任意一个保存寄存器）
sw s1, 4(sp) # 保存 s1（或任意一个保存寄存器）

# 代码略

# 尾声
lw s0, 0(sp) # 加载 s0（或任意一个保存寄存器）
lw s1, 4(sp) # 加载 s1（或任意一个保存寄存器）
addi sp, sp, 8 # 恢复栈指针
```
### 调用约定的代码示例
下面是一个 RISC-V 函数里调用约定的示例。

被调用者保存寄存器（比如 `s0`）在函数开头保存、在返回之前恢复，因为这些寄存器必须由函数负责保留。

调用者保存寄存器（比如 `t1` 和 `ra`）由调用者在调用另一个函数之前保存，因为被调用者可以改动这些寄存器。**注意**：虽然 `ra` 是调用者保存寄存器，但按约定，它通常是在函数的最开头和最末尾保存，如下所示。
```
func_a:

 # 序言：保存被调用者保存寄存器和返回地址
 addi sp, sp, -8 # 分配栈空间
 sw ra, 0(sp) # 保存返回地址
 sw s0, 4(sp) # 保存 s0

 addi t1, x0, 10 # 修改 t1
 addi s0, x0, 20 # 修改 s0

 # 调用函数前先保存调用者保存寄存器
 addi sp, sp, -4 # 再分配一些栈空间
 sw t1, 0(sp) # 保存 t1（调用者保存寄存器）

 jal func_b # 调用另一个函数

 # 函数调用之后恢复调用者保存寄存器
 lw t1, 0(sp) # 恢复 t1（调用者保存寄存器）
 addi sp, sp, 4 # 释放给调用者保存寄存器用的空间
 addi t1, t1, 5 # 修改 t1
 addi s0, s0, 5 # 修改 s0

 # 尾声：恢复被调用者保存寄存器
 lw ra, 0(sp) # 恢复返回地址
 lw s0, 4(sp) # 恢复 s0
 addi sp, sp, 8 # 释放栈空间

 ret # 从 func_a 返回
 ```

## 教材阅读

P&H 2.8

<!-- ## 其他参考资料 -->

## 练习
检验一下你的掌握程度！

### 概念复习

:::{exercise}
:label: procs-01
1. 调用一个函数、并且该函数返回之后，`t` 寄存器可能在函数执行期间被改动过，而 `a` 寄存器不会。
:::

:::{solution} procs-01
:label: procs-01-sol
:class: dropdown

**错误。** `a0` 和 `a1` 寄存器常常用来存放函数的返回值，所以函数在返回之前可以把它们的值设成自己的返回值。

:::

:::{exercise}
:label: procs-02
2. 要在函数里使用保存寄存器（`s0`-`s11`），我们必须先保存它们的值再使用，并在返回之前恢复它们的值。
:::

:::{solution} procs-02
:label: procs-02-sol
:class: dropdown

**正确。** 保存寄存器是被调用者保存的，所以我们必须在函数的开头和结尾把它们保存起来、再恢复回去。这件事经常放在组织好的代码块里做，这些代码块就叫作“函数序言”和“函数尾声”。

:::

:::{exercise}
:label: procs-03
3. 栈只应该在函数的开头和结尾被操作，因为被调用者保存寄存器就是在这两处被临时保存的。
:::

:::{solution} procs-03
:label: procs-03-sol
:class: dropdown

**错误。** 单独设一个“序言”和一个“尾声”来把被调用者保存寄存器存到栈上，这确实是个好主意，但栈在函数里的任何地方都是可以被改动的。一个很好的例子是：如果你想保住某个临时寄存器的当前值，可以在发起函数调用之前立刻把 sp 递减，把那个寄存器存到栈上。

:::
