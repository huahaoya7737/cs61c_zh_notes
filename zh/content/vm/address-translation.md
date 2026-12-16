---
title: "地址转换"
---

(sec-vm-address-translation)=
## 学习目标

* 使用预先填好的页表把虚拟地址转换为物理地址。
* 定义缺页（page fault），并判断在什么样的地址转换场景下会触发缺页。

:::{note} 访问内存
:label: block-address-translation

"内存管理器"（见[这一节](#sec-memory-manager)）按如下方式把虚拟地址转换为物理地址来取数据：

1. 进程在某个虚拟地址（VA）上请求一次访存。
1. 把这个虚拟地址转换为物理地址：
    * 从 VA 中取出虚拟页号（VPN）
    * 访问与该 VPN 对应的**页表项（page table entry）**，查出对应的物理页号（PPN）。
1. 构造物理地址（PA）：
    * 如果对应的页表项有效，就从页表项中取出 PPN，把 PPN 与页偏移拼接起来构造出 PA。
    * 如果对应的页表项**不**有效，就触发**缺页（page fault）**。等该页从磁盘装入内存后，重复这一步。
1. 访问内存中该物理地址处的数据，然后返回给进程。

中间那两步是**地址转换**。最后一步是**数据访问**。

:::

本节讨论：

* 当所请求的数据在内存中时（即没有发生缺页），如何做地址转换。
* 当所请求的数据**不**在内存中时（即发生了缺页），如何做地址转换。

系统如何执行地址转换，我们留到[这一节](#sec-memory-manager)描述。

```{embed} #block-page-table
```

页表的细节我们在[另一节](#sec-page-table)讨论。

## 地址转换的概念

### 情形一：页在内存中

考虑这样一个场景：某进程有 32 位虚拟地址空间，物理内存为 16 KiB，并被分页成四个 4 KiB 的页。地址转换有四个步骤，如 @fig-address-translation-i 的动画所示。现在，从概念上说，页表项如果有物理页号（PPN）就是有效的，如果标着"磁盘"就是无效的。

::::{figure}
:label: fig-address-translation-i
:alt: "用来演示虚拟内存地址转换的嵌入式幻灯片动画，情形一：目标页在内存中。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vQOMr3azgvCiLNd6mZyisZqT4gs0-P6I7phPyt7o5KNOE3fJCqPJ-yiyyKixNPxbyMF0CjazcKaAxEH/pubembed?start=false&loop=false
:width: 100%
:enumerated: false
:title: "逐步演示本节中关于地址转换的编号文字的动画。访问[原始 Google Slides](https://docs.google.com/presentation/d/1GtFuG_Oyo6V_ZrY37R5UM7arrzluN5nnuiUuSus-RLE/edit?usp=sharing)"
:::
地址转换，情形一：目标页在内存中。
::::

:::{note} 对 @fig-address-translation-i 的说明
:class: dropdown

1. **程序在某个虚拟地址（VA）上请求一次访存。**这里把地址 `0xFFFF F004` 处的字节加载（load byte）到寄存器 `t0`。值 `0xFFFF F004` 是一个虚拟地址（VA）。
2. **把虚拟地址转换为物理地址**（即内存中的位置）。
    * 从 VA 中取出虚拟页号（VPN）。每个地址的低 12 位保留给页偏移（4 KiB 页 = $2^{12}$ B 页），所以 VPN 是 VA 的高 20 位，即 `0xFFFFF`。
3. **构造物理地址（PA）。**与 VPN `0xFFFFF` 对应的表项是一个有效的页表项。访问这个表项取出物理页号（PPN，`0x1`），把它与偏移 `0x004` 拼接起来，构造出物理地址 `0x1004`。
4. **访问内存中该物理地址处的数据，然后返回给进程。**这里读取地址 `0x1004` 处的字节，返回给进程。
:::

这种情形的前提是页表项有效。页表项有效意味着该虚拟页有对应的物理页号，因此这个页就在内存中。接下来我们看看页_不_在内存中时的情况。

### 情形二：缺页

我们继续用同一个进程的场景。现在假设下一次访存触发了缺页，如 @fig-address-translation-ii 的动画所示。

::::{figure}
:label: fig-address-translation-ii
:alt: "用来演示虚拟内存地址转换的嵌入式幻灯片动画，情形二：目标页不在内存中，触发缺页。"
:::{iframe} https://docs.google.com/presentation/d/e/2PACX-1vTbLQECEMErmE2XPTIZjqwzMUdTYvmZWxYvMa1yvFqvBQ7ZG645I9nZdE2N8S8LLmkNUP16f2174XRQ/pubembed?start=false&loop=false
:width: 100%
:enumerated: false
:title: "逐步演示本节中关于地址转换的编号文字的动画。访问[原始 Google Slides](https://docs.google.com/presentation/d/1F5Y4renut4fcXZh05XArHGSJY4t_0QqvAhba5kAW8No/edit?usp=sharing)"
:::
地址转换，情形二：目标页不在内存中，触发缺页。采用按需分页时，缺页意味着要从磁盘取页。
::::

:::{note} 对 @fig-address-translation-ii 的说明
:class: dropdown

1. **程序在某个虚拟地址（VA）上请求一次访存。**这里把地址 `0x6000 0030` 处的字节加载到寄存器 `t0`。值 `0x6000 0030` 是一个虚拟地址（VA）。
2. **把虚拟地址转换为物理地址**（即内存中的位置）。
    * 从 VA 中取出虚拟页号（VPN）。每个地址的低 12 位保留给页偏移（4 KiB 页 = $2^{12}$ B 页），所以 VPN 是 VA 的高 20 位，即 `0x60000`。
3. **构造物理地址（PA）。**
    * 与 VPN `0x60000` 对应的表项_不_是有效的页表项。页表项_无效_意味着该物理页不在内存中。
    * 请操作系统发起一次中断，从磁盘请求这一页（细节见[这一节](#sec-memory-manager)）。
    * 等该页从磁盘装入内存后（大约一百万周期之后[^jim-gray]），恢复地址转换。
    * 与 VPN `0x60000` 对应的表项（现在）是有效的页表项。访问这个表项取出物理页号（PPN，`0x2`），把它与偏移 `0x030` 拼接起来，构造出物理地址 `0x2030`。
4. **访问内存中该物理地址处的数据，然后返回给进程。**这里读取地址 `0x2030` 处的字节，返回给进程。

[^jim-gray]: Jim Gray 的[类比图](#fig-3-locality)，供你参考。

:::

### 重访图书馆类比

我们用存储层次的[图书馆类比](#sec-library)来理解虚拟内存。

* 书名就像虚拟地址，[美国国会图书馆索书号](https://ask.loc.gov/faq/396298)就像物理地址。我们通常靠书名（VA）记住一本书，而不是靠它的索书号（PA）。
* 卡片目录就像页表，它把书名映射到索书号。如果我们_不_带索书号就直接去书架上找某本书，多半找不到。所以卡片目录（页表）很重要。
* 目录里对应的卡片条目含有一些有用的信息：
  * 有效位（valid bit）：这本书在这个图书馆里吗？（这一页在内存里吗？）还是需要预约登记，等书回到馆里再通知你？（触发缺页，等页从磁盘装入内存后再通知你？）
  * 访问位（access bit）：这本书能借出去，还是只能馆内阅览？（内存页的访问权限我们在[这一节](#sec-page-table)进一步讨论。）

这个类比有一点不太贴切：页表做的是**页号**查找，而不是地址查找。不过我们希望这个不太严谨的类比能帮到你。

## 练习

:::{tip} 快速检查

练习题见 [2025 年春季学期第 34 讲第 30 张幻灯片](https://docs.google.com/presentation/d/1HXo7Adnk8eJZ53UVngsSEhPoneA-H02Qfpn8BjaAs1I/edit?slide=id.g34f3c4927f7_0_15#slide=id.g34f3c4927f7_0_15)。

:::
