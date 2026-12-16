---
title: "小结"
---

## 最后总结一下$\dots$

* 用多路选择器在多个输入之间做选择
  * S 个输入位可以选出 2{sup}`S` 个输入
  * 每个输入的宽度可以是 n 位，与 S 无关
  * 多路选择器可以按层次结构来实现
* ALU 可以用多路选择器来实现
  * 再配上各种基本模块
* N 位加法/减法器用 N 个 1 位加法器实现，输入处加上 XOR 门
  * XOR 充当条件取反器


<!-- ## Textbook Readings -->


## 补充参考资料

这份笔记能写出来，离不开 John Wawrzynek 教授的 CS 61C 讲义：

* [模块讲义](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/blocks.pdf)
