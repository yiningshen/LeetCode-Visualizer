#!/usr/bin/env node
/**
 * JavaScript execution tracer for LeetCode Visualizer.
 * Instruments user code by injecting __trace() calls after each statement,
 * then runs it in a vm sandbox and captures the step trace.
 */

const fs = require('fs');
const path = require('path');
const vm = require('vm');

// ── CLI args ──────────────────────────────────────────────────────────────────
const args = process.argv.slice(2);
function getArg(name) {
  const i = args.indexOf(name);
  return i !== -1 ? args[i + 1] : null;
}
const codeFile = getArg('--code-file');
const inputFile = getArg('--input-file');
const outputFile = getArg('--output');
const maxSteps = parseInt(getArg('--max-steps') || '2000', 10);

if (!codeFile || !outputFile) {
  console.error('Usage: node js_tracer.js --code-file <file> --output <file> [--input-file <json>] [--max-steps N]');
  process.exit(1);
}

// ── Serialization ─────────────────────────────────────────────────────────────
function serializeValue(v, depth = 0, seen = new WeakSet()) {
  if (depth > 6) return { __type: 'truncated' };
  if (v === null) return null;
  if (v === undefined) return { __type: 'undefined' };
  if (typeof v === 'boolean' || typeof v === 'number' || typeof v === 'string') return v;

  if (typeof v === 'object') {
    if (seen.has(v)) return { __type: 'circular_ref' };
    seen.add(v);

    // Array
    if (Array.isArray(v)) {
      return {
        __type: 'list',
        values: v.slice(0, 100).map(x => serializeValue(x, depth + 1, seen)),
      };
    }

    // Detect TreeNode (has val, left, right)
    if ('val' in v && 'left' in v && 'right' in v) {
      return serializeTree(v, depth, seen);
    }

    // Detect ListNode (has val, next but not left/right)
    if ('val' in v && 'next' in v && !('left' in v)) {
      return serializeLinkedList(v, seen);
    }

    // Map
    if (v instanceof Map) {
      return {
        __type: 'dict',
        entries: [...v.entries()].slice(0, 50).map(([k, val]) => ({
          key: serializeValue(k, depth + 1, seen),
          value: serializeValue(val, depth + 1, seen),
        })),
      };
    }

    // Set
    if (v instanceof Set) {
      return {
        __type: 'set',
        values: [...v].slice(0, 50).map(x => serializeValue(x, depth + 1, seen)),
      };
    }

    // Plain object
    const entries = Object.entries(v).slice(0, 50);
    return {
      __type: 'dict',
      entries: entries.map(([k, val]) => ({
        key: k,
        value: serializeValue(val, depth + 1, seen),
      })),
    };
  }

  return { __type: typeof v, repr: String(v).slice(0, 200) };
}

function serializeTree(node, depth, seen, visited = new Set()) {
  if (!node) return null;
  const id = node;
  if (visited.has(id)) return { __type: 'TreeNode', val: node.val, __cycle: true };
  visited.add(id);
  return {
    __type: 'TreeNode',
    val: node.val,
    left: node.left ? serializeTree(node.left, depth + 1, seen, visited) : null,
    right: node.right ? serializeTree(node.right, depth + 1, seen, visited) : null,
  };
}

function serializeLinkedList(node, seen) {
  const values = [];
  const visited = new Set();
  let cur = node;
  while (cur && !visited.has(cur)) {
    visited.add(cur);
    values.push(serializeValue(cur.val, 1, seen));
    cur = cur.next;
  }
  return { __type: 'ListNode', values };
}

// ── Code instrumentation ──────────────────────────────────────────────────────
/**
 * Naive line-level instrumentation: inserts __trace(lineNum, () => ({...vars}))
 * after each non-blank, non-comment line that isn't a block opener.
 * This is a heuristic — for production use, a proper AST transform (Babel) is better.
 * For typical LeetCode solutions (clean, short), this works well.
 */
function instrumentCode(source) {
  const lines = source.split('\n');
  const instrumented = [];

  // Preamble: inject __trace helper and LeetCode stubs
  instrumented.push(`
// ── Tracer preamble ──────────────────────────────────────────────────────────
class ListNode { constructor(val=0, next=null) { this.val=val; this.next=next; } }
class TreeNode { constructor(val=0, left=null, right=null) { this.val=val; this.left=left; this.right=right; } }
// ─────────────────────────────────────────────────────────────────────────────
`);

  for (let i = 0; i < lines.length; i++) {
    const lineNum = i + 1; // 1-indexed
    const line = lines[i];
    const trimmed = line.trim();

    instrumented.push(line);

    // Skip blank lines, comments, block openers (they have no post-state to show)
    const isBlank = trimmed === '';
    const isComment = trimmed.startsWith('//') || trimmed.startsWith('*') || trimmed.startsWith('/*');
    const isBlockOpener = /[{([]$/.test(trimmed) || /^(function|class|if|else|for|while|do|try|catch|finally|switch)\b/.test(trimmed);
    const isClosure = trimmed === '{' || trimmed === '}' || trimmed === '};' || trimmed === ');';

    if (!isBlank && !isComment && !isBlockOpener && !isClosure) {
      instrumented.push(`  __trace(${lineNum});`);
    }
  }

  return instrumented.join('\n');
}

// ── Main ──────────────────────────────────────────────────────────────────────
const sourceCode = fs.readFileSync(codeFile, 'utf8');
const testInput = inputFile ? JSON.parse(fs.readFileSync(inputFile, 'utf8')) : {};

const steps = [];
let stepCount = 0;

// Sandbox globals
const sandbox = {
  console: {
    log: (...a) => steps[steps.length - 1] && (steps[steps.length - 1].stdout += a.join(' ') + '\n'),
  },
  // LeetCode node stubs (also injected in preamble for code usage)
  require: () => ({}),
  __trace: (lineNum) => {
    if (stepCount >= maxSteps) return;
    stepCount++;
    // Capture all sandbox vars except internals
    const locals = {};
    for (const [k, v] of Object.entries(sandbox)) {
      if (k.startsWith('__') || k === 'console' || k === 'require') continue;
      try {
        locals[k] = serializeValue(v);
      } catch {
        locals[k] = { __type: 'unserializable' };
      }
    }
    steps.push({
      event: 'line',
      line: lineNum,
      func: '__main__',
      stack: ['__main__'],
      locals,
      stdout: '',
    });
  },
};

const instrumented = instrumentCode(sourceCode);

try {
  vm.runInNewContext(instrumented, sandbox, { timeout: 10000 });
} catch (err) {
  steps.push({
    event: 'error',
    line: 0,
    func: '__main__',
    stack: [],
    locals: {},
    exception: err.message,
    stdout: '',
  });
}

const output = {
  language: 'javascript',
  code: sourceCode,
  steps,
  total_steps: steps.length,
};

fs.writeFileSync(outputFile, JSON.stringify(output, null, 2));
console.log(`Trace complete: ${steps.length} steps → ${outputFile}`);
