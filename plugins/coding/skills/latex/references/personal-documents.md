# Personal documents

The rules for the CV and the theses. Read before changing or publishing them.

## The CV

The CV lives in the `cv` repo (`~/Documents/repos/cv`): a Deedy XeLaTeX template, fonts bundled repo-relative (`fonts/lato/`, `fonts/raleway/`), entry point `main.tex`.

### Sync with Overleaf

The personal Home Repo owns the remotes, the branch and PR flow, the Overleaf login and the repo hygiene rules. Read `~/Documents/repos/home-personal/docs/adr/0002-overleaf-as-cv-editing-home.md` before you change the CV.

- If a fetch fails with `could not read Password`, the Overleaf token is not stored yet. Ask the user to fetch once interactively. Never ask for tokens in chat or commit them.
- Never commit build artifacts (PDFs, logs) into the CV repo.

### Publish to the website

The personal website (`jakobhavtorn.github.io`) serves the CV at `data/cv.pdf`. After a source change:

1. Compile locally (SKILL.md Step 3).
2. Verify the text (SKILL.md Step 4) — the new content is present, the previous edition's stale strings are gone.
3. Copy the PDF to the website repo's `data/cv.pdf` on a feature branch and open a pull request. Never push to the website's default branch directly.

## The theses

The PhD thesis (`phd-thesis`) and master's thesis (`master-thesis`) repos are plain LaTeX repositories — local compiles only, no Overleaf remote. The same compile and verify steps apply. Commit policy follows each repo's own conventions.
