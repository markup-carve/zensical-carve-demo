# zensical-carve-demo

A [Zensical][zensical] documentation site whose pages are written in
[Carve][carve] instead of Markdown, built by [zensical-carve][plugin] with
the standard Carve extensions except tab normalization and the transform that
turns inline footnotes into parentheses.

**→ [markup-carve.github.io/zensical-carve-demo](https://markup-carve.github.io/zensical-carve-demo/)**

Zensical is the successor to MkDocs and Material for MkDocs, from the same team.

## What is in it

| Page | Source | Shows |
| --- | --- | --- |
| The inline set | [`docs/index.crv`](docs/index.crv) | the inline marks against their Markdown spellings, symbols as twemoji, automatic typography, semantic spans, a spoiler, a color swatch |
| Blocks | [`docs/blocks.crv`](docs/blocks.crv) | admonitions, a collapsible section, tabs, a table with header cells and a caption, a CSV table, a list table, a code group, code callouts, math, a line block |
| Diagrams | [`docs/diagrams.crv`](docs/diagrams.crv) | Graphviz drawn at build time; Mermaid, Chart.js and Vega-Lite drawing in the browser; D2, WaveDrom and ABC as source |
| Markdown, for contrast | [`docs/markdown.md`](docs/markdown.md) | the same constructs in Markdown plus the 22 extensions `zensical new` enables |
| Reference features | [`docs/reference.crv`](docs/reference.crv) | citations with typed locators, a glossary, an index entry, numbered headings, a captioned figure |
| Integration and AST | [`docs/integration.crv`](docs/integration.crv) | a real include, the published Python API, AST 3.0 IDs, and highlighted Carve source |

## Build it yourself

```bash
pip install -r requirements.txt
sudo apt-get install graphviz   # `dot` draws one diagram at build time
./build.sh                      # renders every .crv, then builds
zensical serve                  # or preview at localhost:8000
```

The local build and the deploy workflow both install [`requirements.txt`](requirements.txt).
It pins Zensical, the `zensical-carve` plugin, the `carve-lang` Python binding
and the `pygments-carve` lexer. These packages have independent release cycles.

`build.sh` enables the Carve 0.2 standard extensions listed by the engine,
apart from the two transforms the demo deliberately leaves out. It enables
includes with a containment root at the checkout, so the integration page can
pull a snippet from outside the site page directory. The Carve fences on the
Markdown page render with the same extensions as the `.crv` pages.

Everything that is not the list is configured in `zensical.toml`, in a
`[tool.zensical-carve]` table Zensical itself ignores:

```toml
[tool.zensical-carve]
emoji = "twemoji"
prerender = ["graphviz"]

[tool.zensical-carve.prerender-command]
graphviz = "dot -Tsvg {input}"
```

A flag beats the table, which is what lets the extension list stay dynamic in
`build.sh` while these settings stay written down.

The `.crv` files are the sources. `zensical-carve build` writes a `.md` beside
each one, and those are gitignored - regenerate rather than edit them. A
handwritten `.md` is never overwritten: a `.crv` with the same name is skipped
with a warning.

## Things worth knowing, all measured

- **The table of contents, permalinks, syntax highlighting and copy button are
  the theme's own.** The plugin hands headings and code blocks back to Zensical
  as Markdown; everything else stays as Carve's HTML. A page rendered as HTML all
  the way down builds fine and then has an empty table of contents.
- **One diagram is drawn during the build, the rest in your browser.**
  `prerender = ["graphviz"]` sends the Graphviz source through the local `dot`
  binary and puts the SVG in the page, so nothing is downloaded for it and
  nothing shifts when it appears - the demo dropped `@hpcc-js/wasm` and its
  hydration code with it. Mermaid, Chart.js and Vega-Lite stay client-side on
  purpose, so one page shows both shapes.
- **`:smile:` needs a symbol map, not an extension.** The parsing is core Carve;
  the map from a name to a glyph is a render option, and a document that reaches
  an engine without one renders the shortcode as its own source text. This site
  sets `emoji = "twemoji"`, which reuses Zensical's own emoji index, so a
  shortcode on a Carve page and one on a Markdown page cannot drift apart.
- **Mermaid needed no configuration.** Carve's `fenced-render` preset emits
  `<pre class="mermaid">`, which is the same hook Zensical's own mermaid fence
  emits, so a site that already draws mermaid picks these up unchanged. The
  demo's own hydration script deliberately does *not* handle mermaid - running it
  twice makes the theme throw `UnknownDiagramError`.
- **D2 stays source here.** Carve ships it as one of eight diagram presets, but a
  preset only marks the block for a client library, and this site loads none for
  D2. Zensical tracks D2 support as an open change request
  ([zensical/backlog#29][d2]).
- **A wiki link is written `:wiki[page]`.** `[[page]]` is not Carve 0.2 syntax and
  stays literal. The page name becomes a relative URL, and `:wiki[page|text]`
  gives the link its own text.
- **`docs/stylesheets/carve.css`** styles the constructs Material does not know
  about - tabs, spoilers, swatches, callouts, captions, line blocks - scoped
  under `.md-typeset` and using the theme's own color tokens, so both color
  schemes work. It also hides Carve's heading permalinks, because with every
  extension on both Carve and the theme add one.
- **The Python tree view uses AST 3.0.** Its explicit heading ID is read from
  `attrs.id`; generated heading IDs appear as `generatedId`. The integration's
  TOML and command-line configuration use extension name strings, not an enum.

[carve]: https://markup-carve.github.io/carve/
[zensical]: https://zensical.org/
[plugin]: https://github.com/markup-carve/zensical-carve
[d2]: https://github.com/zensical/backlog/issues/29
