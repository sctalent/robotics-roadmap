"""Measure every lesson and write its reading time into embedded.html and index.html.

Run after changing lessons:   python3 tools/read_times.py
Only report outdated labels:  python3 tools/read_times.py --check

Careful reading of technical text: 120 words per minute, plus time for each
line of code, diagram and equation. Exercises ("Do it") are not counted.
"""
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORDS_PER_MINUTE, CODE_LINE_S, DIAGRAM_S, EQUATION_S = 120, 5, 40, 20


def minutes(lesson):
    code = re.findall(r"<pre>.*?</pre>", lesson, re.S)
    prose = re.sub(r"<svg.*?</svg>|<pre>.*?</pre>|<div class=\"doit\">.*?</div>", " ", lesson, flags=re.S)
    words = len(re.sub(r"<[^>]+>", " ", prose).split())
    lines = sum(1 for block in code for line in block.splitlines() if line.strip())
    seconds = lines * CODE_LINE_S + lesson.count("<figure") * DIAGRAM_S + lesson.count('class="eq"') * EQUATION_S
    return math.ceil(words / WORDS_PER_MINUTE + seconds / 60)


def spoken(total):
    if total < 60:
        return f"{total} min"
    hours, rest = divmod(5 * round(total / 5), 60)
    return f"{hours} h {rest} min" if rest else f"{hours} h"


def update(path_page, home_page):
    totals = {}

    def stage(match):
        block, total = match.group(0), 0

        def lesson(found):
            nonlocal total
            took = minutes(found.group(0))
            total += took
            return re.sub(r'(<span class="lesson-time">)[^<]*', rf"\g<1>{took} min read", found.group(0), count=1)

        block = re.sub(r'<section class="lesson" id="[^"]+">.*?</section>', lesson, block, flags=re.S)
        totals[match.group(1)] = total
        return re.sub(r'(<span class="stage-reading">)[^<]*', rf"\g<1>{spoken(total)}", block, count=1)

    path_page = re.sub(r'<details id="([^"]+)" class="stage.*?(?=\n        <details id="|\Z)', stage, path_page, flags=re.S)
    totals["total"] = sum(value for key, value in totals.items() if key != "math")
    home_page = re.sub(
        r'(<span class="read-time" data-read="([^"]+)">)[^<]*',
        lambda m: m.group(1) + (f"{round(totals['total'] / 60)} hours" if m.group(2) == "total" else spoken(totals[m.group(2)]) + " read"),
        home_page,
    )
    return path_page, home_page, totals


if __name__ == "__main__":
    files = [ROOT / "embedded.html", ROOT / "index.html"]
    before = [f.read_text(encoding="utf-8") for f in files]
    *after, totals = update(*before)
    if "--check" in sys.argv:
        old = [f.name for f, a, b in zip(files, before, after) if a != b]
        print("outdated reading times in: " + ", ".join(old) if old else "reading times are current")
        sys.exit(bool(old))
    for f, text in zip(files, after):
        f.write_text(text, encoding="utf-8")
    print(", ".join(f"{key} {spoken(value)}" for key, value in totals.items()))
