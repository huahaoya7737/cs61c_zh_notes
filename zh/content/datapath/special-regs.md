---
title: "控制与状态寄存器"
subtitle: 本节内容不考
---

::::{note} 🎥 课程视频
:class: dropdown

:::{iframe} https://www.youtube.com/embed/WgV4h7NTp5U
:width: 100%
:title: "[CS61C FA20] 第 20.1 讲 - 单周期 CPU 控制：控制与状态寄存器"
:::

::::

到目前为止，我们已经设计好了数据通路（datapath）和控制逻辑，能够支持 RV32I 基础 ISA 里的指令，从而运行任意一个编译好的 C 程序。但还有几个部件是每台计算机都必需的，我们仍然缺着。

## 控制与状态寄存器（CSRs）

**控制与状态寄存器**（control and status registers，CSRs）是独立于寄存器堆（`x0`-`x31`）的另一组寄存器。CSR 并不在基础 ISA 里，但对几乎每一种实现来说都必不可少。因为 ISA 是模块化的，所以计数器和定时器、以及和外设的通信，都得靠 CSR 来完成。换句话说，CSR 负责监视状态和性能，比如统计已经执行了多少个周期，以及和外设（比如打印机）或同一块芯片上的其他单元（比如浮点协处理器）通信。

RISC-V ISA 留出了最多可寻址 4096 个 CSR 的空间。通信通常是这样做的：把一个控制字放进寄存器里，让外设去取；取完之后，外设再把自己的状态（就绪 ready、等待 waiting 或完成 done）放回这个寄存器。有时候这种通信只是一位（bit）的信息，很像邮局信箱——把旗子立起来就表示有信件可以取了。这也是处理器里那些单位的信息位被称为 flag（标志位）的原因，我们对它做“置位（set）”和“清零（clear）”。

想进一步了解 CSR，见 [RISC-V 特权 ISA 规范第二卷第二章](https://docs.riscv.org/reference/isa/priv/priv-csrs.html)。

### CSR 指令格式

CSR 指令不在基础 ISA 里，而是自成一个标准扩展模块。CSR 指令格式和 [I-Type](#sec-i-type) 相似，只是高 12 位字段保留给 CSR 地址 `csr`（而不是立即数 `imm`）。

@tab-csr-types 给出了 CSR 指令的两种指令格式类型：

:::{table} CSR 指令格式类型
:label: tab-csr-types
:align: center

<table style="border: 1px solid black; border-collapse: collapse; font-family: monospace; width: 100%;">
  <thead>
    <tr style="background-color: #f2f2f2;">
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>31</span><span>25</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>24</span><span>20</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>19</span><span>15</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>14</span><span>12</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>11</span><span>7</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>6</span><span>0</span></div></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td colspan="2" style="border: 1px solid black; text-align: center;">csr</td>
      <td style="border: 1px solid black; text-align: center;">rs</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
    <tr>
      <td colspan="2" style="border: 1px solid black; text-align: center;">csr</td>
      <td style="border: 1px solid black; text-align: center;">uimm</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
  </tbody>
</table>

:::

* **寄存器操作数** `rs`：使用一个源寄存器。
* **立即数操作数** `uimm`：使用一个 5 位的立即数值，它总是零扩展到 32 位。（状态位不做任何算术运算）。

所有 CSR 指令的 `opcode` 字段都是 `1110011`（SYSTEM）。

### CSR 指令

:::{note} 本节内容出自 RISC-V ISA

想进一步了解 CSR 指令在 Zicsr 扩展里的定义，见 [RISC-V 非特权规范第一卷第六章](https://docs.riscv.org/reference/isa/unpriv/zicsr.html)。
:::

@tab-csr-instructions-reg 里的这些指令，大体上都是在 CSR 和通用寄存器之间交换值。

:::{table} CSR 指令：寄存器操作数
:label: tab-csr-instructions-reg

| Instruction | `rd` is `x0` | `rs1` is `x0` | Reads CSR | Writes CSR |
| :--- | :--- | :--- | :--- | :--- |
| CSRRW | 是 | - | 否 | 是 |
| CSRRW | 否 | - | 是 | 是 |
| CSRRS/CSRRC | - | 是 | 是 | 否 |
| CSRRS/CSRRC | - | 否 | 是 | 是 |

:::


* **CSRRW（原子读/写 CSR）** 指令把某个指定 CSR 的值复制到目的寄存器（`rd`），同时把源寄存器（`rs1`）的值复制[^atomic]进那个 CSR。
* **CSRRS（原子读并置位 CSR 中的位）** 指令读出某个 CSR 的值并写入目的寄存器 `rd`，同时把 CSR 里与 `rs1` 中初始为 1 的位相对应的那些位[^atomic]置位（前提是该 CSR 位可写）。
* **CSRRC（原子读并清零 CSR 中的位）** 指令和 CSRRS 一样，只是这次 `rs` 中为 1 的位会让 CSR 里对应的位被同时清零[^atomic]（前提是该 CSR 位可写）。
* 在所有这些指令里，如果 `rd` 是 `x0`，那么该指令不得读取 CSR，也不得引发任何读 CSR 时可能产生的副作用。

[^atomic]: 这类成对的并发操作叫作**原子（atomic）**操作；这个概念我们后面再讨论。

@tab-csr-instructions-imm 里的立即数操作数指令，用法和对应的寄存器操作数指令类似。这些指令根据一个 5 位无符号立即数字段 `uimm`（零扩展到 32 位）来更新 CSR。

:::{table} CSR 指令：立即数操作数
:label: tab-csr-instructions-imm

| Instruction | `rd` is `x0` | `uimm` is `0` | Reads CSR | Writes CSR |
| :--- | :--- | :--- | :--- | :--- |
| CSRRWI | 是 | - | 否 | 是 |
| CSRRWI | 否 | - | 是 | 是 |
| CSRRSI/CSRRCI | - | 是 | 是 | 否 |
| CSRRSI/CSRRCI | - | 否 | 是 | 是 |

:::

还有一些伪指令（pseudo-instruction）干脆不读 CSR，选择设 `rd=x0`：

* `csrw csr rs1` 就是 `csrrw x0 csr rs1`。这条伪指令只把 `rs1` 写进指定的 CSR。
* `csrwi csr uimm` 就是 `csrrwi x0 csr uimm`。这条伪指令只把 `uimm` 写进指定的 CSR。

### 实现

实现 CSR 和 CSR 指令并不“神奇”；和 RegFile 一样，CSR 也只是一块寄存器。不过时钟和写使能信号仍然是必需的，免得一不小心把某个 CSR 给“涂改”了。

## 系统指令

基础指令集里还有几条指令共用同一个 SYSTEM 操作码 `1110011`，你迟早会碰到：

* `ecall`（I-Type）向支持它的执行环境（操作系统）发出请求，比如系统调用（又称 **syscall**）
* `ebreak` ——（I-Type）用于（例如被调试器使用）把控制权交给调试环境。
* `fence` —— 按其他线程或协处理器看到的顺序，对内存（以及 I/O）访问进行排序。

:::{note} 阅读 RV32I 基础 ISA

* [第 2.1.8 节：环境调用与断点](https://docs.riscv.org/reference/isa/unpriv/rv32.html#ecall-ebreak)：`ecall`、`ebreak`
* [第 2.1.7 节：内存排序指令](https://docs.riscv.org/reference/isa/unpriv/rv32.html#fence)：`fence`

:::
