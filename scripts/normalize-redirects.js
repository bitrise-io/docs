#!/usr/bin/env node
/**
 * Normalize, flatten and group redirects.json.
 *
 *   node scripts/normalize-redirects.js            # dry run: report only
 *   node scripts/normalize-redirects.js --write    # rewrite redirects.json
 *   node scripts/normalize-redirects.js --check    # exit 1 if the file is not
 *                                                  # already in canonical form
 *
 * Rules (also described in CLAUDE.md, "Don't change a slug without a redirect"):
 *   1. Sources have no `.html` suffix and no trailing slash. The upload to
 *      Cloudflare (cloudflare.js) adds the `.html` variant itself, plus the
 *      /ja/ and /jp/ variants of every /en/ source.
 *   2. Targets are clean URLs: no `.html` (Pages answers `.html` with a 308,
 *      an extra hop), a leading slash, no trailing slash.
 *   3. Every target is a final, live page: chains are flattened. A target
 *      that is another source is replaced by where that source ends up.
 *   4. The file is grouped by destination: one section per page, sections
 *      separated by a blank line, sorted by destination path. Wildcard rules
 *      come first, external destinations last.
 *
 * Two keys that collapse to the same source keep the target that the
 * current upload keeps (the later key), and are listed so they can be
 * reviewed.
 *
 * Exit code is non-zero when a destination does not resolve to a live page,
 * a cycle exists, or (with --check) the file would change.
 */
const fs = require('fs');
const path = require('path');
const { ROOT, norm, isExternal, liveRoutes, isLive } = require('./redirects-lib');

const FILE = path.join(ROOT, 'redirects.json');
const WRITE = process.argv.includes('--write');
const CHECK = process.argv.includes('--check');

const raw = fs.readFileSync(FILE, 'utf8');
const original = JSON.parse(raw);

// A trailing slash is part of the source URL: the Cloudflare list matches the
// URL as written, so `/x` and `/x/` are two rules. Only `.html` is dropped
// (cloudflare.js adds that variant itself).
const cleanSource = (s) => (s.endsWith('*') ? s : s.replace(/\.html$/, ''));
function cleanTarget(t) {
  if (isExternal(t)) return t;
  let u = t.startsWith('/') ? t : '/' + t;
  u = u.replace(/\.html$/, '');
  return u.length > 1 ? u.replace(/\/+$/, '') : u;
}

// 1. Normalize keys and targets. Later key wins, as in the upload.
const rules = new Map();
const log = { fixedTargets: [], mergedKeys: [], conflicts: [] };
for (const [k, v] of Object.entries(original)) {
  const s = cleanSource(k);
  const t = cleanTarget(v);
  if (!isExternal(v) && !v.startsWith('/')) log.fixedTargets.push([k, v, t]);
  if (rules.has(s)) {
    if (rules.get(s) !== t) log.conflicts.push({ source: s, kept: t, dropped: rules.get(s) });
    else log.mergedKeys.push(s);
  }
  rules.set(s, t);
}

const wildcards = [...rules.keys()].filter((k) => k.endsWith('*'));

// 2. Follow a target until it is no longer redirected.
function step(u) {
  const n = norm(u);
  // Targets are clean URLs without a trailing slash, so only the exact rule
  // for that URL applies to a reader who lands on it.
  if (rules.has(u) && !u.endsWith('*')) return rules.get(u);
  for (const w of wildcards) {
    const prefix = w.slice(0, -1).replace(/\/+$/, '');
    if (n === prefix || n.startsWith(prefix + '/')) {
      const rest = n.slice(prefix.length);
      const tgt = rules.get(w);
      return tgt.endsWith('$1') ? tgt.slice(0, -2).replace(/\/+$/, '') + rest : tgt;
    }
  }
  return null;
}

function finalOf(start) {
  const seen = new Set();
  let cur = start;
  for (;;) {
    if (isExternal(cur)) return { final: cur };
    const n = norm(cur);
    if (seen.has(n)) return { cycle: true, final: cur };
    seen.add(n);
    const next = step(cur);
    if (next === null || next === undefined) return { final: cur };
    cur = cleanTarget(next);
  }
}

const live = liveRoutes();
const result = new Map();
const problems = { cycles: [], dead: [], changed: 0 };
for (const [s, t] of rules) {
  if (s.endsWith('*')) {
    // Wildcard destinations: clean, and resolve unless they carry $1.
    if (t.endsWith('$1')) {
      result.set(s, t);
      continue;
    }
  }
  const r = finalOf(t);
  if (r.cycle) {
    problems.cycles.push([s, t]);
    result.set(s, t);
    continue;
  }
  if (!isExternal(r.final) && !isLive(r.final, live) && !(s.endsWith('*') && t.endsWith('$1'))) {
    problems.dead.push([s, r.final]);
  }
  if (r.final !== t) problems.changed++;
  result.set(s, r.final);
}

// 3. Group by destination.
const natural = (a, b) => a.localeCompare(b, 'en', { numeric: true });
const groups = new Map();
for (const [s, t] of result) {
  const key = s.endsWith('*') ? '\u0000' + t : t; // wildcards first
  if (!groups.has(key)) groups.set(key, []);
  groups.get(key).push([s, t]);
}
const rank = (k) => (k.startsWith('\u0000') ? 0 : isExternal(k) ? 3 : k.startsWith('/en') ? 1 : 2);
const ordered = [...groups.keys()].sort((a, b) => rank(a) - rank(b) || natural(a, b));

const sections = ordered.map((k) =>
  groups
    .get(k)
    .sort((x, y) => natural(x[0], y[0]))
    .map(([s, t]) => `  ${JSON.stringify(s)}: ${JSON.stringify(t)}`)
    .join(',\n'),
);
const output = '{\n' + sections.join(',\n\n') + '\n}\n';
JSON.parse(output); // must stay valid JSON

// 4. Report.
const lines = [
  `entries before:            ${Object.keys(original).length}`,
  `entries after:             ${result.size}`,
  `  keys merged (.html etc): ${log.mergedKeys.length}`,
  `  conflicting keys:        ${log.conflicts.length}`,
  `  malformed targets fixed: ${log.fixedTargets.length}`,
  `  targets rewritten:       ${[...rules].filter(([s, t]) => result.get(s) !== t).length} (chains flattened; .html stripped from every target)`,
  `sections (destinations):   ${groups.size}`,
  `cycles:                    ${problems.cycles.length}`,
  `destinations not live:     ${problems.dead.length}`,
];
console.log(lines.join('\n'));
if (log.conflicts.length) {
  console.log('\nConflicting keys (kept = what the current upload keeps):');
  for (const c of log.conflicts) console.log(`  ${c.source}\n    kept    ${c.kept}\n    dropped ${c.dropped}`);
}
if (log.fixedTargets.length) {
  console.log('\nMalformed targets fixed:');
  for (const [k, v, t] of log.fixedTargets) console.log(`  ${k}\n    ${v}\n -> ${t}`);
}
for (const [label, list] of [['Cycles', problems.cycles], ['Destinations not live', problems.dead]]) {
  if (list.length) {
    console.log(`\n${label}:`);
    for (const [s, t] of list) console.log(`  ${s} -> ${t}`);
  }
}

const planIdx = process.argv.indexOf('--plan');
if (planIdx >= 0) fs.writeFileSync(process.argv[planIdx + 1], JSON.stringify(Object.fromEntries(result), null, 2));

const same = output === raw;
if (WRITE) {
  if (problems.cycles.length || problems.dead.length) {
    console.error('\nRefusing to write: resolve the problems above first.');
    process.exit(1);
  }
  fs.writeFileSync(FILE, output);
  console.log(`\nWrote ${path.relative(ROOT, FILE)}`);
} else if (CHECK) {
  if (!same || problems.cycles.length || problems.dead.length) {
    console.error('\nredirects.json is not canonical. Run: node scripts/normalize-redirects.js --write');
    process.exit(1);
  }
} else {
  console.log('\nDry run: nothing written. Use --write to apply.');
}
process.exit(problems.cycles.length || problems.dead.length ? 1 : 0);
