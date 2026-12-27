// Check that leaving a page releases its charts, against a minimal fake page.

import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import vm from "node:vm"

const live = new Set()
let context = true
class Chart {
  constructor(canvas) {
    if (!context) {
      this.canvas = null
      return
    }
    this.canvas = canvas
    live.add(this)
  }
  destroy() {
    live.delete(this)
    this.canvas = null
  }
}

let page = []
let changed

function chartElement() {
  const element = {
    attached: true,
    querySelector: () => ({ textContent: '{"type": "bar"}' }),
    appendChild(canvas) {
      Object.defineProperty(canvas, "isConnected", { get: () => element.attached })
    },
  }
  return element
}

function show(elements) {
  page.forEach((element) => (element.attached = false))
  page = elements
  changed()
}

const source = new URL("../docs/javascripts/carve-hydrate.js", import.meta.url)
vm.runInNewContext(readFileSync(source, "utf8"), {
  Chart,
  document: {
    readyState: "complete",
    body: {},
    createElement: () => ({}),
    querySelectorAll: (selector) => (selector === "div.chart" ? page : []),
  },
  MutationObserver: class {
    constructor(callback) {
      changed = callback
    }
    observe() {}
  },
})

for (let visit = 1; visit <= 3; visit++) {
  show([chartElement(), chartElement()])
  changed()
  assert.equal(live.size, 2, `visit ${visit}: each chart is drawn once`)
  show([])
  assert.equal(live.size, 0, `visit ${visit}: leaving the page releases its charts`)
}
context = false
show([chartElement()])
context = true
show([chartElement()])
assert.equal(live.size, 1, "a chart without a 2D context does not stop the next page")
console.log("charts drawn once per visit and released on leaving")
