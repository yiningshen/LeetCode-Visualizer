# Visualization Types Reference

How to detect and render each LeetCode data structure in the HTML viewer.

## Detection rules (applied per variable in the trace)

| Priority | Condition | Type assigned |
|---|---|---|
| 1 | `__type === "TreeNode"` | `tree` |
| 2 | `__type === "ListNode"` | `linked_list` |
| 3 | Variable name is `stack`, `stk`, `mono_stack` | `stack` |
| 4 | Variable name is `queue`, `q`, `deque` | `queue` |
| 5 | `__type === "list"` and all values are lists → 2D | `matrix` |
| 6 | `__type === "dict"` and some values are lists of ints | `graph` (adjacency list) |
| 7 | `__type === "list"` with primitives | `array` |
| 8 | `__type === "dict"` | `hashmap` |
| 9 | `__type === "set"` | `set_viz` |
| 10 | primitive | `scalar` |

---

## Array (`array`)

Render as a horizontal row of equal-width cells.

```
index:  [0] [1] [2] [3] [4]
value:  [ 2][ 7][11][15]
```

- Each cell: fixed width (40px), bordered box, index label above
- Highlight cells referenced by pointer variables (e.g. if `i=2`, highlight index 2 with accent color)
- If a variable named `left`/`right`/`i`/`j`/`lo`/`hi` is a number, draw an arrow or colored border on that index

## Binary Tree (`tree`)

Render as a top-down node/edge diagram.

- Use a layered BFS layout: root at top, children below
- Each node: circle with `val` label
- Edges: lines connecting parent to children
- Max depth rendered: 6 (deeper nodes shown as `...`)
- Null children not drawn (just empty space)
- Highlight the node currently being visited if a pointer variable matches its value (e.g. `curr.val == node.val`)

## Linked List (`linked_list`)

Render as horizontal boxes with arrows.

```
[1] → [2] → [3] → [4] → null
```

- Each node: bordered rectangle with `val`
- Arrow between nodes
- `null` terminator shown as a small "∅"
- If variables `prev`, `curr`, `next` exist, draw colored labels below the corresponding node

## Stack (`stack`)

Render as a vertical tower, top of stack at the top.

```
┌───┐  ← top
│ 3 │
│ 1 │
│ 4 │
└───┘
```

- Items pushed/popped animate in/out (CSS transition)
- Label "TOP" on the top cell

## Queue (`queue`)

Render as horizontal, enqueue on right, dequeue on left.

```
← dequeue  [ 3 | 1 | 4 | 1 | 5 ]  enqueue →
```

## Hash Map (`hashmap`)

Render as a 2-column table: key | value.

- Rows sorted by insertion order (not alphabetically)
- Highlight newly added/changed entries in accent color

## Matrix (`matrix`)

Render as a grid.

- Cell values shown
- If variable `i`, `j`, `r`, `c`, `row`, `col` exist and are ints, highlight that cell
- Max 10×10 shown; larger matrices truncated with "..." row/col

## Graph — adjacency list (`graph`)

Render as a force-directed or circle-layout node/edge diagram.

- Each key is a node (labeled circle)
- Each value list entry is an edge
- Directed if the adjacency list is asymmetric, undirected otherwise
- For simple LeetCode graphs (≤12 nodes), a fixed circle layout works well

## Set (`set_viz`)

Render as a bubble cluster or sorted horizontal list.

```
{ 1, 3, 5, 7 }
```

## Scalar (`scalar`)

Render as a colored badge: `variable_name = value`

- Group all scalars in a compact grid at the top of the state panel

---

## Pointer variable detection

These variable names, when they are integers, are treated as index pointers into the most recently seen array:

`i`, `j`, `k`, `l`, `r`, `lo`, `hi`, `left`, `right`, `start`, `end`, `mid`, `slow`, `fast`, `ptr`

Draw a colored indicator (arrow or highlighted cell) on the array at the index these variables point to. Use different colors for each pointer (cycle through: #4CAF50, #2196F3, #FF5722, #9C27B0).

---

## Color scheme for visualizations

Match the warm notebook aesthetic from the design system:
- Background: `#FAF7F2`
- Node/cell fill: `#FFFFFF`
- Border: `#D94F30` (accent) for highlighted, `#C8C4BE` for inactive
- Arrow/edge: `#5C5A58`
- Pointer colors: `#4CAF50`, `#2196F3`, `#FF5722`, `#9C27B0`
- Font: JetBrains Mono for values, DM Sans for labels
