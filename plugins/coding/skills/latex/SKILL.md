---
name: latex
description: >-
  Compile and fix LaTeX documents locally with tectonic. Build the
  CV, a thesis, a paper, or any .tex file into a PDF. Diagnose compile
  failures — missing packages, XeLaTeX and fontspec font errors, undefined
  control sequences.
  Use when the user says "compile my CV", "build the PDF", "this LaTeX will
  not compile", "update my thesis", "add this to my CV",
  or mentions tectonic, XeLaTeX, fontspec, or a .tex file.
---

# LaTeX

Compile LaTeX documents locally with tectonic — a self-contained XeTeX engine that downloads packages on demand — and follow the rules of each document's own repo.

## Step 1: Detect the toolchain and the document

```bash
command -v tectonic || echo "no tectonic"
command -v xelatex latexmk || echo "no tex live"
```

- **tectonic found** → proceed with tectonic (preferred: one binary, no TeX Live install, XeTeX engine).
- **only xelatex/latexmk (MacTeX)** → compile with `latexmk -xelatex` instead; the steps below are identical apart from the command.
- **neither** → install tectonic. On machines bootstrapped by the dotfiles repo, add `brew "tectonic"` to the Brewfile and apply chezmoi; a direct `brew install tectonic` works on any other macOS machine. Ask before installing system-wide packages.

Then find the document. The entry point is the newest `.tex` file that contains `\documentclass`; class files (`.cls`) and a `fonts/` directory next to it belong to the same document.

Gate: read the `AGENTS.md` of the document's repo, if it has one, before changing or publishing anything — it holds the document's own sync and publish rules.

## Step 2: Read the document before compiling

Check the source for things that change how it compiles:

| Signal in the source | Meaning |
|---|---|
| `\setmainfont`, `\usepackage{fontspec}` | Needs the XeTeX engine — tectonic provides it |
| `Path = fonts/...` in font commands | Fonts are repo-relative — compile from the document directory, never a parent |
| `\bibliography`, `\addbibresource` | Tectonic runs bibtex/biber automatically; a second `tectonic` run resolves references |
| Custom `.cls` next to the `.tex` | Bundle document; compile from its directory |

## Step 3: Compile

From the document directory, with a scratch output directory outside the repo:

```bash
mkdir -p "$SCRATCH" && tectonic -o "$SCRATCH" main.tex
```

- The first run on a machine downloads the TeX package bundle and can take minutes; later runs are fast. The cache lives in `~/Library/Caches/Tectonic`.
- Exit code 0 and a written PDF → Step 4.
- Any `error:` line → Step 5.
- `warning:` lines (underfull/overfull hbox, font shape substitutions) are cosmetic; note them, do not chase them unless the user cares about typography.

## Step 4: Verify the output

Agents without image input must verify by text extraction, not by looking:

```bash
uv run --no-project --with pypdf python -c "
from pypdf import PdfReader
r = PdfReader('$SCRATCH/main.pdf')
t = '\n'.join(p.extract_text() for p in r.pages)
print(len(r.pages), 'pages')
for probe in ['expected string 1', 'expected string 2']:
    print(probe, 'FOUND' if probe in t else 'MISSING')"
```

Gate: page count plausible, and every probe found — especially strings that should have changed, and stale strings that must be gone.

## Step 5: Fix failures

Route by error class; the catalog with fixes is `references/troubleshooting.md`. The frequent ones:

- Package not found → wrong package name or not in the tectonic bundle.
- Undefined control sequence → typo or missing `\usepackage`.
- Font not found → `Path=` is wrong, or compile ran from the wrong directory.

Re-run Step 3 after each fix. Two failed guesses on the same error → read the reference file before the third.

## Step 6: Follow the document's own flow

Sync and publish as the `AGENTS.md` of the document's repo says. Without such rules, stop at the verified PDF. Commit build artifacts only when the repo already tracks them.

## Step 7: Report

1. What compiled: document, entry file, engine and version.
2. Output: PDF path, page count, size.
3. Probes: expected strings found, stale strings gone.
4. Warnings: count and the notable ones, or none.
5. Next actions: publish step, remotes pushed, open PRs.

## Defaults

| Parameter | Default | When to deviate |
|---|---|---|
| Engine | tectonic | MacTeX machines: `latexmk -xelatex` |
| Working directory | The `.tex` file's directory | Never a parent — relative font paths break |
| Output directory | Scratch dir outside the repo | The source repo stays free of artifacts |
| Compile count | Once; rerun on fix or if references unresolved | Bibliographies can need a second pass |
| Warnings | Report, do not fix | User asks for typographic polish |

## Reference Files

- `references/troubleshooting.md` — error catalog: package, font, engine, and tectonic-specific failures with fixes.
