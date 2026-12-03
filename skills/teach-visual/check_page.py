#!/usr/bin/env python3
"""Check a teach-visual page against its own rules.

Usage: python3 -I check_page.py page.html

Exits 0 when the page passes and 1 when it does not. Each failure names the
card and the rule, so the fix is obvious.
"""
import re
import sys
from html.parser import HTMLParser

MAX_WORDS_PER_PARAGRAPH = 45
MAX_SENTENCES_PER_PARAGRAPH = 3
MAX_WORDS_PER_CARD = 120  # outside <details>, <pre>, <svg>, and the diagram captions
MIN_CARDS, MAX_CARDS = 3, 8

VOID = {"meta", "link", "br", "hr", "img", "input", "path", "rect", "circle",
        "polygon", "line", "ellipse", "polyline", "source"}
SKIP = {"details", "pre", "svg", "script", "style", "title", "ol"}  # ol: diagram captions
BLOCKS = {"p", "li", "dd"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.problems = []
        self.comments = 0
        self.cards = []  # {"name", "words", "paras"}
        self.card_depth = None
        self.para = None
        self.visible = []
        self.has_lang = self.has_viewport = self.has_title = False

    # -- helpers
    def skipping(self):
        return any(tag in SKIP for tag, _ in self.stack)

    def fail(self, message):
        self.problems.append(message)

    # -- parser hooks
    def handle_comment(self, data):
        self.comments += 1

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if tag == "html" and a.get("lang"):
            self.has_lang = True
        if tag == "meta" and a.get("name") == "viewport":
            self.has_viewport = True
        if tag == "title":
            self.has_title = True
        if tag in ("script", "link", "img", "source", "iframe") and re.match(
                r"(https?:)?//", (a.get("src") or a.get("href") or "")):
            self.fail(f"external resource <{tag}> {a.get('src') or a.get('href')}: the page must work offline")
        if tag == "svg" and not (a.get("role") == "img" and a.get("aria-label")):
            self.fail('every <svg> needs role="img" and an aria-label')
        if tag == "section" and "card" in cls:
            self.card_depth = len(self.stack)
            self.cards.append({"name": "card %d" % (len(self.cards) + 1), "words": 0, "paras": []})
        if tag == "h2" and self.cards and self.card_depth is not None:
            self.para = ("h2", [])
        if tag in BLOCKS and self.card_depth is not None and not self.skipping() and self.para is None:
            self.para = (tag, [])
        if tag not in VOID:
            self.stack.append((tag, a))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        while self.stack:
            top, _ = self.stack.pop()
            if top == tag:
                break
        if self.para and self.para[0] == tag and self.cards:
            kind, chunks = self.para
            text = " ".join("".join(chunks).split())
            self.para = None
            if kind == "h2":
                self.cards[-1]["name"] = text.lstrip("0123456789 ")[:40] or self.cards[-1]["name"]
            else:
                self.cards[-1]["paras"].append(text)
        if tag == "section" and self.card_depth is not None and len(self.stack) == self.card_depth:
            self.card_depth = None

    def handle_data(self, data):
        if self.skipping():
            return
        self.visible.append(data)
        if self.para is not None:
            self.para[1].append(data)


def check(path):
    with open(path, encoding="utf-8") as handle:
        raw = handle.read()
    page = Page()
    page.feed(raw)
    page.close()
    problems = list(page.problems)

    if not page.has_lang:
        problems.append('<html> needs a lang attribute, for example lang="en"')
    if not page.has_viewport:
        problems.append("missing the viewport meta tag, so phones show it tiny")
    if not page.has_title:
        problems.append("missing <title>")
    if "TODO" in raw:
        problems.append("a TODO is left in the page")
    if page.comments:
        problems.append("%d HTML comment(s) left: delete the template comments" % page.comments)
    if re.search(r"@import|url\(\s*['\"]?(https?:)?//", raw):
        problems.append("a stylesheet pulls in an outside file: inline everything")
    if not MIN_CARDS <= len(page.cards) <= MAX_CARDS:
        problems.append("%d cards: use %d to %d" % (len(page.cards), MIN_CARDS, MAX_CARDS))

    for card in page.cards:
        words = 0
        for para in card["paras"]:
            n = len(para.split())
            sentences = len([s for s in re.split(r"(?<=[.!?])\s+", para) if s])
            words += n
            if n > MAX_WORDS_PER_PARAGRAPH:
                problems.append(f'"{card["name"]}": a paragraph has {n} words (max {MAX_WORDS_PER_PARAGRAPH}): "{para[:50]}..."')
            if sentences > MAX_SENTENCES_PER_PARAGRAPH:
                problems.append(f'"{card["name"]}": a paragraph has {sentences} sentences (max {MAX_SENTENCES_PER_PARAGRAPH}): "{para[:50]}..."')
        if words > MAX_WORDS_PER_CARD:
            problems.append(f'"{card["name"]}": {words} words outside details (max {MAX_WORDS_PER_CARD}): move depth into <details>')

    text = " ".join(page.visible)
    if re.search("[–—]", text):
        problems.append("an em or en dash is in the visible text: use a period or a comma")
    return problems, page


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    problems, page = check(argv[1])
    if problems:
        print("FAIL: %d problem(s)" % len(problems))
        for p in problems:
            print("  -", p)
        return 1
    print("OK: %d cards, no outside files, every paragraph short" % len(page.cards))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
