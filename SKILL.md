---
name: leetcode-visualizer
description: Generates an interactive, step-by-step HTML visualizer for LeetCode algorithm solutions — similar to Python Tutor. Shows variable state at every line of code plus specialized visual renderings for arrays, binary trees, graphs, linked lists, and more. Use this skill whenever the user wants to visualize a LeetCode problem, debug an algorithm step by step, understand how a solution works, or generate an explanation of code execution. Trigger on: "visualize this solution", "show me step by step", "leetcode visualizer", "trace through my code", "how does this algorithm work", "make this interactive", even if the user just pastes code without explicitly asking for visualization.
---

# LeetCode Step-by-Step Visualizer

Transforms a LeetCode solution into a fully interactive, browser-based HTML file that steps through execution line by line — like Python Tutor, but with specialized renderings for LeetCode data structures (arrays, trees, graphs, linked lists).

## What you produce

A single self-contained `solution-visualizer.html` file the user can open in any browser. It contains:
- **Code panel** (left): source code with the current line highlighted in real time
- **State panel** (right): variable values at each step, rendered appropriately for the data type
- **Visual panel** (bottom or right): specialized graph/tree/array diagram that updates each step
- **Step controls**: prev / next buttons, a scrubber, and a play button
- **Mode toggle**: user can switch between "Variable State view" (PythonTutor-style) and "Specialized Visualization" (or show both)

The output must be self-contained — all CSS, JS, and trace data inline. No external dependencies.

---

## Phase 0: Understand the input

Three input modes — detect which applies:

**Mode A — URL provided**: User gives a LeetCode URL (e.g. `https://leetcode.com/problems/two-sum/`).
- Run `python3 scripts/fetch_leetcode.py "<url>"` to extract the problem title, description, examples, and constraints.
- If code was also provided, use it. If not, proceed to generate a solution (Phase 1B).

**Mode B — Code + optional description**: User pastes code and maybe describes the problem.
- Use the code as-is. The description is context only.

**Mode C — No code**: User only describes a problem or gives a URL with no code.
- Generate a clean, well-commented solution in the language they prefer (default Python). Explain that you're generating one and what approach you're using before writing the full code.

After establishing the input, read `references/trace-format.md` for the exact JSON schema you'll produce in Phase 2.

---

## Phase 1: Ask about visualization preference

Before tracing, ask the user one question (keep it brief):

> "Would you like:
> 1. **Both** — specialized data structure diagrams (arrays/trees/graphs) + variable state panel side by side
> 2. **Specialized only** — visual diagrams front and center, variable state in a collapsed sidebar
> 3. **Variable state only** — Python Tutor style, all variables shown as plain values"

Default to **Both** if they don't respond. This shapes the HTML template you use.

---

## Phase 2: Generate the execution trace

The trace is a JSON array of steps baked into the HTML. Each step captures the full program state at one line of execution. See `references/trace-format.md` for the exact schema.

### Python (use the real tracer — most accurate)

```bash
python3 ~/.claude/skills/leetcode-visualizer/scripts/python_tracer.py \
  --code-file /tmp/solution.py \
  --input-file /tmp/test_input.json \
  --output /tmp/trace.json
```

Before running:
1. Write the solution code to `/tmp/solution.py`
2. Write a representative test input to `/tmp/test_input.json` (use the first example from the problem, or invent one if no examples)
3. Add a `__main__` block to the solution that calls the function with the test input — the tracer needs to actually run

If the tracer errors, check the error, fix the code or test input, and retry once.

### JavaScript / TypeScript (use the JS tracer)

```bash
node ~/.claude/skills/leetcode-visualizer/scripts/js_tracer.js \
  --code-file /tmp/solution.js \
  --input-file /tmp/test_input.json \
  --output /tmp/trace.json
```

Same setup: write code + test input first. For TypeScript, transpile with `npx tsc --target ES2020 --module commonjs` first, then trace the compiled JS.

### Java / C++ / other languages (Claude-generated trace)

You can't run these locally without a compiler setup. Instead, read `references/trace-format.md` and generate the trace yourself:

1. Mentally execute the code with the test input, step by step.
2. For each line that executes, emit one step in the trace JSON with the correct variable states.
3. Be faithful — show variables as they actually are at that moment, not what you wish they were. Include loop counter values, intermediate results, etc.
4. Write the trace to `/tmp/trace.json`.

This is less mechanically precise but still educational and accurate for typical LeetCode solutions.

---

## Phase 3: Detect data structure types

Read the trace from `/tmp/trace.json`. For each variable in the trace, classify it:

| Variable type | Visualization |
|---|---|
| `list` / `array` of primitives | Horizontal bar array with index labels |
| `dict` / `map` | Hash map: key→value pairs in a table |
| `list of lists` / 2D array | Grid / matrix |
| Object with `.val` + `.left` + `.right` | Binary tree (node/edge diagram) |
| Object with `.val` + `.next` | Linked list (box-and-arrow) |
| `dict` / `list` used as adjacency list (values are lists of ints) | Graph (node/edge with BFS layout) |
| Primitive (`int`, `str`, `bool`) | Plain value badge |
| Stack / Queue (if named `stack`, `queue`, `deque`) | Vertical/horizontal stack rendering |

Read `references/visualization-types.md` for the rendering rules and HTML/CSS patterns for each type.

---

## Phase 4: Build the HTML

Read `assets/viewer-template.html` — this is your base. Fill in these placeholders:

- `__PROBLEM_TITLE__` — problem name or "LeetCode Solution"
- `__LANGUAGE__` — python / javascript / java / cpp / etc.
- `__CODE_LINES__` — JSON array of code lines (strings)
- `__TRACE_DATA__` — the full trace JSON from Phase 2
- `__VIZ_MODE__` — `"both"`, `"specialized"`, or `"state"` (from Phase 1)
- `__DS_TYPES__` — JSON map of variable names → detected type (from Phase 3)

Write the final file to `./solution-visualizer.html` in the current working directory (where the user is working), then tell the user to open it in their browser.

---

## Quality checklist before delivering

- [ ] Step count is reasonable (not 2 steps for a 20-line solution — trace should show intermediate loop iterations)
- [ ] Highlighted line in the code panel matches the step's `line` field
- [ ] All variables visible in the code appear in at least one step's state
- [ ] Specialized visualizations update frame-by-frame (not static)
- [ ] HTML opens without errors in a browser (no broken JS, no missing assets)
- [ ] Play button advances steps automatically at ~1 step/second

If any check fails, fix it before delivering.

---

## Reference files

- `references/trace-format.md` — exact JSON schema for the trace (read this in Phase 2)
- `references/visualization-types.md` — rendering rules for each data structure (read this in Phase 3)
- `assets/viewer-template.html` — the interactive HTML base (read and fill in Phase 4)
- `scripts/python_tracer.py` — run for Python solutions
- `scripts/js_tracer.js` — run for JavaScript solutions
