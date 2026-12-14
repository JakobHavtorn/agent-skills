# Troubleshooting catalog

Every entry: the error as tectonic prints it, the usual cause, the fix.

## Missing packages

**`error: failed to load package "X"` or `! LaTeX Error: File 'X.sty' not found.`**
The package name in the source does not match a package in the tectonic bundle.

- Check the spelling first; `fontawesome` vs `fontawesome5` is the classic pair
  — the old `fontawesome` package ships few icons and older templates assume it.
- Search CTAN for the real package name; some `.sty` files live inside a
  bundle (e.g. `xcolor.sty` is part of the `xcolor` package, but `algorithm2e`
  is its own).
- If the package exists but is missing from the tectonic bundle, options:
  vendor the `.sty` next to the document, or compile with MacTeX
  (`latexmk -xelatex`) which has everything.

## Undefined control sequences

**`! Undefined control sequence.` with the offending macro in the log.**

- A typo: `\runsubection` instead of `\runsubsection`.
- A command the class defines but a package must load: check the `.cls`.
- A Unicode character typed as a macro: `’` vs `\'e` — tectonic handles UTF-8
  natively; prefer literal characters.

## Fonts

**`error: cannot find font "X"` or `! fontspec error: "font-not-found".**

- Repo-relative `Path = fonts/...` in fontspec commands resolves against the
  main `.tex` file's directory — compile from there, not a parent.
- The font name must match a filename in the `Path` directory, without
  extension; check case.
- System fonts (no `Path=`) must be installed; tectonic uses fontconfig on
  macOS — `~/Library/Fonts` and `/Library/Fonts` both work.

**`font shape ... undefined` warnings** — fontspec substitutes a weight.
Cosmetic; silence with `BoldFont=`/`ItalicFont=` options if it matters.

## Engine and encoding

**`! Package inputenc Error: Unicode character X not set up for use with LaTeX.`**
The document loads `inputenc` but contains UTF-8 beyond its map. With tectonic
(XeTeX), drop `inputenc` and `fontenc` entirely — the engine is native UTF-8.

**`! LaTeX Error: Command \url already defined.`** — template loads `hyperref`
and `url` in a clashing order; remove one.

## Bibliographies

**References print as `[?]` or citation keys show raw.**
Run tectonic again — it reruns bibtex/biber until stable, but an interrupted
first run can leave one pass short. If `biber` data is malformed, its `.blg`
log names the entry.

## Tectonic specifics

**Slow first compile / "downloading" notes** — normal; the bundle cache fills
once (`~/Library/Caches/Tectonic`).

**`error: file "X" not found` for a local file** — pass the working directory:
run from the document directory, or list the file in the tectonic command.

**Shell-escape (`\write18`) is off by default** — tectonic enables it with
`-Z shell-escape`; only for trusted documents.

**Offline compile** — add `--only-cached` to use only cached packages.

## When the PDF looks wrong but compiles

- Overfull boxes pushing into margins: long words or URLs; `\sloppy` locally,
  or break manually.
- Missing glyph boxes (tofu): the font lacks the character — check the log's
  `Missing character` lines.
