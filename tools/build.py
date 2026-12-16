#!/usr/bin/env python3
"""Build the CS61C Chinese study site from translated MyST markdown."""
from __future__ import annotations

import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from myst_render import Site, PageRenderer, pygments_css, esc  # noqa: E402

ROOT = "/Users/huahao/DSH/DSH-chat/cs61c-zh"
EN = "/Users/huahao/DSH/DSH-chat/cs61c-course-notes"
ZH = os.path.join(ROOT, "zh")
OUT = os.path.join(ROOT, "build")
ASSETS = os.path.join(OUT, "assets")

CHAPTERS = [
    {"num": "1", "desc": "二进制、十六进制、无符号与补码", "title": "数制表示", "en": "Number Representation", "groups": [
        {"num": None, "title": None, "pages": [
            "content/number-rep/index.md",
            "content/number-rep/binary-decimal-hex.md",
            "content/number-rep/integer-representations.md",
            "content/number-rep/summary.md"]}]},
    {"num": "2", "desc": "编译、指针、栈堆、泛型与函数指针", "title": "C 语言", "en": "C", "groups": [
        {"num": "2.1", "title": "C 基础", "pages": [
            "content/c-basics/index.md",
            "content/c-basics/compile-vs-interpret.md",
            "content/c-basics/c-vs-java.md",
            "content/c-basics/c-variables.md",
            "content/c-basics/c-syntax.md",
            "content/c-basics/summary.md"]},
        {"num": "2.2", "title": "指针、数组与字符串", "pages": [
            "content/c-pointers-arrays-strings/index.md",
            "content/c-pointers-arrays-strings/pointers.md",
            "content/c-pointers-arrays-strings/arrays.md",
            "content/c-pointers-arrays-strings/strings.md",
            "content/c-pointers-arrays-strings/summary.md"]},
        {"num": "2.3", "title": "内存管理", "pages": [
            "content/c-memory-management/index.md",
            "content/c-memory-management/stack.md",
            "content/c-memory-management/heap.md",
            "content/c-memory-management/heap-allocator.md",
            "content/c-memory-management/summary.md"]},
        {"num": "2.4", "title": "C 语言零碎知识", "pages": [
            "content/c-odds-and-ends/index.md",
            "content/c-odds-and-ends/endianness.md",
            "content/c-odds-and-ends/ll-add-front.md",
            "content/c-odds-and-ends/ll-full.md",
            "content/c-odds-and-ends/summary.md"]},
        {"num": "2.5", "title": "泛型与函数指针", "pages": [
            "content/c-generics/index.md",
            "content/c-generics/generics.md",
            "content/c-generics/fn-ptr.md",
            "content/c-generics/summary.md"]},
        {"num": "2.6", "title": "IEC 与十进制前缀", "pages": ["content/misc/iec-prefixes.md"]}]},
    {"num": "3", "desc": "IEEE 754、规格化、特殊值与舍入", "title": "浮点数", "en": "Floating Point", "groups": [
        {"num": None, "title": None, "pages": [
            "content/floating-point/index.md",
            "content/floating-point/fp-floating-point.md",
            "content/floating-point/fp-examples.md",
            "content/floating-point/fp-special-numbers.md",
            "content/floating-point/fp-discussion.md",
            "content/floating-point/summary.md"]}]},
    {"num": "4", "desc": "ISA、算术、访存、分支与过程调用", "title": "RISC-V 汇编", "en": "RISC-V", "groups": [
        {"num": "4.1", "title": "RISC-V 入门", "pages": [
            "content/rv-intro/index.md",
            "content/rv-intro/elements.md",
            "content/rv-intro/rv-isa.md",
            "content/rv-intro/rv-arithmetic.md",
            "content/rv-intro/rv-bitwise.md",
            "content/rv-intro/summary.md"]},
        {"num": "4.2", "title": "数据传送", "pages": [
            "content/rv-data-transfer/index.md",
            "content/rv-data-transfer/rv-load-store.md",
            "content/rv-data-transfer/examples.md",
            "content/rv-data-transfer/example-sp.md",
            "content/rv-data-transfer/summary.md"]},
        {"num": "4.3", "title": "决策与分支", "pages": [
            "content/rv-decision-making/index.md",
            "content/rv-decision-making/branches.md",
            "content/rv-decision-making/loops.md",
            "content/rv-decision-making/summary.md"]},
        {"num": "4.4", "title": "过程调用", "pages": [
            "content/rv-procs/index.md",
            "content/rv-procs/rv-jumps-stack.md",
            "content/rv-procs/rv-calling-conv.md",
            "content/rv-procs/examples.md",
            "content/rv-procs/summary.md"]}]},
    {"num": "5", "desc": "R/I/S/B/J/U 六种指令格式与编码", "title": "RISC-V 指令格式", "en": "RISC-V Instruction Formats", "groups": [
        {"num": "5.1", "title": "指令格式（一）", "pages": [
            "content/rv-isa-formats-i/index.md",
            "content/rv-isa-formats-i/r-type.md",
            "content/rv-isa-formats-i/i-type.md",
            "content/rv-isa-formats-i/s-type.md",
            "content/rv-isa-formats-i/summary.md"]},
        {"num": "5.2", "title": "指令格式（二）", "pages": [
            "content/rv-isa-formats-ii/index.md",
            "content/rv-isa-formats-ii/b-type.md",
            "content/rv-isa-formats-ii/j-type.md",
            "content/rv-isa-formats-ii/u-type.md",
            "content/rv-isa-formats-ii/summary.md"]}]},
    {"num": "6", "desc": "汇编器、链接器、加载器与翻译层次", "title": "CALL：编译、汇编、链接与加载", "en": "CALL", "groups": [
        {"num": None, "title": None, "pages": [
            "content/call/index.md",
            "content/call/assembler-object-file.md",
            "content/call/linker-resolve-references.md",
            "content/call/example.md",
            "content/call/interpret-translate.md",
            "content/call/summary.md"]}]},
    {"num": "7", "desc": "晶体管、组合逻辑、时序、FSM", "title": "同步数字系统", "en": "Synchronous Digital Systems", "groups": [
        {"num": "7.1", "title": "数字系统入门", "pages": [
            "content/sds-intro/index.md",
            "content/sds-intro/transistors.md",
            "content/sds-intro/summary.md"]},
        {"num": "7.2", "title": "组合逻辑", "pages": [
            "content/sds-combinational-logic/index.md",
            "content/sds-combinational-logic/boolean-algebra.md",
            "content/sds-combinational-logic/cl-design.md",
            "content/sds-combinational-logic/summary.md"]},
        {"num": "7.3", "title": "状态与时序", "pages": [
            "content/sds-state/index.md",
            "content/sds-state/register.md",
            "content/sds-state/timing-synchronous-system.md",
            "content/sds-state/fsm.md",
            "content/sds-state/pipelining.md",
            "content/sds-state/summary.md"]},
        {"num": "7.4", "title": "组合逻辑模块", "pages": [
            "content/sds-blocks/index.md",
            "content/sds-blocks/adder-subtractor.md",
            "content/sds-blocks/alu.md",
            "content/sds-blocks/summary.md"]}]},
    {"num": "8", "desc": "数据通路逐条指令搭建，控制信号与时序", "title": "单周期 CPU", "en": "Single-Cycle CPU", "groups": [
        {"num": "8.1", "title": "数据通路（一）", "pages": [
            "content/datapath/index.md",
            "content/datapath/elements.md",
            "content/datapath/r-type.md",
            "content/datapath/i-type.md"]},
        {"num": "8.2", "title": "数据通路（二）", "pages": [
            "content/datapath/load-store.md",
            "content/datapath/b-type.md",
            "content/datapath/jump.md",
            "content/datapath/u-type.md"]},
        {"num": "8.3", "title": "控制信号与指令时序", "pages": [
            "content/datapath/control.md",
            "content/datapath/instruction-timing.md",
            "content/datapath/special-regs.md",
            "content/datapath/summary.md"]}]},
    {"num": "9", "desc": "五级流水线、三类冒险与性能定律", "title": "流水线", "en": "Pipelining", "groups": [
        {"num": "9.1", "title": "吞吐、延迟与五级流水线", "pages": [
            "content/pipeline/index.md",
            "content/pipeline/laundry.md",
            "content/pipeline/five-stage-pipeline.md",
            "content/pipeline/iron-law-cpi.md",
            "content/pipeline/superscalar.md",
            "content/pipeline/energy.md",
            "content/pipeline/summary.md"]},
        {"num": "9.2", "title": "冒险", "pages": [
            "content/pipeline-hazards/index.md",
            "content/pipeline-hazards/structural-hazards.md",
            "content/pipeline-hazards/data-hazards.md",
            "content/pipeline-hazards/control-hazards.md",
            "content/pipeline-hazards/summary.md"]}]},
    {"num": "10", "desc": "AMAT、三种映射、缺失与分块优化", "title": "缓存", "en": "Caches", "groups": [
        {"num": "10.1", "title": "缓存性能", "pages": [
            "content/caches-intro/index.md",
            "content/caches-intro/memory-hierarchy.md",
            "content/caches-intro/amat.md",
            "content/caches-intro/summary.md"]},
        {"num": "10.2", "title": "缓存设计", "pages": [
            "content/caches-ii/index.md",
            "content/caches-ii/fully-associative.md",
            "content/caches-ii/direct-mapped.md",
            "content/caches-ii/set-associative.md",
            "content/caches-ii/summary.md"]},
        {"num": "10.3", "title": "缺失与优化", "pages": [
            "content/caches-iii/index.md",
            "content/caches-iii/optimizations.md",
            "content/caches-iii/blocking.md",
            "content/caches-iii/summary.md"]}]},
    {"num": "11", "desc": "Amdahl、SIMD、OpenMP、一致性与锁", "title": "性能与并行编程", "en": "Performance Programming", "groups": [
        {"num": "11.1", "title": "阿姆达尔定律", "pages": [
            "content/parallel-performance/index.md",
            "content/parallel-performance/optimization-gcc.md",
            "content/parallel-performance/dgemm.md",
            "content/parallel-performance/dgemm-sisd.md",
            "content/parallel-performance/summary.md"]},
        {"num": "11.2", "title": "Flynn 分类与 SIMD", "pages": [
            "content/parallel-dlp/index.md",
            "content/parallel-dlp/simd.md",
            "content/parallel-dlp/dgemm-simd.md",
            "content/parallel-dlp/intrinsics.md",
            "content/parallel-dlp/summary.md"]},
        {"num": "11.3", "title": "MIMD 与线程级并行", "pages": [
            "content/parallel-tlp/index.md",
            "content/parallel-tlp/threads.md",
            "content/parallel-tlp/openmp.md",
            "content/parallel-tlp/dgemm-mimd.md",
            "content/parallel-tlp/openmp-examples.md"]},
        {"num": "11.4", "title": "同步", "pages": [
            "content/parallel-tlp/data-race.md",
            "content/parallel-tlp/cache-coherence.md",
            "content/parallel-tlp/locks-amos.md",
            "content/parallel-tlp/summary.md"]}]},
    {"num": "12", "desc": "页表、TLB 与完整存储层次", "title": "虚拟内存", "en": "Virtual Memory", "groups": [
        {"num": "12.1", "title": "虚拟内存入门", "pages": [
            "content/vm/index.md",
            "content/vm/address-translation.md",
            "content/vm/memory-manager.md"]},
        {"num": "12.2", "title": "TLB 与完整存储层次", "pages": [
            "content/vm/page-table.md",
            "content/vm/tlb.md",
            "content/vm/memory-hierarchy-full.md",
            "content/vm/summary.md"]}]},
]

APPENDIX = [
    {"num": "A", "title": "RV32I 速查卡", "en": "RV32I Green Card", "pages": ["content/misc/rv32i-green-card.md"]},
    {"num": "B", "title": "参考文献", "en": "References", "pages": ["content/reference.md"]},
]

EXTRA_PAGES = ["tools/ieee754-converter.md"]


# ---------------------------------------------------------------- helpers
def url_of(rel: str) -> str:
    return re.sub(r"\.md$", ".html", rel)


def strip_number(t: str) -> str:
    return re.sub(r"^\s*\d+(\.\d+)*[.、]?\s+", "", t).strip()


def zh_title(doc) -> str:
    t = doc["frontmatter"].get("title") or doc["rel"]
    return strip_number(t)


def count_text(nodes) -> tuple[int, int]:
    """Return (cjk_chars, latin_words) by walking the AST text."""
    text_parts = []

    def walk(ns):
        for nd in ns:
            t = nd["type"]
            if t in ("para", "heading"):
                text_parts.append(nd.get("text", ""))
            elif t == "code":
                continue
            elif t == "list":
                for it in nd["items"]:
                    walk(it)
            elif t in ("blockquote",):
                walk(nd["children"])
            elif t == "directive":
                if nd["name"] == "code":
                    continue
                walk(nd["children"])
            elif t == "table":
                for r in nd["rows"]:
                    text_parts.extend(r)
    walk(nodes)
    text = " ".join(text_parts)
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    latin = len(re.findall(r"[A-Za-z]{2,}", text))
    return cjk, latin


def reading_minutes(cjk: int, latin: int) -> int:
    return max(1, round(cjk / 320 + latin / 170))


def nice_num(n: str) -> str:
    return n


# ---------------------------------------------------------------- load
def load_site() -> Site:
    site = Site(EN, ZH)
    seen = set()
    for ch in CHAPTERS + APPENDIX:
        groups = ch.get("groups") or [{"num": None, "title": None, "pages": ch["pages"]}]
        for g in groups:
            for rel in g["pages"]:
                if rel in seen:
                    continue
                seen.add(rel)
                site.load(rel, url_of(rel))
    for rel in EXTRA_PAGES:
        if rel not in seen:
            seen.add(rel)
            site.load(rel, url_of(rel))
    # landing content
    site.load("index.md", "index.html")
    return site


# ---------------------------------------------------------------- layout
def chapter_of(rel: str):
    for ch in CHAPTERS + APPENDIX:
        groups = ch.get("groups") or [{"num": None, "title": None, "pages": ch["pages"]}]
        for g in groups:
            if rel in g["pages"]:
                return ch, g
    return None, None


def build_flat() -> list[dict]:
    flat = []
    for ch in CHAPTERS + APPENDIX:
        groups = ch.get("groups") or [{"num": None, "title": None, "pages": ch["pages"]}]
        for g in groups:
            for idx, rel in enumerate(g["pages"], 1):
                if g["num"]:
                    num = f"{g['num']}.{idx}"
                elif ch["num"].isdigit():
                    num = f"{ch['num']}.{idx}"
                else:
                    num = f"{ch['num']}.{idx}"
                flat.append({"rel": rel, "url": url_of(rel), "num": num,
                             "chapter": ch, "group": g})
    return flat


def nav_html(site, flat, current_rel):
    by_chapter = {}
    for item in flat:
        by_chapter.setdefault(item["chapter"]["num"], []).append(item)
    out = ['<nav class="nav" aria-label="课程目录">']
    out.append('<a class="nav-home" href="%s"><span class="nav-home-ico">◈</span>课程首页</a>'
               % relative_prefix(current_rel, "index.html"))
    for ch in CHAPTERS + APPENDIX:
        items = by_chapter.get(ch["num"], [])
        cur = any(i["rel"] == current_rel for i in items)
        out.append(f'<details class="nav-ch" {"open" if cur else ""}>')
        first = items[0] if items else None
        href = relative_prefix(current_rel, first["url"]) if first else "#"
        out.append(f'<summary class="nav-ch-head"><span class="nav-ch-num">{ch["num"]}</span>'
                   f'<span class="nav-ch-title">{esc(ch["title"])}</span>'
                   f'<span class="nav-ch-count">{len(items)}</span></summary>')
        out.append('<div class="nav-ch-body">')
        groups = ch.get("groups") or [{"num": None, "title": None, "pages": ch["pages"]}]
        for g in groups:
            if g["num"] and g["title"]:
                out.append(f'<div class="nav-group">{esc(g["title"])}<span class="nav-group-num">{g["num"]}</span></div>')
            for item in [i for i in items if i["group"] is g]:
                doc = site.pages[item["rel"]]
                t = zh_title(doc)
                cur_cls = " is-current" if item["rel"] == current_rel else ""
                out.append(f'<a class="nav-link{cur_cls}" href="{relative_prefix(current_rel, item["url"])}">'
                           f'<span class="nav-num">{item["num"]}</span><span class="nav-t">{esc(t)}</span></a>')
        out.append("</div></details>")
    out.append(f'<a class="nav-home nav-ext" href="{relative_prefix(current_rel, "glossary.html")}">'
               f'<span class="nav-home-ico">◇</span>术语中英对照表</a>')
    out.append("</nav>")
    return "".join(out)


def relative_prefix(current_rel: str, target_url: str) -> str:
    """Return a relative link from the current page to target_url (site-root relative)."""
    cur_dir = os.path.dirname(current_rel)
    depth = 0 if cur_dir == "" else len(cur_dir.split("/"))
    return "../" * depth + target_url


def toc_html(toc: list[dict]) -> str:
    if not toc:
        return ""
    out = ['<div class="toc-head">本页目录</div><nav class="toc-list">']
    for h in toc:
        if h["level"] > 3:
            continue
        lvl = h["level"]
        out.append(f'<a class="toc-l{lvl}" href="#{h["id"]}">{esc(h["text"])}</a>')
    out.append("</nav>")
    return "".join(out)


def stat_bar(cjk, latin, mins, original_url):
    body = f'{cjk:,} 字' if cjk else f'{latin:,} 词'
    return (f'<div class="doc-stats"><span>{body}</span>'
            f'<span>约 {mins} 分钟</span>'
            f'<a class="orig-link" href="{original_url}" target="_blank" rel="noopener">英文原文 ↗</a></div>')


def asset_ver(name):
    try:
        return str(int(os.path.getmtime(os.path.join(ROOT, "theme", name))))
    except Exception:
        return "1"


VER_CSS = asset_ver("site.css")
VER_JS = asset_ver("site.js")


def page_shell(site, flat, rel, doc, content_html, toc, title, chapter_label, prev_item, next_item, landing=False):
    depth_prefix = relative_prefix(rel, "")
    ch, g = chapter_of(rel)
    crumb = ""
    if ch:
        crumb = (f'<span class="crumb-ch">{esc(ch["title"])}</span>'
                 f'<span class="crumb-sep">/</span><span class="crumb-sec">{esc(title)}</span>')
    cjk, latin = count_text(doc["nodes"])
    mins = reading_minutes(cjk, latin)
    original_url = "https://notes.cs61c.org/" + re.sub(r"\.md$", "", rel)
    if rel == "index.md":
        original_url = "https://notes.cs61c.org/"

    pager = ""
    if not landing:
        prev_html = ""
        next_html = ""
        if prev_item:
            prev_html = (f'<a class="pager-prev" href="{relative_prefix(rel, prev_item["url"])}">'
                         f'<span class="pager-k">上一节 · {prev_item["num"]}</span>'
                         f'<span class="pager-t">{esc(zh_title(site.pages[prev_item["rel"]]))}</span></a>')
        else:
            prev_html = '<span class="pager-prev is-empty"></span>'
        if next_item:
            next_html = (f'<a class="pager-next" href="{relative_prefix(rel, next_item["url"])}">'
                         f'<span class="pager-k">下一节 · {next_item["num"]}</span>'
                         f'<span class="pager-t">{esc(zh_title(site.pages[next_item["rel"]]))}</span></a>')
        else:
            next_html = '<span class="pager-next is-empty"></span>'
        pager = f'<div class="pager">{prev_html}{next_html}</div>'

    return f"""<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · CS61C 中文讲义</title>
<meta name="description" content="UC Berkeley CS61C 计算机体系结构课程讲义中文版：{esc(title)}">
<link rel="icon" href="{depth_prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{depth_prefix}assets/site.css?v={VER_CSS}">
<link rel="stylesheet" href="{depth_prefix}assets/katex/katex.min.css">
<script>
(function(){{try{{var q=new URLSearchParams(location.search).get('theme');var t=q||localStorage.getItem('cs61c-theme')||'auto';if(q){{try{{localStorage.setItem('cs61c-theme',q);}}catch(e){{}}}}var d=t==='auto'?(window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):t;document.documentElement.dataset.theme=d;}}catch(e){{}}}})();
</script>
</head>
<body id="top">
<div class="read-progress" id="readProgress"></div>
<header class="topbar">
  <button class="icon-btn menu-btn" id="menuBtn" aria-label="打开目录"><span></span><span></span><span></span></button>
  <a class="brand" href="{depth_prefix}index.html">
    <span class="brand-mark" aria-hidden="true">61C</span>
    <span class="brand-text"><strong>计算机体系结构</strong><em>CS61C 中文精读</em></span>
  </a>
  <div class="crumb">{crumb}</div>
  <div class="top-actions">
    <button class="search-btn" id="searchBtn" aria-label="搜索讲义"><svg viewBox="0 0 20 20" width="15" height="15" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12.8 12.8L17 17" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg><span>搜索</span><kbd>⌘K</kbd></button>
    <button class="icon-btn focus-btn" id="focusBtn" aria-label="专注模式" title="专注模式 (F)"><svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><path d="M3 7V3h4M17 7V3h-4M3 13v4h4M17 13v4h-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>
    <button class="icon-btn theme-btn" id="themeBtn" aria-label="切换主题"><svg class="i-sun" viewBox="0 0 20 20" width="16" height="16"><circle cx="10" cy="10" r="4" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M10 2v2M10 16v2M2 10h2M16 10h2M4.3 4.3l1.4 1.4M14.3 14.3l1.4 1.4M15.7 4.3l-1.4 1.4M5.7 14.3l-1.4 1.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><svg class="i-moon" viewBox="0 0 20 20" width="16" height="16"><path d="M16 12.4A6.6 6.6 0 017.6 4a6.6 6.6 0 108.4 8.4z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg></button>
  </div>
</header>
<div class="scrim" id="scrim"></div>
<div class="layout">
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-inner">
      {nav_html(site, flat, rel)}
    </div>
  </aside>
  <main class="main" id="main">
    <article class="doc{' doc-landing' if landing else ''}">
      <div class="doc-head">
        <div class="doc-eyebrow">{(('附录 ' + chapter_label.split('.')[0]) if chapter_label and not chapter_label.split('.')[0].isdigit() else ('第 ' + chapter_label)) if chapter_label else '课程首页'}</div>
        <h1 class="doc-title">{esc(title)}</h1>
        {stat_bar(cjk, latin, mins, original_url) if not landing else ''}
      </div>
      <div class="content" id="content">
{content_html}
      </div>
      {pager}
      <footer class="doc-foot">
        <p>本页译自 UC Berkeley CS 61C 官方课程讲义（作者：CS 61C Staff / Lisa Yan），原文遵循 CC BY-NC-ND 4.0。
        <a href="{original_url}" target="_blank" rel="noopener">查看英文原文 ↗</a></p>
      </footer>
    </article>
  </main>
  <aside class="toc-rail">
    <div class="toc-inner">
      {toc_html(toc)}
      <a class="toc-top" href="#top">回到顶部 ↑</a>
    </div>
  </aside>
</div>
<div class="search-modal" id="searchModal" hidden>
  <div class="search-panel" role="dialog" aria-label="搜索讲义">
    <div class="search-field">
      <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12.8 12.8L17 17" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
      <input id="searchInput" type="search" placeholder="搜索章节、术语、代码…" autocomplete="off" spellcheck="false">
      <kbd>ESC</kbd>
    </div>
    <div class="search-results" id="searchResults"><p class="search-hint">输入关键词，回车打开第一条结果</p></div>
    <div class="search-foot"><span><kbd>↑</kbd><kbd>↓</kbd> 选择</span><span><kbd>↵</kbd> 打开</span><span id="searchCount"></span></div>
  </div>
</div>
<script>window.__ROOT__='{depth_prefix}';</script>
<script src="{depth_prefix}assets/katex/katex.min.js" defer></script>
<script src="{depth_prefix}assets/katex/contrib/auto-render.min.js" defer></script>
<script src="{depth_prefix}assets/site.js?v={VER_JS}" defer></script>
</body>
</html>"""


# ---------------------------------------------------------------- landing
def landing_html(site, flat):
    doc = site.pages["index.md"]
    renderer = site.renderer_for("index.md")
    intro = renderer.render_nodes(doc["nodes"])

    cards = []
    for ch in CHAPTERS:
        items = [i for i in flat if i["chapter"]["num"] == ch["num"]]
        cjk = 0
        minutes = 0
        for it in items:
            c, l = count_text(site.pages[it["rel"]]["nodes"])
            cjk += c
            minutes += reading_minutes(c, l)
        groups = ch.get("groups") or [{"num": None, "title": None, "pages": ch["pages"]}]
        sub = " · ".join(g["title"] for g in groups if g.get("title")) if len(groups) > 1 else ""
        if not sub and groups and groups[0]["title"] is None:
            sub = ""
        cards.append({
            "num": ch["num"], "title": ch["title"], "en": ch["en"],
            "count": len(items), "mins": minutes, "cjk": cjk,
            "url": url_of(items[0]["rel"]) if items else "#",
            "sub": sub, "desc": ch.get("desc", ""),
        })

    cards_html = []
    for i, c in enumerate(cards):
        bin_num = format(int(c["num"]), "04b") if c["num"].isdigit() else "----"
        cards_html.append(f"""<a class="ch-card" href="{c['url']}" style="--i:{i}">
  <div class="ch-top"><span class="ch-num">{c['num']}</span><span class="ch-bin">{bin_num}</span></div>
  <h3 class="ch-title">{esc(c['title'])}</h3>
  <p class="ch-desc">{esc(c.get('desc', ''))}</p>
  <div class="ch-meta"><span>{c['count']} 节</span><span>{c['mins']} 分钟</span></div>
  <div class="ch-line" aria-hidden="true"></div>
</a>""")

    total_min = sum(c["mins"] for c in cards)
    total_pages = len(flat)

    return f"""<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CS61C 计算机体系结构 · 中文精读</title>
<meta name="description" content="UC Berkeley CS61C 官方课程讲义的中文精读版：数制表示、C 语言、浮点数、RISC-V、单周期 CPU、流水线、缓存、并行与虚拟内存。">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/site.css?v={VER_CSS}">
<link rel="stylesheet" href="assets/katex/katex.min.css">
<script>
(function(){{try{{var q=new URLSearchParams(location.search).get('theme');var t=q||localStorage.getItem('cs61c-theme')||'auto';if(q){{try{{localStorage.setItem('cs61c-theme',q);}}catch(e){{}}}}var d=t==='auto'?(window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):t;document.documentElement.dataset.theme=d;}}catch(e){{}}}})();
</script>
</head>
<body class="landing" id="top">
<header class="topbar topbar-landing">
  <a class="brand" href="index.html">
    <span class="brand-mark" aria-hidden="true">61C</span>
    <span class="brand-text"><strong>计算机体系结构</strong><em>CS61C 中文精读</em></span>
  </a>
  <nav class="landing-nav">
    <a href="#chapters">章节目录</a>
    <a href="#about">关于本讲义</a>
    <a href="glossary.html">术语对照</a>
    <a href="content/misc/rv32i-green-card.html">RV32I 速查卡</a>
  </nav>
  <div class="top-actions">
    <button class="search-btn" id="searchBtn" aria-label="搜索讲义"><svg viewBox="0 0 20 20" width="15" height="15" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12.8 12.8L17 17" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg><span>搜索</span><kbd>⌘K</kbd></button>
    <button class="icon-btn theme-btn" id="themeBtn" aria-label="切换主题"><svg class="i-sun" viewBox="0 0 20 20" width="16" height="16"><circle cx="10" cy="10" r="4" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M10 2v2M10 16v2M2 10h2M16 10h2M4.3 4.3l1.4 1.4M14.3 14.3l1.4 1.4M15.7 4.3l-1.4 1.4M5.7 14.3l-1.4 1.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><svg class="i-moon" viewBox="0 0 20 20" width="16" height="16"><path d="M16 12.4A6.6 6.6 0 017.6 4a6.6 6.6 0 108.4 8.4z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg></button>
  </div>
</header>

<section class="hero">
  <div class="hero-grid" aria-hidden="true"></div>
  <div class="hero-inner">
  <div class="hero-copy">
    <div class="hero-eyebrow"><span class="dot"></span> UC Berkeley · CS 61C · Great Ideas in Computer Architecture</div>
    <h1 class="hero-title">从<span class="hl">比特</span>到<span class="hl">处理器</span>，<br>把一门体系结构课读透。</h1>
    <p class="hero-sub">伯克利 CS61C 官方课程讲义的完整中文版。不是摘要，不是二手笔记——是原文逐段翻译，保留每一个推导、每一张图、每一行汇编，术语中英对照。</p>
    <div class="hero-cta">
      <a class="btn btn-primary" href="{url_of([i for i in flat if i['chapter']['num']=='1'][0]['rel'])}">从第 1 章开始 →</a>
      <a class="btn btn-ghost" href="#chapters">浏览 12 章目录</a>
    </div>
    <dl class="hero-stats">
      <div><dt>{total_pages}</dt><dd>节完整讲义</dd></div>
      <div><dt>12</dt><dd>章知识主线</dd></div>
      <div><dt>{total_min // 60}<span>h</span>{total_min % 60:02d}</dt><dd>预计通读时长</dd></div>
      <div><dt>100<span>%</span></dt><dd>术语中英对照</dd></div>
    </dl>
  </div>
  <div class="hero-art" aria-hidden="true">
    <div class="art-layer art-layer-1"></div>
    <div class="art-layer art-layer-2"></div>
    <pre class="art-code">0x003262  <span># berkeley blue</span>
0xFDB515  <span># california gold</span>
addi t0, zero, 61
slli t1, t0, 1
add  t2, t0, t1</pre>
  </div>
  </div>
</section>

<section class="chapters" id="chapters">
  <div class="sec-head">
    <h2 class="sec-title">章节目录</h2>
    <p class="sec-desc">按课程原顺序排列。左侧数字是原文的章节编号，括号里是这一章在中译本中的预计阅读时长。</p>
  </div>
  <div class="ch-grid">
    {''.join(cards_html)}
  </div>
  <div class="appendix-strip">
    <span class="ap-label">附录</span>
    <a class="ap-link" href="content/misc/rv32i-green-card.html">RV32I 速查卡 <span>指令表、寄存器与调用约定</span></a>
    <a class="ap-link" href="glossary.html">术语中英对照 <span>全部技术名词</span></a>
    <a class="ap-link" href="content/reference.html">参考文献 <span>原讲义引用来源</span></a>
  </div>
</section>

<section class="about" id="about">
  <div class="sec-head">
    <h2 class="sec-title">关于本讲义</h2>
  </div>
  <div class="about-grid">
    <div class="about-copy content">
      {intro}
    </div>
    <aside class="about-side">
      <div class="note-card">
        <h3>怎么用这份讲义</h3>
        <ol>
          <li>按章节顺序读。每一节都对应原文一节，标题编号一致。</li>
          <li>术语首次出现写成「中文（English）」，后面直接用中文；不确定时查<a href="glossary.html">术语对照表</a>。</li>
          <li>每页右下角的「英文原文 ↗」直达伯克利原站，可逐句核对。</li>
          <li>代码块可一键复制，右侧有本页目录，搜索支持 ⌘K / Ctrl+K。</li>
        </ol>
      </div>
      <div class="note-card note-card-quiet">
        <h3>翻译原则</h3>
        <p>只做语言转换，不做内容增删：原文的段落数、图注、表格、公式、代码、练习题全部保留，顺序不变。术语用「中文（English）」标注一次，之后统一用中文；汇编指令、寄存器名、函数名、地址等专有记号一律保留原文。</p>
      </div>
    </aside>
  </div>
</section>

<footer class="site-foot">
  <p>基于 <a href="https://notes.cs61c.org/" target="_blank" rel="noopener">notes.cs61c.org</a> 翻译整理 ·
  原文作者 CS 61C Staff（Lisa Yan 等）· 原文许可 <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/" target="_blank" rel="noopener">CC BY-NC-ND 4.0</a></p>
  <p class="foot-fine">本中文版仅用于个人学习，不用于商业用途；如与原站表述冲突，以英文原文为准。</p>
</footer>

<div class="search-modal" id="searchModal" hidden>
  <div class="search-panel" role="dialog" aria-label="搜索讲义">
    <div class="search-field">
      <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12.8 12.8L17 17" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
      <input id="searchInput" type="search" placeholder="搜索章节、术语、代码…" autocomplete="off" spellcheck="false">
      <kbd>ESC</kbd>
    </div>
    <div class="search-results" id="searchResults"><p class="search-hint">输入关键词，回车打开第一条结果</p></div>
    <div class="search-foot"><span><kbd>↑</kbd><kbd>↓</kbd> 选择</span><span><kbd>↵</kbd> 打开</span><span id="searchCount"></span></div>
  </div>
</div>
<script>window.__ROOT__='';</script>
<script src="assets/katex/katex.min.js" defer></script>
<script src="assets/katex/contrib/auto-render.min.js" defer></script>
<script src="assets/site.js?v={VER_JS}" defer></script>
</body>
</html>"""


# ---------------------------------------------------------------- glossary
def glossary_html(rows):
    cats = [
        ("数据与数字", ["bit", "byte", "nibble", "word", "number representation", "binary", "decimal", "hexadecimal",
                        "two's complement", "sign-magnitude", "one's complement", "overflow", "sign extension",
                        "zero extension", "floating point", "sign / exponent / mantissa (significand)",
                        "normalized / denormalized", "bias", "rounding"]),
        ("C 语言与工具链", ["compiler / interpreter", "assembler", "linker", "loader", "object file", "executable",
                          "symbol table", "relocation", "pointer", "array / string", "struct / union",
                          "heap / stack", "memory leak", "dangling pointer", "endianness (little/big endian)",
                          "linked list", "function pointer", "generic / void*"]),
        ("RISC-V 与汇编", ["ISA (instruction set architecture)", "instruction", "opcode / funct", "immediate",
                          "register", "program counter (PC)", "stack pointer (sp)", "calling convention",
                          "caller / callee", "prologue / epilogue", "pseudo-instruction", "load / store",
                          "branch / jump", "label"]),
        ("数字逻辑", ["logic gate", "transistor", "combinational logic", "sequential logic", "boolean algebra",
                    "truth table", "Karnaugh map", "sum of products (SOP)", "multiplexer (MUX) / demultiplexer",
                    "decoder / encoder", "adder / subtractor", "ALU", "flip-flop", "clock / clock period / clock frequency",
                    "setup time / hold time", "critical path", "finite state machine (FSM)"]),
        ("处理器与流水线", ["datapath", "control unit", "control signal", "single-cycle CPU", "instruction timing",
                          "pipeline / pipelining", "stage", "throughput / latency",
                          "hazard (structural/data/control)", "forwarding / bypassing", "stall / bubble",
                          "load-use hazard", "branch prediction", "delay slot", "superscalar", "CPI / clock rate"]),
        ("存储层次与缓存", ["memory hierarchy", "cache", "cache hit / miss", "hit rate / miss rate", "block / line",
                          "tag / index / offset", "direct-mapped / fully associative / set associative", "set / way",
                          "associativity", "replacement policy (LRU)", "write-through / write-back",
                          "write-allocate / no-write-allocate", "dirty bit", "valid bit", "AMAT",
                          "spatial / temporal locality", "cache blocking / tiling", "prefetch"]),
        ("虚拟内存", ["virtual memory", "physical / virtual address", "page / page table / page fault", "TLB",
                    "VPN / PPN / VPO / PPO", "translation", "context switch", "page replacement"]),
        ("并行与性能", ["SIMD / MIMD / SISD / MISD", "Flynn's taxonomy", "vector / intrinsic", "thread",
                      "parallel / concurrency", "race condition / data race", "critical section", "lock / mutex",
                      "atomic memory operation (AMO)", "cache coherence", "false sharing", "synchronization",
                      "deadlock", "matrix multiplication", "loop unrolling", "register blocking",
                      "strength reduction", "Amdahl's law", "speedup"]),
    ]
    index = {r[0]: r[1] for r in rows}
    used = set()
    blocks = []
    for cat, terms in cats:
        items = []
        for t in terms:
            if t in index:
                items.append((t, index[t]))
                used.add(t)
        if items:
            lis = "".join(f'<tr><td class="g-en">{esc(a)}</td><td class="g-zh">{esc(b)}</td></tr>' for a, b in items)
            blocks.append(f'<section class="g-cat"><h2>{cat}</h2><table class="g-table"><tbody>{lis}</tbody></table></section>')
    rest = [(a, b) for a, b in rows if a not in used]
    if rest:
        lis = "".join(f'<tr><td class="g-en">{esc(a)}</td><td class="g-zh">{esc(b)}</td></tr>' for a, b in rest)
        blocks.append(f'<section class="g-cat"><h2>其他</h2><table class="g-table"><tbody>{lis}</tbody></table></section>')

    search_json = json.dumps([{"en": a, "zh": b} for a, b in rows], ensure_ascii=False)
    return f"""<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>术语中英对照表 · CS61C 中文讲义</title>
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/site.css?v={VER_CSS}">
<script>(function(){{try{{var q=new URLSearchParams(location.search).get('theme');var t=q||localStorage.getItem('cs61c-theme')||'auto';if(q){{try{{localStorage.setItem('cs61c-theme',q);}}catch(e){{}}}}var d=t==='auto'?(window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):t;document.documentElement.dataset.theme=d;}}catch(e){{}}}})();</script>
</head>
<body id="top">
<header class="topbar">
  <a class="brand" href="index.html"><span class="brand-mark">61C</span><span class="brand-text"><strong>计算机体系结构</strong><em>CS61C 中文精读</em></span></a>
  <div class="crumb"><span class="crumb-ch">附录</span><span class="crumb-sep">/</span><span class="crumb-sec">术语中英对照表</span></div>
  <div class="top-actions">
    <button class="icon-btn theme-btn" id="themeBtn" aria-label="切换主题"><svg class="i-sun" viewBox="0 0 20 20" width="16" height="16"><circle cx="10" cy="10" r="4" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M10 2v2M10 16v2M2 10h2M16 10h2M4.3 4.3l1.4 1.4M14.3 14.3l1.4 1.4M15.7 4.3l-1.4 1.4M5.7 14.3l-1.4 1.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><svg class="i-moon" viewBox="0 0 20 20" width="16" height="16"><path d="M16 12.4A6.6 6.6 0 017.6 4a6.6 6.6 0 108.4 8.4z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg></button>
  </div>
</header>
<main class="glossary-page">
  <div class="glossary-head">
    <div class="doc-eyebrow">附录 · Glossary</div>
    <h1>术语中英对照表</h1>
    <p class="glossary-sub">讲义正文里每个术语第一次出现时写成「中文（English）」，之后统一用中文。这里是全部术语的索引，共 {len(rows)} 条。</p>
    <input id="gFilter" class="g-filter" type="search" placeholder="筛选术语，例如 cache / 缓存 / 流水线" autocomplete="off">
  </div>
  <div class="glossary-body" id="glossaryBody">
    {''.join(blocks)}
  </div>
</main>
<script>window.__ROOT__='';</script>
<script src="assets/site.js?v={VER_JS}" defer></script>
</body>
</html>"""


# ---------------------------------------------------------------- build
def copy_assets():
    if os.path.exists(ASSETS):
        shutil.rmtree(ASSETS)
    os.makedirs(ASSETS, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    theme = os.path.join(ROOT, "theme")
    shutil.copy(os.path.join(theme, "site.css"), os.path.join(ASSETS, "site.css"))
    shutil.copy(os.path.join(theme, "site.js"), os.path.join(ASSETS, "site.js"))
    shutil.copy(os.path.join(theme, "favicon.svg"), os.path.join(ASSETS, "favicon.svg"))
    katex_src = os.path.join(ROOT, "vendor", "katex")
    shutil.copytree(katex_src, os.path.join(ASSETS, "katex"))
    css = pygments_css()
    open(os.path.join(ASSETS, "code.css"), "w").write(css)
    with open(os.path.join(ASSETS, "site.css"), "a") as f:
        f.write("\n/* pygments */\n" + css)


SKIP_DIRS = {"pptx", ".git", "_build"}


def copy_content_assets():
    for root, dirs, files in os.walk(os.path.join(EN, "content")):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.endswith("_files")]
        rel_root = os.path.relpath(root, EN)
        for f in files:
            if f.endswith((".md", ".html", ".htm")):
                continue
            dst_dir = os.path.join(OUT, rel_root)
            os.makedirs(dst_dir, exist_ok=True)
            shutil.copy2(os.path.join(root, f), os.path.join(dst_dir, f))


def parse_glossary():
    path = os.path.join(ROOT, "TRANSLATE_GUIDE.md")
    rows = []
    in_table = False
    for line in open(path, encoding="utf-8"):
        s = line.strip()
        if s.startswith("|") and "英文" in s:
            in_table = True
            continue
        if in_table:
            if not s.startswith("|"):
                if rows:
                    break
                continue
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 2 and not set(cells[0]) <= set("-: "):
                rows.append((cells[0], cells[1]))
    return rows


def render_footnotes(r) -> str:
    if not getattr(r, "used_fns", None):
        return ""
    items = []
    for fid, text, _ in r.fn_defs:
        if fid not in r.used_fns:
            continue
        num = r.used_fns[fid]
        sid = re.sub(r"[^a-z0-9_-]+", "-", fid.lower())
        items.append((num, f'<li id="fn-{sid}"><span class="fn-no">{num}</span>'
                          f'<span class="fn-text">{text}</span>'
                          f'<a class="fn-back" href="#fnref-{sid}" aria-label="回到正文">↩</a></li>'))
    if not items:
        return ""
    items.sort()
    return ('<section class="footnotes"><h2 class="fn-head">注释</h2><ol>'
            + "".join(x[1] for x in items) + "</ol></section>")


def build():
    print("loading pages…")
    site = load_site()
    flat = build_flat()

    # renderers per page (needed for embeds)
    site.renderers = {}

    def renderer_for(rel):
        if rel not in site.renderers:
            site.renderers[rel] = PageRenderer(site, site.pages[rel], {})
        return site.renderers[rel]

    site.renderer_for = renderer_for

    print("rendering pages…")
    os.makedirs(OUT, exist_ok=True)
    search_index = []

    for idx, item in enumerate(flat):
        rel = item["rel"]
        doc = site.pages[rel]
        r = renderer_for(rel)
        r.link_prefix = relative_prefix(rel, "")
        body = r.render_nodes(doc["nodes"])
        body += render_footnotes(r)
        title = zh_title(doc)
        ch, g = chapter_of(rel)
        prev_item = flat[idx - 1] if idx > 0 else None
        next_item = flat[idx + 1] if idx + 1 < len(flat) else None
        html_out = page_shell(site, flat, rel, doc, body, r.toc, title, item["num"],
                              prev_item, next_item)
        out_path = os.path.join(OUT, url_of(rel))
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html_out)

        cjk, latin = count_text(doc["nodes"])
        # plain text for search
        plain = re.sub(r"<[^>]+>", " ", body)
        plain = re.sub(r"\s+", " ", plain).strip()
        search_index.append({
            "t": title, "u": url_of(rel), "n": item["num"], "c": ch["title"] if ch else "",
            "h": [{"i": h["id"], "t": h["text"]} for h in r.toc if h["level"] == 2][:20],
            "x": plain[:3000],
        })

    for rel in EXTRA_PAGES:
        doc = site.pages[rel]
        r = renderer_for(rel)
        r.link_prefix = relative_prefix(rel, "")
        body = r.render_nodes(doc["nodes"])
        html_out = page_shell(site, flat, rel, doc, body, r.toc, zh_title(doc), "", None, None)
        out_path = os.path.join(OUT, url_of(rel))
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html_out)

    print("landing…")
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(landing_html(site, flat))

    print("glossary…")
    rows = parse_glossary()
    with open(os.path.join(OUT, "glossary.html"), "w", encoding="utf-8") as f:
        f.write(glossary_html(rows))

    print("assets…")
    copy_assets()
    copy_content_assets()

    with open(os.path.join(ASSETS, "search.json"), "w", encoding="utf-8") as f:
        json.dump(search_index, f, ensure_ascii=False)
    with open(os.path.join(ASSETS, "search.js"), "w", encoding="utf-8") as f:
        f.write("window.SEARCH_DATA=" + json.dumps(search_index, ensure_ascii=False) + ";")

    missing = [rel for rel in site.pages if not site.pages[rel]["translated"]]
    print(f"pages: {len(flat)}  translated: {len(flat) - len([m for m in missing if m in [i['rel'] for i in flat]])}")
    print(f"untranslated: {len(missing)}")
    for m in missing[:20]:
        print("   missing:", m)


if __name__ == "__main__":
    build()
