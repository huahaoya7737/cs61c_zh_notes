# CS61C 计算机体系结构 · 中文精读

> **在线阅读：<https://huahaoya7737.github.io/cs61c_zh_notes/>**
> 源码仓库：<https://github.com/huahaoya7737/cs61c_zh_notes>（`main` = 源码，`gh-pages` = 成品站）

UC Berkeley **CS 61C: Great Ideas in Computer Architecture** 官方课程讲义（[notes.cs61c.org](https://notes.cs61c.org/)）的完整中文版，重排成一个可以直接阅读的静态网站。

不是摘要，不是二手笔记：**逐段翻译**，保留原文的每一个推导、每一张图、每一张真值表、每一行汇编，术语首次出现写成「中文（English）」，之后统一用中文；指令、寄存器名、代码、公式、地址一律保留原样。

## 打开方式

**方式一（最简单）**：双击 `build/index.html`，浏览器直接打开。

**方式二（推荐，搜索等功能最稳）**：在本目录执行

```bash
./serve.sh            # 默认 http://127.0.0.1:8000
```

或手动：

```bash
python3 -m http.server 8000 --directory build
# 然后浏览器打开 http://127.0.0.1:8000
```

## 目录内容

| 路径 | 说明 |
|---|---|
| `build/` | **成品网站**，可整个文件夹拷走离线使用（约 137 MB，主要是原讲义图片） |
| `zh/` | 中文 Markdown 源文件（MyST 语法，与英文原文结构一一对应） |
| `tools/` | 构建工具：MyST→HTML 渲染器、站点生成器、结构校验、翻译质检 |
| `theme/` | 站点样式与交互脚本 |
| `vendor/katex/` | 离线数学公式渲染（KaTeX） |
| `TRANSLATE_GUIDE.md` | 翻译规范（术语表、结构保真规则、自检清单） |

## 站点功能

- 三栏阅读布局：左侧完整课程目录（12 章 · 154 节 + 附录），中间正文，右侧本页目录 + 滚动高亮
- 深色 / 浅色主题，跟随系统；`?theme=dark` 可强制指定
- 全站搜索（⌘K / Ctrl+K / `/`），支持章节、术语、代码关键词
- 专注模式（按 `F`）：隐藏两侧栏，只留正文
- 代码块一键复制、YouTube 讲座视频（折叠）、图注 / 表注自动编号、图表交叉引用、脚注
- 公式用 KaTeX 本地渲染，无任何外部请求，断网可用
- 术语中英对照表（132 条，可筛选）、RV32I 速查卡
- 每页底部「英文原文 ↗」直达伯克利原站对应页，可逐句核对

## 成品规模

- 154 节讲义（12 章 + 附录）、157 个页面，约 **24 万汉字**的中文正文
- 457 张原讲义插图、119 张表、200+ 段代码、38 组公式，全部随页面渲染
- 132 条中英术语对照；每页标注字数与预计阅读时间（合计约 12 小时）

`preview/` 里是几张成品截图，可以先看效果。

## 章节结构

1. 数制表示 · 2. C 语言 · 3. 浮点数 · 4. RISC-V 汇编 · 5. RISC-V 指令格式 ·
6. CALL（编译、汇编、链接、加载）· 7. 同步数字系统 · 8. 单周期 CPU · 9. 流水线 ·
10. 缓存 · 11. 性能与并行编程 · 12. 虚拟内存

附录：RV32I 速查卡、参考文献、术语表。

## 重新构建

修改 `zh/` 里的 Markdown 或 `theme/` 里的样式后：

```bash
python3 tools/build.py          # 重新生成 build/
python3 tools/check_structure.py # 对比中英文结构是否一致
python3 tools/lint_zh.py         # 译文质检（残留英文、坏引用、坏链接）
```

## 版权与来源

- 原讲义：CS 61C Course Notes，作者 CS 61C Staff（Lisa Yan 等），
  许可 [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)。
- 本中文版为非商业的个人学习译本，仅做语言转换与排版；如与英文原文有出入，以原文为准。
