# LeetCode Step-by-Step Visualizer

A Claude Code skill that turns any LeetCode solution into an interactive, browser-based HTML visualizer — similar to [Python Tutor](https://pythontutor.com), but with specialized renderings for LeetCode data structures.

## What it produces

A single self-contained `solution-visualizer.html` file you can open in any browser. No server, no dependencies.

![Layout: code panel on the left with line highlighting, variable state top-right, visual diagram bottom-right, step controls at the bottom]

**Left panel — Code**: source code with the currently executing line highlighted in real time.

**Top-right — Variable State**: every variable shown as a live card that flashes when it changes. Variables only appear once they've been assigned — nothing leaks in early.

**Bottom-right — Visualization**: specialized diagram for the data structures in the solution (array, tree, linked list, graph, hashmap, stack, queue, matrix).

**Bottom bar — Controls**: Prev / Play / Next buttons, a step scrubber, and a step counter. Keyboard: `←` / `→` to step, `Space` to play/pause. Clicking Next on the last step loops back to the beginning.

The visualization always shows the **result** of executing the highlighted line, so what you see matches what the line did — not what existed before it ran.

---

## How to use it

Just describe what you want — the skill picks up on natural phrasing:

```
Visualize my Two Sum solution step by step
```
```
Show me how this sliding window works — here's the code: [paste]
```
```
https://leetcode.com/problems/binary-tree-inorder-traversal/ — generate a solution and visualize it
```
```
I don't have code yet, can you show me how BFS on a graph works?
```

The skill will ask one question: do you want **Both** (visual diagram + variable state), **Specialized only** (diagram front and center), or **Variable state only** (Python Tutor style)?

---

## Input modes

| Mode | What you provide |
|------|-----------------|
| **Paste code** | Your solution + optional problem description |
| **URL + code** | A LeetCode problem URL and your solution |
| **URL only / description only** | The skill generates a clean solution for you |

---

## Supported languages

| Language | Trace method | Accuracy |
|----------|-------------|----------|
| Python | `sys.settrace` — real execution | Exact |
| JavaScript | Node.js `vm` instrumentation — real execution | Exact |
| Java / C++ / other | Claude-generated trace from code analysis | High (suitable for typical LeetCode solutions) |

---

## Visualizations

The skill auto-detects the data structure type of each variable and picks the right renderer:

| Data structure | How it renders |
|---|---|
| Array / list | Horizontal cells with index labels; pointer variables (`i`, `left`, `right`, `lo`, `hi`, etc.) shown as colored arrows |
| Binary tree (`TreeNode`) | Top-down node/edge diagram, updates each step |
| Linked list (`ListNode`) | Box-and-arrow chain with null terminator |
| Hash map / dict | Two-column key → value table, new entries highlighted |
| Stack (`stack`, `stk`) | Vertical tower, top marked |
| Queue (`queue`, `deque`) | Horizontal lane with enqueue/dequeue labels |
| Matrix (list of lists) | Grid with cell highlighting for `row`/`col` pointers |
| Graph (adjacency list) | Circle-layout node/edge diagram |

---

## File structure

```
leetcode-visualizer/
├── SKILL.md                    ← skill instructions
├── scripts/
│   ├── python_tracer.py        ← real execution tracer (sys.settrace)
│   └── js_tracer.js            ← real execution tracer (Node.js vm)
├── references/
│   ├── trace-format.md         ← JSON schema for trace data
│   └── visualization-types.md  ← detection rules + rendering specs
├── assets/
│   └── viewer-template.html    ← interactive HTML viewer base
└── evals/
    └── evals.json              ← test cases
```

---

## Example problems

The skill works well across all common LeetCode categories:

- **Arrays / two pointers** — Two Sum, Container With Most Water, 3Sum
- **Sliding window** — Longest Substring Without Repeating Characters, Minimum Window Substring
- **Dynamic programming** — Delete and Earn, Climbing Stairs, Coin Change
- **Trees** — Inorder Traversal, Maximum Depth, Level Order Traversal
- **Graphs** — Number of Islands, Clone Graph, Course Schedule
- **Linked lists** — Reverse Linked List, Merge Two Sorted Lists, Detect Cycle
- **Backtracking** — Subsets, Permutations, N-Queens

---

## Tips

- **Test input matters**: the visualizer traces one specific execution. Use an example input that exercises the interesting case (e.g., an input where the condition is actually hit).
- **Long traces**: for solutions with many iterations (large inputs), reduce the input size so the trace stays readable.
- **Multi-language**: if you have Java or C++ code, the skill generates the trace analytically. Results are accurate for standard LeetCode patterns.
