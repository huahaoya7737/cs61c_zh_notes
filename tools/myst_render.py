#!/usr/bin/env python3
"""A focused MyST-Markdown -> HTML renderer for the CS61C course notes.

Covers exactly the constructs used in 61c-teach/course-notes:
directives (figure/table/list-table/note-family/iframe/embed/tab-set/card/
grid/math/code/epigraph/image/blockquote), labels, cross refs, math,
footnotes, roles, pipe tables, nested lists.
"""
from __future__ import annotations

import html
import os
import re
from typing import Any

from markdown_it import MarkdownIt

MD = MarkdownIt("commonmark", {"html": True})
MD.disable("html_block")

# ---------------------------------------------------------------- utilities

def slugify(label: str) -> str:
    return re.sub(r"[^a-z0-9_-]+", "-", label.lower()).strip("-")


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def label_of(nd: dict):
    if nd.get("type") in ("directive", "code", "math"):
        return (nd.get("opts") or {}).get("label") or nd.get("label")
    return nd.get("label")


# ---------------------------------------------------------------- AST parse

DIRECTIVE_OPEN = re.compile(r"^(\s*)(:{3,})\{([A-Za-z][\w-]*)\}\s*(.*)$")
LABEL_LINE = re.compile(r"^\(#?([A-Za-z0-9][A-Za-z0-9_-]*)\)=\s*$")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
OPTION = re.compile(r"^:([A-Za-z][\w-]*):\s*(.*)$")


def split_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    fm_text = text[3:end].strip()
    body = text[end + 4:].lstrip("\n")
    fm = {}
    for line in fm_text.split("\n"):
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            v = m.group(2).strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            v = v.replace('\\"', '"').replace("\\\\", "\\")
            fm[m.group(1)] = v
    return fm, body


class Parser:
    def __init__(self, base_dir: str, rel: str):
        self.base_dir = base_dir
        self.rel = rel

    # -- entry ------------------------------------------------------------
    def parse(self, text: str) -> dict:
        fm, body = split_frontmatter(text)
        nodes = self.blocks(body.split("\n"))
        return {"frontmatter": fm, "nodes": nodes, "rel": self.rel}

    # -- block parsing ----------------------------------------------------
    def blocks(self, lines: list[str]) -> list[dict]:
        out: list[dict] = []
        i = 0
        label = None
        n = len(lines)
        while i < n:
            line = lines[i]
            s = line.strip()
            if not s:
                i += 1
                continue
            # html comment block
            if s.startswith("<!--"):
                while i < n and "-->" not in lines[i]:
                    i += 1
                i += 1
                continue
            m = LABEL_LINE.match(s)
            if m:
                label = m.group(1)
                i += 1
                continue
            start_i = i
            m = DIRECTIVE_OPEN.match(line)
            if m:
                node, i = self.directive(lines, i, label)
                if node is not None:
                    out.append(node)
                label = None
                continue
            if s.startswith("```"):
                node, i = self.fenced(lines, i, label)
                out.append(node)
                label = None
                continue
            if s.startswith("$$"):
                node, i = self.mathblock(lines, i, label)
                out.append(node)
                label = None
                continue
            m = HEADING.match(line)
            if m:
                out.append({"type": "heading", "level": len(m.group(1)),
                            "text": m.group(2).strip(), "label": label})
                label = None
                i += 1
                continue
            if re.match(r"^\^+$", s):
                i += 1
                continue
            mplus = re.match(r"^\+{3,}\s*(.*)$", s)
            if mplus:
                meta = mplus.group(1).strip()
                if meta.startswith("{"):
                    try:
                        import json as _json
                        obj = _json.loads(meta)
                        if "label" in obj and out:
                            out[-1]["label"] = obj["label"]
                            if out[-1]["type"] == "directive":
                                out[-1]["opts"]["label"] = obj["label"]
                    except Exception:
                        pass
                i += 1
                continue
            if s.startswith("|"):
                node, i = self.pipe_table(lines, i, label)
                if node:
                    out.append(node)
                label = None
                continue
            m = LIST_ITEM.match(line)
            if m:
                node, i = self.lst(lines, i)
                out.append(node)
                label = None
                continue
            if s.startswith(">"):
                node, i = self.quote(lines, i)
                out.append(node)
                label = None
                continue
            if re.match(r"^(\*\s*){3,}$|^(-\s*){3,}$|^(_\s*){3,}$", s):
                out.append({"type": "hr"})
                i += 1
                continue
            if s.startswith("[^") and "]:" in s:
                m = re.match(r"^\[\^([^\]]+)\]:\s*(.*)$", s)
                node = {"type": "fnref_def", "id": m.group(1), "text": m.group(2)}
                i += 1
                # continuation lines for footnote
                extra = []
                while i < n and lines[i].strip() and lines[i].startswith((" ", "\t")):
                    extra.append(lines[i].strip())
                    i += 1
                if extra:
                    node["text"] += " " + " ".join(extra)
                out.append(node)
                label = None
                continue
            if s.startswith("<") and re.match(r"^<(table|div|figure|p|br|hr|img|tbody)", s):
                node, i = self.raw_html(lines, i)
                out.append(node)
                label = None
                continue
            # paragraph
            para_lines = [line]
            i += 1
            while i < n:
                nxt = lines[i]
                if not nxt.strip():
                    break
                if (DIRECTIVE_OPEN.match(nxt) or nxt.strip().startswith("```")
                        or HEADING.match(nxt) or LIST_ITEM.match(nxt)
                        or nxt.strip().startswith(("$$", ">", "|", "+++", "^^^"))
                        or LABEL_LINE.match(nxt.strip())):
                    break
                para_lines.append(nxt)
                i += 1
            out.append({"type": "para", "text": "\n".join(para_lines).strip(),
                        "label": label})
            label = None
        return out

    # -- constructs -------------------------------------------------------
    def directive(self, lines: list[str], i: int, label: str | None):
        m = DIRECTIVE_OPEN.match(lines[i])
        colons = len(m.group(2))
        name = m.group(3)
        arg = m.group(4).strip()
        close = re.compile(r"^:" + "{" + str(colons) + r"}\s*$")
        j = i + 1
        body: list[str] = []
        while j < len(lines):
            if close.match(lines[j].strip()):
                break
            body.append(lines[j])
            j += 1
        raw = "\n".join(body)
        # options at head of body
        opts: dict[str, str] = {}
        k = 0
        while k < len(body):
            cur = body[k]
            if not cur.strip():
                k += 1
                continue
            om = OPTION.match(cur.strip())
            if om:
                opts[om.group(1)] = om.group(2).strip()
                k += 1
                continue
            break
        rest = body[k:]
        children = self.blocks(rest)
        node = {"type": "directive", "name": name, "arg": arg, "opts": opts,
                "children": children, "label": label, "raw": raw}
        return node, j + 1

    def fenced(self, lines: list[str], i: int, label):
        first = lines[i].strip()
        m = re.match(r"^`{3,}\s*(.*)$", first)
        info = m.group(1).strip() if m else ""
        j = i + 1
        body: list[str] = []
        while j < len(lines) and not lines[j].strip().startswith("```"):
            body.append(lines[j])
            j += 1

        opts: dict[str, str] = {}
        while body and re.match(r"^:[A-Za-z][\w-]*:", body[0].strip()):
            om = OPTION.match(body[0].strip())
            opts[om.group(1)] = om.group(2).strip()
            body.pop(0)
        while body and not body[0].strip():
            body.pop(0)

        if info.startswith("{"):
            dm = re.match(r"^\{([\w-]+)\}\s*(.*)$", info)
            name = dm.group(1) if dm else ""
            arg = dm.group(2).strip() if dm else ""
            if name == "math":
                latex = "\n".join(l for l in body if l.strip())
                latex = re.sub(r"^:[a-z-]+:.*$", "", latex, flags=re.M).strip()
                return {"type": "math", "latex": latex.strip(), "label": label,
                        "opts": opts, "raw": "\n".join(body), "_num": 0}, j + 1
            if name not in ("code", "code-block"):
                return {"type": "directive", "name": name, "arg": arg,
                        "opts": opts, "children": self.blocks(body), "label": label,
                        "raw": "\n".join(body)}, j + 1
            lang = arg
        else:
            lang = info
        return {"type": "code", "lang": lang, "text": "\n".join(body),
                "label": label, "opts": opts}, j + 1

    def mathblock(self, lines: list[str], i: int, label):
        first = lines[i].strip()
        if first != "$$" and first.startswith("$$") and first.endswith("$$") and len(first) > 4:
            return {"type": "math", "latex": first[2:-2].strip(), "label": label}, i + 1
        j = i + 1
        body = []
        while j < len(lines):
            if lines[j].strip() == "$$":
                break
            body.append(lines[j])
            j += 1
        return {"type": "math", "latex": "\n".join(body).strip(), "label": label}, j + 1

    def pipe_table(self, lines: list[str], i: int, label):
        head = lines[i]
        if i + 1 >= len(lines) or not TABLE_SEP.match(lines[i + 1]):
            # not a table: treat this line as a plain paragraph
            return {"type": "para", "text": lines[i], "label": label}, i + 1
        def cells(row: str) -> list[str]:
            row = row.strip()
            if row.startswith("|"):
                row = row[1:]
            if row.endswith("|"):
                row = row[:-1]
            return [c.strip() for c in re.split(r"(?<!\\)\|", row)]
        header = cells(head)
        seps = cells(lines[i + 1])
        align = []
        for sp in seps:
            sp = sp.strip()
            if sp.startswith(":") and sp.endswith(":"):
                align.append("center")
            elif sp.endswith(":"):
                align.append("right")
            elif sp.startswith(":"):
                align.append("left")
            else:
                align.append("")
        j = i + 2
        rows = []
        while j < len(lines) and lines[j].strip().startswith("|"):
            rows.append(cells(lines[j]))
            j += 1
        return {"type": "table", "header": header, "align": align, "rows": rows,
                "caption": None, "label": label}, j

    def lst(self, lines: list[str], i: int):
        m = LIST_ITEM.match(lines[i])
        indent = len(m.group(1))
        ordered = bool(re.match(r"\d", m.group(2)))
        start = int(re.match(r"(\d+)", m.group(2)).group(1)) if ordered else 1
        items = []
        n = len(lines)
        while i < n:
            m = LIST_ITEM.match(lines[i])
            if not m or len(m.group(1)) != indent:
                break
            content_indent = len(m.group(1)) + len(m.group(2)) + 1
            item_lines = [m.group(3)]
            i += 1
            while i < n:
                l = lines[i]
                if not l.strip():
                    # blank line: keep if the item continues afterwards
                    j = i + 1
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n:
                        nxt = lines[j]
                        ni = len(nxt) - len(nxt.lstrip())
                        if ni > indent:
                            item_lines.append("")
                            i += 1
                            continue
                    break
                ind = len(l) - len(l.lstrip())
                if ind >= content_indent:
                    item_lines.append(l[content_indent:])
                    i += 1
                elif ind > indent:
                    item_lines.append(l[ind:])
                    i += 1
                else:
                    break
            items.append(self.blocks(item_lines))
        return {"type": "list", "ordered": ordered, "start": start, "items": items}, i

    def quote(self, lines: list[str], i: int):
        body = []
        n = len(lines)
        while i < n and lines[i].strip().startswith(">"):
            body.append(re.sub(r"^\s*>\s?", "", lines[i]))
            i += 1
        return {"type": "blockquote", "children": self.blocks(body)}, i

    def raw_html(self, lines: list[str], i: int):
        s = lines[i].strip()
        if s.startswith("<table"):
            body = [lines[i]]
            j = i + 1
            while j < len(lines) and "</table>" not in lines[j]:
                body.append(lines[j])
                j += 1
            if j < len(lines):
                body.append(lines[j])
            return {"type": "raw", "html": "\n".join(body)}, j + 1
        return {"type": "para", "text": lines[i]}, i + 1


# ---------------------------------------------------------------- renderer

def pygments_css(light="friendly", dark="monokai"):
    from pygments.formatters import HtmlFormatter

    def scope(css, prefix):
        out = []
        for block in css.split("}"):
            block = block.strip()
            if not block:
                continue
            sel, _, body = block.partition("{")
            sels = ", ".join(prefix + s.strip() for s in sel.split(","))
            out.append(f"{sels}{{{body}}}")
        return "\n".join(out)

    light_css = scope(HtmlFormatter(style=light).get_style_defs(".code-block pre"),
                      'html[data-theme="light"] ')
    dark_css = scope(HtmlFormatter(style=dark).get_style_defs(".code-block pre"),
                     'html[data-theme="dark"] ')
    extra = """
html[data-theme="light"] .code-block pre { background: #f7f9fb; color: #24292f; }
html[data-theme="dark"] .code-block pre { background: #0f141b; color: #ccd6e0; }
.code-block pre code, .code-block pre code span { background: transparent !important; }
"""
    return light_css + "\n" + dark_css + extra


MATH_TEXT = {
    "rightarrow": "→", "to": "→", "leftarrow": "←", "leftrightarrow": "↔",
    "Rightarrow": "⇒", "times": "×", "cdot": "·", "div": "÷", "pm": "±",
    "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "neq": "≠", "approx": "≈",
    "infty": "∞", "sum": "∑", "prod": "∏", "lfloor": "⌊", "rfloor": "⌋",
    "lceil": "⌈", "rceil": "⌉", "equiv": "≡", "circ": "∘", "oplus": "⊕",
    "langle": "⟨", "rangle": "⟩", "ldots": "…", "dots": "…", "quad": " ",
    "qquad": " ", "text": "", "texttt": "", "mathrm": "", "times10": "×10",
}


def math_to_text(latex: str) -> str:
    latex = latex.strip()
    if latex in MATH_TEXT:
        return MATH_TEXT[latex]
    out = latex
    out = re.sub(r"\\([A-Za-z]+)", lambda m: MATH_TEXT.get(m.group(1), m.group(1)), out)
    out = out.replace("{", "").replace("}", "").replace("\\", "")
    out = out.replace("$", "")
    return out


def plain_text(md: str) -> str:
    s = md
    s = re.sub(r"\{sub\}`([^`]*)`", r"\1", s)
    s = re.sub(r"\{sup\}`([^`]*)`", r"\1", s)
    s = re.sub(r"\{del\}`([^`]*)`", r"\1", s)
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\$([^$]+)\$", lambda m: math_to_text(m.group(1)), s)
    s = re.sub(r"[*_`]", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


CALLOUT_META = {
    "note": ("ℹ", "note"),
    "tip": ("✦", "tip"),
    "hint": ("💡", "hint"),
    "warning": ("⚠", "warning"),
    "caution": ("⚠", "caution"),
    "danger": ("☠", "danger"),
    "important": ("‼", "important"),
    "exercise": ("✎", "exercise"),
    "solution": ("✓", "solution"),
    "seealso": ("→", "seealso"),
}


class Site:
    """Holds all parsed pages and cross-page registries."""

    def __init__(self, en_dir: str, zh_dir: str):
        self.en_dir = en_dir
        self.zh_dir = zh_dir
        self.pages: dict[str, dict] = {}          # rel -> parsed doc
        self.label_index: dict[str, tuple[str, str, int]] = {}  # label -> (rel, kind, num)
        self.url_of: dict[str, str] = {}

    def load(self, rel: str, url: str):
        zh_path = os.path.join(self.zh_dir, rel)
        en_path = os.path.join(self.en_dir, rel)
        path = zh_path if os.path.exists(zh_path) else en_path
        text = open(path, encoding="utf-8").read()
        doc = Parser(self.en_dir, rel).parse(text)
        doc["url"] = url
        doc["source"] = path
        doc["translated"] = os.path.exists(zh_path)
        doc["images"] = self._collect_images(doc["nodes"])
        self.pages[rel] = doc
        self.url_of[rel] = url
        self._index_labels(doc)
        return doc

    def _collect_images(self, nodes) -> list[str]:
        out = []
        def walk(ns):
            for nd in ns:
                if nd["type"] == "directive":
                    if nd["name"] in ("figure", "image"):
                        if nd["arg"] and not nd["arg"].startswith("#"):
                            out.append(nd["arg"])
                    walk(nd["children"])
                elif nd["type"] in ("list",):
                    for it in nd["items"]:
                        walk(it)
                elif nd["type"] in ("blockquote",):
                    walk(nd["children"])
        walk(nodes)
        return out

    def _index_labels(self, doc):
        counters = {"fig": 0, "tab": 0, "eq": 0}
        rel = doc["rel"]

        def kind_of(nd):
            t = nd["type"]
            if t == "directive":
                n = nd["name"]
                if n in ("figure", "image"):
                    return "fig"
                if n in ("table", "list-table"):
                    return "tab"
                if n == "math":
                    return "eq"
                return ""
            if t == "table":
                return "tab"
            if t == "math":
                return "eq"
            if t == "code":
                return "code"
            return ""

        def walk(ns, skip_tab=False):
            for nd in ns:
                t = nd["type"]
                k = kind_of(nd)
                if k in ("fig", "tab", "eq"):
                    if not (k == "tab" and skip_tab):
                        counters[k] += 1
                        nd["_num"] = counters[k]
                elif k:
                    nd["_num"] = 0
                lbl = label_of(nd)
                if lbl and lbl not in self.label_index:
                    self.label_index[lbl] = (rel, k, nd.get("_num", 0))
                if t == "list":
                    for it in nd["items"]:
                        walk(it, skip_tab=skip_tab)
                elif t == "blockquote":
                    walk(nd["children"], skip_tab=skip_tab)
                elif t == "directive":
                    walk(nd["children"], skip_tab=(t == "directive" and nd["name"] in ("table", "list-table")))
        walk(doc["nodes"])

    def label_kind_num(self, label):
        return self.label_index.get(label)


class PageRenderer:
    def __init__(self, site: Site, doc: dict, build_pages: dict[str, str]):
        self.site = site
        self.doc = doc
        self.fn_defs: list[tuple[str, str, int]] = []
        self.used_fns: dict[str, int] = {}
        self.urls = build_pages
        self.toc: list[dict] = []
        self.heading_ids: list[str] = []
        self.seen_labels: dict[str, int] = {}
        self.link_prefix = ""

    # ---- inline -------------------------------------------------------
    def inline(self, text: str) -> str:
        if text is None:
            return ""
        text = text.replace("\u00a0", " ")
        protected: list[str] = []

        def keep(html_str: str) -> str:
            protected.append(html_str)
            return f"\ue000{len(protected) - 1}\ue001"

        # math
        def math_repl(m):
            return keep(f'<span class="math">\\({esc(m.group(1))}\\)</span>')
        text = re.sub(r"(?<!\\)\$(?!\$)((?:\\.|[^$\\])+?)(?<!\\)\$", math_repl, text)

        # inline code spans (protect before emphasis handling)
        def code_repl(m):
            return keep("<code>" + esc(m.group(1)) + "</code>")
        text = re.sub(r"`([^`\n]+)`", code_repl, text)

        # roles
        def role_repl(m):
            role, content = m.group(1), m.group(2)
            tag = {"sub": "sub", "sup": "sup", "del": "del", "abbr": "abbr",
                   "kbd": "kbd", "underline": "u"}.get(role)
            if not tag:
                return m.group(0)
            return keep(f"<{tag}>{esc(content)}</{tag}>")
        text = re.sub(r"\{(sub|sup|del|abbr|kbd|underline)\}`([^`]*)`", role_repl, text)

        # cross references
        text = self._refs(text)

        # footnotes refs
        def fnref(m):
            fid = m.group(1)
            if fid not in self.used_fns:
                self.used_fns[fid] = len(self.used_fns) + 1
            num = self.used_fns[fid]
            return keep(f'<sup class="fnref"><a href="#fn-{slugify(fid)}" id="fnref-{slugify(fid)}">{num}</a></sup>')
        text = re.sub(r"\[\^([^\]]+)\](?!:)", fnref, text)

        # emphasis -> explicit tags (CommonMark fails on CJK punctuation flanking)
        text = re.sub(r"\*\*(?!\s)([^*]+?)(?<!\s)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![*\\])\*(?![\s*])([^*\n]+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", text)
        text = re.sub(r"(?<![A-Za-z0-9_])_(?!\s)([^_\n]+?)(?<!\s)_(?![A-Za-z0-9_])", r"<em>\1</em>", text)

        out = MD.renderInline(text)
        out = re.sub(r'href="([^"]*?)\.md(#[^"]*)?"', lambda m: 'href="' + m.group(1) + '.html' + (m.group(2) or '') + '"', out)
        out = re.sub(r'href="((?:content|tools|assets)/[^"]*)"', lambda m: 'href="' + self.link_prefix + m.group(1) + '"', out)
        out = re.sub(r'href="@([A-Za-z0-9_-]+)"', lambda m: 'href="#' + m.group(1) + '"', out)
        out = re.sub(r'href="#([^"]*?)="', r'href="#\1"', out)
        out = re.sub(r'href="([A-Za-z0-9_-]+)="', r'href="#\1"', out)

        def local_anchor(m):
            anc = m.group(1)
            info = self.site.label_index.get(anc)
            if info and info[0] != self.doc["rel"]:
                return 'href="' + self.link_prefix + self.site.url_of.get(info[0], "") + "#" + anc + '"'
            return m.group(0)
        out = re.sub(r'href="#([A-Za-z0-9_-]+)"', local_anchor, out)
        # restore in reverse to handle nesting
        for idx in reversed(range(len(protected))):
            out = out.replace(f"\ue000{idx}\ue001", protected[idx])
        return out

    def _refs(self, text: str) -> str:
        def repl(m):
            label = m.group(1)
            info = self.site.label_kind_num(label)
            if not info:
                return m.group(0)
            rel, kind, num = info
            word = {"fig": "图", "tab": "表", "eq": "式"}.get(kind, "节")
            url = "#" + slugify(label)
            if rel != self.doc["rel"]:
                url = self.link_prefix + self.site.url_of.get(rel, "#") + "#" + slugify(label)
            cls = "xref"
            return f'<a class="{cls}" href="{url}">{word} {num}</a>'
        return re.sub(r"@((?:fig|tab|eq|sec)-[A-Za-z0-9_-]+)", repl, text)

    # ---- blocks -------------------------------------------------------
    def render_nodes(self, nodes: list[dict]) -> str:
        out = []
        for nd in nodes:
            out.append(self.node(nd))
        return "\n".join(x for x in out if x)

    def node(self, nd: dict) -> str:
        t = nd["type"]
        fn = getattr(self, "n_" + t, None)
        if fn is None:
            return ""
        out = fn(nd)
        lbl = label_of(nd)
        if lbl and out and f'id="{slugify(lbl)}"' not in out:
            out = f'<span class="anchor-target" id="{slugify(lbl)}"></span>' + out
        return out

    def n_para(self, nd):
        return f'<p>{self.inline(nd["text"])}</p>'

    def n_hr(self, nd):
        return '<hr class="rule">'

    def n_raw(self, nd):
        h = nd["html"]
        if h.lstrip().startswith("<table"):
            return f'<div class="table-wrap">{h}</div>'
        return h

    def n_fnref_def(self, nd):
        self.fn_defs.append((nd["id"], self.inline(nd["text"]), 0))
        return ""

    def n_heading(self, nd):
        level = nd["level"]
        label = nd.get("label")
        hid = slugify(label) if label else f"h{len(self.heading_ids) + 1}"
        if hid in self.seen_labels:
            hid = f"{hid}-{len(self.heading_ids)}"
        self.seen_labels[hid] = 1
        self.heading_ids.append(hid)
        text = self.inline(nd["text"])
        if level <= 3:
            self.toc.append({"level": level, "id": hid, "text": plain_text(nd["text"]), "label": label})
        return f'<h{level} id="{hid}">{text}<a class="h-anchor" href="#{hid}" aria-hidden="true">#</a></h{level}>'

    def n_blockquote(self, nd):
        return f'<blockquote>{self.render_nodes(nd["children"])}</blockquote>'

    def n_list(self, nd):
        if nd["ordered"]:
            start = "" if nd["start"] == 1 else f' start="{nd["start"]}"'
            return f"<ol{start}>" + "".join(
                f"<li>{self.render_nodes(it)}</li>" for it in nd["items"]) + "</ol>"
        return "<ul>" + "".join(
            f"<li>{self.render_nodes(it)}</li>" for it in nd["items"]) + "</ul>"

    def n_code(self, nd):
        lang = (nd.get("lang") or "").strip()
        lang = lang.split()[0] if lang else ""
        code = nd["text"]
        try:
            from pygments import highlight
            from pygments.lexers import get_lexer_by_name, TextLexer
            from pygments.formatters import HtmlFormatter
            lexer = get_lexer_by_name(lang) if lang else None
        except Exception:
            lexer = None
        if lexer is None:
            body = esc(code)
            cls = "hl"
        else:
            try:
                body = highlight(code, lexer, HtmlFormatter(nowrap=True))
                cls = "hl"
            except Exception:
                body = esc(code)
                cls = "hl"
        linenos = "linenos" in (nd.get("opts") or {})
        if linenos:
            lines = body.split("\n")
            rows = "".join(
                f'<span class="ln"><span class="ln-no">{i + 1}</span><span class="ln-tx">{l or " "}</span></span>'
                for i, l in enumerate(lines))
            body = f'<span class="ln-wrap">{rows}</span>'
        label = nd.get("label")
        idattr = f' id="{slugify(label)}"' if label else ""
        return (f'<div class="code-block"{idattr} data-lang="{esc(lang)}">'
                f'<div class="code-head"><span class="code-lang">{esc(lang) or "text"}</span>'
                f'<button class="code-copy" type="button" aria-label="复制代码">复制</button></div>'
                f'<pre class="{cls}"><code>{body}</code></pre></div>')

    def n_math(self, nd):
        label = nd.get("label")
        idattr = f' id="{slugify(label)}"' if label else ""
        num = nd.get("_num")
        numhtml = f'<span class="eq-no">({num})</span>' if label else ""
        return f'<div class="math-block"{idattr}><div class="math">\\[{nd["latex"]}\\]</div>{numhtml}</div>'

    def n_table(self, nd):
        return self.render_table(nd["header"], nd["align"], nd["rows"],
                                 label=nd.get("label"), caption=nd.get("caption"),
                                 num=nd.get("_num"))

    def render_table(self, header, align, rows, label=None, caption=None, num=None):
        def cell(tag, txt, al):
            style = f' style="text-align:{al}"' if al else ""
            return f"<{tag}{style}>{self.inline(txt)}</{tag}>"
        head = ""
        if header:
            head = "<thead><tr>" + "".join(
                cell("th", c, align[i] if i < len(align) else "")
                for i, c in enumerate(header)) + "</tr></thead>"
        body_rows = []
        for r in rows:
            body_rows.append("<tr>" + "".join(
                cell("td", c, align[i] if i < len(align) else "")
                for i, c in enumerate(r)) + "</tr>")
        table = f'<div class="table-wrap"><table>{head}<tbody>{"".join(body_rows)}</tbody></table></div>'
        idattr = f' id="{slugify(label)}"' if label else ""
        cap = ""
        if caption or (label and num):
            numhtml = f'<span class="tbl-no">表 {num}</span>' if label and num else ""
            cap = f'<figcaption>{numhtml}{self.inline(caption or "")}</figcaption>'
        return f'<figure class="tbl"{idattr}>{cap}{table}</figure>'

    # ---- directives ---------------------------------------------------
    def n_directive(self, nd):
        name = nd["name"]
        if name in ("figure", "image"):
            return self.d_figure(nd)
        if name == "table":
            return self.d_table(nd)
        if name == "list-table":
            return self.d_list_table(nd)
        if name in CALLOUT_META:
            return self.d_callout(nd)
        if name == "iframe":
            return self.d_iframe(nd)
        if name == "embed":
            return self.d_embed(nd)
        if name == "tab-set":
            return self.d_tabset(nd)
        if name == "tab-item":
            return self.d_tabitem(nd)
        if name == "card":
            return self.d_card(nd)
        if name in ("grid", "grid-item"):
            return self.d_grid(nd)
        if name == "math":
            return self.d_math(nd)
        if name in ("code", "code-block"):
            return self.d_code(nd)
        if name == "epigraph":
            return f'<blockquote class="epigraph">{self.render_nodes(nd["children"])}</blockquote>'
        if name == "blockquote":
            return f'<blockquote>{self.render_nodes(nd["children"])}</blockquote>'
        # unknown: render children in a generic container
        cls = "dx-" + re.sub(r"[^a-z0-9-]", "", name)
        title = ""
        if nd["arg"]:
            title = f'<div class="dx-title">{self.inline(nd["arg"])}</div>'
        return f'<div class="{cls}">{title}{self.render_nodes(nd["children"])}</div>'

    def d_figure(self, nd):
        arg = nd["arg"].strip()
        opts = nd["opts"]
        label = label_of(nd)
        alt = opts.get("alt", "")
        width = opts.get("width", "")
        align = opts.get("align", "center")
        nodes = list(nd["children"])
        caption = ""
        if nodes:
            last = nodes[-1]
            txt = None
            if last["type"] == "para":
                txt = last["text"]
            elif last["type"] == "list" and len(last["items"]) == 1:
                item = last["items"][0]
                if len(item) == 1 and item[0]["type"] == "para":
                    txt = item[0]["text"]
                    if last.get("ordered"):
                        start = last.get("start", 1)
                        txt = f"{start}. " + txt
            if txt is not None and len(txt) < 160:
                caption = self.inline(txt)
                nodes = nodes[:-1]
        body_extra = self.render_nodes(nodes).strip()
        idattr = f' id="{slugify(label)}"' if label else ""
        num = nd.get("_num")
        no = f'<span class="fig-no">图 {num}</span>' if label and num else ""

        if arg.startswith("#"):
            inner = self.embed_html(arg[1:], strip_ids=True)
            body_html = inner + body_extra
        elif arg:
            style = f' style="width:{width}"' if width else ""
            img = f'<img src="{esc(arg)}" alt="{esc(alt)}" loading="lazy" decoding="async"{style}>'
            body_html = f'<div class="fig-img">{img}</div>' + body_extra
        else:
            body_html = body_extra

        wrapcls = "fig"
        if align == "left":
            wrapcls += " align-left"
        elif align == "right":
            wrapcls += " align-right"
        caphtml = f'<figcaption>{no}{caption}</figcaption>' if (caption or no) else ""
        return (f'<figure class="{wrapcls}"{idattr}><div class="fig-body">{body_html}</div>{caphtml}</figure>')

    def d_table(self, nd):
        cap_nodes = nd["children"]
        caption = nd["arg"]
        rows = []
        table_node = None
        for c in cap_nodes:
            if c["type"] in ("table",):
                table_node = c
            elif c["type"] == "raw":
                return f'<figure class="tbl">{self.render_nodes([c])}</figure>'
        if table_node is None:
            return self.render_nodes(cap_nodes)
        return self.render_table(table_node["header"], table_node["align"],
                                 table_node["rows"], label=label_of(nd) or label_of(table_node),
                                 caption=caption, num=nd.get("_num"))

    def d_list_table(self, nd):
        opts = nd["opts"]
        header_rows = int(opts.get("header-rows", "0") or 0)
        rows: list[list[str]] = []
        for item in nd["children"]:
            if item["type"] != "list":
                continue
            row = []
            for cell_nodes in item["items"]:
                row.append(self.render_nodes(cell_nodes).strip())
            rows.append(row)
        if not rows:
            return ""
        ncols = max(len(r) for r in rows)
        for r in rows:
            while len(r) < ncols:
                r.append("")
        head = rows[:header_rows]
        body = rows[header_rows:]
        caption = nd["arg"]
        label = label_of(nd)
        num = nd.get("_num")
        headhtml = ""
        if head:
            headhtml = "<thead>" + "".join("<tr>" + "".join(f"<th>{c}</th>" for c in r) + "</tr>" for r in head) + "</thead>"
        bodyhtml = "<tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body) + "</tbody>"
        idattr = f' id="{slugify(label)}"' if label else ""
        no = f'<span class="tbl-no">表 {num}</span>' if label and num else ""
        cap = f'<figcaption>{no}{self.inline(caption)}</figcaption>' if caption or no else ""
        return (f'<figure class="tbl"{idattr}>{cap}<div class="table-wrap">'
                f"<table>{headhtml}{bodyhtml}</table></div></figure>")

    def d_callout(self, nd):
        name = nd["name"]
        icon, cls = CALLOUT_META[name]
        title = nd["arg"]
        classes = nd["opts"].get("class", "")
        dropdown = "dropdown" in classes
        body = self.render_nodes(nd["children"])
        title_html = self.inline(title) if title else {
            "note": "说明", "tip": "技巧", "hint": "提示", "warning": "注意",
            "caution": "小心", "danger": "危险", "important": "重要",
            "exercise": "练习", "solution": "解答", "seealso": "参见"}.get(name, "")
        has_emoji = any(ch in title for ch in "🎥📺📝⚠️💡🧠🔧✏️")
        icon_html = "" if has_emoji else f'<span class="co-icon" aria-hidden="true">{icon}</span>'
        title_html = f'<span class="co-title">{title_html}</span>' if title_html else ""
        head = icon_html + title_html
        if dropdown:
            return (f'<details class="callout {cls} in-{name}"><summary>{head}'
                    f'<span class="co-chevron" aria-hidden="true"></span></summary>'
                    f'<div class="co-body">{body}</div></details>')
        return f'<div class="callout {cls} in-{name}"><div class="co-head">{head}</div><div class="co-body">{body}</div></div>'

    def d_iframe(self, nd):
        url = nd["arg"].strip().strip('"')
        if url.startswith("/static/") or "ieee754-converter" in url:
            ext = "https://notes.cs61c.org" + url
            return (f'<a class="tool-card" href="{esc(ext)}" target="_blank" rel="noopener">'
                    f'<span class="tool-ico">⌗</span>'
                    f'<span class="tool-txt"><strong>IEEE 754 在线转换器</strong>'
                    f'<em>原站交互工具：十进制 / 二进制与单双精度浮点位模式互转</em></span>'
                    f'<span class="tool-go">打开 ↗</span></a>')
        title = nd["opts"].get("title", "课程视频").strip('"')
        width = nd["opts"].get("width", "100%")
        label = nd.get("label")
        idattr = f' id="{slugify(label)}"' if label else ""
        return (f'<div class="video"{idattr} style="max-width:{width}">'
                f'<div class="video-frame"><iframe src="{esc(url)}" title="{esc(title)}" '
                f'loading="lazy" frameborder="0" allow="accelerometer; autoplay; clipboard-write; '
                f'encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe></div>'
                f'<div class="video-cap"><span>{self.inline(title)}</span>'
                f'<a href="{esc(url)}" target="_blank" rel="noopener">在新窗口打开</a></div></div>')

    def resolve_label(self, label: str):
        if label in self.site.label_index:
            return label
        stripped = re.sub(r"^(?:code|block|fig|tab|sec)-", "", label)
        cands = [c for c in self.site.label_index
                 if c == stripped or c.startswith(label) or label.startswith(c)
                 or re.sub(r"^(?:code|block|fig|tab|sec)-", "", c) == stripped]
        if len(cands) == 1:
            return cands[0]
        if cands:
            return sorted(cands, key=len)[-1]
        return None

    def rebase_urls(self, html_str: str, source_rel: str) -> str:
        import posixpath
        srcdir = posixpath.dirname(source_rel)

        base_url = self.site.url_of.get(source_rel, "")

        def repl(m):
            attr, url = m.group(1), m.group(2)
            if url.startswith("#fn-"):
                return f'{attr}="{self.link_prefix}{base_url}{url}"'
            if re.match(r"^(?:[a-z]+:|//|#|/)", url, re.I):
                return m.group(0)
            frag = ""
            if "#" in url:
                url, frag = url.split("#", 1)
                frag = "#" + frag
            query = ""
            if "?" in url:
                url, query = url.split("?", 1)
                query = "?" + query
            if not url:
                return m.group(0)
            stripped = url
            while stripped.startswith("../"):
                stripped = stripped[3:]
            if stripped.startswith(("content/", "tools/", "assets/")):
                target = stripped
            else:
                target = posixpath.normpath(posixpath.join(srcdir, url))
            return f'{attr}="{self.link_prefix}{target}{query}{frag}"'
        return re.sub(r'(src|href)="([^"]+)"', repl, html_str)

    def embed_html(self, label: str, strip_ids=False) -> str:
        resolved = self.resolve_label(label)
        if resolved:
            label = resolved
        info = self.site.label_index.get(label)
        if not info:
            return f'<p class="missing-embed">（缺少引用的内容：{esc(label)}）</p>'
        rel, kind, num = info
        target_doc = self.site.pages[rel]
        target_renderer = self.site.renderer_for(rel)
        html_str = target_renderer.render_label(label)
        if rel != self.doc["rel"]:
            html_str = self.rebase_urls(html_str, rel)
        if strip_ids:
            html_str = re.sub(r'\sid="[^"]*"', "", html_str)
            html_str = re.sub(r'<a class="h-anchor".*?</a>', "", html_str)
        return html_str

    def d_embed(self, nd):
        label = nd["arg"].strip().lstrip("#")
        opts = nd["opts"]
        inner = self.embed_html(label)
        if "caption" in opts:
            return inner
        return f'<div class="embed">{inner}</div>'

    def render_label(self, label: str) -> str:
        info = self.site.label_index.get(label)
        if info and info[1] == "sec":
            sec = self.section_nodes(label)
            if sec:
                return self.render_nodes(sec)
        for nd in self._iter_labeled(self.doc["nodes"]):
            if label_of(nd) == label:
                if nd["type"] == "heading":
                    sec = self.section_nodes(label)
                    if sec:
                        return self.render_nodes(sec)
                return self.node(nd)
        return f'<p class="missing-embed">（缺少引用的内容：{esc(label)}）</p>'

    def _iter_labeled(self, nodes):
        for nd in nodes:
            yield nd
            if nd["type"] == "list":
                for it in nd["items"]:
                    yield from self._iter_labeled(it)
            elif nd["type"] == "directive":
                yield from self._iter_labeled(nd["children"])
            elif nd["type"] == "blockquote":
                yield from self._iter_labeled(nd["children"])

    def section_nodes(self, label: str):
        nodes = self.doc["nodes"]
        for i, nd in enumerate(nodes):
            if nd["type"] == "heading" and label_of(nd) == label:
                lvl = nd["level"]
                out = [nd]
                for nx in nodes[i + 1:]:
                    if nx["type"] == "heading" and nx["level"] <= lvl:
                        break
                    out.append(nx)
                return out
        return None

    def d_tabset(self, nd):
        items = [c for c in nd["children"] if c["type"] == "directive" and c["name"] == "tab-item"]
        if not items:
            return self.render_nodes(nd["children"])
        gid = f"tabs-{len(self.heading_ids)}-{abs(hash(nd['arg'] + str(len(self.toc)))) % 10000}"
        buttons, panels = [], []
        for idx, it in enumerate(items):
            label = it["arg"] or f"选项 {idx + 1}"
            active = " active" if idx == 0 else ""
            buttons.append(
                f'<button type="button" class="tab-btn{active}" role="tab" aria-selected="{"true" if idx == 0 else "false"}" '
                f'data-tab="tab-{gid}-{idx}">{self.inline(label)}</button>')
            panels.append(
                f'<div class="tab-panel{active}" role="tabpanel" id="tab-{gid}-{idx}">'
                f'{self.render_nodes(it["children"])}</div>')
        return (f'<div class="tabs" data-tabs><div class="tab-bar" role="tablist">{"".join(buttons)}</div>'
                f'<div class="tab-panels">{"".join(panels)}</div></div>')

    def d_tabitem(self, nd):
        return self.render_nodes(nd["children"])

    def d_card(self, nd):
        header = nd["opts"].get("header", "") or nd["arg"]
        body = self.render_nodes(nd["children"])
        head = f'<div class="card-head">{self.inline(header)}</div>' if header else ""
        return f'<div class="card">{head}<div class="card-body">{body}</div></div>'

    def d_grid(self, nd):
        if nd["name"] == "grid":
            cols = nd["opts"].get("cols") or (nd["arg"] or "3").strip() or "3"
            return f'<div class="grid" style="--cols:{cols}">{self.render_nodes(nd["children"])}</div>'
        return f'<div class="grid-item">{self.render_nodes(nd["children"])}</div>'

    def d_math(self, nd):
        latex = "\n".join(
            c.get("text", "") if c["type"] == "para" else ""
            for c in nd["children"]).strip()
        latex = nd["raw"].strip() if not latex else latex
        # strip option lines from raw
        latex = re.sub(r"^:[a-z-]+:.*$", "", latex, flags=re.M).strip()
        latex = "\n".join(l for l in latex.split("\n") if l.strip())
        label = label_of(nd)
        num = nd.get("_num")
        idattr = f' id="{slugify(label)}"' if label else ""
        no = f'<span class="eq-no">({num})</span>' if label and num else ""
        return f'<div class="math-block"{idattr}><div class="math">\\[{latex}\\]</div>{no}</div>'

    def d_code(self, nd):
        lang = nd["arg"].strip()
        text = nd["raw"]
        text = re.sub(r"^:[a-z-]+:\s*$", "", text, flags=re.M).strip("\n")
        fake = {"type": "code", "lang": lang, "text": text, "opts": nd["opts"], "label": label_of(nd)}
        return self.n_code(fake)

