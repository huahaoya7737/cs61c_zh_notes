#!/usr/bin/env python3
"""QA lint over translated markdown: leftovers, broken syntax, untranslated prose."""
import os, re, sys, json

EN = "/Users/huahao/DSH/DSH-chat/cs61c-course-notes"
ZH = "/Users/huahao/DSH/DSH-chat/cs61c-zh/zh"

CJK = re.compile(r"[\u4e00-\u9fff]")
LATIN_WORD = re.compile(r"[A-Za-z][A-Za-z'-]{2,}")


def en_labels():
    labels = set()
    for root, dirs, files in os.walk(EN):
        for f in files:
            if not f.endswith(".md"):
                continue
            t = open(os.path.join(root, f), encoding="utf-8").read()
            labels.update(re.findall(r"^###?\s?\(([a-zA-Z0-9_-]+)\)=", t, re.M))
            labels.update(re.findall(r"^\s*:label:\s*([A-Za-z0-9_-]+)", t, re.M))
            labels.update(re.findall(r"^\(([a-zA-Z0-9_-]+)\)=\s*$", t, re.M))
            labels.update(re.findall(r'"label"\s*:\s*"([^"]+)"', t))
    return labels


def main():
    labels = en_labels()
    problems = []
    for root, dirs, files in os.walk(ZH):
        for f in files:
            if not f.endswith(".md"):
                continue
            path = os.path.join(root, f)
            rel = os.path.relpath(path, ZH)
            lines = open(path, encoding="utf-8").read().split("\n")
            in_code = False
            for i, line in enumerate(lines, 1):
                s = line.strip()
                if s.startswith("```"):
                    in_code = not in_code
                    continue
                if in_code:
                    continue
                # unresolved references
                for ref in re.findall(r"@((?:fig|tab|sec|eq)-[A-Za-z0-9_-]+)", line):
                    if ref not in labels:
                        problems.append((rel, i, "bad-ref", ref))
                # broken link syntax: [text] not followed by ( or [ or :
                if re.search(r"\[[^\]\n]{1,40}\](?!\(|\[|:|\{)", line) and "`" not in line:
                    frag = re.search(r"\[[^\]\n]{1,40}\](?!\(|\[|:|\{)", line).group(0)
                    if not frag.startswith("[^"):
                        problems.append((rel, i, "broken-link", frag))
                # unbalanced bold
                if line.count("**") % 2 == 1:
                    problems.append((rel, i, "odd-bold", s[:60]))
                # untranslated prose line: long latin sentence, no CJK
                if not CJK.search(line) and len(LATIN_WORD.findall(line)) > 8 and not s.startswith(("|", "-", "*", ":", "#", "!")):
                    problems.append((rel, i, "untranslated", s[:70]))


    print(json.dumps(problems, ensure_ascii=False, indent=0)[:200])
    print(f"\n{len(problems)} problems in {len(set(p[0] for p in problems))} files")
    by_kind = {}
    for rel, i, kind, frag in problems:
        by_kind.setdefault(kind, []).append((rel, i, frag))
    for kind, items in by_kind.items():
        print(f"\n== {kind} ({len(items)})")
        for rel, i, frag in items[:25]:
            print(f"  {rel}:{i}  {frag}")


if __name__ == "__main__":
    main()
