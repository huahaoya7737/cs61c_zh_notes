---
title: "RV32I 绿卡（Green Card）"
short_title: "RV32I 绿卡"
subtitle: 32 位 RISC-V 处理器，整数指令集
---


这张“绿卡（green card）”比一页长，是因为网页这种格式要让所有人都能访问。作为补偿，我们在这些速查表里适当地补充了对官方 ISA 和/或汇编手册的引用。如果你想要同样内容的正反两面参考卡，可以看我们课程网站上的 PDF 参考卡。

**参考资料**：官方 RISC-V 非特权 ISA 规范，[RV32I 基础整数指令集，版本 2.1](https://docs.riscv.org/reference/isa/unpriv/rv32.html)。实际动手时，[ASM 手册](https://github.com/riscv-non-isa/riscv-asm-manual/blob/main/src/asm-manual.adoc)里就有你需要的全部内容。

(sec-green-card)=
## RV32I 基础整数指令集

(sec-green-card-arithmetic)=
### 算术运算

:::{table} RV32I 指令：算术运算
:label: tab-rv32i-arithmetic
:align: center

| 指令（Instruction） | 名称（Name） | 描述（Description） | 类型 | 操作码（Opcode） | Funct3 | Funct7 |
| :--- | :--- | :--- | :---: | :------ | :--- | :--- |
| `add rd rs1 rs2` | 加法（ADD） | `R[rd] = R[rs1] + R[rs2]` | R | `011 0011` | `000` | `000 0000` |
| `sub rd rs1 rs2` | 减法（SUBtract） | `R[rd] = R[rs1] - R[rs2]` | R | `011 0011` | `000` | `010 0000` |
| `and rd rs1 rs2` | 按位与（bitwise AND） | `R[rd] = R[rs1] & R[rs2]` | R | `011 0011` | `111` | `000 0000` |
| `or rd rs1 rs2` | 按位或（bitwise OR） | `R[rd] = R[rs1] \| R[rs2]` | R | `011 0011` | `110` | `000 0000` |
| `xor rd rs1 rs2` | 按位异或（bitwise XOR） | `R[rd] = R[rs1] ^ R[rs2]` | R | `011 0011` | `100` | `000 0000` |
| `sll rd rs1 rs2` | 逻辑左移（Shift Left Logical） | `R[rd] = R[rs1] << R[rs2]` | R | `011 0011` | `001` | `000 0000` |
| `srl rd rs1 rs2` | 逻辑右移（Shift Right Logical） | `R[rd] = R[rs1] >> R[rs2]`（零扩展） | R | `011 0011` | `101` | `000 0000` |
| `sra rd rs1 rs2` | 算术右移（Shift Right Arithmetic） | `R[rd] = R[rs1] >> R[rs2]`（符号扩展） | R | `011 0011` | `101` | `010 0000` |
| `slt rd rs1 rs2` | 小于则置位（Set Less Than） | `if (R[rs1] < R[rs2]) `<br/>`{   R[rd] = 1 } else {`<br/>`   R[rd] = 0 }` | R | `011 0011` | `010` | `000 0000` |
| `sltu rd rs1 rs2`| 小于则置位·无符号（Set Less Than (Unsigned)） | `if (R[rs1] < R[rs2]) `<br/>`{   R[rd] = 1 } else {`<br/>`   R[rd] = 0 }` | R | `011 0011` | `011` | `000 0000` |
| `addi rd rs1 imm`| 立即数加法（ADD Immediate） | `R[rd] = R[rs1] + imm` | I | `001 0011` | `000` | - |
| `andi rd rs1 imm`| 按位与立即数（bitwise AND Immediate） | `R[rd] = R[rs1] & imm` | I | `001 0011` | `111` | - |
| `ori rd rs1 imm` | 按位或立即数（bitwise OR Immediate） | `R[rd] = R[rs1] \| imm` | I | `001 0011` | `110` | - |
| `xori rd rs1 imm`| 按位异或立即数（bitwise XOR Immediate） | `R[rd] = R[rs1] ^ imm` | I | `001 0011` | `100` | - |
| `slli rd rs1 imm`| 逻辑左移立即数（Shift Left Logical Immediate） | `R[rd] = R[rs1] << imm` | I* | `001 0011` | `001` | `000 0000` |
| `srli rd rs1 imm`| 逻辑右移立即数（Shift Right Logical Immediate） | `R[rd] = R[rs1] >> imm`（零扩展） | I* | `001 0011` | `101` | `000 0000` |
| `srai rd rs1 imm`| 算术右移立即数（Shift Right Arithmetic Immediate） | `R[rd] = R[rs1] >> imm`（符号扩展） | I* | `001 0011` | `101` | `010 0000` |
| `slti rd rs1 imm`| 立即数小于则置位（有符号）（Set Less Than Immediate (signed)） | `if (R[rs1] < imm) `<br/>`{   R[rd] = 1 } else {`<br/>`   R[rd] = 0 }` | I | `001 0011` | `010` | - |
| `sltiu rd rs1, imm`| 立即数小于则置位（无符号）（Set Less Than Immediate (Unsigned)） | `if (R[rs1] < imm) `<br/>`{   R[rd] = 1 } else {`<br/>`   R[rd] = 0 }`  | I | `001 0011` | `011` | - |

:::

### 访存

:::{table} RV32I 指令：访存
:label: tab-rv32i-memory
:align: center

| 指令（Instruction） | 名称（Name） | 描述（Description） | 类型 | 操作码（Opcode） | Funct3 |
| :--- | :--- | :--- | :---: | :---: | :---: | 
| `lb rd imm(rs1)` | 加载字节（Load Byte） | `R[rd] = M[R[rs1] + imm][7:0]`（符号扩展） | I | `000 0011` | `000` |
| `lbu rd imm(rs1)` | 加载字节·无符号（Load Byte (Unsigned)） | `R[rd] = M[R[rs1] + imm][7:0]`（零扩展） | I | `000 0011` | `100` |
| `lh rd imm(rs1)` | 加载半字（Load Half-word） | `R[rd] = M[R[rs1] + imm][15:0]`（符号扩展）| I | `000 0011` | `001` |
| `lhu rd imm(rs1)` | 加载半字·无符号（Load Half-word (Unsigned)）| `R[rd] = M[R[rs1] + imm][15:0]`（零扩展）| I | `000 0011` | `101` |
| `lw rd imm(rs1)` | 加载字（Load Word） | `R[rd] = M[R[rs1] + imm][31:0]` | I | `000 0011` | `010` |
| `sb rs2 imm(rs1)` | 存储字节（Store Byte） | `M[R[rs1] + imm][7:0] = `<br/>`R[rs2][7:0]` | S | `010 0011` | `000` |
| `sh rs2 imm(rs1)` | 存储半字（Store Half-word） | `M[R[rs1] + imm][15:0] = `<br/>`R[rs2][15:0]` | S | `010 0011` | `001` |
| `sw rs2 imm(rs1)` | 存储字（Store Word） | `M[R[rs1] + imm][31:0] = `<br/>`R[rs2][31:0]` | S | `010 0011` | `010` |

:::

### 控制转移

:::{table} RV32I 指令：控制转移
:label: tab-rv32i-control
:align: center

| 指令（Instruction） | 名称（Name） | 描述（Description） | 类型 | 操作码（Opcode） | Funct3 |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `beq rs1 rs2 label` | 相等则分支（Branch if EQual） | `if (R[rs1] == R[rs2]) PC = PC + offset` | B | `110 0011` | `000` |
| `bne rs1 rs2 label` | 不相等则分支（Branch if Not Equal） | `if (R[rs1] != R[rs2]) PC = PC + offset` | B | `110 0011` | `001` |
| `blt rs1 rs2 label` | 小于则分支·有符号（Branch if Less Than (signed)） | `if (R[rs1] < R[rs2]) PC = PC + offset` | B | `110 0011` | `100` |
| `bltu rs1 rs2 label`| 小于则分支·无符号（Branch if Less Than (Unsigned)）| `if (R[rs1] < R[rs2]) PC = PC + offset` | B | `110 0011` | `110` |
| `bge rs1 rs2 label` | 大于等于则分支·有符号（Branch if Greater or Equal (signed)）| `if (R[rs1] >= R[rs2]) PC = PC + offset`| B | `110 0011` | `101` |
| `bgeu rs1 rs2 label`| 大于等于则分支·无符号（Branch if Greater or Equal (Unsigned)）| `if (R[rs1] >= R[rs2]) PC = PC + offset`| B | `110 0011` | `111` |
| `jal rd label` | 跳转并链接（Jump And Link） | `R[rd] = PC + 4;`<br/>`PC = PC + offset` | J | `110 1111` | - |
| `jalr rd rs1 imm` | 跳转并链接寄存器（Jump And Link Register） | `R[rd] = PC + 4;`<br/>`PC = R[rs1] + imm` | I | `110 0111` | `000` |

:::

### 其他

:::{table} RV32I 指令：其他
:label: tab-rv32i-other
:align: center

| 指令（Instruction） | 名称（Name） | 描述（Description） | 类型 | 操作码（Opcode） | Funct3 | 
| :--- | :--- | :--- | :---: | :---: | :---: | 
| `auipc rd immu` | 把高位立即数加到 PC（Add Upper Imm to PC） | `imm = immu << 12`<br/>`R[rd] = PC + imm` | U | `001 0111` | - |
| `lui rd immu` | 加载高位立即数（Load Upper Immediate） | `imm = immu << 12`<br/>`R[rd] = imm` | U | `011 0111` | - |
| `ebreak` | 环境断点（Environment BREAK） | 请求调试器做某件事（`imm = 0`）| I | `111 0011` | `000` |
| `ecall` | 环境调用（Environment CALL） | 请求操作系统做某件事（`imm = 1`） | I | `111 0011` | `000` |

:::


:::{table} RV32I 扩展指令
:label: tab-rv32i-extension
:align: center

| 指令（Instruction） | 名称（Name） | 描述（Description） |
| :--- | :--- | :--- |
| `mul rd rs1 rs2` | 乘法（属于 `mul` ISA 扩展） | `R[rd] = (R[rs1]) * (R[rs2])` |

:::

## 伪指令

见 [ASM 手册](https://github.com/riscv-non-isa/riscv-asm-manual/blob/main/src/asm-manual.adoc#pseudoinstructions) 和 [这个 2024 年的 GitHub issue 讨论](https://github.com/riscv/riscv-isa-manual/issues/1470)。

:::{table} RV32I 常用伪指令
:label: tab-rv32i-pseudoinstructions
:align: center

| 伪指令（Pseudoinstruction） | 名称（Name） | 描述（Description） | 翻译（Translation） |
| :--- | :--- | :--- | :--- |
| `beqz rs1 label` | 等于零则分支（Branch if EQuals Zero） | `if (R[rs1] == 0)`<br/>`PC = PC + offset` | `beq rs1 x0 label` |
| `bnez rs1 label` | 不等于零则分支（Branch if Not Equals Zero） | `if (R[rs1] != 0)`<br/>`PC = PC + offset` | `bne rs1 x0 label` |
| `j label` | 跳转（Jump） | `PC = PC + offset` | `jal x0 label` |
| `jal label` | 跳转并链接·伪指令（Jump And Link (Pseudo)） | `R[ra] = PC + 4`<br/>`PC = PC + offset` | `jal ra label` |
| `jr rs1` | 寄存器跳转（Jump Register） | `PC = R[rs1]` | `jalr x0 rs1 0` |
| `la rd label` | 加载绝对地址（Load absolute Address） | `R[rd] = &label` | `auipc`, `addi` |
| `li rd imm` | 加载立即数（Load Immediate） | `R[rd] = imm` | `lui`（如果需要）、`addi` |
| `mv rd rs1` | 传送（MoVe） | `R[rd] = R[rs1]` | `addi rd rs1 0` |
| `neg rd rs1` | 取负（NEGate） | `R[rd] = -(R[rs1])` | `sub rd x0 rs1` |
| `nop` | 空操作（No OPeration） | 什么也不做 | `addi x0 x0 0` |
| `not rd rs1` | 按位取反（bitwise NOT） | `R[rd] = ~(R[rs1])` | `xori rd rs1 -1` |
| `ret` | 返回（RETurn，即 `jr ra`） | `PC = R[ra]` | `jalr x0 ra 0` |

:::

## 寄存器约定

见 [ASM 手册](https://github.com/riscv-non-isa/riscv-asm-manual/blob/main/src/asm-manual.adoc#general-registers)里的那张表，我们认为它最有用。其他参考资料还包括 RISC-V ELF psABI 规范（[RISC-V 调用约定](https://github.com/riscv-non-isa/riscv-elf-psabi-doc/blob/master/riscv-cc.adoc)），它取代了 Volume I, V2.1, 2014 的[第 18 章 调用约定](https://riscv.org/wp-content/uploads/2024/12/riscv-calling.pdf)。

:::{table} RV32I 寄存器约定
:label: tab-calling-convention
:align: center

| 寄存器（Register(s)） | 名称（Name） | 描述（Description） | 保存者（Saver） |
| :--- | :--- | :--- | :---: |
| `x0` | `zero` | 常量 0（Constant 0） | - |
| `x1` | `ra` | 返回地址（Return Address） | 调用者（Caller） |
| `x2` | `sp` | 栈指针（Stack Pointer） | 被调用者（Callee） |
| `x3` | `gp` | 全局指针（Global Pointer）[^gp-tp] | - |
| `x4` | `tp` | 线程指针（Thread Pointer）[^gp-tp] | - |
| `x5-7` | `t0-2` | 临时寄存器（Temporary Registers） | 调用者（Caller） |
| `x8` | `s0` / `fp` | 保存寄存器 0 / 帧指针（Saved Register 0 / Frame Pointer） | 被调用者（Callee） |
| `x9` | `s1` | 保存寄存器（Saved Register） | 被调用者（Callee） |
| `x10-11` | `a0-1` | 函数参数 / 返回值（Function Arguments / Return Values） | 调用者（Caller） |
| `x12-17` | `a2-7` | 函数参数（Function Arguments） | 调用者（Caller） |
| `x18-x27` | `s2-11` | 保存寄存器（Saved Registers） | 被调用者（Callee） |
| `x28-31` | `t3-6` | 临时寄存器（Temporaries） | 调用者（Caller） |
:::

[^gp-tp]: 超出本课范围：`gp`（全局指针，用来保存指向堆（heap）的引用）和 `tp`（线程指针，用来为各线程保存独立的栈（stack））。请把这两个寄存器当成“禁区”——用了它们就违反了寄存器约定！

## 指令格式类型

:::{table} RV32I 指令格式类型
:label: tab-rv32i-types
:align: center

<table style="border: 1px solid black; border-collapse: collapse; font-family: monospace; width: 100%;">
  <thead>
    <tr style="background-color: #f2f2f2;">
      <th style="border: 1px solid black; padding: 5px; text-align: center;">类型</th>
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
      <td style="border: 1px solid black; text-align: center;"><b>R</b></td>
      <td style="border: 1px solid black; text-align: center;">funct7</td>
      <td style="border: 1px solid black; text-align: center;">rs2</td>
      <td style="border: 1px solid black; text-align: center;">rs1</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
    <tr>
      <td style="border: 1px solid black; text-align: center;"><b>I</b></td>
      <td colspan="2" style="border: 1px solid black; text-align: center;">imm[11:0]</td>
      <td style="border: 1px solid black; text-align: center;">rs1</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
    <tr>
      <td style="border: 1px solid black; text-align: center;"><b>I*</b></td>
      <td style="border: 1px solid black; text-align: center;">funct7</td>
      <td style="border: 1px solid black; text-align: center;">imm[4:0]</td>
      <td style="border: 1px solid black; text-align: center;">rs1</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
    <tr>
      <td style="border: 1px solid black; text-align: center;"><b>S</b></td>
      <td style="border: 1px solid black; text-align: center;">imm[11:5]</td>
      <td style="border: 1px solid black; text-align: center;">rs2</td>
      <td style="border: 1px solid black; text-align: center;">rs1</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">imm[4:0]</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
    <tr>
      <td style="border: 1px solid black; text-align: center;"><b>B</b></td>
      <td style="border: 1px solid black; text-align: center;">imm[12|10:5]</td>
      <td style="border: 1px solid black; text-align: center;">rs2</td>
      <td style="border: 1px solid black; text-align: center;">rs1</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">imm[4:1|11]</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
    <tr>
      <td style="border: 1px solid black; text-align: center;"><b>U</b></td>
      <td colspan="4" style="border: 1px solid black; text-align: center;">imm[31:12]</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
    <tr>
      <td style="border: 1px solid black; text-align: center;"><b>J</b></td>
      <td colspan="4" style="border: 1px solid black; text-align: center;">imm[20|10:1|11|19:12]</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
  </tbody>
</table>

:::
