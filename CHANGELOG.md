# Changelog

## 0.2.7 - 2026-12-30

- If you have used the skill with 0.2.6 or older, upgrade before you uninstall.
  For each skill folder you installed, run
  `npx deeper-reading@0.2.7 install --target <name> --scope <user|project>`,
  from the project directory for project scope. For `<name>`, use `target` from
  the folder's `.install-receipt.json`, not `auto`, which can now pick another
  folder. Name the version: without it, `npx` runs an older global install if
  you have one. With the Python installer, run `install` from 0.2.7 with the
  same target, scope and project directory. Uninstalling without the upgrade
  leaves the skill folder behind, and the next `install` refuses it.
- The Node installer now removes a managed file's symbolic link during
  uninstall and keeps the user file it points to inside the install folder.
  Thanks to @Navinkumar2001.
- The Python installer now refuses a receipt path whose folder is outside the
  install folder, even when the file there links back inside. Uninstall used
  to delete that outside link. The Node installer refuses it too.
- Running the skill's scripts directly no longer writes a `scripts/__pycache__`
  folder into the installed skill. Uninstall used to leave that folder behind,
  and the next install then refused the skill folder.
- Installing over an existing install, with either installer, now drops
  anything named `__pycache__` from the skill folder and keeps your other
  files.
- When `install` or `uninstall` refuses a skill folder with no receipt, the
  message now also names files left by an earlier uninstall as a cause, and
  says to move out any file you want to keep and delete the folder. A folder
  that an uninstall has already left behind must still be deleted by hand once.

## 0.2.6 - 2026-11-09

- Installer (Node): the install folder and the project check now resolve links
  by asking the operating system, so a relative link reached through another
  link leads to its real folder, and a link that leads nowhere (the folder it
  points to does not exist) is refused with exit 2 and nothing changed; create
  that folder, or remove the link. A 0.2.5 install that landed at the wrong
  place through such a relative link is no longer found by `verify` or
  `uninstall` and stays where it is; delete it by hand. The Python installer
  does not resolve links this way: at user scope it still installs through a
  link that leads nowhere and creates the missing folder.
- Installer: `install` (also with `--dry-run`), `verify` and `uninstall` now
  read the receipt in the skill folder and refuse a folder that another
  target or scope installed. This can happen when a skills folder is a link.
  Before, `uninstall --target claude` through a link could delete a codex
  install. Now the command exits 2 and changes nothing. `doctor` is not
  checked.
- Installer: a project-scope folder that resolves outside its project, for
  example a `.claude` that is a link out of the project, is refused. `install`
  (also `--dry-run`) refuses it before writing anything. Such a project worked
  in 0.2.5 and can no longer install at project scope: use `--scope user` or
  a real folder in the project.
- Installer: a receipt whose target or scope is missing or unknown is
  refused. The message says to delete the skill folder.
- Installer: if `~/.claude/skills` is a link to `~/.agents/skills`, the
  second target you use on that folder is now refused. The message names the
  owning target and the command that works (`--target <owner>`). `codex` and
  `generic-agents` share a folder by design and are still allowed.
- Installer: with `--json`, a failure may now carry a `code`. The codes are
  `installer.owner.mismatch`, `installer.project.escape`,
  `installer.receipt.owner_invalid` and `installer.receipt.missing`. A failed
  `verify` now also carries `passed: false`.
- Installer: when `install` or `uninstall` finds a folder with no receipt, as
  after `npx skills add`, the refusal now carries `installer.receipt.missing`
  and says how to recover. For `claude` and `codex` it gives the
  `npx skills remove` command. Other targets get the delete route. Nothing is
  changed. `verify` keeps its existing failure, with no code.
- `installer/USAGE.md` says the project's own installers are the supported
  route, with npm the primary one, what `npx skills add` does to an npm
  install, and how to recover. It also lists the ownership checks and their
  codes.
- Layout: the skill now lives in `skills/deeper-reading/` in the repository.
  `SKILL.md`, `VERSION`, `references/`, `scripts/` and the workflow modules
  moved there. `MANIFEST.json` names the folder in a new optional field,
  `skill.root`. The root `LICENSE` stays, and the skill folder holds a copy.
  If you installed by hand, copy `skills/deeper-reading/`, not the repository
  or ZIP root; or use `install`.
- Layout: the npm package and the release ZIP now hold the skill under
  `skills/deeper-reading/`, not at the package root. Each gains one file,
  the `LICENSE` copy inside the skill.
- Layout: the installed skill has the same 38 files as 0.2.5. The folder move
  changes no installed path; the module rename below changes six. A 0.2.5
  install still verifies and uninstalls. It upgrades unless you edited or
  deleted a file the installer put there, as in 0.2.5 (see Compatibility).
- Layout: `npx skills add` on the repository (checked with `skills@1.7.6`)
  finds one skill and installs those 38 files, not the whole repository. This
  is the same list as an npm install.
- Layout: the two repository helper skills in `.github/skills/` are marked
  internal, so `npx skills add` does not install them by default.
- Installer: a `skill.root` that is not a relative path, has a `..` segment,
  resolves outside the package or has no `SKILL.md` is refused. `doctor`,
  `install` and `verify` exit 2 in both installers, and Node `uninstall` does
  too; Python `uninstall` does not read the manifest. `doctor` in the Python
  installer now reads the manifest, so it also exits 2 when the manifest is
  missing or damaged. It did not read it before. The Node `doctor` already
  exited 2 in that case.
- Installer: in the Node installer, a `skill.root` that lies beneath a file or
  beneath a symlink loop is refused with one error; on Linux it gave a raw
  filesystem error.
- Installer: on Python before 3.13, a symlink loop in `skill.root` (`doctor`,
  `install`), in a payload entry (`install`) or in the target folder
  (`install`, `install --dry-run`, `uninstall`) now exits 2 with an error
  message. It was a traceback.
- Installer: if an install or upgrade fails after it replaced the skill folder,
  and the installer then cannot remove the new folder (a file in it is open in
  another program, or the Python installer meets a read-only file on Windows),
  it no longer deletes your previous install. Before, the previous install and
  any files you had added to the skill folder were deleted and a half-removed
  folder was left. Now the previous install stays in a hidden
  `.deeper-reading.backup-<id>` folder beside the skill folder, and the error
  (exit 2, as before) ends with `the previous install is in <path>`. To restore
  it, delete the leftover skill folder or move it out of the skills folder, and
  rename the backup folder to `deeper-reading`. 0.2.5 has the same defect. A
  failure that rolls back cleanly is unchanged and leaves no backup.
- Layout: the six workflow modules are now plain files at
  `modules/<name>.md`, for example `modules/exhaustive-document-traversal.md`,
  and no module is named `SKILL.md`. Before, in the installed skill, each sat
  at `skills/<name>/SKILL.md`, so a client that collects every `SKILL.md`, as
  Codex does, found them beside the real skill. `MANIFEST.json` `payload`
  lists `modules` where it listed `skills`, and both installers refuse a
  package whose payload lacks `modules`. The installed skill still has 38
  files. An upgrade from 0.2.5 removes the old `skills/<name>/SKILL.md`
  files; each installer has a test for it.
- Layout: module links are paths from the skill root (`references/...`, not
  `../../references/...`), and module commands use `<skill-root>`. The root
  `SKILL.md` says that `<skill-root>` and relative paths in a module mean the
  folder that holds `SKILL.md`.
- Skill: `references/evidence.md` now names which events make a passed
  verification stale (the verification node's own `node_passed` must come
  before `verification_passed`) and says the `qa` names are the run's own.
- Skill: a phase-receipt row written after its gate, or a module read before
  its phase, is no longer a failure that blocks Done: note it and carry on.
  Before, an agent that wrote a receipt late could never honestly finish the
  run.
- Skill: the per-chunk steps now say each verdict goes in the draft and
  `build_evidence.py` builds `evidence/chunk-evidence.json` after the last
  chunk, as the builder requires; and `references/evidence.md` names the two
  `source.authority` values the verifier accepts.
- The `description` in `SKILL.md` now says what the skill does (formats, a
  verdict for every chunk, a verifier that blocks Done) as well as when to use
  it. A test checks that it is one line, unquoted YAML and at most 1,024
  characters.
- CI: the lint job now runs `agentskills validate skills/deeper-reading`,
  with `skills-ref` pinned to 0.1.1.
- Docs: `CONTRIBUTING.md`, `AGENTS.md` and `installer/USAGE.md` name
  `modules/<name>.md` in place of the old `skills/` module paths.
- Docs: `README.md` is rewritten for a reader deciding whether to use the
  skill, and it is the page npm shows. `docs/examples/` holds a real run to
  check with the verifier, and `AUDIT.md` and `MUTATION_REPORT.md` moved to
  `docs/history/0.2.0/`.

### Compatibility

- An upgrade is refused with `modified managed files` when you edited or
  deleted any file the installer put in the skill folder, as in 0.2.5. This
  includes the six module files under `skills/`, which 0.2.6 replaces with
  `modules/<name>.md`. Copy your edits out first, then run `uninstall --force`,
  which removes the edited files.
- `uninstall` keeps files the installer does not own, and running the skill's
  scripts creates some (`scripts/__pycache__`). If `uninstall` reports
  `preserved_root: true`, delete the `deeper-reading` folder by hand before you
  run `install` again; otherwise `install` refuses with
  `installer.receipt.missing`. The `npx skills remove` command in that message
  does not clear this folder. This was so in 0.2.5 too.

## 0.2.5 - 2026-11-08

- `README.md` is no longer installed into the skill directory, and an upgrade
  from an earlier release removes it. npm and the release ZIP still include it.
- `CONTRIBUTING.md` is no longer in the release ZIP.
- `oai-native` guidance lives in `references/oai-native.md` and is read only
  when the document profile is or becomes `oai-native`.
- `references/run-workspace.md` (the run-root layout and the `--run-root`
  extractor commands) is now read before extraction.
- Markdown: an image link whose destination uses a character reference,
  such as `[figure](plot&#46;png)`, is now recorded as media. The recorded
  reference keeps the original spelling. A destination that decodes to a
  fragment (`p&num;.png` is the file `p`) is no longer recorded as an image.
- Markdown: in raw HTML, an attribute name inside another attribute's value
  (`<div title="class=example" class="mermaid">`,
  `<img title="src=x.png" src="y.png">`) no longer hides a diagram or
  records the wrong image. When a tag repeats an attribute, the last value
  is used, as in the HTML extractor.
- Markdown: a numeric character reference of more than 4300 digits in a
  raw-HTML attribute no longer stops extraction with an error.

### Compatibility

- A user who edited or deleted the installed `README.md` gets
  `modified managed files` on upgrade. Run `uninstall --force` and then
  install again; a plain install over a modified target is also refused.
- A run folder made with 0.2.4 from a Markdown source whose media list
  changed fails reproduction (`reproduction.mismatch`) until the source is
  re-extracted and the evidence rebuilt, because the verifier compares the
  whole manifest, including its media list. That happens when an image link
  destination uses a character reference that changes the file extension or
  the fragment (`plot&#46;png`, `p&num;.png`), or when raw HTML repeats an
  attribute or has an attribute name inside another attribute's value.

## 0.2.4 - 2026-11-08

- Verifier: it deletes an existing `dod.json` file in the run root before it
  writes a new one, so a run that fails after that point leaves no stale
  passing file. The exit code stays the authority: a read-only or symlinked
  `dod.json` still fails the run (exit 1) and is left in place.
- Verification of very large runs (tens of thousands of chunks) is much faster.
- HTML: text after an unclosed or mismatched heading is no longer lost. Words in
  table cells, at `<br>` and in `<pre>` no longer merge, and table and `<pre>`
  blocks end with one newline.
- DOCX: text boxes are read once, field instructions no longer leak into the
  text, and deleted, inserted and moved text is kept with `[deleted: ...]` /
  `[inserted: ...]` markers.
- Markdown: a fence closes only on a matching closer. One-column and one-dash
  tables are tables, `## Using C#` keeps its `#`, and fence and table blocks no
  longer glue to the next line.
- Extraction exits 1 with a "no extractable text" message when a source yields
  no text at all, instead of writing an empty manifest. PDFs without a text
  layer point at OCR (the `oai-native` profile).
- Verifier: a ledger with unresolved nodes or unresolved failures now fails
  before `done` is appended (`done.node.unresolved`,
  `done.failure.unresolved`); such ledgers used to pass until `done` existed.
- Verifier: any exception raised while validating a ledger now yields
  `ledger.validation.error` and rewrites `dod.json` with `passed: false` (a
  stale passing `dod.json` no longer survives); a non-object chunk `locator`
  reports `coverage.chunk.atomic_kind.missing` instead of crashing.
- Verifier: a run folder copied to another location now verifies, as long as
  `source.local_path` in `run.json` still resolves there (a path relative to the
  run folder moves with it). The extraction reproduction no longer compares the
  absolute `source.path`; the bytes stay bound by `sha256` and `size`.
- Installers (Windows): `--target copilot`, `--target gemini` and `--target auto`
  now work when the host CLI is a `.cmd` shim, in both the Python and Node
  installers. A `.cmd` or `.bat` host path containing any of `" % & | < > ^ ! ( ) , ; =` or a
  line break is refused: host discovery is reported as `failed` and the shim is
  not run.
- Installers (all platforms): host lookup searches only absolute `PATH` entries,
  in both the Python and Node installers: never the current directory, and no
  relative entry such as `bin` or `node_modules/.bin`.
- Installers: if removing the old backup fails after an upgrade has put the new
  version in place, the install stays committed instead of rolling back. The
  install result gains an additive `warnings` key naming the leftover backup to
  remove by hand.
- Installers: a corrupt install receipt (invalid JSON, not an object, or
  `payload_hashes`, `document_status` or `host_discovery` not an object) makes
  install, verify and uninstall stop with `invalid installation receipt` (exit
  2) and remove nothing.
- Node installer: `install` with an unready document profile now reports
  `state: blocked` with exit 2 and changes nothing, as the Python installer does.
- Docs: `references/evidence.md` now carries a worked first run (a one-chunk
  source, its commands, a `run.json` and a draft verdict) that a test drives
  through the real scripts to `passed: true`. The `run.json`, event and draft
  verdict shapes and the preflight receipts layout are documented, and
  `definition-of-done.md` says which proofs the verifier only checks for
  existence.
- Installers: `LICENSE` is now installed with the skill. Upgrading an existing
  install adds it as a managed file.
- Extraction: Markdown, HTML and DOCX extractors now record images, SVG,
  diagrams and embedded objects (Markdown and HTML images, Markdown links to
  image files, inline SVG, mermaid blocks and diagram fences, `<object>` and
  `<embed>`; DOCX drawings, VML images
  and OLE objects in every story part). They appear in an optional top-level
  `media` list of the manifest (`media-0001`, with chunk, kind, syntax,
  reference and alt text). Chunk text, ids and hashes do not change, and a
  manifest without media is byte-identical to before. PDF media is not
  recorded. In Markdown, media outside a closed, well-formed fenced code block
  counts, inline code and HTML comments included, so a doubtful case costs a
  `not_read` disposition. Known limits: a fence-looking line inside an HTML
  comment or `<pre>` pairs with a later fence, and brackets and parentheses
  nest one level only.
- Evidence: format QA gives every media reference a disposition in a top-level
  `media` list of the chunk evidence ledger: `read` (with the host vision tool
  and a summary) or `not_read` (with a reason). `build_evidence.py` rejects a
  draft whose list does not match the manifest, and the verifier reports
  `media.disposition.missing`, `.unknown`, `.duplicate` and `.invalid`. The
  check proves each reference has a disposition, not that the media was
  understood.
- Reports: `TRAVERSAL_REPORT.md` gains media counts and a `## Media` table when
  the manifest has media, and `inspect_chunks.py` lists each chunk's media (and
  `media:N` in `--summary`) so the ids are known before the ledger exists.

### Compatibility

- Run folders made with 0.2.3 for HTML, DOCX or Markdown sources whose extraction
  changed fail reproduction until the source is re-extracted (chunk text, ids and
  hashes change).
- Run folders whose Markdown, HTML or DOCX source holds media no longer
  reproduce from their earlier manifest: the verifier reports
  `reproduction.mismatch`, with the hint "manifest predates media recording;
  re-extract" when only the `media` list differs. Re-extract the source, add a
  `media` list of dispositions to the draft, rebuild the ledger with
  `build_evidence.py`, re-render `TRAVERSAL_REPORT.md`, and record the new
  manifest hash in `run.json` (`chunking.manifest_sha256`), then verify.
- The verifier finding codes `preflight.legacy` and `events.legacy` are removed.
  Ledgers carrying the four old preflight keys (such as `using_superpowers_read`)
  or `systematic_debugging` / `brainstorming` events now verify instead of
  failing.
- A host CLI reachable only through a relative `PATH` entry is no longer
  auto-detected by the installers. Use `--target`, or put an absolute directory
  on `PATH`.

## 0.2.3 - 2026-11-07

Combines the v0.2.2 structured-verification work with installer and script
hardening. It is the first release on npm (`npx deeper-reading`), and on GitHub
Releases with the distribution ZIP and its SHA-256.

- Shared Python/Node transaction locks cover ownership reads, staging,
  replacement, discovery, receipts, rollback, cleanup and uninstall.
- Discovery requires an exact enabled skill record; failed processes and
  unsupported output formats produce diagnostics rather than false verification.
- Structured findings preserve `validate_run() -> list[str]` compatibility and
  add stable `codes` to `dod.json`. CLI verification uses one findings pass.
- PDF manifests carry backend/version/capability provenance, checked against
  the run ledger and fresh extraction. Page boundaries and empty-page order are
  preserved. Committed plain/encrypted fixtures replace the reportlab-dependent test.
- Output writes are atomic, reject input collisions, and guard run-root symlink
  escapes. Invalid ledger shapes, including JSON null, fail diagnostically.
- README reorganized around installation, commands, artifacts, and actual limits.
- ZIP builds use a defined runtime/installer inventory and atomic publication;
  private worktree files, old archives and source-overwriting outputs are excluded.

### Compatibility

- Regenerate pre-0.2.3 PDF manifests and their evidence; chunk boundaries changed
  and PDF ledgers now require the emitted `extraction` object.
- Copilot discovery needs `skill list --json`; unsupported older versions fail
  discovery. Gemini uses the documented list-record format.
- Old installers do not cooperate with the new lock. Never run mixed old/new
  installers against one target. Interrupted locks require deliberate recovery.
- PDF encryption is tested at extraction; the final verifier cannot receive a
  password. No OCR or layout-verification capability is added.

### Deferred from the exploratory v0.2.2 plan

- Building a new stdlib PDF parser is not part of this release. A synthetic
  fixture writer is not evidence that a general PDF reader is feasible.
- The findings catalogue is populated and checked against source declarations;
  exhaustive executed coverage of every individual finding code remains a
  separate test-coverage task. Existing mutation tests and new regression tests
  cover the demonstrated failures; no universal parser/security guarantee is claimed.
