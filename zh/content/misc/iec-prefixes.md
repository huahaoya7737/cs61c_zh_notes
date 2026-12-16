---
title: "IEC 前缀与十进制前缀"
---

(sec-iec-prefixes)=
## 学习目标

* 使用十进制前缀来表示十的幂。
* 使用二进制前缀来表示二的幂。
* 熟悉涉及二的幂的数学运算。

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/IObh0p5Qe_A
:width: 100%
:title: "[CS61C FA20] 第 24.1 讲 - 缓存 I：二进制前缀"
:::

::::

在 32 位体系结构上，要用 4,294,967,296 这样的数字来描述 $2^{32}$ 字节的地址空间实在很笨拙。我们更愿意说 2 GiB（“gibibytes”，基比字节）这样的叫法。

这份简短的参考资料介绍用于表示十的幂和二的幂的数字前缀。这套术语能帮我们描述各种量——从缓存（cache）和硬盘的容量，到网络传输速率。

### 十进制前缀

用“千（kilo）”“吉（giga）”这类前缀来表示很大的十进制（base-10）数，会让我们觉得非常方便。@tab-base-10-prefixes 列出了本课程常用的十进制前缀。


:::{table} 数字的十进制前缀。
:label: tab-base-10-prefixes
:align: center

| 前缀 | 缩写 | 幂 |数值 |
| :--- | :--- | :--- | :--- |
| 千（kilo） | K | $10^3$ | 1,000 |
| 兆（mega） | M | $10^6$ | 1,000,000 |
| 吉（giga） | G | $10^9$ | 1,000,000,000 |
| 太（tera） | T | $10^{12}$ | 1,000,000,000,000 |
| 拍（peta） | P | $10^{15}$ | 1,000,000,000,000,000 |
| 艾（exa） | E | $10^{18}$ | 1,000,000,000,000,000,000 |
| 泽（zetta） | Z | $10^{21}$ | 1,000,000,000,000,000,000,000 |
| 尧（yotta） | Y | $10^{24}$ | 1,000,000,000,000,000,000,000,000 |
:::

这些缩写随后被当作单位的前缀使用：4 KB（四千字节）、10 Mbps（每秒十兆位）等等。

这些“常用前缀”与 SI（[国际单位制](https://en.wikipedia.org/wiki/International_System_of_Units)）所用的前缀很接近，只有“千”是例外：在 SI 里写作小写 “k”，而在计算机领域写作大写 “K”。

:::{tip} 快速检查

4 KB 是多少？
:::

:::{note} 显示答案
:class: dropdown

4,000 字节。4 KB = $ 4 \times 10^3 $ B
:::

## IEC（二进制）前缀

IEC（国际电工委员会，International Electrotechnical Commission）定义了“基比（kibi）”“梅比（mebi）”这类二进制前缀（binary prefix），用来表示很大的二进制数。@tab-binary-prefixes 列出了本课程常用的二进制前缀。


:::{table} 数字的二进制（IEC）前缀。
:label: tab-binary-prefixes
:align: center

| 前缀 | 缩写 | 幂 | 数值 |
| :--- | :--- | :--- | :--- |
| 基比（kibi） | Ki | $2^{10}$ | 1,024 |
| 梅比（mebi） | Mi | $2^{20}$ | 1,048,576 |
| 吉比（gibi） | Gi | $2^{30}$ | 1,073,741,824 |
| 太比（tebi） | Ti | $2^{40}$ | 1,099,511,627,776 |
| 拍比（pebi） | Pi | $2^{50}$ | 1,125,899,906,842,624 |
| 艾比（exbi） | Ei | $2^{60}$ | 1,152,921,504,606,846,976 |
| 泽比（zebi） | Zi | $2^{70}$ | 1,180,591,620,717,411,303,424 |
| 尧比（yobi） | Yi | $2^{80}$ | 1,208,925,819,614,629,174,706,176 |
:::

和前面一样，这些缩写也可以当作单位的前缀使用：4 GiB（四个 _gibi_ 字节，读作 “ghee-bee”）。每个前缀里的 “bi” 大概代表 binary（二进制），但读作 “bee”。

:::{tip} 快速检查

4 KiB 是多少？
:::

:::{note} 显示答案
:class: dropdown

4,096 字节。4 KiB = $ 4 \times 2^{10} $ B
:::

## 熟悉换算

在数值较小时，二进制和十进制是相近的，因为一千（千，kilo，$10^3$）与 1,024（基比，kibi，$2^{10}$）很接近。这 2.4% 的差异会随指数逐级放大，而且二进制前缀所指的数总是比对应的十进制前缀所指的更大。[^comparison]

[^comparison]: 参见 [维基百科](https://en.wikipedia.org/wiki/Binary_prefix#Comparison_of_binary_and_decimal_prefixes)

不管怎样，要记住哪个二进制前缀对应哪个十进制前缀，我们建议记住这个近似关系：

$$ 2^{10} \approx 10^3 $$

:::{tip} 快速检查

$2^{34}$ B 是多少？

:::

:::{note} 显示答案
:class: dropdown

$$
\begin{align}
2^{34} &= 2^{4} \times 2^{30} \\
&= 16 \times 2^{30}
\end{align}
$$

$2^{34}$ B 就是 16 GiB。
:::

熟悉前缀换算，有助于判断某个特定应用需要多少内存或存储空间。

:::{tip} 快速检查

要寻址 2.5 TiB 的内存，最少需要多少位？
:::

:::{note} 显示答案
:class: dropdown

2.5 TiB 即：

\begin{align}
2.5 \times 2^{40} &= 2^{40+x} \\
&= 2^x \times 2^{40}
\end{align}

我们需要的总位数是下面两项之和：

* 40 位，用于在每个 tebibyte（TiB）块内寻址到字节；以及
* $x$ 位，用于指明我们处在 2.5 个块中的哪一块。要用最少的位数表示 0 到 2.5，就向上取整到最接近的 2 的幂，即 $2.5 \leq 4 = 2^2$ 个块。所以 $x = 2$（这个 2 的幂）。

要寻址 2.5 TiB 的内存，我们最少需要 42 位。
:::

## 记忆口诀

你应当对十进制前缀和二进制前缀都非常熟悉。下面是往届学生和老师贡献的一些记忆口诀：

* Kid meets giant Texas people exercising zen yoga. —— Rolf O
* Kind men give ten percent extra, zestfully, youthfully. —— Hava E
* Kindness means giving, teaching, permeating excess zeal yourself. —— Hava E
* Kindergarten means giving teachers perfect examples (of) zeal (&) youth
* Kissing Mel Gibson, Teddy Pendergrass exclaimed: “Zesty, yo!” —— Dan G
* Kissing mom gives ten percent extra zeal & youth!

## 该用哪一种？

**十进制**前缀常被硬盘厂商和电信行业使用。例如，一条 Mbit/s 的连接每秒传输 $10^6$ 位。

**二进制**前缀常用于内存（RAM）和缓存，因为它们在概念上更贴近体系结构。

操作系统在两者之间摇摆，但似乎已经定在十进制上了。

题外话：记住，十进制的数比对应的二进制数小，例如 1TB 大约是 1TiB 的 90%。这个数值差异曾经是许多起诉存储厂商的官司的焦点，这些官司指控厂商[虚假宣传](https://en.wikipedia.org/wiki/Vroegh_v._Eastman_Kodak_Co.)，等等。

在本课程中，我们将用 @tab-base-10-prefixes 和 @tab-binary-prefixes 里的缩写来标注数字。

## 小练习

**换算**：把下面的数字换算成每一项所代表的字节数（答案可以写成 2 的幂的形式）。

:::{exercise}
:label: iec-01
**a) 4 KiB**
:::

:::{solution} iec-01
:label: iec-01-sol
:class: dropdown
一个 KiB 是 $2^{10}$，而 $4 = 2^2$，所以 $4 \text{ KiB} = 2^2 \times 2^{10} = 2^{12}$ 字节。
:::

:::{exercise}
:label: iec-02
**b) 2 MiB**
:::

:::{solution} iec-02
:label: iec-02-sol
:class: dropdown
一个 MiB 是 $2^{20}$，而 $2 = 2^1$，所以 $2 \text{ MiB} = 2^1 \times 2^{20} = 2^{21}$ 字节。
:::

:::{exercise}
:label: iec-03
**c) 8 Kib**
:::

:::{solution} iec-03
:label: iec-03-sol
:class: dropdown
注意这里的单位是 Kib（Kibibits，基比位），而不是 KiB（Kibibytes，基比字节）。一个 Kib 是 $2^{10}$ 位，所以 $8 \text{ Kib} = 2^3 \times 2^{10} = 2^{13}$ 位。因为一个字节里有 $8 = 2^3$ 位，我们把答案除以它，就得到 $8 \text{ Kib} = 2^{10}$ 字节。  
*（注意 $8 \text{ Kib} = 1 \text{ KiB}$）*
:::

:::{exercise}
:label: iec-04
**d) 24 GiB**
:::

:::{solution} iec-04
:label: iec-04-sol
:class: dropdown
我们可以对 $24 = 4 \times 6 = 2^2 \times 2 \times 3 = 2^3 \times 3$ 做因式分解。一个 GiB = $2^{30}$，于是可以写成 $24 \text{ GiB} = 2^3 \times 3 \times 2^{30} = 3 \times 2^{33}$ 字节（也可以就写 $24 \times 2^{30}$ 字节）。
:::

:::{exercise}
:label: iec-05
**e) 19 TiB**
:::

:::{solution} iec-05
:label: iec-05-sol
:class: dropdown
注意 19 既不能分解，也不容易用 2 的幂表示。按照上面同样的步骤，我们可以化简为 $19 \text{ TiB} = 19 \times 2^{40}$ 字节 $\approx 19$ 万亿字节。
:::
