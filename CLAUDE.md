# Bitrise documentation — contributor guide

This repo is the source of [docs.bitrise.io](https://docs.bitrise.io). It's a Docusaurus 3 site sourced from Markdown / MDX in `docs/` plus reusable fragments in `src/partials/`. Anyone editing here — human or AI — must keep the build green and **all live URLs intact**. The rules below let you do that deterministically.

If a question isn't answered here, the canonical sources are:
- [Bitrise Style Guide on Confluence](https://bitrise.atlassian.net/wiki/spaces/CX/pages/35029184/Style+Guide) — voice, tone, terminology, formatting (longer-form)
- `migration/glossary.json` — the terms that get a `<GlossTerm>` tooltip, with their definitions
- `src/partials/` — every reusable content chunk (`migration/partials_index.json` maps component names to these files for the build)

## Run locally

See [README.md](./README.md#run-the-docs-locally) — it has the full step-by-step (Node install → `npm install` → `npm start`).

---

## Repo layout

| Path | What it's for | Touch when |
|---|---|---|
| `docs/<section>/<page>.mdx` | A documentation page — always `.mdx`, never `.md`. Subfolder structure becomes the sidebar tree. | Editing or adding pages. |
| `docs/<section>/<sub>/_category_.json` | Sidebar category metadata (label, position, optional link). `link: null` means "non-clickable toggle". `customProps.appendApiHubLink` (plus optional `appendApiHubLinkLabel`, default "API reference") adds a new-tab reference link as the last item. | Renaming/reordering sidebar entries; never delete by hand. |
| `src/partials/<slug>.mdx` | Reusable content fragment imported by `<Partial_X />`. **Edit here once, every consumer updates.** | Editing shared content; adding new reusable chunks. |
| `static/img/<topic>/<file>.png` | Static images served at `/img/<topic>/<file>.png`. UUID-prefixed files in `_paligo/` are migration-managed — don't rename. | Adding new screenshots; replacing existing ones. |
| `static/llms.txt` | Hand-curated index of the docs for AI agents (#114). `docusaurus-plugin-llms` generates `llms-full.txt` and per-page `.md` mirrors, but not the root `llms.txt` — that file is maintained by hand. `bitrise.io/llms.txt`, kept in [bitrise-io/llms-txt](https://github.com/bitrise-io/llms-txt), points its documentation section here rather than repeating it, so this file is the developer surface an agent reaches from the marketing site. | Adding a product area or major section; renaming or moving a page listed in it. |
| `src/pages/index.tsx` | The portal landing page (`/`). | Changing the homepage cards/links. |
| `src/components/GlossTerm/` | Tooltip glossary component. | Almost never. |
| `migration/` | Supporting JSON the build reads (partial index, glossary), plus legacy data from the Paligo migration (URL map, nav labels). | Adding a glossary term or registering a partial. |
| `docusaurus.config.ts` | Site config + `markdown.preprocessor` (escapes JSX-looking text, expands list-context partials). | Changing site-wide config, navbar, footer, integrations. |
| `redirects.json` | Cloudflare redirect rules, grouped by destination page. Keep it canonical with `scripts/normalize-redirects.js` (see "Don't change a slug without a redirect"). | Anytime a page slug changes. |
| `src/css/custom.css` | Brand colors and Docusaurus IFM overrides. | Visual changes. |

---

## Writing style

The full guide is on Confluence. The actionable rules:

### Voice

We talk to people, not at them. **American English.** Three properties:

- **Clear** — a quick scan tells the reader what the page is about.
- **Direct** — get to the point. Lead with what they need.
- **Helpful** — the goal is to help users get things done, not to impress.

### Examples (verbose ✗ / scannable ✓)

| ✗ Don't | ✓ Do |
|---|---|
| Configure your Bitrise user account to receive email notifications on the subject of the builds triggered either automatically or manually. | Set up email notifications for your builds on your account. |
| Bitrise is a platform with many different capabilities. We have a lot of features that are very simple to use for your Continuous Integration needs. | Bitrise is a CI/CD service that is easy to use, with a wide range of features. |
| The setting enables user-created tests with valid targets only. | Set it to run your tests but make sure they have valid targets. |
| The bitrise.yml will determine the configuration of your build. | The `bitrise.yml` determines the configuration of your build. |
| A workspace is set up from the Account settings page of a user's account. | Set up a new workspace from the **Account settings** page of your account. |

### Grammar

- **Tense:** present. Things you describe happen now, not later.
- **Voice:** active. ("Bitrise downloads the source" — not "the source is downloaded by Bitrise".)
- **Mood:** indicative for descriptions, imperative for procedures. Don't switch within a sentence.
- **Acronyms:** spell out on first use, then use the acronym (`Unique Device Identifier (UDID)`, then `UDID`). Skip if your audience certainly knows it (`SSH`, `URL`, `API`).

### Capitalization

- **Sentence case for all titles, headings, and UI labels.** Not title case.
  - ✓ `Registering a test device`
  - ✗ `Registering a Test Device`
- **Capitalize Bitrise features and products:**
  `Bitrise`, `Step`, `Step bundle`, `Workflow`, `Workflow Editor`, `Pipeline`, `Secret`, `Environment Variable` (`Env Var`), `Identity Provider` (`IdP`), `Bitrise CI`, `Build Hub`, `Build Cache`, `Release Management`, `Insights`, `Remote Dev Environment` (`RDE`).
- **Lowercase the same word when it's generic, belongs to another product, or is code:** `a CI/CD pipeline`, `a client secret`, `a GitHub Actions workflow`, `pipelines:` in YAML.
- **Lowercase** general-purpose nouns even though they describe Bitrise features:
  `workspace`, `project`, `app`, `build`, `dashboard`, `trigger`, `stage`, `stack`, `repository`, `certificate`, `provisioning profile`, `pull request`, `virtual machine` (`VM` is OK uppercase), `log in`, `sign in`, `sign up`.
- **Plans:** avoid naming a plan when you can, because plans change. Point to the [pricing page](https://bitrise.io/pricing) instead: `See the pricing page for plans.` If you have to name one, capitalize the name but not the word `plan`: `the Enterprise plan`.
- **Other companies' products:** use the name the company itself uses, and the same name everywhere on the page: `GitHub Copilot`, not `Copilot`; `Kiro`, not `AWS Kiro`.
- **Role names** are capitalized: `Admin`, `Developer`, `Platform Engineer`, `Tester/QA`. `workspace owner` is lowercase.
- **Match UI capitalization** when you reference a UI element. One exception: a label the UI shows in all caps is written in sentence case: `**Apps & artifacts**`, not `**APPS & ARTIFACTS**`.

### Numbers

- Spell out **0–9**, use numerals for **10+**.
- Be consistent within a category: if any number in the category needs numerals, all of them do (`between 5 and 50`, not `between five and 50`).
- Inside tables and UI text, numerals are always fine.

### Lists

- Use **2–7 items**. Never a list with one item.
- **Ordered** for procedures (numbered steps).
- **Unordered** for grouped options or requirements.
- **One level of bullets under a numbered step is fine**, for the fields or options of that step. Nothing deeper, and no numbered list inside a numbered list.
- Capitalize the first word of each item.
- End each item with a period **only if any item is a full sentence** (or completes one with the introduction). Otherwise no period.
- Introduce lists with a sentence or fragment ending in a colon.

### Titles

- **Procedures** — gerund: `Running Xcode tests on Bitrise`.
- **Concepts** — short noun phrase, replaceable with "it": `Selective builds`.
- Avoid generic page titles (`Overview`, `Introduction`) — they're fine as section headings inside a page.

### Punctuation

- **No end punctuation** in titles, headings, UI labels, or short list items (≤ 3 words).
- **Periods** end sentences. Avoid exclamation marks except in critical warnings.
- **Question marks** sparingly — we answer questions, we don't ask them.
- **No quotation marks** for emphasis. Say it directly.

### Describing the UI

Aligned where possible with the product's UX writing patterns.

**Labels**

- **Bold** for UI labels, with the exact text of the UI: `Click **Save changes**.`, `Open the **Workflows** tab.` Keep the UI's capitalization too, except for all-caps labels (see Capitalization).
- Another product's labels keep that product's capitalization: `**Runner groups**` on GitHub.
- A Step's name keeps its own capitalization: `the **Git Clone Repository** Step`.
- An icon with no text label: its name in bold lowercase, then the word `icon`: `Click the **eye** icon.`
- **Backticks** for user-renameable identifiers: workflow names (`` `release-build` ``), branch names (`` `main` ``), Step IDs.

**Where something is**

- Say where before what: name the product, page, or tab first, then the action. `On the **Internal testing** tab, click **+ New group**.`
- Join the labels of a menu path with `>`, with a space on both sides. The labels are bold, the `>` isn't: `Go to **Insights** > **Tests** > **Flaky tests** > **Test cases**.`
- Use `Go to` for moving to a page or tab. Not `Navigate to`.

**Actions**

| For | Verb | Example |
|---|---|---|
| Buttons, links | Click | `Click **Save changes**.` |
| Buttons on a touchscreen | Tap | `Tap **Register device**.` |
| Items in a menu, list, or dropdown; checkboxes | Select | `Select **Account settings**.` |
| Typing into a field | Enter | `Enter a group name.` |
| Clipboard content | Paste | `Paste the entry below.` |
| Apps, files, panels | Open | `Open the Workflow Editor.` |
| Commands | Run | `Run this command in your terminal:` |
| Toggles | Turn on, Turn off | `Turn on the **Remote access** toggle.` |

- Don't write `click on` or `hit`.
- Keep to one screen or one task per step. Join the actions inside a step with `, then`: `Paste the entry below, then save the file.`
- Put a condition before the action: `If it's an empty bundle, click **Add Step or Step bundle**.`

**Steps**

- End every step that is a full sentence with a period.
- A step that introduces a code block ends with a colon.
- Put prerequisites before step 1, not inside a step. Introduce them with `Before you start`.

---

## Terminology cheat sheet

The full term list is the [Terminology/Glossary page on Confluence](https://bitrise.atlassian.net/wiki/spaces/CX/pages/39223623/Terminology+Glossary). `migration/glossary.json` holds the tooltip definitions. Most-used entries:

| Term | Use | Don't use |
|---|---|---|
| Bitrise | The product. | bitrise (lowercase, except in `bitrise.yml`) |
| `bitrise.yml` | Always lowercase, in backticks. | Bitrise YAML, Bitrise YML |
| Step (capital S) | A single integration in a Workflow. | step, integration |
| Workflow (capital W) | A sequence of Steps. | workflow (except in code) |
| Workflow Editor | The UI for editing Workflows. | workflow editor |
| Environment Variable / `Env Var` | Capitalized. Use abbreviation in titles. | environment variable |
| workspace | Lowercase. Where a team manages its projects and members on Bitrise. | Workspace (mid-sentence), Organization, Org. `organization` is only for another product's term, such as a GitHub organization. |
| Pipeline (capital P) | The Bitrise feature: Workflows organized with dependencies. | pipeline for the Bitrise feature. Lowercase is right for a generic CI/CD pipeline and in code. |
| Secret (capital S) | The Bitrise feature: an encrypted Environment Variable. | secret for the Bitrise feature. Lowercase is right for a client secret, a webhook secret, and in code. |
| configuration YAML | Lowercase in running text, when you mean the file. Capital `C` only when you quote the UI label: `**Configuration YAML**`. | Configuration YAML (mid-sentence, for the file) |
| dashboard | Lowercase in running text. Capitalized and bold when it's the UI label: `**Dashboard**`. | Dashboard (mid-sentence, when it isn't the UI label) |
| project | Lowercase. The Bitrise unit that holds a repository connection, Workflows, and Secrets. Older UI, the API (`app-slug`), and some legacy pages still call it an "app". | Project (capitalized), app (in prose) |
| app | Lowercase. Only the user's own mobile or web app that Bitrise builds, or API names such as `app-slug`. | application, project (as a synonym for the user's own app) |
| build | Lowercase. The output of a Workflow run. | Build |
| pull request | Lowercase. Spelled out. | PR, pull-request |
| repository | Lowercase. Spelled out. | repo |
| URL | Always uppercase. | url, Url |
| CI/CD | The shorter form. Use `continuous integration and delivery` only on landing pages. | CI / CD with spaces |
| log in / sign in | Use the verb the screen you're describing uses. The Bitrise website says **Log in**, so write `log in` there. Where a screen or prompt says **Sign in** (the CLI, the MCP setup), write `sign in`. With no screen in view, use `log in`. Two words for the verb. | `login` as a verb; two different verbs for the same screen on one page |
| sign up (verb) | Two words for the action. | signup, register |
| stack | Lowercase generic. Capitalize when quoting a specific stack name (`Android & Docker, on Ubuntu 16.04 - LTS Stack`). | Stack |
| Bitrise Docs | The name of the docs site, both words capitalized. `docs.bitrise.io` is its address. | DevCenter, Bitrise docs, the Docs |
| guide / article | Synonyms for a page on Bitrise Docs. | post (that's blog content) |
| deploy key | Two words. GitHub's term — keep it. | deployment key |
| SSH key pair | `key pair` is two words. | SSH keypair |
| self-managed GitLab instance | A GitLab server the customer runs. `GitLab Self-Managed` is GitLab's name for the offering. A UI label that says **Self-hosted GitLab** is copied as it is. | self-hosted GitLab (in running text) |
| ad-hoc | Lowercase, with a hyphen: `ad-hoc distribution`. | Ad-hoc, Ad Hoc (mid-sentence) |
| Google Play | The store's name, without "Store". `Google Play Console` keeps its full name. | Google Play Store, Google Play store |
| AI agent | A third-party AI tool that acts for the user, such as Claude Code or Cursor. Say `MCP client` for the app a reader adds an MCP server to, and `AI agent (MCP)` in tab and list labels next to UI / CLI / API. | AI assistant (that's the Workflow Editor's AI configuration assistant) |

If you introduce a new Bitrise-specific term, add it to `migration/glossary.json` so `<GlossTerm>` works. The format is one entry per term:
```json
"workflow": {
  "term": "Workflow",
  "definition": "A collection of Steps, environment variables, and other configurations."
}
```

---

## Authoring mechanics

### Frontmatter

Every page starts with YAML frontmatter:

```yaml
---
title: "Running Xcode tests on Bitrise"
description: "Configure the Xcode Test Step to run unit and UI tests on Bitrise."
sidebar_position: 3
slug: /bitrise-ci/testing/running-xcode-tests-on-bitrise
sidebar_label: "Run Xcode tests"   # optional, only if it differs from title
---
```

- `title` and `slug` are required. **Always add `description` too, on every new page** — it's not just SEO copy: pages without their own `image` frontmatter get a social preview card auto-generated from `title` + `description` (see `functions/og.js`), so a missing description means that page's link previews fall back to the generic site tagline instead of describing the actual page.
- **Slugs always start with `/`.** Otherwise Docusaurus prefixes them with the file's natural path and you get duplicated segments.
- **Don't change an existing slug** without adding a redirect in `redirects.json`. An old URL keeps resolving, in one hop.
- `sidebar_label` lets the navigation entry differ from the page's H1.

### Always `.mdx`, never `.md`

**Every page under `docs/` is `.mdx`.** Create new ones that way too, even when
the page has no JSX in it today. There are no `.md` pages left in `docs/`; if
you see one, rename it.

The reason is translation. A protected term is marked in the source with a
`<NT>` do-not-translate wrapper (`src/components/NT`), and that's JSX — a `.md`
page physically cannot carry one. The tagging pass that adds those wrappers
only globs `**/*.mdx`, so a stray `.md` page is skipped **silently**: no error,
just a page whose product names, UI labels, and Step names go unprotected and
get machine-translated.

Two things follow from the extension, both of which turned up as build failures
during the bulk rename on pages that had been fine as `.md`:

- The file is parsed as MDX, not CommonMark. Bare `<Word>` placeholders and
  `{kebab-case}` become JSX and fail the build (see Common pitfalls below), and
  void HTML tags must self-close — `<br/>`, not `<br>`.
- `docusaurus.config.ts`'s `markdown.preprocessor` is gated on `.mdx`, so the
  page now also goes through `expandListPartials` and the JSX tag escaper.

Importing a partial, `<Tabs>`, `<GlossTerm>`, or `<NT>` needs the matching
`import` line at the top:

```mdx
import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';
import GlossTerm from '@site/src/components/GlossTerm';
import NT from '@site/src/components/NT';
```

Renaming `.md` → `.mdx` needs no redirect: every page carries an explicit
`slug:`, and Docusaurus strips either extension when building the route.

Scripts that write pages must emit `.mdx` too — `scripts/sync_mcp_docs.py`
pins the extension rather than reusing the source repo's filename, because a
`.md` twin of an existing `.mdx` page is a duplicate-route error (both carry
the same `slug:`).

### Images

- New images go to `static/img/<topic>/<filename>.<ext>` (e.g. `static/img/code-signing/keychain-export.png`). Reference as `/img/code-signing/keychain-export.png`.
- Always include alt text: `![Keychain export dialog](/img/code-signing/keychain-export.png)`.
- Capture at **1728 × 875** (per Style Guide). Resize the browser window to that exact size before screenshotting; it gives consistent dialog framing.
- Don't rename the UUID-prefixed files in `static/img/_paligo/` — they're migration-managed and referenced by UUID across the corpus.

### Code

- Inline: backticks for filenames, command names, env var names. ``Open `bitrise.yml`.``
- Blocks: triple backticks with a language hint. `docusaurus.config.ts` adds `yaml`, `bash`, `json`, `swift`, `kotlin`, `groovy`, `ruby`, `dart`, `diff` on top of the languages `prism-react-renderer` bundles (among others `javascript`, `typescript`, `xml`, `go`, `python`). Use `text` for plain text, such as file names.
- **Don't put code blocks inside admonitions.** Render the admonition first, then the code block as a sibling.

**Showing a change to an existing file**

Readers meet two situations, and they need two different blocks.

Use a `diff` block when the reader edits a file they already have and the change is a few lines. Mark added lines with `+`, removed lines with `-`, and keep enough surrounding context that the reader can find the spot:

```diff
  dependencies {
+     implementation("com.microsoft.codepush.react:react-native-code-push:+")
  }
```

Use a normal language-tagged block when the file is new, or when you show it whole.

One page uses one convention. Don't mix a `diff` block with a `// ...existing` placeholder or a bare `...` on the same page.

A `diff` block is for reading, not for pasting. The copy button hands the reader the `+` and `-` characters, so if a snippet is meant to be copied whole, it isn't a diff block — show the full file instead.

### Admonitions

```mdx
:::note[Workflows in YAML]

This guide is about creating a Workflow in the Workflow Editor.

:::
```

Use four types: `note`, `tip`, `important`, `warning`. Title in square brackets is optional.

- `note` — heads-up ("Please note that…").
- `tip` — best-practice suggestion.
- `important` — non-skippable info on prerequisites or constraints.
- `warning` — something that can break or can't be undone.

Don't use `caution` on new pages: Docusaurus 3 deprecated it in favor of `warning`. Don't use `info` either: `important` already renders as the info box, so one name is enough.

### Tabs

Use for parallel instructions (e.g. Workflow Editor vs configuration YAML):

```mdx
<Tabs>
<TabItem value="workflow-editor" label="Workflow Editor" default>

1. Open the Workflow Editor.
1. Click **Save changes**.

</TabItem>
<TabItem value="configuration-yaml" label="Configuration YAML">

```yaml
workflows:
  primary:
    steps: []
```

</TabItem>
</Tabs>
```

- `value` is the URL hash slug (kebab-case).
- `label` is what the user sees.
- Mark the first tab `default`.

### Cross-references

- Internal links use **bare absolute paths — no locale prefix**. Each locale
  (`en`, `ja`, ...) has its own `baseUrl` (see `docusaurus.config.ts`'s
  `i18n.localeConfigs`), so a hardcoded `/en/...` prefix breaks under any
  other locale (`/ja/en/...`, which doesn't exist). Docusaurus resolves a
  bare path against whichever locale is currently rendering.
- The link target is the page's **slug**, not its file path:
  ```mdx
  See [Adding a new project](/bitrise-ci/getting-started/adding-a-new-project).
  ```
- Don't add the `.html` suffix; Docusaurus handles it.
- Keep the **leading slash**. These are absolute paths; `bitrise-ci/foo` without
  it resolves relative to the current page, which looks correct on a hub landing
  page and is wrong everywhere else.
- In JSX (components, `docs/*/index.mdx` props), link with `<Link to="/path">`
  and resolve assets with `useBaseUrl('/img/...')`. A raw `<a href>` or
  `<img src>` skips baseUrl resolution entirely, so it requests the path at the
  domain root — where nothing is served (see the root-files pitfall below).
- For glossary terms, prefer `<GlossTerm baseform="Workflow">Workflow</GlossTerm>` on first mention so readers get the inline tooltip.

---

## Reusable content (partials)

The biggest authoring lever in this repo. **Edit one file, every page that uses it updates.**

### What's a partial

Anything reused across pages: a setup-prerequisites paragraph, a "how to open the Workflow Editor" set of steps, a shared admonition. Each lives at `src/partials/<readable-slug>.mdx` (e.g. `opening-the-workflow-editor.mdx`).

### Use an existing partial

1. Find the right one in `src/partials/`. The file name is the slug.
2. In your page (`.mdx`), add the import at the top:
   ```mdx
   import Partial_OpeningTheWorkflowEditor from '@site/src/partials/opening-the-workflow-editor.mdx';
   ```
3. Reference it where the content goes:
   - **Block context** (between paragraphs, in a section): on its own line — `<Partial_OpeningTheWorkflowEditor />`
   - **List context** (inside a numbered procedure): as a list item — `1. <Partial_OpeningTheWorkflowEditor />`. The build's preprocessor splices the partial's actual list items in, so step numbering stays continuous.

### Create a new partial

1. Create `src/partials/<readable-slug>.mdx` with the standard import header (`Tabs`, `TabItem`, `GlossTerm`) and your content.
2. The slug is kebab-case derived from the topic title (`opening-the-workflow-editor`, not `opening_the_workflow_editor` or `OpeningTheWorkflowEditor`).
3. The component name is `Partial_` + PascalCased title (`Partial_OpeningTheWorkflowEditor`).
4. Update `migration/partials_index.json` to register the mapping (component → slug). The build reads it to expand a partial used in list context.
5. Reference it from any page that needs it (see above).

### Don't

- Don't paste a partial's content directly into a page. The whole point is one source of truth.
- Don't put a section heading at the top of a partial that's used in list context — the preprocessor only extracts the first list block, and a heading would be left dangling.

### Japanese translations of partials

Every partial is also translated: `src/partials/<slug>.mdx` → `i18n/ja/partials/<slug>.mdx`, by `translate_docs.py`, or by `scripts/ja_manual_translate.py` when no API key is available (`scripts/detect_ja_drift.py` lists the missing and stale partials and pages). Translated pages import the Japanese copy (`@site/i18n/ja/partials/<slug>.mdx`) instead of the English one; list-context references are filled from the Japanese copy by `docusaurus.config.ts` for pages under `i18n/ja/`. Edit only the English partial — never the `i18n/ja/partials/` copy.

### Japanese UI strings and frontmatter

Not everything reader-visible is page prose. Frontmatter `title`, `description` and `sidebar_label`, plus `title` / `label` / `description` string props in JSX hub pages, are translated by `translate_docs.py` (`scripts/translatable_strings.py`); keep each such prop on its own line (`label: 'Text',`) or it stays English. Sidebar labels, navbar items and other UI strings live in `i18n/ja/*.json` and are translated by `scripts/translate_ui_strings.py` using the English-to-Japanese map in `localization/ja-ui-strings.yaml` (edit a value there to change it everywhere). New UI text in React code must go through `translate({id, message, description})` with literal arguments, or `write-translations` cannot see it.

---

## Glossary terms

Every Bitrise-specific term that appears in body text should use the `<GlossTerm>` component on its first mention per page. The reader gets a hover tooltip with the definition, and clicking jumps to the glossary page.

```mdx
A <GlossTerm baseform="Workflow">Workflow</GlossTerm> is a collection of Steps.
```

- `baseform` is the canonical form (matches a key in `migration/glossary.json`).
- The element's text is what's displayed (so it can be inflected — `Workflows`, `workflow`).
- If `migration/glossary.json` doesn't have the term yet, add it:
  ```json
  {
    "workflow": {
      "term": "Workflow",
      "definition": "A sequence of Steps that Bitrise runs to build, test, or deploy your app."
    }
  }
  ```

---

## Common pitfalls

These caused build failures during the migration. Watch for them.

### Don't write raw `<Word>` placeholders

```mdx
✗  Replace <username> with your handle.
✓  Replace `<username>` with your handle.
```

MDX parses bare `<Word>` as a JSX tag and the build fails. Wrap placeholder tokens in backticks (or HTML entities `&lt;username&gt;`).

### Escape `{kebab-case}` in tables

```mdx
✗  | `GET /apps/{app-slug}/builds` | List builds. |
✓  | `GET /apps/\{app-slug\}/builds` | List builds. |
```

MDX reads `{...}` as a JSX expression. Hyphens make it invalid (kebab-case isn't a valid JS identifier), so MDX errors. Escape both braces.

### Don't change a slug without a redirect

If you rename a page or change its `slug`, add a rule in `redirects.json` so the old URL still resolves. Cloudflare serves the redirects. If the page is listed in `static/llms.txt` (the hand-curated AI-agent index), update its link there too — the weekly `check-llms-txt.yml` job fails on dead llms.txt links.

A rule maps the old URL to the new one: `"/en/old/path": "/en/new/path"`. Rules for the file:

- **No `.html`.** Neither in the old URL nor in the new one. The upload to Cloudflare (`cloudflare.js`) adds the `.html` variant of every old URL, and for `/en/` URLs also the `/ja/` and `/jp/` variants. A `.html` target costs the reader an extra hop, because Cloudflare Pages redirects it to the clean URL.
- **One hop.** The new URL is a live page, never another redirected URL. If you move a page that other rules already point to, point those rules at the new URL too.
- **Keep the file canonical.** After you edit it, run `node scripts/normalize-redirects.js --write`. It strips `.html`, flattens chains, groups the rules by destination page (one section per page, a blank line between sections), and refuses to write if a destination isn't a live page. Run it with `--check` to verify without writing. Don't sort the file by hand.

### Don't add an `index.mdx` to a topichead category

Some sidebar categories are intentionally non-clickable — they only toggle expand/collapse. Their `_category_.json` has `"link": null`. Adding an `index.mdx` makes Docusaurus auto-link the category and breaks that behavior.

### Don't put images at random paths

All images go under `static/img/`. References in pages start with `/img/...` (Docusaurus serves `static/` from root). Don't reference `static/img/...` directly — that path doesn't exist at runtime.

### Don't assume anything is served from the domain root

Each locale has its own `baseUrl`, so Docusaurus writes the whole build — all of
`static/`, plus the generated `sitemap.xml` and the `docusaurus-plugin-llms`
output — into `build/en/` and `build/ja/`. **Nothing lands at `build/` itself.**

Anything that a client can only ever request at the root (`/robots.txt`,
`/sitemap.xml`, `/llms.txt`, `/favicon.ico`, `/changelog.xml`, `404.html`,
`_redirects`, `_headers`, the `<page>.md` mirrors) is copied back up by
`scripts/promote-root-static-files.js`,
which runs as part of `npm run build`. If you add a file that needs a root URL,
add it there too — the build stays green either way, so nothing else will catch
it. Large directories (`/img`, `/fonts`) are 301'd to `/en/...` in
`static/_redirects` instead of being copied a third time.

Cloudflare Pages Functions are routed by their path under `functions/`, so a
function reached from a page also needs a locale-prefixed route (see
`functions/[locale]/og.js`) — page-emitted URLs go through `baseUrl`.

### Don't break numbered lists with unindented content

Code blocks, admonitions, and plain text that belong to a numbered list item must be indented to the item's content column (3 spaces for `1. `, 4 for `10. `, etc.). Unindented content terminates the list, causing every subsequent item to restart numbering from 1.

````mdx
✗  1. Do the thing
   ```bash
   code
   ```
   2. Do the next thing   ← renders as step 1

✓  1. Do the thing

      ```bash
      code
      ```

   2. Do the next thing   ← renders as step 2
````

The same rule applies to admonitions and continuation paragraphs mid-procedure.

### Don't introduce `Title Case` titles

Sentence case only. ✓ `Adding a new project` ✗ `Adding a New Project`.

---

## Syncing MCP docs

When asked to sync, pull, or update the Bitrise MCP docs, run:

```bash
python3 scripts/sync_mcp_docs.py
```

This fetches `.md` files from `bitrise-io/bitrise-mcp/docs/` on GitHub and writes them as `.mdx` (with injected frontmatter, link rewriting, and MDX/list rendering fixes) to `docs/bitrise-platform/ai/bitrise-mcp/`. Set `GITHUB_TOKEN` in the environment for authenticated requests (5,000 req/hr vs 60 req/hr unauthenticated).

The script is idempotent. After running, review the diff and commit if the changes look correct. The script reads each page's title from its `# Title` heading, writes it to the frontmatter, and drops the heading from the body. A page draws its title from the frontmatter, and the Markdown actions (copy, view, llms.txt) sit under that title. So a title change in the source repo reaches the page on the next sync. Never manually edit the synced files — edits belong in the source repo. The one exception is each page's frontmatter `description`: the script rebuilds the frontmatter on every run, so a description lives in the script's `DESCRIPTIONS` dict (keyed by file stem). Add an entry there for a newly synced page.

---

## Generating API reference docs

The API references are generated:

- Bitrise CI API — `docs/bitrise-api/api-reference/`
- RDE API — `docs/bitrise-rde-api/api-reference/`
- Insights API — `docs/insights-api/api-reference/`
- Release Management APIs — `docs/release-management-api/{apps,store-releases,code-push,build-distributions}/api-reference/`

They are generated from their OpenAPI specs using `docusaurus-plugin-openapi-docs` (specs configured in `docusaurus.config.ts`). Never edit the generated files by hand — they are overwritten on every run.

### Regenerating after a spec update

```bash
npm run gen-api-docs
```

This runs two things in sequence:

1. `docusaurus gen-api-docs all` — generates the `.api.mdx` files and `sidebar.ts` for every configured spec (the CI, RDE, Insights and four Release Management APIs).
2. `node scripts/patch-api-info.js` — applies fixes the plugin doesn't handle, to each generated `*.info.mdx`:
   - Adds `displayed_sidebar` so the page renders inside the correct sidebar (`bitriseAPISidebar` for the CI API, `rdeSidebar` for the RDE API, `insightsSidebar` for the Insights API, `releaseManagementSidebar` for the Release Management APIs).
   - Fills in the empty License section with the name from the spec — CI API only (`MIT`).

Always use the npm script, not the bare `docusaurus` command, so the patch is always applied.

### Preprocessor skip rule

`docusaurus.config.ts` has a `markdown.preprocessor` that escapes JSX-looking text across all `.mdx` files. The generated API files contain multi-line JSX components (`<StatusCodes>`, `<RequestSchema>`, etc.) that the line-by-line escaper would mangle. They are skipped entirely via an early return that matches every generated reference (`bitrise-api`, `bitrise-rde-api`, `insights-api`, `release-management-api`):

```ts
if (filePath.includes('/api-reference/')) return fileContent;
```

Do not remove this rule — it prevents the preprocessor from breaking the generated files.

### Cache gotcha after merging

If `docusaurus.config.ts` changes (including merge commits that touch it), the webpack cache in `.docusaurus/` can become partially stale, producing confusing MDX parse errors like `Expected a closing tag for <StatusCodes>` even though the generated files are correct. Fix: clear the cache before starting the dev server.

```bash
npm run clear   # or: rm -rf .docusaurus
npm start
```

---

## Updating this file

If you discover a new convention or pitfall while editing, **add it here** so the next contributor (human or AI) doesn't relearn it. Keep the file < 400 lines; if a section grows long, link to a deeper page on Confluence instead.

## Validating links before a change

Before proposing any docs edit (new page, moved page, changed slug, or reworded heading), run the source-level checker on the files you touched and fix anything it flags. This catches broken internal links and missing `#anchor` targets at authoring time — before the PR — rather than relying on the build-time `onBrokenLinks` warning.

Run `node scripts/check-links-source.js docs/path/to/edited-page.mdx` to check specific files, or `node scripts/check-links-source.js` with no arguments to scan the whole `docs/` tree. Exit code is non-zero if any internal link points to a missing page or any `#anchor` points to a heading that doesn't exist on the target page. It follows `@site/src/partials/*.mdx` imports and understands OpenAPI-generated `.api.mdx` / `.info.mdx` routes, so those aren't false positives. Don't hand over a page with unresolved cross-references.

## Checking for a missing description before a PR

Whenever you edit or create a page (`.mdx` under `docs/`), check its frontmatter for a `description` field. If it's missing, **warn the user explicitly before opening a PR** — don't silently add a placeholder and don't skip the check. Say which file(s) lack one and ask whether to write one now or proceed without it. This matters beyond SEO: the social preview card (`functions/og.js`) is generated from `title` + `description`, so a page without one falls back to the generic site tagline in link previews instead of describing that page.

CI enforces this: `node scripts/check-descriptions-source.js` fails when a page under `docs/` has no `description`, except the generated `api-reference/` pages. Run it locally before a PR. Write the description fresh rather than pasting the page's first paragraph: `docusaurus-plugin-llms` removes a body paragraph that exactly matches it from the `.md` mirror. When you add one to an English page, add the Japanese translation to the matching page under `i18n/ja/docusaurus-plugin-content-docs/current/` in the same PR.

The plugin writes the description as a `>` line under the title of every `.md` mirror. `npm run build` removes it again with `scripts/strip-mirror-descriptions.js`, which relies on every page having a frontmatter description and only removes a quote whose text equals one.

## Before you open a pull request

- **Preview.** When CI passes, a preview URL is commented on the pull request. Open it and confirm your change renders correctly.
- **Links.** Run the link checker on the files you touched (see above).
- **Redirects.** If you moved, renamed, or deleted a page, add a rule to `redirects.json` and run `node scripts/normalize-redirects.js --write`.
- **Partials.** Reuse a partial instead of pasting shared content.
- **Description.** Every page you touched has a `description` (see above).
- **Changelog.** A change that gives readers new information gets a changelog entry: a new page or a changed procedure. Formatting, link fixes, and renames don't. Run `/update-changelog`: it edits `src/partials/changelog-content.mdx`, and the hub changelog pages update from it.
- **Ready for review.** A draft pull request can't be merged, and code owners aren't asked to review it. Mark it **Ready for review** when the change is done.
- **Reviewer.** Post the pull request in #team-tech-writers. Docs owners are added as code owners automatically, but the post is what gets a reviewer on it.
