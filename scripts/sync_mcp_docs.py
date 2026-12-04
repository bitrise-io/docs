#!/usr/bin/env python3
"""
Sync .md files from bitrise-io/bitrise-mcp/docs into the devcenter.

Usage:
  python3 scripts/sync_mcp_docs.py            # sync all files
  python3 scripts/sync_mcp_docs.py --dry-run  # preview without writing

What it does:
  1. Fetches the file list from the GitHub API for bitrise-io/bitrise-mcp/docs.
  2. For each .md file (skipping bitrise-mcp.md if it ever appears):
     a. Downloads the raw content.
     b. Strips any existing frontmatter.
     c. Derives title (from H1), sidebar_label, slug, and sidebar_position.
     d. Writes to the correct destination:
        - install-*.md → docs/bitrise-platform/ai/bitrise-mcp/installing-the-bitrise-mcp-server/
        - everything else → docs/bitrise-platform/ai/bitrise-mcp/
  3. Idempotent: re-running produces no changes if the source is unchanged.

Authentication:
  Set GITHUB_TOKEN in the environment to use authenticated requests
  (5000 req/hr vs 60 req/hr unauthenticated).
"""

import json
import os
import re
import sys
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional

REPO_ROOT    = Path(__file__).parent.parent
BASE_DIR     = REPO_ROOT / "docs/bitrise-platform/ai/bitrise-mcp"
INSTALL_DIR  = BASE_DIR / "installing-the-bitrise-mcp-server"
API_URL      = "https://api.github.com/repos/bitrise-io/bitrise-mcp/contents/docs"
RAW_BASE     = "https://raw.githubusercontent.com/bitrise-io/bitrise-mcp/main/docs"
SLUG_BASE    = "/bitrise-platform/ai/bitrise-mcp"
SLUG_INSTALL = f"{SLUG_BASE}/installing-the-bitrise-mcp-server"
SKIP_FILES   = {"bitrise-mcp.md"}
DRY_RUN      = "--dry-run" in sys.argv

# sidebar_position within the install subcategory
INSTALL_POSITIONS: Dict[str, int] = {
    "install-claude":             1,
    "install-cursor":             2,
    "install-antigravity-cli":    3,
    "install-kiro":               4,
    "install-other-copilot-ides": 5,
    "install-vscode":             6,
    "install-windsurf":           7,
    "install-codex":              8,
}

# sidebar_position within bitrise-mcp/ (top-level siblings of the install category)
ROOT_POSITIONS: Dict[str, int] = {
    "tools": 3,
}

# Frontmatter `description` per page. The source repo's own frontmatter is
# stripped and the block rebuilt in build_frontmatter(), so a description added
# by hand to a synced page is overwritten on the next sync; it lives here
# instead. The social preview card and the .md mirror both read it, and
# scripts/check-descriptions-source.js fails the build when a page has none, so
# a newly synced page needs an entry here.
DESCRIPTIONS: Dict[str, str] = {
    "install-antigravity-cli":    "Add the Bitrise MCP server to Google Antigravity CLI with OAuth or a personal access token, run the local server, or move over from Gemini CLI.",
    "install-claude":             "Add the Bitrise MCP server to Claude Code and Claude Desktop with OAuth, or run the local server with a personal access token.",
    "install-codex":              "Add the Bitrise MCP server to OpenAI Codex with OAuth, or fall back to a personal access token or the local server.",
    "install-cursor":             "Install the Bitrise MCP server in Cursor from the marketplace or by hand, using OAuth or a personal access token.",
    "install-kiro":               "Install the Bitrise MCP server in AWS Kiro as a Kiro Power, authenticating with a Bitrise personal access token.",
    "install-other-copilot-ides": "Add the Bitrise MCP server to GitHub Copilot in Visual Studio, JetBrains IDEs, Xcode, and Eclipse.",
    "install-vscode":             "Add the Bitrise MCP server to VS Code with OAuth, or fall back to a personal access token or the local server.",
    "install-windsurf":           "Add the Bitrise MCP server to Windsurf with OAuth, or fall back to a personal access token or the local server.",
    "tools":                      "Limit which tools the Bitrise MCP server exposes to your MCP client, and look up every available tool by toolset.",
}


def gh_request(url: str) -> bytes:
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "sync-mcp-docs"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return resp.read()


def list_source_files() -> List[str]:
    data = json.loads(gh_request(API_URL))
    return [e["name"] for e in data if e["type"] == "file" and e["name"].endswith(".md")]


def fetch_raw(filename: str) -> str:
    return gh_request(f"{RAW_BASE}/{filename}").decode("utf-8")


def strip_frontmatter(content: str) -> str:
    if content.startswith("---"):
        end = content.find("\n---", 3)
        if end != -1:
            return content[end + 4:].lstrip("\n")
    return content


def extract_h1(content: str) -> Optional[str]:
    for line in content.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return None


def strip_leading_h1(content: str, h1: Optional[str]) -> str:
    """
    Drop the page's own `# Title` line when it is the first thing in the body.

    The title is already written to the frontmatter (build_frontmatter), and
    Docusaurus draws it from there in the page header. A heading left in the
    body would be drawn instead, and the page would lose what the header
    carries: the Markdown actions under the title (src/theme/DocItem/Content).
    Only a heading at the very top that matches the extracted title is removed,
    so a `# comment` inside a code block is never touched.
    """
    if not h1:
        return content
    lines = content.split("\n")
    first = 0
    while first < len(lines) and not lines[first].strip():
        first += 1
    if first >= len(lines) or not lines[first].startswith("# ") or lines[first][2:].strip() != h1:
        return content
    rest = first + 1
    while rest < len(lines) and not lines[rest].strip():
        rest += 1
    return "\n".join(lines[rest:])


def is_install_file(stem: str) -> bool:
    return stem.startswith("install-")


def derive_sidebar_label(stem: str, h1: Optional[str]) -> str:
    if stem == "tools":
        return "Tools"
    if h1:
        prefix = "Install Bitrise MCP Server in "
        if h1.startswith(prefix):
            return h1[len(prefix):]
        return h1
    return stem.replace("-", " ").capitalize()


def derive_position(stem: str, install_stems: List[str], root_stems: List[str]) -> int:
    if is_install_file(stem):
        if stem in INSTALL_POSITIONS:
            return INSTALL_POSITIONS[stem]
        known_max = max(INSTALL_POSITIONS.values(), default=0)
        unknown = sorted(s for s in install_stems if s not in INSTALL_POSITIONS)
        return known_max + 1 + (unknown.index(stem) if stem in unknown else len(unknown))
    else:
        if stem in ROOT_POSITIONS:
            return ROOT_POSITIONS[stem]
        known_max = max(ROOT_POSITIONS.values(), default=2)
        unknown = sorted(s for s in root_stems if s not in ROOT_POSITIONS)
        return known_max + 1 + (unknown.index(stem) if stem in unknown else len(unknown))


def rewrite_internal_links(content: str) -> str:
    """
    Rewrite links that use the source repo's path (/docs/<file>.md) to the
    equivalent devcenter slug (/bitrise-platform/ai/bitrise-mcp/...).

    The slug is a bare absolute path with no locale prefix. Each locale has
    its own baseUrl (i18n.localeConfigs in docusaurus.config.ts), which
    Docusaurus prepends at render time — so a hardcoded /en/ would resolve to
    /ja/en/... under any other locale, which doesn't exist.
    """
    def replace(m: re.Match) -> str:
        stem = m.group(1)
        anchor = m.group(2) or ""  # e.g. "#section" or ""
        if is_install_file(stem):
            slug = f"{SLUG_INSTALL}/{stem}"
        else:
            slug = f"{SLUG_BASE}/{stem}"
        return f"({slug}{anchor})"

    # Matches (/docs/<stem>.md) or (/docs/<stem>.md#anchor)
    return re.sub(r'\(/docs/([^)#]+?)\.md(#[^)]*)?\)', replace, content)


GITHUB_ALERT_RE = re.compile(r"^( *)> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\][ \t]*$", re.IGNORECASE)


def convert_github_alerts(content: str) -> str:
    """
    Convert GitHub alerts into Docusaurus admonitions.

    The source repo's docs are read on GitHub, which renders its own alert
    syntax and shows a Docusaurus `:::note` block as literal text. The site
    needs the reverse, so the source stays in GitHub syntax and is converted
    here. The five GitHub types (NOTE, TIP, IMPORTANT, WARNING, CAUTION) are
    all Docusaurus admonition types.

    Before:
        > [!NOTE]
        > Text of the note.

    After:
        :::note

        Text of the note.

        :::

    An alert indented inside a list item keeps its indentation, so it stays
    part of the item.
    """
    lines = content.split('\n')
    out = []
    i = 0
    while i < len(lines):
        m = GITHUB_ALERT_RE.match(lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue

        indent, kind = m.group(1), m.group(2).lower()
        quote_prefix = f"{indent}>"
        body = []
        i += 1
        while i < len(lines) and lines[i].startswith(quote_prefix):
            text = lines[i][len(quote_prefix):]
            body.append(text[1:] if text.startswith(' ') else text)
            i += 1

        out.append(f"{indent}:::{kind}")
        out.append('')
        out.extend(f"{indent}{t}" if t.strip() else '' for t in body)
        out.append('')
        out.append(f"{indent}:::")

    return '\n'.join(out)


VOID_TAG_RE = re.compile(r"<(br|hr|img)((?:\s[^<>]*?)?)\s*(?<!/)>")


def fix_void_html_tags(content: str) -> str:
    """
    Self-close bare void HTML tags (`<br>` -> `<br/>`).

    The source repo's docs are plain Markdown, which tolerates an unclosed
    `<br>`. These pages land here as .mdx, where MDX parses it as JSX and
    demands a closing tag or a self-closing slash — an unclosed one fails the
    build with "Unexpected closing tag ..., expected corresponding closing tag
    for <br>".

    Applied at sync time rather than fixed by hand in the written files: these
    are generated, so a manual edit is silently reverted by the next run.
    """
    return VOID_TAG_RE.sub(r"<\1\2/>", content)


def fix_list_code_blocks(content: str) -> str:
    """
    Indent code fences that follow ordered list items so they are parsed as
    list item content rather than terminating the list.

    Without this, each list item followed by an unindented code fence becomes
    its own <ol>, causing all items to render as step 1.

    Before:
        1. Do thing
        ```bash
        code
        ```

        2. Do next thing

    After:
        1. Do thing

           ```bash
           code
           ```

        2. Do next thing
    """
    lines = content.split('\n')
    out = []
    i = 0
    content_col = None  # indentation level for code blocks in the current list item

    while i < len(lines):
        line = lines[i]

        # Ordered list item — record the content column ("1. " = 3, "10. " = 4, etc.)
        m = re.match(r'^( *)(\d+)\. ', line)
        if m:
            content_col = len(m.group(1)) + len(m.group(2)) + 2
            out.append(line)
            i += 1
            continue

        # Blank line — keep list context, pass through
        if not line.strip():
            out.append(line)
            i += 1
            continue

        # Unindented code fence inside a list context — indent the whole block
        if content_col is not None and line.startswith('```'):
            pad = ' ' * content_col
            if out and out[-1].strip():  # ensure a blank line precedes the fence
                out.append('')
            out.append(pad + line)
            i += 1
            while i < len(lines):
                out.append(pad + lines[i])
                i += 1
                if lines[i - 1].startswith('```'):
                    break
            continue

        # Any other non-blank, non-indented line resets list context
        if not line.startswith(' '):
            content_col = None

        out.append(line)
        i += 1

    return '\n'.join(out)


def build_frontmatter(stem: str, h1: Optional[str], sidebar_label: str, position: int) -> str:
    title = h1 if h1 else stem.replace("-", " ").capitalize()
    slug  = f"{SLUG_INSTALL}/{stem}" if is_install_file(stem) else f"{SLUG_BASE}/{stem}"
    description_line = []
    if stem in DESCRIPTIONS:
        escaped = DESCRIPTIONS[stem].replace("\\", "\\\\").replace('"', '\\"')
        description_line = [f'description: "{escaped}"']
    return "\n".join([
        "---",
        f'title: "{title}"',
        *description_line,
        f'sidebar_label: "{sidebar_label}"',
        f"sidebar_position: {position}",
        f"slug: {slug}",
        "---",
        "",
    ])


def sync():
    filenames = [f for f in list_source_files() if f not in SKIP_FILES]
    install_stems = [Path(f).stem for f in filenames if is_install_file(Path(f).stem)]
    root_stems    = [Path(f).stem for f in filenames if not is_install_file(Path(f).stem)]

    changed = 0
    for filename in sorted(filenames):
        stem = Path(filename).stem
        raw  = fetch_raw(filename)
        body = strip_frontmatter(raw)
        h1   = extract_h1(body)
        label    = derive_sidebar_label(stem, h1)
        position = derive_position(stem, install_stems, root_stems)
        body = rewrite_internal_links(body)
        body = strip_leading_h1(body, h1)
        new_content = build_frontmatter(stem, h1, label, position) + fix_void_html_tags(fix_list_code_blocks(convert_github_alerts(body)))

        if stem not in DESCRIPTIONS:
            print(
                f"  WARNING    {stem}: no entry in DESCRIPTIONS, so the page has no frontmatter "
                f"description and scripts/check-descriptions-source.js will fail. "
                f"Add one to DESCRIPTIONS in this script and run it again.",
                file=sys.stderr,
            )

        # The synced pages live in this repo as .mdx, not .md — the source
        # repo's own extension. Writing `filename` verbatim would recreate a
        # second, .md copy of a page that already exists as .mdx, and both
        # carry the same explicit `slug`, which Docusaurus rejects as a
        # duplicate route.
        dest = (INSTALL_DIR if is_install_file(stem) else BASE_DIR) / f"{stem}.mdx"
        existing = dest.read_text(encoding="utf-8") if dest.exists() else None

        if existing == new_content:
            print(f"  unchanged  {dest.name}")
            continue

        print(f"  {'(dry-run) ' if DRY_RUN else ''}write      {dest.name}")
        if not DRY_RUN:
            dest.write_text(new_content, encoding="utf-8")
        changed += 1

    print(f"\n{changed} file(s) {'would be ' if DRY_RUN else ''}written.")


if __name__ == "__main__":
    sync()
