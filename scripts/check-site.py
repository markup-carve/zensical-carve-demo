"""Check every published demo surface after a real Zensical build."""

from pathlib import Path
import re

import carve


PAGES = {
    "inline": Path("site/index.html"),
    "blocks": Path("site/blocks/index.html"),
    "diagrams": Path("site/diagrams/index.html"),
    "reference": Path("site/reference/index.html"),
    "integration": Path("site/integration/index.html"),
    "markdown": Path("site/markdown/index.html"),
}
html = {name: path.read_text(encoding="utf-8") for name, path in PAGES.items()}

for name, page in html.items():
    headings = re.findall(r"<h[1-6]([^>]*)>", page)
    assert headings and all(re.search(r'\bid="[^"]+"', tag) for tag in headings), name
    assert 'class="md-nav__list" data-md-component="toc"' in page, name

assert '<a href="#The-inline-set">Section 1.1 - The inline set</a>' in html["inline"]
assert html["inline"].count('class="twemoji"') >= 3
assert 'class="spoiler"' in html["inline"]
assert 'class="swatch"' in html["inline"]
assert '<a href="https://zensical.org"' in html["inline"]
assert '<a href="blocks/" class="wikilink"' in html["inline"]
assert '<q>so it goes</q>' in html["inline"]
for name in ("inline", "reference"):
    assert 'class="spoiler" tabindex="0"' in html[name], name
for arrow in ("→", "←", "↔", "⇒", "⇐", "⇔"):
    assert arrow in html["inline"], arrow
assert '&lt;=&gt;' in html["inline"]

for name in ("inline", "reference"):
    assert not re.search(r"&lt;/#[A-Za-z]", html[name]), f"unresolved cross-reference: {name}"

blocks = html["blocks"]
for marker in ('<details>', 'class="tabs"', 'class="code-group"', '<caption>', '<table>',
               'class="task-list"', '<ol class="callouts">', 'language-python highlight',
               'language-javascript highlight', 'language-csv highlight',
               'language-tsv highlight', 'class="line-block"'):
    assert marker in blocks, marker
assert '<td>carve-py, the binding</td>' in blocks
assert '<p>+</p>' not in blocks

for marker in ('class="mermaid"', 'class="chart"', 'class="vega-lite"',
               'carve-diagram carve-diagram-graphviz', '<svg'):
    assert marker in html["diagrams"], marker
assert '<pre class="graphviz"' not in html["diagrams"]
for marker in ('data-cite-key', 'class="glossary"', '<div class="index">',
               '<figure id="wide">', '<a href="#wide">Figure 1</a>',
               '<figcaption'):
    assert marker in html["reference"], marker
for marker in ('id="included-example"', 'language-python highlight',
               'language-crv highlight', 'language-php highlight',
               'language-javascript highlight', 'AST contract 3.0',
               'Rendered outside the fence: A → B and A &lt;=&gt; B.'):
    assert marker in html["integration"], marker
for marker in ('<u>underline</u>', '<mark>highlighted</mark>',
               '<strong><em>bold italic</em></strong>'):
    assert marker in html["markdown"], marker

source = '{#intro}\n= Introduction\n\nText.\n'
tree = carve.parse(source)["tree"]
heading = tree["children"][0]
assert tree["astVersion"] == "3.0"
assert heading["type"] == "heading" and heading["attrs"]["id"] == "intro"
assert carve.to_html(source).startswith('<section id="intro">')
assert carve.to_html('--> <-- <--> ==> <== <==> <=>') == (
    '<p>→ ← ↔ ⇒ ⇐ ⇔ &lt;=&gt;</p>'
)
print("six pages, headings, extensions, includes, code highlighting and AST 3.0 checked")
