#!/usr/bin/env python3
"""Compare structure signatures between English source and Chinese translation."""
import os, re, json, sys

EN = "/Users/huahao/DSH/DSH-chat/cs61c-course-notes"
ZH = "/Users/huahao/DSH/DSH-chat/cs61c-zh/zh"

DIRECTIVE = re.compile(r'^(:{3,})\{(\w[\w-]*)\}', re.M)
FENCE = re.compile(r'^```(.*)$', re.M)

def sig(text):
    lines = text.split('\n')
    directives = [(len(m.group(1)), m.group(2)) for m in DIRECTIVE.finditer(text)]
    fences = [l.strip() for l in lines if l.startswith('```')]
    labels = re.findall(r'^\(([a-z0-9-]+)\)=\s*$', text, re.M)
    opts = re.findall(r'^:label:\s*(\S+)', text, re.M)
    refs = re.findall(r'@(?:fig|tab|sec|eq)-[a-z0-9-]+', text)
    anchors = re.findall(r'\]\(#([a-z0-9-]+)\)', text)
    imgs = re.findall(r'images/[A-Za-z0-9_./-]+\.(?:png|jpg|jpeg|gif|svg)', text)
    embeds = re.findall(r':::\{embed\}\s*(#\S+)', text)
    iframes = re.findall(r':::\{iframe\}\s*(\S+)', text)
    urls = re.findall(r'https?://[^\s\)]+', text)
    heads = [(len(m.group(1)), ) for m in re.finditer(r'^(#{1,6})\s', text, re.M)]
    rows = [l for l in lines if l.strip().startswith('|')]
    items = [l for l in lines if re.match(r'^\s*(?:[-*+]|\d+\.)\s', l)]
    math_blocks = len(re.findall(r'\$\$', text))
    return dict(directives=directives, fences=fences, labels=labels, opts=opts,
                refs=refs, anchors=anchors, imgs=imgs, embeds=embeds,
                iframes=len(iframes), urls=len(urls), heads=len(heads),
                rows=len(rows), items=len(items), math=math_blocks)

def cmp(a, b, key):
    if a[key] != b[key]:
        return (key, a[key], b[key])
    return None

def main(files=None):
    report = []
    total = 0
    for root, dirs, fs in os.walk(EN):
        if '.git' in root:
            continue
        for f in fs:
            if not f.endswith('.md'):
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, EN)
            if files and rel not in files:
                continue
            total += 1
            q = os.path.join(ZH, rel)
            if not os.path.exists(q):
                report.append((rel, 'MISSING', None, None))
                continue
            a = sig(open(p, encoding='utf-8').read())
            b = sig(open(q, encoding='utf-8').read())
            diffs = []
            for k in ('directives', 'fences', 'labels', 'opts', 'refs', 'anchors',
                      'imgs', 'embeds', 'iframes', 'urls', 'heads', 'rows', 'items', 'math'):
                d = cmp(a, b, k)
                if d:
                    diffs.append(d)
            if diffs:
                report.append((rel, 'DIFF', diffs, None))
    print(f"checked {total} files, {len(report)} problems")
    for rel, kind, diffs, _ in report:
        if kind == 'MISSING':
            print(f"MISSING {rel}")
        else:
            print(f"DIFF {rel}")
            for k, av, bv in diffs:
                if k in ('directives',):
                    print(f"   directives en={av} zh={bv}")
                elif k == 'fences':
                    print(f"   fences en={av} zh={bv}")
                else:
                    print(f"   {k}: en={av!r} zh={bv!r}")
    return len(report)

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1:] or None) == 0 else 1)
