---
title: "小结"
---

## 结语$\dots$



## 教材阅读

P&H 1.7, 1.8, 2.11, 4.10, 4.11, 5.10, 6.1-6.3, 6.5, 6.7

## 补充参考

## 练习
检验一下你掌握得怎么样！

### 概念复习

:::{exercise}
:label: parallel-01
1. **对/错？** 使用写直达（write-through）缓存，就不再需要缓存一致性（cache coherence）了。
:::

:::{solution} parallel-01
:label: parallel-01-sol
:class: dropdown

**错。** 你手里有一份副本。我执行一次写（写直达，写到内存）。那你读的时候，怎么拿到更新后的值？
:::

:::{exercise}
:label: parallel-02
2. **对/错？** 每个处理器的存储（store）指令都必须检查其他缓存的内容。
:::

:::{solution} parallel-02
:label: parallel-02-sol
:class: dropdown

**错。** 这些协议的意义恰恰就在这里：知道别人有没有副本，从而判断我到底是只做一次存储就行，还是要做别的事。
:::

:::{exercise}
:label: parallel-03
3. **对/错？** 在任一时刻，同一个内存位置只能被唯一一个处理器缓存。
:::

:::{solution} parallel-03
:label: parallel-03-sol
:class: dropdown

**错。** 要是它们全都在读呢？那样效率就太低了。
:::

### 短练习
