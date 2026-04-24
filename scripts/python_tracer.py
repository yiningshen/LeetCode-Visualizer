#!/usr/bin/env python3
"""
Python execution tracer for LeetCode Visualizer.
Uses sys.settrace to capture variable state at every line.
Outputs a JSON trace file compatible with the viewer template.
"""

import sys
import json
import copy
import argparse
import importlib.util
import traceback
import types
from pathlib import Path


def is_primitive(v):
    return isinstance(v, (int, float, str, bool, type(None)))


def serialize_value(v, depth=0, _seen=None):
    """Recursively serialize a Python value to a JSON-safe structure."""
    if _seen is None:
        _seen = set()

    if depth > 6:
        return {"__type": "truncated"}

    obj_id = id(v)
    if not is_primitive(v) and obj_id in _seen:
        return {"__type": "circular_ref"}
    if not is_primitive(v):
        _seen = _seen | {obj_id}

    if v is None:
        return None
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        return v
    if isinstance(v, (list, tuple)):
        return {
            "__type": "list" if isinstance(v, list) else "tuple",
            "values": [serialize_value(x, depth + 1, _seen) for x in v[:100]]
        }
    if isinstance(v, dict):
        return {
            "__type": "dict",
            "entries": [
                {"key": serialize_value(k, depth + 1, _seen), "value": serialize_value(val, depth + 1, _seen)}
                for k, val in list(v.items())[:50]
            ]
        }
    if isinstance(v, set):
        return {
            "__type": "set",
            "values": [serialize_value(x, depth + 1, _seen) for x in list(v)[:50]]
        }
    # Detect TreeNode (LeetCode binary tree)
    if hasattr(v, 'val') and hasattr(v, 'left') and hasattr(v, 'right'):
        return serialize_tree_node(v, depth, _seen)
    # Detect ListNode (LeetCode linked list)
    if hasattr(v, 'val') and hasattr(v, 'next') and not hasattr(v, 'left'):
        return serialize_linked_list(v, depth, _seen)
    # Generic object
    try:
        attrs = {k: serialize_value(getattr(v, k), depth + 1, _seen)
                 for k in dir(v)
                 if not k.startswith('_') and not callable(getattr(v, k, None))}
        return {"__type": type(v).__name__, "attrs": attrs}
    except Exception:
        return {"__type": type(v).__name__, "repr": repr(v)[:200]}


def serialize_tree_node(node, depth, _seen, visited=None):
    if visited is None:
        visited = set()
    if node is None:
        return None
    node_id = id(node)
    if node_id in visited:
        return {"__type": "TreeNode", "val": getattr(node, 'val', '?'), "__cycle": True}
    visited = visited | {node_id}
    return {
        "__type": "TreeNode",
        "val": node.val,
        "left": serialize_tree_node(node.left, depth + 1, _seen, visited),
        "right": serialize_tree_node(node.right, depth + 1, _seen, visited),
    }


def serialize_linked_list(node, depth, _seen):
    result = []
    visited = set()
    current = node
    while current is not None and id(current) not in visited:
        visited.add(id(current))
        result.append(serialize_value(current.val, depth + 1, _seen))
        current = current.next
    return {"__type": "ListNode", "values": result}


SKIP_MODULES = {"sys", "json", "copy", "argparse", "importlib", "traceback", "types", "pathlib"}
SKIP_FILES_CONTAINING = ["python_tracer.py", "<frozen", "<string>", "importlib"]


class Tracer:
    def __init__(self, user_file: str, max_steps: int = 2000):
        self.user_file = str(Path(user_file).resolve())
        self.max_steps = max_steps
        self.steps = []
        self.call_stack = []  # list of frame names
        self._active = False

    def _should_trace(self, filename: str) -> bool:
        fname = str(filename)
        if fname == self.user_file:
            return True
        # Also trace files in /tmp that the user might have imported
        if fname.startswith("/tmp/") and not any(s in fname for s in SKIP_FILES_CONTAINING):
            return True
        return False

    def _capture_locals(self, frame) -> dict:
        """Capture and serialize local variables from a frame."""
        result = {}
        for k, v in frame.f_locals.items():
            if k.startswith("__"):
                continue
            try:
                result[k] = serialize_value(copy.deepcopy(v))
            except Exception:
                try:
                    result[k] = serialize_value(v)
                except Exception:
                    result[k] = {"__type": "unserializable", "repr": repr(v)[:200]}
        return result

    def trace_calls(self, frame, event, arg):
        filename = frame.f_code.co_filename
        if not self._should_trace(filename):
            return None

        if len(self.steps) >= self.max_steps:
            return None

        func_name = frame.f_code.co_name
        lineno = frame.f_lineno

        if event == "call":
            self.call_stack.append(func_name)
            locals_snapshot = self._capture_locals(frame)
            self.steps.append({
                "event": "call",
                "line": lineno,
                "func": func_name,
                "stack": list(self.call_stack),
                "locals": locals_snapshot,
                "stdout": "",
            })
            return self.trace_lines

        return None

    def trace_lines(self, frame, event, arg):
        filename = frame.f_code.co_filename
        if not self._should_trace(filename):
            return self.trace_lines

        if len(self.steps) >= self.max_steps:
            return None

        func_name = frame.f_code.co_name
        lineno = frame.f_lineno

        if event == "line":
            locals_snapshot = self._capture_locals(frame)
            self.steps.append({
                "event": "line",
                "line": lineno,
                "func": func_name,
                "stack": list(self.call_stack),
                "locals": locals_snapshot,
                "stdout": "",
            })

        elif event == "return":
            locals_snapshot = self._capture_locals(frame)
            ret_val = serialize_value(arg) if arg is not None else None
            self.steps.append({
                "event": "return",
                "line": lineno,
                "func": func_name,
                "stack": list(self.call_stack),
                "locals": locals_snapshot,
                "return_value": ret_val,
                "stdout": "",
            })
            if self.call_stack and self.call_stack[-1] == func_name:
                self.call_stack.pop()

        elif event == "exception":
            exc_type, exc_val, _ = arg
            self.steps.append({
                "event": "exception",
                "line": lineno,
                "func": func_name,
                "stack": list(self.call_stack),
                "locals": self._capture_locals(frame),
                "exception": f"{exc_type.__name__}: {exc_val}",
                "stdout": "",
            })

        return self.trace_lines

    def run(self, code_path: str, test_input: dict = None):
        """Execute the user's code with tracing enabled."""
        spec = importlib.util.spec_from_file_location("user_solution", code_path)
        mod = importlib.util.module_from_spec(spec)

        self._active = True
        sys.settrace(self.trace_calls)
        try:
            spec.loader.exec_module(mod)
        except SystemExit:
            pass
        except Exception as e:
            self.steps.append({
                "event": "error",
                "line": 0,
                "func": "__main__",
                "stack": list(self.call_stack),
                "locals": {},
                "exception": traceback.format_exc(),
                "stdout": "",
            })
        finally:
            sys.settrace(None)
            self._active = False

        return self.steps


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--code-file", required=True)
    parser.add_argument("--input-file", help="Optional JSON file with test inputs")
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-steps", type=int, default=2000)
    args = parser.parse_args()

    test_input = {}
    if args.input_file:
        with open(args.input_file) as f:
            test_input = json.load(f)

    code_path = str(Path(args.code_file).resolve())
    with open(code_path) as f:
        code_text = f.read()

    tracer = Tracer(user_file=code_path, max_steps=args.max_steps)
    steps = tracer.run(code_path, test_input)

    output = {
        "language": "python",
        "code": code_text,
        "steps": steps,
        "total_steps": len(steps),
    }

    with open(args.output, "w") as f:
        json.dump(output, f, indent=2, default=str)

    print(f"Trace complete: {len(steps)} steps → {args.output}")


if __name__ == "__main__":
    main()
