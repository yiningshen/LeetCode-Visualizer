# Trace JSON Format

This is the schema for `/tmp/trace.json` — the data baked into the HTML viewer.

## Top-level structure

```json
{
  "language": "python",
  "code": "def twoSum(nums, target):\n    ...",
  "steps": [ ...Step objects... ],
  "total_steps": 42
}
```

## Step object

```json
{
  "event": "line",
  "line": 5,
  "func": "twoSum",
  "stack": ["twoSum"],
  "locals": { ...variable map... },
  "stdout": "",
  "return_value": null,
  "exception": null
}
```

| Field | Type | Description |
|---|---|---|
| `event` | string | `"call"`, `"line"`, `"return"`, `"exception"`, `"error"` |
| `line` | int | 1-indexed line number currently executing |
| `func` | string | Name of the current function |
| `stack` | string[] | Call stack (bottom → top), e.g. `["main", "twoSum"]` |
| `locals` | object | Variable name → serialized value (see below) |
| `stdout` | string | Output printed so far at this step |
| `return_value` | any | Only on `"return"` events |
| `exception` | string | Only on `"exception"` / `"error"` events |

## Serialized value types

Values in `locals` use a typed wrapper so the renderer can pick the right visualization:

### Primitive — rendered as plain badge
```json
42          // number
"hello"     // string
true        // boolean
null        // null
```

### List / Array
```json
{ "__type": "list", "values": [2, 7, 11, 15] }
```

### Dictionary / Map
```json
{
  "__type": "dict",
  "entries": [
    { "key": "a", "value": 1 },
    { "key": "b", "value": 2 }
  ]
}
```

### Set
```json
{ "__type": "set", "values": [1, 3, 5] }
```

### Binary Tree (TreeNode)
```json
{
  "__type": "TreeNode",
  "val": 3,
  "left": { "__type": "TreeNode", "val": 9, "left": null, "right": null },
  "right": { "__type": "TreeNode", "val": 20, "left": null, "right": null }
}
```

### Linked List (ListNode)
```json
{ "__type": "ListNode", "values": [1, 2, 3, 4, 5] }
```

### Stack / Deque (same as list, but named `stack`, `deque`, or `queue`)
```json
{ "__type": "list", "values": [3, 1, 4] }
```
The renderer detects the variable name and applies stack/queue styling.

## Claude-generated trace (non-Python/JS)

When you generate the trace yourself for Java/C++/etc., follow the same schema exactly. Each time a line executes, emit one step. Show loop iterations individually — don't collapse them. A 10-iteration loop with 3 lines per body = 30 steps minimum. Include all variables visible at that point in `locals`.

**Example for Java two-sum (first few steps):**

```json
{
  "language": "java",
  "code": "class Solution {\n    public int[] twoSum(int[] nums, int target) {\n        Map<Integer,Integer> map = new HashMap<>();\n        for (int i = 0; i < nums.length; i++) {\n            int complement = target - nums[i];\n            if (map.containsKey(complement)) {\n                return new int[] { map.get(complement), i };\n            }\n            map.put(nums[i], i);\n        }\n        return new int[] {};\n    }\n}",
  "steps": [
    {
      "event": "call",
      "line": 2,
      "func": "twoSum",
      "stack": ["twoSum"],
      "locals": {
        "nums": { "__type": "list", "values": [2, 7, 11, 15] },
        "target": 9
      },
      "stdout": ""
    },
    {
      "event": "line",
      "line": 3,
      "func": "twoSum",
      "stack": ["twoSum"],
      "locals": {
        "nums": { "__type": "list", "values": [2, 7, 11, 15] },
        "target": 9,
        "map": { "__type": "dict", "entries": [] }
      },
      "stdout": ""
    }
  ],
  "total_steps": 12
}
```
