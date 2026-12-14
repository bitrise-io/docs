/**
 * Shared helpers for the redirect scripts (audit-redirects.js,
 * normalize-redirects.js): which routes exist, and how a redirect target is
 * normalized. No dependencies, so it runs in a fresh worktree.
 */
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (/\.mdx?$/.test(e.name)) out.push(p);
  }
  return out;
}

function frontmatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  const fm = {};
  if (!m) return fm;
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^(slug|id):\s*(.*?)\s*$/);
    if (kv) fm[kv[1]] = kv[2].replace(/^["']|["']$/g, '');
  }
  return fm;
}

/** Docusaurus route of a docs file: slug, else id, else file name. */
function routeFor(file) {
  const rel = path.relative(path.join(ROOT, 'docs'), file).replace(/\\/g, '/');
  const dir = path.posix.dirname(rel) === '.' ? '' : path.posix.dirname(rel);
  const base = path.posix.basename(rel).replace(/\.mdx?$/, '');
  const fm = frontmatter(fs.readFileSync(file, 'utf8'));
  if (fm.slug) {
    if (fm.slug.startsWith('/')) return fm.slug;
    return '/' + path.posix.join(dir, fm.slug);
  }
  const id = fm.id || base;
  const last = dir.split('/').pop();
  if (id === 'index' || id === 'README' || id === last) return '/' + dir;
  return '/' + path.posix.join(dir, id);
}

/** Strip query, hash, `.html` and trailing slash. */
const norm = (u) => u.replace(/[?#].*$/, '').replace(/\.html$/, '').replace(/\/+$/, '') || '/';

const isExternal = (u) => /^(https?:)?\/\//.test(u);

/** Map of live English routes ("/en/...") to the file that serves them. */
function liveRoutes() {
  const live = new Map();
  for (const f of walk(path.join(ROOT, 'docs'))) {
    const r = '/en' + norm(routeFor(f));
    if (!live.has(r)) live.set(r, f);
  }
  live.set('/en', 'src/pages/index.tsx');
  return live;
}

/**
 * Is this internal target served? A `/x.md` target is the Markdown mirror of
 * page `/x` (the product index mirrors live at `/<product>.md`).
 */
function isLive(target, live) {
  const n = norm(target);
  if (live.has(n)) return true;
  if (/\.md$/.test(n)) {
    const page = n.replace(/\.md$/, '').replace(/\/index$/, '');
    return live.has(page) || live.has('/en' + page);
  }
  return false;
}

module.exports = { ROOT, norm, isExternal, liveRoutes, isLive };
