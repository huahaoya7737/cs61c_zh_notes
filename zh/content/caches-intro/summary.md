---
title: "总结"
---

## 结语$\dots$

### AMAT（平均访存时间）
回顾一下，AMAT 是 Average Memory Access Time（平均访存时间）的缩写。它是衡量缓存系统性能的一种方式。AMAT 的公式是：

$\text{AMAT} = (\text{Hit Time}) + (\text{Miss Rate}) * (\text{Miss Penalty})$

<!--
在多级存储层次（例如多级缓存）里，我们可以把缺失率分成两种类型，对每一层分别考察。
* **全局（Global）**：该层的缺失访问次数除以**对整个存储系统**的总访问次数。
* **局部（Local）**：该层的缺失访问次数除以**对该存储层**的总访问次数。
-->

## 教材阅读

P&H 5.1-5.4, 5.8, 5.9, 5.13

## 补充参考

* [Cache 流程图](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/caches.pdf)

Ketrina（Yim）Thompson 绘制的精美插图：[CS Illustrated](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2009/EECS-2009-79.html) 的缓存讲义

* [缓存基础](https://csillustrated.berkeley.edu/PDFs/posters/cache-1-basics-poster.pdf)
* [缓存相联度](https://csillustrated.berkeley.edu/PDFs/posters/cache-3-associativity-poster.pdf)
* [缓存缺失](https://csillustrated.berkeley.edu/PDFs/posters/cache-2-misses-poster.pdf)

## 练习

:::{exercise}
:label: caches-01
**判断对错**：如果一份数据既在缓存里又在内存里，那么从缓存读它比从内存读它更快。
:::

:::{solution} caches-01
:label: caches-01-sol
:class: dropdown
**对。** 缓存比内存更小、也更快。
:::
