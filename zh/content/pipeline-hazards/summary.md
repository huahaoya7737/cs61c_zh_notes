---
title: "总结"
---

## 结论$\dots$

流水线的代价之一，是它会引入流水线冒险（pipeline hazard）。**冒险（hazard）**一般来说指的是 CPU 指令流水线中某个环节出了问题，可能导致下一条指令执行错误。

我们讨论三类冒险：

* 结构冒险（硬件不够）
* 数据冒险（计算时使用了过时的值）
* 控制冒险（执行了错误的指令）。

## 教材阅读

P&H 4.8, 4.10

## 补充参考

## 练习

### 简答题

:::{exercise}
:label: haz-01
1. **判断对错**：给寄存器堆（register file）配上两个“读”端口和一个“写”端口，就能解决两条指令同时读写同一个寄存器所带来的冒险。
:::

:::{solution} haz-01
:label: haz-01-sol
:class: dropdown
**错误。** 给 RegFile 增加独立端口，可以让多条指令同时访问 RegFile（例如一条指令正在读取两个操作数的值，而另一条指令正在写入返回寄存器）。但是，如果两条指令在同一时刻读写同一个寄存器，这么做就行不通。这类数据冒险的一些解决办法是：停顿后面的那条指令，或者把上一条指令的读值前递（forwarding）过来，完全绕过 RegFile。
::: 

:::{exercise}
:label: haz-02
2. **判断对错**：在没有前递、也没有双泵（double-pumping）的情况下，数据冒险通常会带来 3 次停顿。
:::

:::{solution} haz-02
:label: haz-02-sol
:class: dropdown
**正确。** 下一条指令必须先等前一条指令完成 EX、MEM 和 WB，才能开始自己的 EX。
::: 

:::{exercise}
:label: haz-03
3. **判断对错**：所有数据冒险都能靠前递解决。
:::

:::{solution} haz-03
:label: haz-03-sol
:class: dropdown
**错误。** 紧跟在 lw 之后的冒险无法完全靠前递解决，因为直到 MEM 级之后才知道输出值。除了从 MEM/WB 流水线寄存器前递到 EX 级之外，我们仍然需要一次停顿。
::: 

:::{exercise}
:label: haz-04
4. **判断对错**：停顿是解决控制冒险的唯一办法。
:::

:::{solution} haz-04
:label: haz-04-sol
:class: dropdown
**错误。** 还有其他更高级的技术，比如分支预测（branch prediction），它预测分支会走哪条路径，如果预测错了就冲刷流水线。
::: 
